"""Control the player car."""

import pygame

import config


# This class moves and draws the player car.
class Player:
    # This sets the car image and starting position.
    def __init__(self, screen, image):
        self.screen = screen
        self.image = pygame.transform.scale_by(image, config.CAR_SCALE)
        self.x = screen.get_width() / 2 - self.image.get_width() / 2
        self.y = screen.get_height() - self.image.get_height() - config.PLAYER_BOTTOM_MARGIN
        self.speed = 0.0
        self.fuel = config.FUEL_MAX
        self.boost_timer = 0
        self.set_level(1)

    # This sets the player speed for the level.
    def set_level(self, level):
        level = max(1, level)
        self.max_speed = min(
            config.PLAYER_SPEED_CAP,
            config.PLAYER_MAX_SPEED + (level - 1) * config.PLAYER_SPEED_STEP,
        )

    # This moves the car to fit a new window size.
    def resize(self, screen, road_x, road_width, road_margin):
        self.screen = screen
        self.y = screen.get_height() - self.image.get_height() - config.PLAYER_BOTTOM_MARGIN
        half_width = self.image.get_width() / 2
        center_x = self.x + half_width
        center_x = max(road_x + road_margin + half_width, min(center_x, road_x + road_width - road_margin - half_width))
        self.x = center_x - half_width

    # This reads keys and changes the car speed and position.
    def update(self, keys, delta_time, road_x, road_width, road_margin):
        self.boost_timer = max(0, self.boost_timer - delta_time)
        max_speed = self.max_speed
        if self.boost_timer > 0:
            max_speed = config.PLAYER_BOOST_MAX_SPEED
        else:
            self.speed = min(self.speed, self.max_speed)
        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.fuel > 0:
            self.speed += config.PLAYER_ACCELERATION * delta_time
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.speed -= config.PLAYER_BRAKE * delta_time
        else:
            self.speed -= config.PLAYER_FRICTION * delta_time

        self.speed = max(0, min(self.speed, max_speed))
        fuel_used = self.speed / config.PLAYER_MAX_SPEED * config.FUEL_USE_PER_SECOND * delta_time
        self.fuel = max(0, min(config.FUEL_MAX, self.fuel - fuel_used))
        if self.fuel == 0:
            self.speed = 0

        # This moves the car left or right.
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= config.PLAYER_STEER_SPEED * delta_time
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += config.PLAYER_STEER_SPEED * delta_time

        # This keeps the car inside the road.
        half_width = self.image.get_width() / 2
        center_x = self.x + half_width
        center_x = max(road_x + road_margin + half_width, min(center_x, road_x + road_width - road_margin - half_width))
        self.x = center_x - half_width

    # This starts one short speed boost.
    def activate_boost(self):
        if self.boost_timer > 0:
            return False
        self.boost_timer = config.PLAYER_BOOST_DURATION
        self.speed = min(self.speed * config.PLAYER_BOOST_MULTIPLIER, config.PLAYER_BOOST_MAX_SPEED)
        return True

    # This draws the player car.
    def draw(self):
        self.screen.blit(self.image, (round(self.x), round(self.y)))
