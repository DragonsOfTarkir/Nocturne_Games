"""Unit and integration tests for Nocturne Game Companion."""
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as app_module
from app import (
    recommend_games,
    nightowl_filter_ids,
    validate_session_with_dsl,
    call_racket_dsl,
    find_racket,
    build_ai_request,
    Game,
)

GAMES = [
    {"id": 1, "title": "Moonlit Vale", "genre": "RPG", "price": 29.99, "rating": 4.7},
    {"id": 2, "title": "Ashen Kingdom", "genre": "RPG", "price": 39.99, "rating": 4.8},
    {"id": 3, "title": "Star Circuit", "genre": "Racing", "price": 19.99, "rating": 4.2},
]


class RecommendationUnitTests(unittest.TestCase):
    def test_genre_and_price_filters(self):
        result = recommend_games(GAMES, "RPG", 35)
        self.assertEqual([game["title"] for game in result], ["Moonlit Vale"])

    def test_results_are_sorted_by_rating(self):
        result = recommend_games(GAMES, "", 50)
        self.assertEqual(
            [game["title"] for game in result],
            ["Ashen Kingdom", "Moonlit Vale", "Star Circuit"],
        )

    def test_minimum_rating_filter(self):
        result = recommend_games(GAMES, "", 50, 4.5)
        self.assertEqual(
            [game["title"] for game in result],
            ["Ashen Kingdom", "Moonlit Vale"],
        )

    def test_no_matches(self):
        self.assertEqual(recommend_games(GAMES, "Puzzle", 10), [])

    def test_original_game_list_is_not_reordered_or_changed(self):
        original = [dict(game) for game in GAMES]
        recommend_games(GAMES, "", 50)
        self.assertEqual(GAMES, original)

    def test_nightowl_fallback_filters_ids(self):
        with patch.object(app_module, "call_racket_dsl", return_value=(None, "Racket CLI not found")):
            ids, status = nightowl_filter_ids(GAMES, "RPG", 35, 4.0)
        self.assertEqual(ids, {1})
        self.assertIn("Python fallback", status)

    def test_nightowl_uses_ids_returned_by_racket(self):
        with patch.object(
            app_module, "call_racket_dsl",
            return_value=({"ok": True, "matching_ids": [2]}, "Racket DSL active"),
        ):
            ids, status = nightowl_filter_ids(GAMES, "RPG", 35, 4.0)
        self.assertEqual(ids, {2})
        self.assertEqual(status, "Racket DSL active")

    def test_sessionguard_fallback_rejects_too_long_session(self):
        with patch.object(app_module, "call_racket_dsl", return_value=(None, "test error")):
            errors, status = validate_session_with_dsl("Moonlit Vale", 1500)
        self.assertTrue(any("limit" in error.lower() for error in errors))
        self.assertIn("Python fallback", status)


class FlaskApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test_nocturne.db"
        self.database_patch = patch.object(app_module, "DATABASE", self.database_path)
        self.database_patch.start()
        app_module.init_db()
        app_module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app_module.app.test_client()

    def tearDown(self):
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def session_count(self):
        with app_module.get_db() as db:
            return db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]

    def first_game_id(self):
        with app_module.get_db() as db:
            return db.execute("SELECT id FROM games ORDER BY id LIMIT 1").fetchone()[0]

    def test_home_page_loads_and_shows_catalog(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Moonlit Vale", response.data)
        # The current page does not display a separate NightOwl status label.
        # LiveRacketIntegrationTests verify NightOwl directly.

    def test_filter_form_shows_matching_recommendation(self):
        response = self.client.get("/?genre=RPG&max_price=35&min_rating=4.0")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Moonlit Vale", response.data)
        # Ashen Kingdom remains in the session dropdown even when filtered out
        # of recommendations, so check only the recommendation grid.
        html = response.data.decode("utf-8")
        match = re.search(
            r'<div class="game-grid">(.*?)</section>',
            html,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(match, "Recommendation grid was not found")
        self.assertNotIn("Ashen Kingdom", match.group(1))

    def test_invalid_filter_input_shows_validation_message(self):
        response = self.client.get("/?max_price=-1&min_rating=9")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter a non-negative price", response.data)

    def test_valid_session_is_saved(self):
        response = self.client.post("/sessions", data={
            "game_id": str(self.first_game_id()), "minutes": "90", "notes": "Test session"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Gaming session saved", response.data)
        self.assertEqual(self.session_count(), 1)

    def test_session_over_limit_is_rejected(self):
        response = self.client.post("/sessions", data={
            "game_id": str(self.first_game_id()), "minutes": "1441", "notes": "Too long"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"exceeds the configured limit", response.data)
        self.assertEqual(self.session_count(), 0)

    def test_zero_minute_session_is_rejected(self):
        response = self.client.post("/sessions", data={
            "game_id": str(self.first_game_id()), "minutes": "0"
        }, follow_redirects=True)
        self.assertIn(b"duration from 1 to 1440", response.data.lower())
        self.assertEqual(self.session_count(), 0)

    def test_unknown_game_is_rejected(self):
        response = self.client.post("/sessions", data={
            "game_id": "99999", "minutes": "30"
        }, follow_redirects=True)
        self.assertIn(b"could not be found", response.data)
        self.assertEqual(self.session_count(), 0)

    def test_ai_request_includes_recent_play_history_and_catalog(self):
        catalog = [Game(1, "Moonlit Vale", "RPG", "PC", 29.99, 4.7, "Fantasy story")]
        history = [{"game_title": "Star Circuit", "minutes": 75, "played_on": "2026-11-30 20:00"}]
        prompt = build_ai_request("Something relaxing", catalog, history)
        self.assertIn("Something relaxing", prompt)
        self.assertIn("Star Circuit (75 minutes)", prompt)
        self.assertIn("Moonlit Vale", prompt)
        self.assertNotIn("played_on", prompt)

    def test_play_history_returns_saved_sessions_without_notes(self):
        game_id = self.first_game_id()
        self.client.post("/sessions", data={
            "game_id": str(game_id), "minutes": "45", "notes": "Private test note"
        })
        history = app_module.fetch_play_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["minutes"], 45)
        self.assertNotIn("notes", history[0])

    def test_blank_ai_request_is_rejected(self):
        response = self.client.post("/ai-assistant", data={"description": "   "}, follow_redirects=True)
        self.assertIn(b"Enter what you want to play first", response.data)

    def test_missing_api_key_is_handled(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            response = self.client.post(
                "/ai-assistant", data={"description": "A story-driven RPG"}, follow_redirects=True
            )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"AI assistant needs an API key", response.data)


@unittest.skipUnless(find_racket(), "Racket CLI is not installed; live DSL tests skipped")
class LiveRacketIntegrationTests(unittest.TestCase):
    def test_nightowl_racket_process_returns_matching_game_ids(self):
        payload = {
            "genre": "RPG", "max_price": 35, "min_rating": 4.0,
            "games": GAMES,
        }
        result, status = call_racket_dsl("DSL_1.rkt", payload)
        self.assertEqual(status, "Racket DSL active")
        self.assertIsNotNone(result)
        self.assertTrue(result["ok"])
        self.assertEqual(result["matching_ids"], [1])

    def test_sessionguard_accepts_valid_session(self):
        result, status = call_racket_dsl(
            "DSL_2.rkt",
            {"title": "Moonlit Vale", "minutes": 90, "max_minutes": 1440},
        )
        self.assertEqual(status, "Racket DSL active")
        self.assertEqual(result["errors"], [])

    def test_sessionguard_rejects_session_over_limit(self):
        result, status = call_racket_dsl(
            "DSL_2.rkt",
            {"title": "Moonlit Vale", "minutes": 1500, "max_minutes": 1440},
        )
        self.assertEqual(status, "Racket DSL active")
        self.assertTrue(any("limit" in error.lower() for error in result["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
