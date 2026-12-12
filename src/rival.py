"""Control the main race rival."""

import random

import pygame

import config


# This controls one rival car.
class Rival:
    # This sets the rival car and its start point.
    def __init__(self, image, road, traffic, start_y, level):
        self.image = pygame.transform.scale_by(image, config.CAR_SCALE)
        self.level = 1
        self.lane = 0
        self.x = 0
        self.y = start_y
        self.distance = 0
        self.speed = 0
        self.target_speed = 0
        self.speed_timer = 0
        self.reset(road, traffic, start_y)
        self.set_level(level)

    # This sets the rival speed for the level.
    def set_level(self, level):
        self.level = max(1, level)
        self.base_speed = min(
            config.RIVAL_SPEED_CAP,
            config.RIVAL_BASE_SPEED + (self.level - 1) * config.RIVAL_SPEED_STEP,
        )
        if self.level >= 3:
            self.base_speed = config.RIVAL_SPEED_CAP
        self.speed = self.base_speed
        self.target_speed = self.base_speed
        self.speed_timer = 0

    # This puts the rival at the starting line.
    def reset(self, road, traffic, start_y):
        self.distance = 0
        self.lane = 0
        self.x = traffic.get_lanes(road)[self.lane]
        self.y = start_y

    # This moves the rival to the new road size.
    def resize(self, road, traffic, player_y, camera_world_offset):
        lanes = traffic.get_lanes(road)
        self.lane = min(self.lane, len(lanes) - 1)
        self.x = lanes[self.lane]
        self.y = player_y - (self.distance - camera_world_offset) * config.RACE_VIEW_SCALE

    # This keeps the rival away from traffic cars.
    def choose_lane(self, lanes, traffic):
        safe_lanes = []
        for lane in range(len(lanes)):
            lane_is_clear = True
            for enemy in traffic.enemies:
                if enemy.lane == lane and abs(enemy.y - self.y) < config.RIVAL_SAFE_GAP:
                    lane_is_clear = False
            if lane_is_clear:
                safe_lanes.append(lane)

        if self.lane in safe_lanes:
            return True
        if safe_lanes:
            self.lane = min(safe_lanes, key=lambda lane: abs(lane - self.lane))
            return True
        return False

    # This moves the rival and updates its race distance.
    def update(self, delta_time, road, traffic, camera_world_offset, player_y):
        self.speed_timer -= delta_time
        if self.speed_timer <= 0:
            change = random.randint(-config.RIVAL_SPEED_RANDOMNESS, config.RIVAL_SPEED_RANDOMNESS)
            self.target_speed = min(config.RIVAL_SPEED_CAP, max(120, self.base_speed + change))
            self.speed_timer = config.RIVAL_SPEED_CHANGE_TIME

        self.y = player_y - (self.distance - camera_world_offset) * config.RACE_VIEW_SCALE
        lanes = traffic.get_lanes(road)
        lane_is_clear = self.choose_lane(lanes, traffic)
        speed_goal = self.target_speed
        if not lane_is_clear:
            speed_goal = max(120, self.base_speed * 0.65)

        speed_change = config.RIVAL_LANE_CHANGE_SPEED * delta_time
        target_x = lanes[self.lane]
        if self.x < target_x:
            self.x = min(target_x, self.x + speed_change)
        elif self.x > target_x:
            self.x = max(target_x, self.x - speed_change)

        speed_step = config.RIVAL_ACCELERATION * delta_time
        if self.speed < speed_goal:
            self.speed = min(speed_goal, self.speed + speed_step)
        elif self.speed > speed_goal:
            self.speed = max(speed_goal, self.speed - speed_step)
        self.distance += self.speed * delta_time
        self.y = player_y - (self.distance - camera_world_offset) * config.RACE_VIEW_SCALE

    # This draws the rival car.
    def draw(self, screen):
        screen.blit(self.image, (round(self.x), round(self.y)))
