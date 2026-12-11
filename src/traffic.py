"""Spawn and move enemy cars."""

import random

import pygame

from src.enemy_car import EnemyCar
import config


# This class manages the enemy cars.
class Traffic:
    # This starts with no enemy cars.
    def __init__(self, images):
        self.images = images
        self.enemies = []
        self.spawn_timer = 0
        self.spawn_delay = self.get_spawn_delay()

    # This picks a short random wait time.
    def get_spawn_delay(self):
        return random.uniform(config.ENEMY_MIN_SPAWN_TIME, config.ENEMY_MAX_SPAWN_TIME)

    # This returns three safe road lane positions.
    def get_lanes(self, road):
        car_width = self.images[0].get_width() * 0.75
        lane_points = [0.30, 0.50, 0.70]
        lanes = []
        for point in lane_points:
            x = road.x + road.width * point - car_width / 2
            x = max(road.x + 8, min(x, road.x + road.width - car_width - 8))
            lanes.append(x)
        return lanes

    # This adds a car to a free lane.
    def spawn_car(self, road):
        lanes = self.get_lanes(road)
        open_lanes = []
        for lane_number, lane_x in enumerate(lanes):
            lane_is_clear = True
            for enemy in self.enemies:
                if enemy.lane == lane_number and enemy.y < config.ENEMY_MIN_GAP:
                    lane_is_clear = False
            if lane_is_clear:
                open_lanes.append((lane_number, lane_x))

        if not open_lanes:
            return

        lane_number, lane_x = random.choice(open_lanes)
        image = random.choice(self.images)
        car = EnemyCar(image, lane_x, -int(image.get_height() * 0.75), random.randint(
            config.ENEMY_MIN_SPEED, config.ENEMY_MAX_SPEED
        ), lane_number)
        self.enemies.append(car)

    # This updates cars and spawns new cars over time.
    def update(self, delta_time, road, screen_height):
        self.spawn_timer += delta_time
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_car(road)
            self.spawn_timer = 0
            self.spawn_delay = self.get_spawn_delay()

        # This moves cars and removes cars below the screen.
        for enemy in self.enemies:
            enemy.update(delta_time)
        self.enemies = [
            enemy for enemy in self.enemies
            if enemy.y < screen_height
        ]

    # This draws all enemy cars.
    def draw(self, screen):
        for enemy in self.enemies:
            enemy.draw(screen)

    # This checks for a crash with the player.
    def hit_player(self, player):
        player_rect = pygame.Rect(
            round(player.x), round(player.y), player.image.get_width(), player.image.get_height()
        )
        for enemy in self.enemies:
            if player_rect.colliderect(enemy.get_rect()):
                return True
        return False
