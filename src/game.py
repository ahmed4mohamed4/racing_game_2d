"""Run the racing game."""

import pygame

import config
from src.asset_manager import AssetManager
from src.player import Player
from src.road import Road
from src.traffic import Traffic
from src.coin import CoinField
from src.wallet import Wallet
from src.fuel import FuelField
from src.lightning import LightningField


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
        self.fuel_image = self.assets.load_image(config.FUEL_IMAGE)
        self.fuel_bar_image = self.assets.load_image(config.FUEL_BAR_IMAGE)
        self.fuel_bar_image.set_colorkey((255, 255, 255))

        self.road = Road(self.screen, road_image)
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.coin_field = CoinField(self.coin_images)
        self.fuel_field = FuelField(self.fuel_image)
        self.lightning_field = LightningField()
        self.wallet = Wallet(config.WALLET_FILE)
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.state = config.MENU
        self.fullscreen = False
        self.window_size = (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.restart_button = None
        self.exit_button = None
        self.start_button = None
        self.game_over_reason = "You hit another car."
        self.pit_message = ""
        self.level = 1
        self.distance = 0
        self.level_message = ""
        self.level_message_timer = 0
        self.level_complete_timer = 0
        self.level_transition_pending = False
        self.lightning_spawned = False
        self.boost_message = ""
        self.boost_message_timer = 0
        self.running = True

    # This draws speed and race coins.
    def draw_hud(self):
        speed_limit = config.PLAYER_BOOST_MAX_SPEED if self.player.boost_timer > 0 else config.PLAYER_MAX_SPEED
        speed_text = f"Speed: {int(self.player.speed)} / {speed_limit}"
        speed_image = self.font.render(speed_text, True, (255, 255, 255))
        coins_text = self.font.render(str(self.race_coins), True, (255, 255, 255))
        pygame.draw.rect(self.screen, (25, 25, 25), (12, 12, 390, 148), border_radius=5)
        self.screen.blit(speed_image, (24, 22))
        self.screen.blit(self.coin_icon, (245, 18))
        self.screen.blit(coins_text, (280, 22))
        meter = pygame.Rect(24, 58, 16, 56)
        pygame.draw.rect(self.screen, (65, 65, 65), meter)
        fill_height = round(meter.height * self.player.fuel / config.FUEL_MAX)
        self.screen.set_clip(pygame.Rect(meter.x, meter.bottom - fill_height, meter.width, fill_height))
        self.screen.blit(self.fuel_bar_image, meter.topleft)
        self.screen.set_clip(None)
        bar = pygame.Rect(54, 65, 140, 16)
        pygame.draw.rect(self.screen, (70, 70, 70), bar, border_radius=3)
        fill_width = round(bar.width * self.player.fuel / config.FUEL_MAX)
        if fill_width > 0:
            color = (220, 55, 45) if self.player.fuel <= config.FUEL_LOW_LEVEL else (70, 190, 75)
            pygame.draw.rect(self.screen, color, (bar.x, bar.y, fill_width, bar.height), border_radius=3)
        pygame.draw.rect(self.screen, (230, 230, 230), bar, 2, border_radius=3)
        fuel_text = self.font.render(f"Fuel: {int(self.player.fuel)}%", True, (255, 255, 255))
        self.screen.blit(fuel_text, (204, 61))
        if self.player.fuel <= config.FUEL_LOW_LEVEL and self.player.fuel > 0:
            warning = self.font.render("LOW FUEL", True, (255, 100, 80))
            self.screen.blit(warning, (300, 61))
        level_text = self.font.render(f"Level {self.level}", True, (255, 255, 255))
        self.screen.blit(level_text, (54, 89))
        progress_bar = pygame.Rect(140, 94, 130, 12)
        pygame.draw.rect(self.screen, (70, 70, 70), progress_bar, border_radius=3)
        next_distance = self.get_level_distance()
        progress = min(1, self.distance / next_distance)
        if progress > 0:
            pygame.draw.rect(
                self.screen, (80, 170, 235),
                (progress_bar.x, progress_bar.y, round(progress_bar.width * progress), progress_bar.height),
                border_radius=3,
            )
        pygame.draw.rect(self.screen, (230, 230, 230), progress_bar, 1, border_radius=3)
        progress_text = self.font.render(f"{int(progress * 100)}%", True, (255, 255, 255))
        self.screen.blit(progress_text, (280, 89))
        if self.pit_message:
            self.screen.blit(self.font.render(self.pit_message, True, (255, 230, 100)), (24, 120))
        elif self.player.x > self.road.x + self.road.width * 0.65:
            self.screen.blit(self.font.render("Pit stop: stop and hold P", True, (210, 220, 230)), (24, 120))
        if self.level_message_timer > 0:
            message = self.font.render(self.level_message, True, (255, 230, 100))
            self.screen.blit(message, message.get_rect(center=(self.screen.get_width() // 2, 174)))
        if self.collect_message_timer > 0:
            message = self.font.render(self.collect_message, True, (255, 230, 100))
            self.screen.blit(message, (24, 158))
        if self.boost_message_timer > 0:
            message = self.font.render(self.boost_message, True, (255, 230, 80))
            self.screen.blit(message, (24, 188))

    # This draws the start screen.
    def draw_start_screen(self):
        self.road.draw()
        self.player.draw()
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((8, 15, 28, 185))
        self.screen.blit(shade, (0, 0))

        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        title = pygame.font.Font(None, 76).render("RACING GAME", True, (255, 255, 255))
        subtitle = self.font.render("DODGE TRAFFIC  |  COLLECT COINS", True, (220, 230, 240))
        self.screen.blit(title, title.get_rect(center=(center_x, center_y - 105)))
        self.screen.blit(subtitle, subtitle.get_rect(center=(center_x, center_y - 55)))

        self.start_button = pygame.Rect(center_x - 145, center_y + 5, 290, 78)
        button_color = (255, 190, 35)
        if self.start_button.collidepoint(pygame.mouse.get_pos()):
            button_color = (255, 215, 75)
        pygame.draw.rect(self.screen, (30, 35, 45), self.start_button, border_radius=14)
        inner = self.start_button.inflate(-6, -6)
        pygame.draw.rect(self.screen, button_color, inner, border_radius=12)
        start_text = pygame.font.Font(None, 48).render("START", True, (25, 30, 38))
        self.screen.blit(start_text, start_text.get_rect(center=self.start_button.center))
        hint = self.font.render("Press ENTER to race", True, (230, 235, 245))
        self.screen.blit(hint, hint.get_rect(center=(center_x, center_y + 112)))

    # This starts a new race from level one.
    def start_game(self):
        self.restart_game()
        self.state = config.PLAYING

    # This returns the distance needed for the next level.
    def get_level_distance(self):
        return config.LEVEL_START_DISTANCE + (self.level - 1) * config.LEVEL_DISTANCE_STEP

    # This adds driving distance and starts new levels.
    def update_level(self, delta_time):
        if self.level_transition_pending:
            return
        self.distance += self.player.speed * delta_time
        self.level_message_timer = max(0, self.level_message_timer - delta_time)
        if self.distance >= self.get_level_distance():
            self.distance = self.get_level_distance()
            self.level_complete_timer = config.LEVEL_COMPLETE_TIME
            self.level_transition_pending = True

    # This starts the next level after the finish line.
    def start_next_level(self):
        self.level += 1
        self.distance = 0
        self.level_complete_timer = 0
        self.level_transition_pending = False
        self.traffic.set_level(self.level)
        self.lightning_field.reset()
        self.lightning_spawned = False
        self.level_message = f"Level {self.level}! Traffic is faster"
        self.level_message_timer = config.LEVEL_UP_MESSAGE_TIME

    # This draws a black and white finish line near the road end.
    def draw_finish_line(self):
        if self.level_transition_pending:
            return
        remaining = self.get_level_distance() - self.distance
        if remaining > config.LEVEL_FINISH_LINE_DISTANCE and self.level_complete_timer <= 0:
            return
        if self.level_complete_timer > 0:
            line_y = round(self.player.y - 20)
        else:
            travel = 1 - remaining / config.LEVEL_FINISH_LINE_DISTANCE
            line_y = round(60 + travel * (self.player.y - 80))
        square = 20
        rows = 2
        for row in range(rows):
            x = self.road.x
            while x < self.road.x + self.road.width:
                column = (x - self.road.x) // square
                color = (245, 245, 245) if (column + row) % 2 == 0 else (20, 20, 20)
                width = min(square, self.road.x + self.road.width - x)
                pygame.draw.rect(self.screen, color, (x, line_y + row * square, width, square))
                x += square

    # This shows the short level transition.
    def draw_level_complete(self):
        if self.level_complete_timer <= 0:
            return
        label = pygame.font.Font(None, 52).render("LEVEL COMPLETED", True, (255, 255, 255))
        box = label.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2))
        pygame.draw.rect(self.screen, (20, 20, 20), box.inflate(36, 24), border_radius=6)
        self.screen.blit(label, box)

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
        self.player.resize(self.screen, self.road.x, self.road.width, self.road.edge_margin)
        self.coin_field.resize(self.road, self.traffic)

    # This starts a clean game after a crash.
    def restart_game(self):
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.coin_field = CoinField(self.coin_images)
        self.fuel_field = FuelField(self.fuel_image)
        self.lightning_field = LightningField()
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.road.offset = 0
        self.state = config.PLAYING
        self.game_over_reason = "You hit another car."
        self.pit_message = ""
        self.level = 1
        self.distance = 0
        self.level_message = ""
        self.level_message_timer = 0
        self.level_complete_timer = 0
        self.level_transition_pending = False
        self.lightning_spawned = False
        self.boost_message = ""
        self.boost_message_timer = 0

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
        if self.state == config.MENU:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.start_game()
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.start_button
                and self.start_button.collidepoint(event.pos)
            ):
                self.start_game()
        elif self.state == config.GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.restart_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.restart_button and self.restart_button.collidepoint(event.pos):
                    self.restart_game()
                elif self.exit_button and self.exit_button.collidepoint(event.pos):
                    self.running = False

    # This moves the game and checks for a crash.
    def update_playing(self, keys, delta_time):
        self.player.update(keys, delta_time, self.road.x, self.road.width, self.road.edge_margin)
        self.boost_message_timer = max(0, self.boost_message_timer - delta_time)
        self.road.update(self.player.speed, delta_time)
        self.traffic.update(delta_time, self.road, self.screen.get_height())
        if not self.lightning_spawned:
            self.lightning_spawned = self.lightning_field.spawn(self.road, self.traffic)
        self.lightning_field.update(self.player.speed, delta_time, self.screen.get_height())
        if self.lightning_field.collect(self.player) and self.player.activate_boost():
            self.boost_message = "LIGHTNING BOOST!"
            self.boost_message_timer = 2
        self.coin_field.update(
            delta_time, self.road, self.traffic, self.player.speed, self.screen.get_height()
        )
        self.fuel_field.update(
            delta_time, self.road, self.traffic, self.player.speed, self.screen.get_height()
        )
        if self.fuel_field.collect(self.player):
            self.pit_message = "Fuel can collected!"
        collected = self.coin_field.collect(self.player)
        if collected > 0:
            self.race_coins += collected
            self.collect_message = f"+{collected} coins"
            self.collect_message_timer = 0.8
        self.collect_message_timer = max(0, self.collect_message_timer - delta_time)
        at_pit = self.player.x > self.road.x + self.road.width * 0.65
        if at_pit and self.player.speed < 1 and keys[pygame.K_p] and self.player.fuel > 0:
            self.player.fuel = min(config.FUEL_MAX, self.player.fuel + 25 * delta_time)
            self.pit_message = "Refueling..."
        elif self.pit_message == "Refueling...":
            self.pit_message = ""
        if self.player.fuel <= 0:
            self.player.speed = 0
            self.game_over_reason = "Out of Fuel"
            self.state = config.GAME_OVER
            self.finish_race()
            return
        if self.traffic.hit_player(self.player):
            self.player.speed = 0
            self.game_over_reason = "You hit another car."
            self.state = config.GAME_OVER
            self.finish_race()
            return
        transition_was_pending = self.level_transition_pending
        self.update_level(delta_time)
        if transition_was_pending and self.level_transition_pending:
            self.level_complete_timer = max(0, self.level_complete_timer - delta_time)
            if self.level_complete_timer == 0:
                self.start_next_level()

    # This draws the game over message and buttons.
    def draw_game_over(self):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        self.screen.blit(shade, (0, 0))

        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        title = pygame.font.Font(None, 56).render("Game Over", True, (255, 255, 255))
        message = self.font.render(self.game_over_reason, True, (255, 255, 255))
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
            if self.state == config.MENU:
                self.draw_start_screen()
            else:
                self.road.draw()
                if self.state == config.PLAYING:
                    self.draw_finish_line()
                self.traffic.draw(self.screen)
                self.coin_field.draw(self.screen)
                self.fuel_field.draw(self.screen)
                self.lightning_field.draw(self.screen)
                self.player.draw()
                if self.state == config.PLAYING:
                    self.draw_hud()
                    self.draw_level_complete()
                else:
                    self.draw_game_over()
            pygame.display.flip()

        pygame.quit()
