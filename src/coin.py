"""Move and collect road coins."""

import random

import pygame

import config


# This class moves and draws one coin.
class Coin:
    # This sets the coin image, value, and place.
    def __init__(self, image, x, y, value, lane):
        self.image = pygame.transform.scale(image, (config.COIN_SIZE, config.COIN_SIZE))
        self.x = x
        self.y = y
        self.value = value
        self.lane = lane

    # This moves the coin with the road.
    def update(self, road_speed, delta_time):
        self.y += (road_speed + config.COIN_MIN_SPEED) * delta_time

    # This draws the coin.
    def draw(self, screen):
        screen.blit(self.image, (round(self.x), round(self.y)))

    # This returns the coin area.
    def get_rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.image.get_width(), self.image.get_height())


# This class creates and collects coins.
class CoinField:
    # This starts with no coins.
    def __init__(self, images):
        self.images = images
        self.coins = []
        self.spawn_timer = 0
        self.spawn_delay = self.get_spawn_delay()

    # This picks a short random wait time.
    def get_spawn_delay(self):
        return random.uniform(config.COIN_MIN_SPAWN_TIME, config.COIN_MAX_SPAWN_TIME)

    # This keeps coins in their lanes after a resize.
    def resize(self, road, traffic):
        lanes = traffic.get_lanes(road)
        car_width = traffic.images[0].get_width() * config.CAR_SCALE
        for coin in self.coins:
            coin.x = lanes[coin.lane] + (car_width - coin.image.get_width()) / 2

    # This adds a coin to a clear lane.
    def spawn_coin(self, road, traffic):
        lanes = traffic.get_lanes(road)
        coin_width = config.COIN_SIZE
        open_lanes = []

        # This keeps coins away from cars and other coins.
        for lane_number, car_x in enumerate(lanes):
            coin_x = car_x + (traffic.images[0].get_width() * config.CAR_SCALE - coin_width) / 2
            lane_is_clear = True
            for enemy in traffic.enemies:
                enemy_center = enemy.y + enemy.image.get_height() / 2
                if enemy.lane == lane_number and abs(enemy_center + 16) < config.COIN_ENEMY_GAP:
                    lane_is_clear = False
            for coin in self.coins:
                if coin.lane == lane_number and -config.COIN_MIN_GAP - coin_width < coin.y < config.COIN_MIN_GAP:
                    lane_is_clear = False
            if lane_is_clear:
                open_lanes.append((lane_number, coin_x))

        if not open_lanes:
            return

        lane_number, coin_x = random.choice(open_lanes)
        value = random.choice(config.COIN_VALUES)
        coin = Coin(self.images[value], coin_x, -config.COIN_SIZE, value, lane_number)
        self.coins.append(coin)

    # This moves coins and adds new coins over time.
    def update(self, delta_time, road, traffic, road_speed, screen_height):
        self.spawn_timer += delta_time
        if self.spawn_timer >= self.spawn_delay and len(self.coins) < config.COIN_MAX_ON_SCREEN:
            self.spawn_coin(road, traffic)
            self.spawn_timer = 0
            self.spawn_delay = self.get_spawn_delay()

        # This moves coins and removes coins below the screen.
        for coin in self.coins:
            coin.update(road_speed, delta_time)
        self.coins = [coin for coin in self.coins if coin.y < screen_height]

    # This draws all coins.
    def draw(self, screen):
        for coin in self.coins:
            coin.draw(screen)

    # This collects coins that touch the player.
    def collect(self, player):
        player_rect = pygame.Rect(
            round(player.x), round(player.y), player.image.get_width(), player.image.get_height()
        )
        collected_value = 0
        remaining_coins = []

        for coin in self.coins:
            if player_rect.colliderect(coin.get_rect()):
                collected_value += coin.value
            else:
                remaining_coins.append(coin)

        self.coins = remaining_coins
        return collected_value
