"""Draw the moving road."""

import math

import pygame

import config


# This class draws a road that moves down.
class Road:
    # This loads the road tile and sets its start point.
    def __init__(self, screen, image):
        self.screen = screen
        self.source_image = image
        self.image = None
        self.x = 0
        self.width = 0
        self.edge_margin = 0
        self.offset = 0
        self.resize(screen)

    # This fits the road to the current window width.
    def resize(self, screen):
        self.screen = screen
        screen_width = screen.get_width()
        self.width = min(config.ROAD_WIDTH, screen_width)
        self.image = pygame.transform.scale(self.source_image, (self.width, self.width))
        self.edge_margin = math.ceil(
            self.width * config.ROAD_EDGE_MARGIN / self.source_image.get_width()
        )
        self.x = (screen_width - self.width) // 2
        self.offset %= self.image.get_height()

    # This moves the road tile down.
    def update(self, speed, delta_time):
        self.offset += speed * delta_time
        self.offset %= self.image.get_height()

    # This draws enough tiles to fill the screen.
    def draw(self):
        tile_height = self.image.get_height()
        screen_height = self.screen.get_height()
        y = self.offset - tile_height
        while y < screen_height:
            self.screen.blit(self.image, (self.x, y))
            y += tile_height

        # This draws the road edges.
        pygame.draw.line(self.screen, (245, 245, 245), (self.x, 0), (self.x, screen_height), 4)
        right_edge = self.x + self.width
        pygame.draw.line(self.screen, (245, 245, 245), (right_edge, 0), (right_edge, screen_height), 4)
