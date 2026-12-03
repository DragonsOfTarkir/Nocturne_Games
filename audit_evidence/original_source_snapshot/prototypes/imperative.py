"""Prototype 1 — Imperative game recommendations."""
GAMES = [
    {"title": "Moonlit Vale", "genre": "RPG", "price": 29.99, "rating": 4.7},
    {"title": "Star Circuit", "genre": "Racing", "price": 19.99, "rating": 4.2},
    {"title": "Dreambound", "genre": "Adventure", "price": 24.99, "rating": 4.5},
    {"title": "Ashen Kingdom", "genre": "RPG", "price": 39.99, "rating": 4.8},
    {"title": "Pixel Harbor", "genre": "Simulation", "price": 14.99, "rating": 4.0},
]

def recommend_games(games, genre, max_price):
    matches = []
    for game in games:
        if game["genre"].lower() == genre.lower() and game["price"] <= max_price:
            matches.append(game)
    # Explicit nested loops make the ranking control flow visible.
    for i in range(len(matches)):
        best = i
        for j in range(i + 1, len(matches)):
            if matches[j]["rating"] > matches[best]["rating"]:
                best = j
        matches[i], matches[best] = matches[best], matches[i]
    return matches

if __name__ == "__main__":
    for game in recommend_games(GAMES, "RPG", 35):
        print(f'{game["title"]}: ${game["price"]:.2f}, rating {game["rating"]}')
