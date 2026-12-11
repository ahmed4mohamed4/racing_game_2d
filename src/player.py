"""Control the player car."""

import pygame

import config


# This class moves and draws the player car.
class Player:
    # This sets the car image and starting position.
    def __init__(self, screen, image):
        self.screen = screen
        self.image = pygame.transform.scale_by(image, 0.75)
        self.x = screen.get_width() / 2 - self.image.get_width() / 2
        self.y = screen.get_height() - self.image.get_height() - config.PLAYER_BOTTOM_MARGIN
        self.speed = 0.0

    # This moves the car to fit a new window size.
    def resize(self, screen, road_x, road_width):
        self.screen = screen
        self.y = screen.get_height() - self.image.get_height() - config.PLAYER_BOTTOM_MARGIN
        left_limit = road_x + 8
        right_limit = road_x + road_width - self.image.get_width() - 8
        self.x = max(left_limit, min(self.x, right_limit))

    # This reads keys and changes the car speed and position.
    def update(self, keys, delta_time, road_x, road_width):
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.speed += config.PLAYER_ACCELERATION * delta_time
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.speed -= config.PLAYER_BRAKE * delta_time
        else:
            self.speed -= config.PLAYER_FRICTION * delta_time

        self.speed = max(0, min(self.speed, config.PLAYER_MAX_SPEED))

        # This moves the car left or right.
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= config.PLAYER_STEER_SPEED * delta_time
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += config.PLAYER_STEER_SPEED * delta_time

        # This keeps the car inside the road.
        left_limit = road_x + 8
        right_limit = road_x + road_width - self.image.get_width() - 8
        self.x = max(left_limit, min(self.x, right_limit))

    # This draws the player car.
    def draw(self):
        self.screen.blit(self.image, (round(self.x), round(self.y)))
