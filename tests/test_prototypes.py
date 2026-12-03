"""Smoke tests for the four standalone paradigm prototypes."""
import importlib.util
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PrototypeTests(unittest.TestCase):
    def test_imperative_prototype_filters_and_ranks(self):
        mod = load_module("imperative_prototype", "prototypes/imperative.py")
        result = mod.recommend_games(mod.GAMES, "RPG", 35)
        self.assertEqual([g["title"] for g in result], ["Moonlit Vale"])

    def test_object_oriented_prototype_filters_and_ranks(self):
        mod = load_module("oop_prototype", "prototypes/object_oriented.py")
        result = mod.sample_catalog().recommend("RPG", 35)
        self.assertEqual([g.title for g in result], ["Moonlit Vale"])

    def test_declarative_sql_prototype_returns_expected_rows(self):
        db = sqlite3.connect(":memory:")
        script = (ROOT / "prototypes/declarative.sql").read_text()
        db.executescript(script)
        rows = db.execute(
            "SELECT title FROM games WHERE lower(genre)=lower(?) AND price <= ? ORDER BY rating DESC",
            ("RPG", 35),
        ).fetchall()
        self.assertEqual(rows, [("Moonlit Vale",)])
        db.close()

    def test_functional_prototype_source_contains_rackunit_checks(self):
        # The executable Racket test is run with `raco test` when Racket is installed.
        source = (ROOT / "prototypes/functional.rkt").read_text()
        self.assertIn("(module+ test", source)
        self.assertIn("check-equal?", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
