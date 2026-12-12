"""Move and collect lightning boosts."""

import random

import pygame

import config


# This creates one lightning boost.
class LightningBoost:
    # This sets the boost place.
    def __init__(self, x, y, lane):
        self.x = x
        self.y = y
        self.lane = lane
        self.size = config.LIGHTNING_BOOST_SIZE

    # This moves the boost down the road.
    def update(self, speed, delta_time):
        self.y += (speed + config.COIN_MIN_SPEED) * delta_time

    # This draws a bright bolt with no background.
    def draw(self, screen):
        x = round(self.x)
        y = round(self.y)
        edge = [(x + 20, y), (x + 5, y + 19), (x + 13, y + 19),
                (x + 9, y + 32), (x + 27, y + 12), (x + 18, y + 12)]
        bolt = [(x + 19, y + 2), (x + 8, y + 17), (x + 15, y + 17),
                (x + 12, y + 28), (x + 24, y + 13), (x + 17, y + 13)]
        pygame.draw.polygon(screen, (40, 35, 20), edge)
        pygame.draw.polygon(screen, (255, 220, 35), bolt)
        pygame.draw.polygon(screen, (255, 250, 170), bolt, 1)

    # This returns the boost area.
    def get_rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.size, self.size)


# This creates one safe boost in each level.
class LightningField:
    # This starts with no boost.
    def __init__(self):
        self.boost = None

    # This adds a boost in a clear lane.
    def spawn(self, road, traffic):
        lanes = traffic.get_lanes(road)
        y = -40
        safe_lanes = []
        for lane_number, car_x in enumerate(lanes):
            clear = True
            for enemy in traffic.enemies:
                if enemy.lane == lane_number and abs(enemy.y - y) < config.ENEMY_MIN_GAP:
                    clear = False
            if clear:
                safe_lanes.append((lane_number, car_x))
        if not safe_lanes:
            return False
        lane, car_x = random.choice(safe_lanes)
        car_width = traffic.images[0].get_width() * config.CAR_SCALE
        x = car_x + (car_width - config.LIGHTNING_BOOST_SIZE) / 2
        self.boost = LightningBoost(x, y, lane)
        return True

    # This moves and removes the boost.
    def update(self, speed, delta_time, screen_height):
        if self.boost:
            self.boost.update(speed, delta_time)
            if self.boost.y >= screen_height:
                self.boost = None

    # This draws the boost when it is on screen.
    def draw(self, screen):
        if self.boost:
            self.boost.draw(screen)

    # This gives the boost to the player when touched.
    def collect(self, player):
        if not self.boost:
            return False
        car = pygame.Rect(round(player.x), round(player.y), player.image.get_width(), player.image.get_height())
        if car.colliderect(self.boost.get_rect()):
            self.boost = None
            return True
        return False

    # This clears any boost at a new level.
    def reset(self):
        self.boost = None
