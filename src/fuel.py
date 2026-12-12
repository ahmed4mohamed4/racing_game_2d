"""Move and collect fuel cans."""

import random

import pygame

import config


# This creates one fuel can.
class FuelPickup:
    # This sets the can image and place.
    def __init__(self, image, x, y, lane):
        self.image = pygame.transform.scale(image, (config.FUEL_PICKUP_SIZE, config.FUEL_PICKUP_SIZE))
        self.x = x
        self.y = y
        self.lane = lane

    # This moves the can down the road.
    def update(self, speed, delta_time):
        self.y += (speed + config.COIN_MIN_SPEED) * delta_time

    # This draws the can.
    def draw(self, screen):
        screen.blit(self.image, (round(self.x), round(self.y)))

    # This returns the can area.
    def get_rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.image.get_width(), self.image.get_height())


# This creates and collects fuel cans.
class FuelField:
    # This starts with no fuel cans.
    def __init__(self, image):
        self.image = image
        self.pickups = []
        self.timer = 0
        self.delay = self.get_delay()

    # This picks the next wait time.
    def get_delay(self):
        return random.uniform(config.FUEL_PICKUP_MIN_SPAWN_TIME, config.FUEL_PICKUP_MAX_SPAWN_TIME)

    # This adds a fuel can in a random road lane.
    def spawn(self, road, traffic):
        lanes = traffic.get_lanes(road)
        lane = random.randrange(len(lanes))
        car_width = traffic.images[0].get_width() * config.CAR_SCALE
        x = lanes[lane] + (car_width - config.FUEL_PICKUP_SIZE) / 2
        self.pickups.append(FuelPickup(self.image, x, -config.FUEL_PICKUP_SIZE, lane))

    # This moves, spawns, and removes cans.
    def update(self, delta_time, road, traffic, speed, screen_height):
        self.timer += delta_time
        if self.timer >= self.delay and not self.pickups:
            self.spawn(road, traffic)
            self.timer = 0
            self.delay = self.get_delay()
        for pickup in self.pickups:
            pickup.update(speed, delta_time)
        self.pickups = [pickup for pickup in self.pickups if pickup.y < screen_height]

    # This draws all fuel cans.
    def draw(self, screen):
        for pickup in self.pickups:
            pickup.draw(screen)

    # This fills the player's tank when a can is touched.
    def collect(self, player):
        car = pygame.Rect(round(player.x), round(player.y), player.image.get_width(), player.image.get_height())
        collected = False
        remaining = []
        for pickup in self.pickups:
            if car.colliderect(pickup.get_rect()):
                player.fuel = min(config.FUEL_MAX, player.fuel + config.FUEL_PICKUP_AMOUNT)
                collected = True
            else:
                remaining.append(pickup)
        self.pickups = remaining
        return collected
