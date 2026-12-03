"""Nocturne Game Companion — Flask application starter."""
import json
import os
import shutil
import sqlite3
import subprocess
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "nocturne.db"
app = Flask(__name__, template_folder="app/templates", static_folder="app/static")
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)

MAX_SESSION_MINUTES = 1440


def find_racket():
    """Find the Racket CLI, including common macOS application installs."""
    executable = shutil.which("racket")
    if executable:
        return executable
    applications = Path("/Applications")
    if applications.exists():
        for candidate in sorted(applications.glob("Racket*/bin/racket"), reverse=True):
            if candidate.is_file():
                return str(candidate)
    return None


def call_racket_dsl(filename, payload):
    """Send JSON to a Racket DSL and return its JSON response, if available."""
    executable = find_racket()
    if not executable:
        return None, "Racket CLI not found"
    try:
        completed = subprocess.run(
            [executable, str(BASE_DIR / filename), "serve"],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if completed.returncode != 0:
            app.logger.warning("Racket DSL %s failed: %s", filename, completed.stderr.strip())
            return None, "Racket DSL returned an error"
        return json.loads(completed.stdout), "Racket DSL active"
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        app.logger.warning("Could not call Racket DSL %s: %s", filename, exc)
        return None, "Racket DSL unavailable"


def nightowl_filter_ids(games, genre, max_price, min_rating):
    """Use NightOwl in Racket when possible; preserve a Python fallback."""
    payload = {
        "genre": genre,
        "max_price": max_price,
        "min_rating": min_rating,
        "games": [
            {"id": game["id"], "genre": game["genre"],
             "price": float(game["price"]), "rating": float(game["rating"])}
            for game in games
        ],
    }
    result, status = call_racket_dsl("DSL_1.rkt", payload)
    if result is not None and result.get("ok") is True:
        return set(result.get("matching_ids", [])), status

    # Fallback keeps the website usable if Racket is not installed or a DSL fails.
    matching_ids = {
        game["id"] for game in games
        if (not genre or game["genre"].casefold() == genre.casefold())
        and float(game["price"]) <= max_price
        and float(game["rating"]) >= min_rating
    }
    return matching_ids, "Python fallback (" + status + ")"


def validate_session_with_dsl(title, minutes):
    """Validate a session through SessionGuard, with a safe Python fallback."""
    result, status = call_racket_dsl(
        "DSL_2.rkt",
        {"title": title, "minutes": minutes, "max_minutes": MAX_SESSION_MINUTES},
    )
    if result is not None and isinstance(result.get("errors"), list):
        return result["errors"], status

    errors = []
    if not isinstance(title, str) or not title.strip():
        errors.append("A game title is required.")
    if not isinstance(minutes, (int, float)) or minutes <= 0:
        errors.append("Duration must be greater than zero.")
    elif minutes > MAX_SESSION_MINUTES:
        errors.append("Duration exceeds the configured limit of 1440 minutes.")
    return errors, "Python fallback (" + status + ")"

class Game:
    """OOP domain model for a catalog game."""
    def __init__(self, game_id, title, genre, platform, price, rating, description):
        self.id, self.title, self.genre, self.platform = game_id, title, genre, platform
        self.price, self.rating, self.description = float(price), float(rating), description

class GamingSession:
    """OOP domain model for a saved play session."""
    def __init__(self, session_id, game_title, minutes, played_on, notes):
        self.id, self.game_title = session_id, game_title
        self.minutes, self.played_on, self.notes = int(minutes), played_on, notes

@contextmanager
def get_db():
    """Open a database connection and always close it after the operation."""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS games (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL UNIQUE, genre TEXT NOT NULL, platform TEXT NOT NULL,
          price REAL NOT NULL CHECK(price >= 0),
          rating REAL NOT NULL CHECK(rating >= 0 AND rating <= 5),
          description TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          game_id INTEGER NOT NULL,
          minutes INTEGER NOT NULL CHECK(minutes > 0),
          played_on TEXT NOT NULL, notes TEXT NOT NULL DEFAULT '',
          FOREIGN KEY(game_id) REFERENCES games(id)
        );
        """)
        if db.execute("SELECT COUNT(*) FROM games").fetchone()[0] == 0:
            db.executemany("""INSERT INTO games
              (title, genre, platform, price, rating, description) VALUES (?, ?, ?, ?, ?, ?)""", [
              ("Moonlit Vale", "RPG", "PC", 29.99, 4.7, "A story-driven fantasy adventure through a sleeping kingdom."),
              ("Star Circuit", "Racing", "PC / Console", 19.99, 4.2, "A fast arcade racer across neon orbital tracks."),
              ("Dreambound", "Adventure", "PC / Console", 24.99, 4.5, "Explore a surreal world shaped by memories and dreams."),
              ("Ashen Kingdom", "RPG", "PC", 39.99, 4.8, "A challenging RPG about a fallen realm."),
              ("Pixel Harbor", "Simulation", "PC / Console", 14.99, 4.0, "Build a small coastal town."),
              ("Quiet Orbit", "Puzzle", "PC / Console", 9.99, 4.3, "Solve spatial puzzles aboard a drifting station.")
            ])

# Functional component: filters and ranks data without mutating the input collection.
def recommend_games(games, genre="", max_price=100.0, min_rating=0.0):
    matching = [g for g in games
                if (not genre or g["genre"].casefold() == genre.casefold())
                and float(g["price"]) <= max_price
                and float(g["rating"]) >= min_rating]
    return sorted(matching, key=lambda g: float(g["rating"]), reverse=True)

def fetch_games():
    # Declarative SQL query specifies which catalog rows are needed.
    with get_db() as db:
        rows = db.execute("""SELECT id, title, genre, platform, price, rating, description
                             FROM games ORDER BY title ASC""").fetchall()
    return [Game(
        row["id"], row["title"], row["genre"], row["platform"],
        row["price"], row["rating"], row["description"]
    ) for row in rows]

def fetch_sessions():
    with get_db() as db:
        rows = db.execute("""SELECT sessions.id, games.title AS game_title, sessions.minutes,
                             sessions.played_on, sessions.notes
                             FROM sessions JOIN games ON games.id = sessions.game_id
                             ORDER BY sessions.played_on DESC, sessions.id DESC""").fetchall()
    return [GamingSession(
        row["id"], row["game_title"], row["minutes"],
        row["played_on"], row["notes"]
    ) for row in rows]

def fetch_play_history(limit=10):
    """Return recent play activity without including private session notes."""
    with get_db() as db:
        rows = db.execute(
            """SELECT games.title AS game_title, sessions.minutes, sessions.played_on
               FROM sessions JOIN games ON games.id = sessions.game_id
               ORDER BY sessions.played_on DESC, sessions.id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def build_ai_request(description, catalog, play_history):
    """Build a catalog-grounded AI request with optional recent play context."""
    catalog_text = "\\n".join(
        f"- {game.title} | Genre: {game.genre} | Platform: {game.platform} | "
        f"Price: ${game.price:.2f} | Rating: {game.rating:.1f}/5 | "
        f"Description: {game.description}"
        for game in catalog
    )
    if play_history:
        history_text = "\\n".join(
            f"- {item['game_title']} ({item['minutes']} minutes)"
            for item in play_history
        )
    else:
        history_text = "No gaming sessions have been recorded yet."
    return (
        f"Player request: {description}\\n\\n"
        f"Recent play history (most recent first):\\n{history_text}\\n\\n"
        f"Available game catalog:\\n{catalog_text}"
    )

@app.route("/", methods=["GET"])
def index():
    # Imperative workflow: parse inputs, validate, fetch, transform, and render.
    genre = request.args.get("genre", "").strip()
    error = None
    try:
        max_price = float(request.args.get("max_price", "50"))
        min_rating = float(request.args.get("min_rating", "0"))
        if max_price < 0 or not 0 <= min_rating <= 5:
            raise ValueError
    except ValueError:
        max_price, min_rating = 50.0, 0.0
        error = "Enter a non-negative price and a rating between 0 and 5."
    games = fetch_games()
    game_rows = [g.__dict__ for g in games]
    matching_ids, nightowl_status = nightowl_filter_ids(
        game_rows, genre, max_price, min_rating
    )
    recommendations = recommend_games(game_rows, genre, max_price, min_rating)
    recommendations = [game for game in recommendations if game["id"] in matching_ids]
    sessions = fetch_sessions()
    with get_db() as db:
        total_minutes = db.execute("SELECT COALESCE(SUM(minutes), 0) FROM sessions").fetchone()[0]
        session_count = db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    return render_template("index.html", games=games, recommendations=recommendations,
        sessions=sessions, genre=genre, max_price=max_price, min_rating=min_rating,
        error=error, total_minutes=total_minutes, session_count=session_count,
        nightowl_status=nightowl_status,
        sessionguard_status=("Racket DSL ready" if find_racket() else "Python fallback (Racket CLI not found)"))

@app.route("/sessions", methods=["POST"])
def add_session():
    try:
        game_id = int(request.form.get("game_id", ""))
        minutes = int(request.form.get("minutes", ""))
        if minutes < 1:
            raise ValueError
    except ValueError:
        flash("Choose a game and enter a session duration from 1 to 1440 minutes.", "error")
        return redirect(url_for("index"))
    notes = request.form.get("notes", "").strip()[:500]
    with get_db() as db:
        game = db.execute("SELECT id, title FROM games WHERE id = ?", (game_id,)).fetchone()
        if game is None:
            flash("That game could not be found.", "error")
            return redirect(url_for("index"))
        validation_errors, validation_status = validate_session_with_dsl(game["title"], minutes)
        if validation_errors:
            for message in validation_errors:
                flash(message, "error")
            return redirect(url_for("index"))
        db.execute("INSERT INTO sessions (game_id, minutes, played_on, notes) VALUES (?, ?, ?, ?)",
                   (game_id, minutes, datetime.now().strftime("%Y-%m-%d %H:%M"), notes))
    flash("Gaming session saved. SessionGuard validation: " + validation_status + ".", "success")
    return redirect(url_for("index"))

@app.route("/ai-assistant", methods=["POST"])
def ai_assistant():
    """Use the OpenAI Responses API to make catalog-grounded game suggestions."""
    description = request.form.get("description", "").strip()[:1000]
    if not description:
        flash("Enter what you want to play first.", "error")
        return redirect(url_for("index"))

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        flash(
            "The AI assistant needs an API key. Set OPENAI_API_KEY in Terminal, "
            "restart the app, and try again. See README.md for setup instructions.",
            "error",
        )
        return redirect(url_for("index"))

    try:
        from openai import OpenAI

        catalog = fetch_games()
        play_history = fetch_play_history()
        ai_input = build_ai_request(description, catalog, play_history)
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions=(
                "You are the Nocturne Game Companion, a helpful game discovery assistant. "
                "Recommend only games that appear in the supplied catalog. Never invent titles, "
                "prices, platforms, or ratings. If nothing fits, say so and suggest the closest "
                "available options. Give up to three recommendations with a short reason for "
                "each, and mention any trade-offs. Keep the answer clear and concise."
            ),
            input=ai_input,
            max_output_tokens=350,
        )
        answer = (response.output_text or "The assistant did not return a suggestion.").strip()
        flash("AI suggestions: " + answer, "info")
    except Exception as exc:
        # Keep technical details in the server console; do not expose secrets to the page.
        app.logger.exception("AI assistant request failed")
        flash(
            "The AI request failed. Check that your API key is valid, your API account "
            "has access to the selected model, and your connection is working. Details "
            "are available in the Terminal output.",
            "error",
        )
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    debug_enabled = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(debug=debug_enabled)
