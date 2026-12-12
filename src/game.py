"""Run the racing game."""

import math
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
from src.rival import Rival
from src.menu import Menu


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
        self.wallet = Wallet(config.WALLET_FILE)

        road_image = self.assets.load_image(config.ROAD_TILE)
        self.car_images = {}
        for car in config.CAR_OPTIONS:
            self.car_images[car["id"]] = self.assets.load_image(car["image"])
        self.player_image = self.car_images[self.wallet.selected_car]
        self.rival_image = self.car_images[self.get_rival_car_id()]
        self.scenery_images = {}
        for name, image_path in config.SCENERY_IMAGES.items():
            self.scenery_images[name] = self.assets.load_image(image_path)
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
        self.road.set_environment(self.wallet.selected_track, self.scenery_images)
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.rival = Rival(self.rival_image, self.road, self.traffic, self.player.y, 1)
        self.coin_field = CoinField(self.coin_images)
        self.fuel_field = FuelField(self.fuel_image)
        self.lightning_field = LightningField()
        self.menu = Menu(self.screen, self.font, self.wallet, self.car_images)
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.state = config.MENU
        self.fullscreen = False
        self.window_size = (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.restart_button = None
        self.exit_button = None
        self.game_over_reason = "You hit another car."
        self.pit_message = ""
        self.level = 1
        self.player_distance = 0
        self.camera_world_offset = 0
        self.start_line_world_position = config.RACE_START_LINE_DISTANCE
        self.finish_line_world_position = self.get_race_distance()
        self.level_message = ""
        self.level_message_timer = 0
        self.countdown_timer = 0
        self.go_message_timer = 0
        self.race_result = ""
        self.race_result_timer = 0
        self.player_final_distance = 0
        self.rival_final_distance = 0
        self.lightning_spawned = False
        self.boost_message = ""
        self.boost_message_timer = 0
        self.running = True

    # This draws speed, fuel, and race progress.
    def draw_hud(self):
        speed_limit = config.PLAYER_BOOST_MAX_SPEED if self.player.boost_timer > 0 else self.player.max_speed
        speed_text = f"Speed: {int(self.player.speed)} / {speed_limit}"
        speed_image = self.font.render(speed_text, True, (255, 255, 255))
        coins_text = self.font.render(str(self.race_coins), True, (255, 255, 255))
        pygame.draw.rect(self.screen, (25, 25, 25), (12, 12, 390, 200), border_radius=5)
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
        self.draw_progress_row("PLAYER", self.player_distance, 89, (80, 180, 245))
        self.draw_progress_row("RIVAL", self.rival.distance, 116, (245, 125, 80))
        remaining = max(0, self.get_race_distance() - self.player_distance)
        gap = abs(self.player_distance - self.rival.distance)
        if self.player_distance > self.rival.distance:
            leader = "PLAYER"
        elif self.rival.distance > self.player_distance:
            leader = "RIVAL"
        else:
            leader = "EVEN"
        race_text = self.font.render(
            f"L{self.level} Rem: {int(remaining)} Gap: {leader} {int(gap)}",
            True,
            (255, 255, 255),
        )
        self.screen.blit(race_text, (54, 145))
        if self.pit_message:
            self.screen.blit(self.font.render(self.pit_message, True, (255, 230, 100)), (24, 174))
        elif self.player.x > self.road.x + self.road.width * 0.65:
            self.screen.blit(self.font.render("Pit stop: stop and hold P", True, (210, 220, 230)), (24, 174))
        if self.level_message_timer > 0:
            message = self.font.render(self.level_message, True, (255, 230, 100))
            self.screen.blit(message, message.get_rect(center=(self.screen.get_width() // 2, 210)))
        if self.collect_message_timer > 0:
            message = self.font.render(self.collect_message, True, (255, 230, 100))
            self.screen.blit(message, (24, 232))
        if self.boost_message_timer > 0:
            message = self.font.render(self.boost_message, True, (255, 230, 80))
            self.screen.blit(message, (24, 260))

    # This draws one race progress bar.
    def draw_progress_row(self, label, distance, y, color):
        race_distance = self.get_race_distance()
        percent = min(1, max(0, distance / race_distance))
        label_image = self.font.render(label, True, (255, 255, 255))
        self.screen.blit(label_image, (54, y))
        bar = pygame.Rect(140, y + 5, 150, 12)
        pygame.draw.rect(self.screen, (70, 70, 70), bar, border_radius=3)
        fill_width = round(bar.width * percent)
        if fill_width > 0:
            pygame.draw.rect(self.screen, color, (bar.x, bar.y, fill_width, bar.height), border_radius=3)
        pygame.draw.rect(self.screen, (230, 230, 230), bar, 1, border_radius=3)
        percent_image = self.font.render(f"{int(percent * 100)}%", True, (255, 255, 255))
        self.screen.blit(percent_image, (300, y))

    # This draws the start screen.
    def draw_start_screen(self):
        self.road.draw()
        self.rival.draw(self.screen)
        self.player.draw()
        self.menu.draw()

    # This picks a different car for the rival.
    def get_rival_car_id(self):
        car_ids = [car["id"] for car in config.CAR_OPTIONS]
        player_id = self.wallet.selected_car
        if player_id not in car_ids:
            player_id = config.DEFAULT_CAR_ID
        player_index = car_ids.index(player_id)
        return car_ids[(player_index + 1) % len(car_ids)]

    # This updates the menu car previews.
    def update_menu_cars(self):
        self.player_image = self.car_images[self.wallet.selected_car]
        self.rival_image = self.car_images[self.get_rival_car_id()]
        self.player = Player(self.screen, self.player_image)
        self.rival = Rival(self.rival_image, self.road, self.traffic, self.player.y, self.level)

    # This applies the selected track art.
    def update_track_art(self):
        self.road.set_environment(self.wallet.selected_track, self.scenery_images)

    # This starts a new race from level one.
    def start_game(self):
        self.update_track_art()
        self.restart_game()

    # This returns the race distance for this level.
    def get_race_distance(self):
        return config.LEVEL_START_DISTANCE + (self.level - 1) * config.LEVEL_DISTANCE_STEP

    # This draws one black and white line.
    def draw_checkered_line(self, line_y):
        square = 20
        for row in range(2):
            x = self.road.x
            while x < self.road.x + self.road.width:
                column = (x - self.road.x) // square
                color = (245, 245, 245) if (column + row) % 2 == 0 else (20, 20, 20)
                width = min(square, self.road.x + self.road.width - x)
                pygame.draw.rect(self.screen, color, (x, line_y + row * square, width, square))
                x += square

    # This maps one world distance to the screen.
    def world_to_screen_y(self, world_distance):
        return round(
            self.player.y - (world_distance - self.camera_world_offset) * config.RACE_VIEW_SCALE
        )

    # This draws the start line at its fixed world point.
    def draw_starting_line(self):
        line_y = self.world_to_screen_y(self.start_line_world_position)
        if line_y + 40 > 0 and line_y < self.screen.get_height():
            self.draw_checkered_line(line_y)

    # This draws the finish line at the race end.
    def draw_finish_line(self):
        if self.camera_world_offset < (
            self.finish_line_world_position * config.FINISH_LINE_VISIBLE_PROGRESS
        ):
            return
        line_y = self.world_to_screen_y(self.finish_line_world_position)
        if line_y + 40 > 0 and line_y < self.screen.get_height():
            self.draw_checkered_line(line_y)

    # This draws the countdown or go message.
    def draw_countdown(self):
        label = str(math.ceil(self.countdown_timer)) if self.state == config.COUNTDOWN else "GO!"
        text = pygame.font.Font(None, 88).render(label, True, (255, 220, 50))
        box = text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2))
        pygame.draw.rect(self.screen, (20, 20, 20), box.inflate(44, 30), border_radius=8)
        self.screen.blit(text, box)

    # This draws the race result and final car distance.
    def draw_race_result(self):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        self.screen.blit(shade, (0, 0))
        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        title = pygame.font.Font(None, 64).render(self.race_result, True, (255, 230, 80))
        player_text = self.font.render(
            f"Player position: {int(self.player_final_distance)} / {self.get_race_distance()}",
            True,
            (255, 255, 255),
        )
        rival_text = self.font.render(
            f"Rival position: {int(self.rival_final_distance)} / {self.get_race_distance()}",
            True,
            (255, 255, 255),
        )
        result_text = self.font.render(f"Race result  |  Level {self.level}", True, (220, 230, 240))
        self.screen.blit(title, title.get_rect(center=(center_x, center_y - 65)))
        self.screen.blit(player_text, player_text.get_rect(center=(center_x, center_y)))
        self.screen.blit(rival_text, rival_text.get_rect(center=(center_x, center_y + 35)))
        self.screen.blit(result_text, result_text.get_rect(center=(center_x, center_y + 75)))

    # This ends the countdown and starts the cars.
    def update_countdown(self, delta_time):
        self.countdown_timer = max(0, self.countdown_timer - delta_time)
        if self.countdown_timer == 0:
            self.state = config.RACING
            self.go_message_timer = 0.75

    # This holds the result before the next level race.
    def update_race_result(self, delta_time):
        self.race_result_timer = max(0, self.race_result_timer - delta_time)
        if self.race_result_timer == 0:
            self.start_next_level()

    # This starts the next level race.
    def start_next_level(self):
        self.level += 1
        self.player.speed = 0
        self.player.set_level(self.level)
        self.player_distance = 0
        self.camera_world_offset = 0
        self.finish_line_world_position = self.get_race_distance()
        self.rival.set_level(self.level)
        self.rival.reset(self.road, self.traffic, self.player.y)
        self.traffic.set_level(self.level)
        self.traffic.enemies = []
        self.lightning_field.reset()
        self.lightning_spawned = False
        self.race_coins = 0
        self.wallet_added = False
        self.race_result = ""
        self.race_result_timer = 0
        self.collect_message = ""
        self.collect_message_timer = 0
        self.level_message = f"Level {self.level} race"
        self.level_message_timer = config.LEVEL_UP_MESSAGE_TIME
        self.countdown_timer = config.RACE_COUNTDOWN_TIME
        self.go_message_timer = 0
        self.state = config.COUNTDOWN

    # This records the first car that crosses the finish line.
    def check_race_finish(self, old_player_distance, old_rival_distance):
        if self.state != config.RACING:
            return
        race_distance = self.finish_line_world_position
        player_crossed = self.player_distance >= race_distance
        rival_crossed = self.rival.distance >= race_distance
        if not player_crossed and not rival_crossed:
            return

        player_fraction = 2
        rival_fraction = 2
        if player_crossed and self.player_distance > old_player_distance:
            player_fraction = (race_distance - old_player_distance) / (self.player_distance - old_player_distance)
        if rival_crossed and self.rival.distance > old_rival_distance:
            rival_fraction = (race_distance - old_rival_distance) / (self.rival.distance - old_rival_distance)

        self.race_result = "YOU WIN!" if player_fraction <= rival_fraction else "YOU LOSE!"
        self.player_final_distance = min(race_distance, self.player_distance)
        self.rival_final_distance = min(race_distance, self.rival.distance)
        self.race_result_timer = config.RACE_RESULT_TIME
        self.state = config.RACE_FINISHED
        self.finish_race()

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
        self.menu.screen = self.screen
        self.menu.buttons = {}
        self.menu.back_button = None
        self.road.resize(self.screen)
        self.player.resize(self.screen, self.road.x, self.road.width, self.road.edge_margin)
        self.rival.resize(
            self.road, self.traffic, self.player.y, self.camera_world_offset
        )
        self.coin_field.resize(self.road, self.traffic)

    # This starts a clean game after a crash.
    def restart_game(self):
        self.player = Player(self.screen, self.player_image)
        self.traffic = Traffic(self.enemy_images)
        self.rival = Rival(self.rival_image, self.road, self.traffic, self.player.y, 1)
        self.coin_field = CoinField(self.coin_images)
        self.fuel_field = FuelField(self.fuel_image)
        self.lightning_field = LightningField()
        self.race_coins = 0
        self.wallet_added = False
        self.collect_message = ""
        self.collect_message_timer = 0
        self.road.offset = 0
        self.camera_world_offset = 0
        self.state = config.COUNTDOWN
        self.game_over_reason = "You hit another car."
        self.pit_message = ""
        self.level = 1
        self.player_distance = 0
        self.start_line_world_position = config.RACE_START_LINE_DISTANCE
        self.finish_line_world_position = self.get_race_distance()
        self.level_message = ""
        self.level_message_timer = 0
        self.countdown_timer = config.RACE_COUNTDOWN_TIME
        self.go_message_timer = 0
        self.race_result = ""
        self.race_result_timer = 0
        self.player_final_distance = 0
        self.rival_final_distance = 0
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
            if (
                event.type == pygame.KEYDOWN
                and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                and self.menu.page == "main"
            ):
                self.start_game()
            old_car = self.wallet.selected_car
            old_track = self.wallet.selected_track
            action = self.menu.handle_event(event)
            if self.wallet.selected_car != old_car:
                self.update_menu_cars()
            if self.wallet.selected_track != old_track:
                self.update_track_art()
            if action == "start":
                self.start_game()
        elif self.state == config.GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.restart_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.restart_button and self.restart_button.collidepoint(event.pos):
                    self.restart_game()
                elif self.exit_button and self.exit_button.collidepoint(event.pos):
                    self.running = False

    # This moves both racers and updates race objects.
    def update_racing(self, keys, delta_time):
        old_player_distance = self.player_distance
        old_rival_distance = self.rival.distance
        self.player.update(keys, delta_time, self.road.x, self.road.width, self.road.edge_margin)
        self.level_message_timer = max(0, self.level_message_timer - delta_time)
        self.player_distance += self.player.speed * delta_time
        self.camera_world_offset += self.player.speed * delta_time
        self.go_message_timer = max(0, self.go_message_timer - delta_time)
        self.boost_message_timer = max(0, self.boost_message_timer - delta_time)
        self.road.update(self.player.speed, delta_time)
        self.traffic.update(delta_time, self.road, self.screen.get_height())
        self.rival.update(
            delta_time,
            self.road,
            self.traffic,
            self.camera_world_offset,
            self.player.y,
        )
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
        self.check_race_finish(old_player_distance, old_rival_distance)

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
            if self.state == config.COUNTDOWN:
                self.update_countdown(delta_time)
                if self.state == config.RACING:
                    self.update_racing(keys, delta_time)
            elif self.state == config.RACING:
                self.update_racing(keys, delta_time)
            elif self.state == config.RACE_FINISHED:
                self.update_race_result(delta_time)

            # This draws the road, cars, and screen text.
            self.screen.fill((58, 130, 56))
            if self.state == config.MENU:
                self.draw_start_screen()
            else:
                self.road.draw()
                if self.state in (config.COUNTDOWN, config.RACING):
                    self.draw_starting_line()
                if self.state == config.RACING:
                    self.draw_finish_line()
                self.traffic.draw(self.screen)
                self.coin_field.draw(self.screen)
                self.fuel_field.draw(self.screen)
                self.lightning_field.draw(self.screen)
                self.rival.draw(self.screen)
                self.player.draw()
                if self.state == config.COUNTDOWN:
                    self.draw_countdown()
                elif self.state == config.RACING:
                    self.draw_hud()
                    if self.go_message_timer > 0:
                        self.draw_countdown()
                elif self.state == config.RACE_FINISHED:
                    self.draw_race_result()
                else:
                    self.draw_game_over()
            pygame.display.flip()

        pygame.quit()
