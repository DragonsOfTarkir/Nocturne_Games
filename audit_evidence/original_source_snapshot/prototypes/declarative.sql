-- Prototype 4 — Declarative SQL recommendations.
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    price REAL NOT NULL CHECK(price >= 0),
    rating REAL NOT NULL CHECK(rating >= 0 AND rating <= 5)
);

INSERT INTO games (title, genre, price, rating) VALUES
 ('Moonlit Vale', 'RPG', 29.99, 4.7),
 ('Star Circuit', 'Racing', 19.99, 4.2),
 ('Dreambound', 'Adventure', 24.99, 4.5),
 ('Ashen Kingdom', 'RPG', 39.99, 4.8),
 ('Pixel Harbor', 'Simulation', 14.99, 4.0);

-- State the desired records; SQLite handles the query execution.
SELECT title, genre, price, rating
FROM games
WHERE lower(genre) = lower('RPG') AND price <= 35
ORDER BY rating DESC;
