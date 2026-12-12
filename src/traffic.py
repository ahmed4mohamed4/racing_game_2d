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
        self.level = 1
        self.spawn_delay = self.get_spawn_delay()

    # This picks a short random wait time.
    def get_spawn_delay(self):
        level_drop = (self.level - 1) * config.ENEMY_SPAWN_REDUCTION
        minimum = max(config.ENEMY_MIN_SPAWN_FLOOR, config.ENEMY_MIN_SPAWN_TIME - level_drop)
        maximum = max(config.ENEMY_MAX_SPAWN_FLOOR, config.ENEMY_MAX_SPAWN_TIME - level_drop)
        return random.uniform(minimum, maximum)

    # This sets the current difficulty level.
    def set_level(self, level):
        self.level = max(1, level)
        self.spawn_timer = 0
        self.spawn_delay = self.get_spawn_delay()

    # This returns three safe road lane positions.
    def get_lanes(self, road):
        car_width = self.images[0].get_width() * config.CAR_SCALE
        lane_points = [0.30, 0.50, 0.70]
        lanes = []
        for point in lane_points:
            x = road.x + road.width * point - car_width / 2
            margin = min(config.ROAD_EDGE_MARGIN, max(0, (road.width - car_width) / 2))
            x = max(road.x + margin, min(x, road.x + road.width - car_width - margin))
            lanes.append(x)
        return lanes

    # This adds a car to a free lane.
    def spawn_car(self, road):
        if len(self.enemies) >= config.ENEMY_MAX_ON_SCREEN:
            return

        lanes = self.get_lanes(road)
        image = random.choice(self.images)
        spawn_y = -int(image.get_height() * config.CAR_SCALE)
        open_lanes = []
        for lane_number, lane_x in enumerate(lanes):
            lane_is_clear = True
            for enemy in self.enemies:
                if enemy.lane == lane_number and abs(enemy.y - spawn_y) < config.ENEMY_MIN_GAP:
                    lane_is_clear = False
            if lane_is_clear:
                open_lanes.append((lane_number, lane_x))

        if not open_lanes:
            return

        lane_number, lane_x = random.choice(open_lanes)
        speed_step = (self.level - 1) * config.ENEMY_SPEED_STEP
        min_speed = min(config.ENEMY_MIN_SPEED_CAP, config.ENEMY_MIN_SPEED + speed_step)
        max_speed = min(config.ENEMY_MAX_SPEED_CAP, config.ENEMY_MAX_SPEED + speed_step)
        car = EnemyCar(image, lane_x, spawn_y, random.randint(min_speed, max_speed), lane_number)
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
