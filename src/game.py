"""Run the racing game."""

import pygame

import config
from src.asset_manager import AssetManager
from src.player import Player
from src.road import Road


# This class runs the game loop.
class Game:
    # This creates the window and game objects.
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.RESIZABLE
        )
        pygame.display.set_caption(config.WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.assets = AssetManager()

        road_image = self.assets.load_image(config.ROAD_TILE)
        player_image = self.assets.load_image(config.PLAYER_IMAGE)
        self.road = Road(self.screen, road_image)
        self.player = Player(self.screen, player_image)
        self.fullscreen = False
        self.window_size = (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.running = True

    # This draws the speed text.
    def draw_hud(self):
        speed_text = f"Speed: {int(self.player.speed)} / {config.PLAYER_MAX_SPEED}"
        speed_image = self.font.render(speed_text, True, (255, 255, 255))
        pygame.draw.rect(self.screen, (25, 25, 25), (12, 12, 290, 40), border_radius=5)
        self.screen.blit(speed_image, (24, 22))

    # This changes between full screen and window mode.
    def toggle_fullscreen(self):
        if self.fullscreen:
            self.screen = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
            self.fullscreen = False
        else:
            self.window_size = self.screen.get_size()
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.fullscreen = True
        self.resize_game()

    # This updates the game objects after a window size change.
    def resize_game(self):
        self.screen = pygame.display.get_surface()
        self.road.resize(self.screen)
        self.player.resize(self.screen, self.road.x, self.road.width)

    # This updates and draws the game.
    def run(self):
        while self.running:
            delta_time = self.clock.tick(config.FPS) / 1000

            # This checks for the quit key and window close button.
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                if event.type == pygame.VIDEORESIZE:
                    self.window_size = event.size
                    self.resize_game()

            keys = pygame.key.get_pressed()
            self.player.update(keys, delta_time, self.road.x, self.road.width)
            self.road.update(self.player.speed, delta_time)

            # This draws the road, car, and HUD.
            self.screen.fill((58, 130, 56))
            self.road.draw()
            self.player.draw()
            self.draw_hud()
            pygame.display.flip()

        pygame.quit()
