"""Prototype 2 — Object-oriented game recommendations."""
class Game:
    def __init__(self, title, genre, price, rating):
        self._title = title
        self._genre = genre
        self._price = float(price)
        self._rating = float(rating)

    @property
    def title(self): return self._title
    @property
    def genre(self): return self._genre
    @property
    def price(self): return self._price
    @property
    def rating(self): return self._rating

    def matches_preferences(self, genre, max_price):
        return self.genre.lower() == genre.lower() and self.price <= max_price

class GameCatalog:
    def __init__(self, games):
        self._games = list(games)

    def recommend(self, genre, max_price):
        matches = [g for g in self._games if g.matches_preferences(genre, max_price)]
        return sorted(matches, key=lambda g: g.rating, reverse=True)

def sample_catalog():
    return GameCatalog([
        Game("Moonlit Vale", "RPG", 29.99, 4.7),
        Game("Star Circuit", "Racing", 19.99, 4.2),
        Game("Dreambound", "Adventure", 24.99, 4.5),
        Game("Ashen Kingdom", "RPG", 39.99, 4.8),
        Game("Pixel Harbor", "Simulation", 14.99, 4.0),
    ])

if __name__ == "__main__":
    for game in sample_catalog().recommend("RPG", 35):
        print(f"{game.title}: ${game.price:.2f}, rating {game.rating}")
