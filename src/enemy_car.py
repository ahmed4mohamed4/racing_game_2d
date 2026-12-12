"""Control one enemy car."""

import pygame
import config


# This class moves and draws one enemy car.
class EnemyCar:
    # This sets the enemy image and lane.
    def __init__(self, image, x, y, speed, lane):
        self.image = pygame.transform.scale_by(image, config.CAR_SCALE)
        self.x = x
        self.y = y
        self.speed = speed
        self.lane = lane

    # This moves the enemy down the road.
    def update(self, delta_time):
        self.y += self.speed * delta_time

    # This draws the enemy car.
    def draw(self, screen):
        screen.blit(self.image, (round(self.x), round(self.y)))

    # This returns the enemy car area.
    def get_rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.image.get_width(), self.image.get_height())
