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
        self.track_id = config.DEFAULT_TRACK_ID
        self.scenery_images = {}
        self.resize(screen)

    # This sets the track and its art.
    def set_environment(self, track_id, scenery_images):
        self.track_id = track_id
        self.scenery_images = {
            "tree": pygame.transform.scale(scenery_images["tree"], (48, 50)),
            "rock": pygame.transform.scale(scenery_images["rock"], (36, 30)),
            "sign": pygame.transform.scale(scenery_images["sign"], (42, 42)),
            "building": pygame.transform.scale(scenery_images["building"], (50, 50)),
        }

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
        self.draw_environment()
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

    # This draws the land outside the road.
    def draw_environment(self):
        height = self.screen.get_height()
        if self.track_id == "city_rush":
            self.screen.fill((75, 83, 93))
            self.draw_city_environment(height)
        elif self.track_id == "desert_highway":
            self.screen.fill((196, 157, 88))
            self.draw_desert_environment(height)
        else:
            self.screen.fill((62, 142, 62))
            self.draw_green_environment(height)

    # This draws trees and signs by the green road.
    def draw_green_environment(self, height):
        spacing = 150
        tile_height = self.image.get_height()
        row_count = math.ceil(tile_height / spacing)
        for row in range(row_count):
            y = (row * spacing + self.offset) % tile_height
            while y < height:
                if row % 2 == 0:
                    self.draw_side_image("tree", True, y)
                    self.draw_side_image("rock", False, y + 42)
                    self.draw_bush(False, y + 82)
                    self.draw_flower(True, y + 66)
                else:
                    self.draw_side_image("rock", True, y + 42)
                    self.draw_side_image("tree", False, y)
                    self.draw_bush(True, y + 82)
                    self.draw_flower(False, y + 66)
                if row % 3 == 0:
                    self.draw_side_image("sign", row % 2 == 0, y + 75)
                y += tile_height

    # This draws buildings by the city road.
    def draw_city_environment(self, height):
        pygame.draw.rect(self.screen, (135, 137, 139), (max(0, self.x - 12), 0, min(12, self.x), height))
        right_space = max(0, self.screen.get_width() - self.x - self.width)
        pygame.draw.rect(self.screen, (135, 137, 139), (self.x + self.width, 0, min(12, right_space), height))
        spacing = 170
        tile_height = self.image.get_height()
        row_count = math.ceil(tile_height / spacing)
        for row in range(row_count):
            y = (row * spacing + self.offset) % tile_height
            while y < height:
                self.draw_side_image("building", True, y)
                self.draw_side_image("building", False, y + 70)
                self.draw_street_light(True, y + 30)
                self.draw_street_light(False, y + 120)
                if row % 2 == 0:
                    self.draw_side_image("sign", False, y + 125)
                y += tile_height

    # This draws sand, rocks, and cactus by the desert road.
    def draw_desert_environment(self, height):
        spacing = 150
        tile_height = self.image.get_height()
        row_count = math.ceil(tile_height / spacing)
        for row in range(row_count):
            y = (row * spacing + self.offset) % tile_height
            while y < height:
                self.draw_cactus(True, y + 5)
                self.draw_side_image("rock", False, y + 55)
                self.draw_side_image("rock", True, y + 75)
                self.draw_cactus(False, y + 95)
                self.draw_palm(row % 2 == 0, y + 48)
                if row % 3 == 0:
                    self.draw_side_image("sign", row % 2 == 1, y + 115)
                y += tile_height

    # This draws one image outside the road.
    def draw_side_image(self, name, left, y):
        image = self.scenery_images.get(name)
        if image is None:
            return
        if left:
            x = self.x - image.get_width() - 5
        else:
            x = self.x + self.width + 5
        if x >= 0 and x + image.get_width() <= self.screen.get_width():
            self.screen.blit(image, (x, y))

    # This draws one simple cactus outside the road.
    def draw_cactus(self, left, y):
        if left:
            x = self.x - 31
        else:
            x = self.x + self.width + 8
        if x < 0 or x + 23 > self.screen.get_width():
            return
        green = (47, 111, 59)
        pygame.draw.rect(self.screen, green, (x + 8, y, 8, 38), border_radius=4)
        pygame.draw.rect(self.screen, green, (x, y + 12, 9, 7), border_radius=3)
        pygame.draw.rect(self.screen, green, (x, y + 12, 6, 18), border_radius=3)
        pygame.draw.rect(self.screen, green, (x + 15, y + 22, 8, 7), border_radius=3)
        pygame.draw.rect(self.screen, green, (x + 17, y + 12, 6, 17), border_radius=3)

    # This draws one small bush outside the road.
    def draw_bush(self, left, y):
        if left:
            x = self.x - 38
        else:
            x = self.x + self.width + 10
        if x < 0 or x + 28 > self.screen.get_width():
            return
        pygame.draw.ellipse(self.screen, (38, 104, 48), (x, y + 8, 28, 16))
        pygame.draw.ellipse(self.screen, (48, 130, 58), (x + 6, y, 18, 18))

    # This draws one small flower outside the road.
    def draw_flower(self, left, y):
        if left:
            x = self.x - 18
        else:
            x = self.x + self.width + 4
        if x < 0 or x + 14 > self.screen.get_width():
            return
        pygame.draw.line(self.screen, (35, 100, 45), (x + 7, y + 8), (x + 7, y + 20), 2)
        pygame.draw.circle(self.screen, (255, 220, 70), (x + 7, y + 7), 5)
        pygame.draw.circle(self.screen, (245, 245, 235), (x + 3, y + 6), 3)
        pygame.draw.circle(self.screen, (245, 245, 235), (x + 11, y + 6), 3)

    # This draws one desert palm outside the road.
    def draw_palm(self, left, y):
        if left:
            x = self.x - 48
        else:
            x = self.x + self.width + 8
        if x < 0 or x + 40 > self.screen.get_width():
            return
        pygame.draw.line(self.screen, (111, 73, 42), (x + 20, y + 48), (x + 17, y + 12), 5)
        top = (x + 17, y + 12)
        pygame.draw.line(self.screen, (45, 113, 57), top, (x, y), 4)
        pygame.draw.line(self.screen, (45, 113, 57), top, (x + 4, y - 6), 4)
        pygame.draw.line(self.screen, (45, 113, 57), top, (x + 20, y - 8), 4)
        pygame.draw.line(self.screen, (45, 113, 57), top, (x + 38, y - 3), 4)
        pygame.draw.line(self.screen, (45, 113, 57), top, (x + 37, y + 7), 4)

    # This draws a simple city street light.
    def draw_street_light(self, left, y):
        if left:
            x = self.x - 24
        else:
            x = self.x + self.width + 8
        if x < 0 or x + 16 > self.screen.get_width():
            return
        pygame.draw.rect(self.screen, (45, 48, 53), (x + 7, y + 10, 4, 50))
        pygame.draw.rect(self.screen, (45, 48, 53), (x, y + 8, 12, 4))
        pygame.draw.rect(self.screen, (255, 220, 120), (x - 1, y + 3, 10, 6), border_radius=2)
