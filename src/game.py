"""Run the racing game."""

import pygame

import config
from src.asset_manager import AssetManager
from src.player import Player
from src.road import Road
from src.traffic import Traffic
from src.coin import CoinField
from src.wallet import Wallet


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
        self.player_image = self.assets.load_image(config.PLAYER_IMAGE)
        self.enemy_images = []
        for image_path in config.ENEMY_IMAGES:
            self.enemy_images.append(self.assets.load_image(image_path))
        self.coin_images = {}
        for value, image_path in config.COIN_IMAGES.items():
            self.coin_images[value] = self.assets.load_image(image_path)
        self.coin_image = self.coin_images[10]
        self.coin_icon = pygame.transform.scale(self.coin_image, (28, 28))

        self.road = Road(self.screen, road_image)
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.coin_field = CoinField(self.coin_images)
        self.wallet = Wallet(config.WALLET_FILE)
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.state = config.PLAYING
        self.fullscreen = False
        self.window_size = (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.restart_button = None
        self.exit_button = None
        self.running = True

    # This draws speed and race coins.
    def draw_hud(self):
        speed_text = f"Speed: {int(self.player.speed)} / {config.PLAYER_MAX_SPEED}"
        speed_image = self.font.render(speed_text, True, (255, 255, 255))
        coins_text = self.font.render(str(self.race_coins), True, (255, 255, 255))
        pygame.draw.rect(self.screen, (25, 25, 25), (12, 12, 390, 40), border_radius=5)
        self.screen.blit(speed_image, (24, 22))
        self.screen.blit(self.coin_icon, (245, 18))
        self.screen.blit(coins_text, (280, 22))
        if self.collect_message_timer > 0:
            message = self.font.render(self.collect_message, True, (255, 230, 100))
            self.screen.blit(message, (24, 58))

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
        self.coin_field.resize(self.road, self.traffic)

    # This starts a clean game after a crash.
    def restart_game(self):
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.coin_field = CoinField(self.coin_images)
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.road.offset = 0
        self.state = config.PLAYING

    # This adds race coins to the wallet once.
    def finish_race(self):
        if not self.wallet_added:
            self.wallet.add_coins(self.race_coins)
            self.wallet_added = True

    # This checks keys and mouse clicks.
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        if event.type == pygame.VIDEORESIZE:
            self.window_size = event.size
            self.resize_game()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.running = False
        if self.state == config.GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.restart_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.restart_button and self.restart_button.collidepoint(event.pos):
                    self.restart_game()
                elif self.exit_button and self.exit_button.collidepoint(event.pos):
                    self.running = False

    # This moves the game and checks for a crash.
    def update_playing(self, keys, delta_time):
        self.player.update(keys, delta_time, self.road.x, self.road.width)
        self.road.update(self.player.speed, delta_time)
        self.traffic.update(delta_time, self.road, self.screen.get_height())
        self.coin_field.update(
            delta_time, self.road, self.traffic, self.player.speed, self.screen.get_height()
        )
        collected = self.coin_field.collect(self.player)
        if collected > 0:
            self.race_coins += collected
            self.collect_message = f"+{collected} coins"
            self.collect_message_timer = 0.8
        self.collect_message_timer = max(0, self.collect_message_timer - delta_time)
        if self.traffic.hit_player(self.player):
            self.player.speed = 0
            self.state = config.GAME_OVER
            self.finish_race()

    # This draws the game over message and buttons.
    def draw_game_over(self):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        self.screen.blit(shade, (0, 0))

        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        title = pygame.font.Font(None, 56).render("Game Over", True, (255, 255, 255))
        message = self.font.render("You hit another car.", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(center_x, center_y - 80)))
        self.screen.blit(message, message.get_rect(center=(center_x, center_y - 35)))
        coins_text = self.font.render(f"Race coins: {self.race_coins}", True, (255, 255, 255))
        wallet_text = self.font.render(f"Wallet: {self.wallet.coins}", True, (255, 230, 100))
        self.screen.blit(coins_text, coins_text.get_rect(center=(center_x, center_y - 5)))
        self.screen.blit(wallet_text, wallet_text.get_rect(center=(center_x, center_y + 25)))

        self.restart_button = pygame.Rect(center_x - 130, center_y + 58, 120, 48)
        self.exit_button = pygame.Rect(center_x + 10, center_y + 58, 120, 48)
        pygame.draw.rect(self.screen, (45, 130, 60), self.restart_button, border_radius=6)
        pygame.draw.rect(self.screen, (150, 50, 45), self.exit_button, border_radius=6)
        restart_text = self.font.render("Restart (R)", True, (255, 255, 255))
        exit_text = self.font.render("Exit", True, (255, 255, 255))
        self.screen.blit(restart_text, restart_text.get_rect(center=self.restart_button.center))
        self.screen.blit(exit_text, exit_text.get_rect(center=self.exit_button.center))

    # This updates and draws the game.
    def run(self):
        while self.running:
            delta_time = self.clock.tick(config.FPS) / 1000

            # This checks for the quit key and window close button.
            for event in pygame.event.get():
                self.handle_event(event)

            keys = pygame.key.get_pressed()
            if self.state == config.PLAYING:
                self.update_playing(keys, delta_time)

            # This draws the road, cars, and screen text.
            self.screen.fill((58, 130, 56))
            self.road.draw()
            self.traffic.draw(self.screen)
            self.coin_field.draw(self.screen)
            self.player.draw()
            if self.state == config.PLAYING:
                self.draw_hud()
            else:
                self.draw_game_over()
            pygame.display.flip()

        pygame.quit()
