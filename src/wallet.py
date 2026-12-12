"""Save the player's total coins."""

import json
from pathlib import Path

import config


# This class reads and saves wallet coins.
class Wallet:
    # This loads the wallet or makes a new one.
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.coins = 0
        self.unlocked_cars = [config.DEFAULT_CAR_ID]
        self.selected_car = config.DEFAULT_CAR_ID
        self.selected_track = config.DEFAULT_TRACK_ID
        self.saved_data = {}
        self.load()

    # This reads saved wallet coins.
    def load(self):
        try:
            with self.file_path.open("r", encoding="utf-8") as wallet_file:
                data = json.load(wallet_file)
        except (OSError, UnicodeError, json.JSONDecodeError):
            data = {}
        if not isinstance(data, dict):
            data = {}

        coins = data.get("coins", 0)
        if isinstance(coins, int) and not isinstance(coins, bool) and coins >= 0:
            self.coins = coins
        self.saved_data = data

        car_ids = [car["id"] for car in config.CAR_OPTIONS]
        saved_cars = data.get("unlocked_cars", [config.DEFAULT_CAR_ID])
        if isinstance(saved_cars, list):
            self.unlocked_cars = [car_id for car_id in saved_cars if car_id in car_ids]
        if config.DEFAULT_CAR_ID not in self.unlocked_cars:
            self.unlocked_cars.insert(0, config.DEFAULT_CAR_ID)

        selected_car = data.get("selected_car", config.DEFAULT_CAR_ID)
        if selected_car in self.unlocked_cars:
            self.selected_car = selected_car
        selected_track = data.get("selected_track", config.DEFAULT_TRACK_ID)
        track_ids = [track["id"] for track in config.TRACK_OPTIONS]
        if selected_track in track_ids:
            self.selected_track = selected_track

    # This writes wallet coins to the JSON file.
    def save(self):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.saved_data["coins"] = self.coins
        self.saved_data["unlocked_cars"] = self.unlocked_cars
        self.saved_data["selected_car"] = self.selected_car
        self.saved_data["selected_track"] = self.selected_track
        with self.file_path.open("w", encoding="utf-8") as wallet_file:
            json.dump(self.saved_data, wallet_file)

    # This adds coins and saves the new total.
    def add_coins(self, amount):
        self.coins += amount
        self.save()

    # This buys a car once.
    def buy_car(self, car_id, price):
        if car_id in self.unlocked_cars:
            return True
        if self.coins < price:
            return False
        self.coins -= price
        self.unlocked_cars.append(car_id)
        self.save()
        return True

    # This saves the selected car.
    def select_car(self, car_id):
        if car_id not in self.unlocked_cars:
            return False
        self.selected_car = car_id
        self.save()
        return True

    # This saves the selected track.
    def select_track(self, track_id):
        track_ids = [track["id"] for track in config.TRACK_OPTIONS]
        if track_id not in track_ids:
            return False
        self.selected_track = track_id
        self.save()
        return True
