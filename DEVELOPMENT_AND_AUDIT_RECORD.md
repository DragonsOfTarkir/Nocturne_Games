# Development and Paradigm Audit Record

## Audited deliverable

The main deliverable reviewed is the Nocturne Game Companion Flask application and its supporting prototypes and Racket DSLs. The source is organized so the four required paradigms have separate, identifiable jobs.

## Initial implementation prompt

The following is the exact initial project prompt retained with the project record (October 19, 2026):

> For Nocturne Games Step 6, I choose the product: Nocturne Game Companion, a player-facing app for game recommendations, gaming-session tracking, and personalized game discovery. Preferred main programming language: Python with Flask. Help me begin implementation, including the four paradigm prototypes.

## Preserved baseline source

The folder `audit_evidence/original_source_snapshot/` contains the source files from the first complete project archive supplied for review (October 20, 2026). It is kept separately from the current application so changes can be compared. The snapshot contains the Flask application, prototypes, DSLs, tests, templates, styles, and README. It does not include the virtual environment or local database.

The available project record preserves the initial implementation prompt and this baseline source snapshot. It does not contain a complete verbatim log of every later correction request, so no later wording is reconstructed or presented as an exact prompt.

## Source review and corrections

| File / component | Intended role | Review finding | Current treatment |
|---|---|---|---|
| `app.py` Flask routes | Imperative | Routes parse form data, validate it, sequence database work, and handle errors. | Kept as the request workflow; automated route tests cover normal and invalid inputs. |
| `Game` and `GamingSession` | Object-oriented | The classes represent catalog games and saved play sessions. | Kept as the domain models. |
| `recommend_games` | Functional style | Filtering and sorting return a new list instead of changing the source collection. | Kept; tests check filtering, ranking, and unchanged input. |
| SQLite access | Declarative | SQL statements describe the records and totals the app needs. | Kept; parameterized statements are used for user-supplied values. |
| `get_db()` | Database resource handling | The earlier helper used SQLite's connection context manager, which commits or rolls back but does not close the connection. | Changed to an explicit context manager that commits on success, rolls back on error, and always closes the connection. |
| Flask startup settings | Basic security | The earlier version used a fixed development secret and enabled debug mode. | The app now reads `FLASK_SECRET_KEY`; debug mode is off unless `FLASK_DEBUG` is enabled. |
| AI Game Assistant | AI integration | The earlier request used the catalog but did not include a player's recent sessions. | The current request includes up to ten recent game titles and session lengths. Session notes are left out. |

## Current verification

- Python test suite: 26 tests run; 23 passed and 3 live Racket integration tests were skipped because the Racket command-line tools were not installed in the test environment.
- Imperative and object-oriented prototype scripts ran successfully and returned Moonlit Vale for the sample RPG/price request.
- Declarative SQL prototype was exercised by the automated test suite and returned the expected sample result.
- The live Racket/RackUnit checks still need to be run on a computer with Racket installed.
- A successful live AI request still needs to be checked with a valid API key. No key is stored in the project.

## Human review points

The app keeps ordinary filtering, validation, database updates, and session totals in conventional code. The AI feature only suggests games from the supplied catalog and recent play context; its output should still be checked. The Racket DSLs are used when Racket is available, and Python fallback rules keep the main app usable when it is not.
