"""Save the player's total coins."""

import json
from pathlib import Path


# This class reads and saves wallet coins.
class Wallet:
    # This loads the wallet or makes a new one.
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.coins = 0
        self.load()

    # This reads saved wallet coins.
    def load(self):
        try:
            with self.file_path.open("r", encoding="utf-8") as wallet_file:
                data = json.load(wallet_file)
            coins = data.get("coins", 0)
            if not isinstance(coins, int) or isinstance(coins, bool) or coins < 0:
                raise ValueError("Wallet coins must be a positive whole number.")
            self.coins = coins
        except (OSError, UnicodeError, json.JSONDecodeError, AttributeError, ValueError):
            self.coins = 0
            self.save()

    # This writes wallet coins to the JSON file.
    def save(self):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with self.file_path.open("w", encoding="utf-8") as wallet_file:
            json.dump({"coins": self.coins}, wallet_file)

    # This adds coins and saves the new total.
    def add_coins(self, amount):
        self.coins += amount
        self.save()
