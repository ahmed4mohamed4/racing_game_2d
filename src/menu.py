"""Draw the main menu and shop pages."""

import pygame

import config


# This class draws menu pages and handles their buttons.
class Menu:
    # This stores the menu data.
    def __init__(self, screen, font, wallet, car_images):
        self.screen = screen
        self.font = font
        self.wallet = wallet
        self.car_images = car_images
        self.small_car_images = {}
        for car_id, image in car_images.items():
            self.small_car_images[car_id] = pygame.transform.scale(image, (30, 56))
        self.page = "main"
        self.buttons = {}
        self.message = ""
        self.back_button = None

    # This draws the open menu page.
    def draw(self):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((8, 15, 28, 185))
        self.screen.blit(shade, (0, 0))
        self.buttons = {}
        if self.page == "cars":
            self.draw_car_shop()
        elif self.page == "tracks":
            self.draw_track_select()
        elif self.page == "wallet":
            self.draw_wallet()
        else:
            self.draw_main()

    # This draws one menu button.
    def draw_button(self, key, label, rect, selected=False):
        self.buttons[key] = rect
        color = (255, 195, 45) if selected else (48, 65, 82)
        pygame.draw.rect(self.screen, (20, 27, 38), rect, border_radius=8)
        pygame.draw.rect(self.screen, color, rect.inflate(-4, -4), border_radius=7)
        text_color = (25, 30, 38) if selected else (255, 255, 255)
        text = self.font.render(label, True, text_color)
        self.screen.blit(text, text.get_rect(center=rect.center))

    # This draws the back button.
    def draw_back_button(self):
        self.back_button = pygame.Rect(20, 20, 112, 42)
        self.draw_button("back", "BACK", self.back_button)

    # This draws the main menu buttons.
    def draw_main(self):
        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        title = pygame.font.Font(None, 72).render("RACING GAME", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(center_x, center_y - 205)))
        balance = self.font.render(f"Coins: {self.wallet.coins}", True, (255, 230, 100))
        self.screen.blit(balance, balance.get_rect(center=(center_x, center_y - 155)))

        labels = [
            ("start", "START RACE"),
            ("cars", "CAR SHOP"),
            ("tracks", "TRACK SELECTION"),
            ("wallet", "WALLET"),
        ]
        for index, (key, label) in enumerate(labels):
            rect = pygame.Rect(center_x - 170, center_y - 105 + index * 68, 340, 58)
            self.draw_button(key, label, rect, key == "start")

    # This draws the car shop list.
    def draw_car_shop(self):
        self.draw_back_button()
        center_x = self.screen.get_width() // 2
        title = pygame.font.Font(None, 54).render("CAR SHOP", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(center_x, 62)))
        coins = self.font.render(f"Coins: {self.wallet.coins}", True, (255, 230, 100))
        self.screen.blit(coins, (self.screen.get_width() - 160, 32))

        for index, car in enumerate(config.CAR_OPTIONS):
            row = pygame.Rect(55, 112 + index * 78, self.screen.get_width() - 110, 70)
            pygame.draw.rect(self.screen, (28, 38, 51), row, border_radius=8)
            image = self.small_car_images[car["id"]]
            self.screen.blit(image, image.get_rect(center=(row.x + 45, row.centery)))
            name = self.font.render(car["name"], True, (255, 255, 255))
            price_text = "Free" if car["price"] == 0 else f'{car["price"]} Coins'
            price = self.font.render(price_text, True, (220, 225, 235))
            self.screen.blit(name, (row.x + 82, row.y + 12))
            self.screen.blit(price, (row.x + 270, row.y + 12))

            if car["id"] in self.wallet.unlocked_cars:
                selected = car["id"] == self.wallet.selected_car
                label = "SELECTED" if selected else "SELECT"
                key = ("select", car["id"])
            else:
                selected = False
                label = f'BUY {car["price"]}'
                key = ("buy", car["id"])
            button = pygame.Rect(row.right - 160, row.y + 12, 145, 46)
            self.draw_button(key, label, button, selected)

        self.draw_message()

    # This draws the three track choices.
    def draw_track_select(self):
        self.draw_back_button()
        center_x = self.screen.get_width() // 2
        title = pygame.font.Font(None, 54).render("TRACK SELECTION", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(center_x, 84)))
        card_width = (self.screen.get_width() - 100) // 3
        colors = [(61, 135, 64), (74, 85, 100), (189, 146, 78)]
        for index, track in enumerate(config.TRACK_OPTIONS):
            x = 25 + index * (card_width + 25)
            card = pygame.Rect(x, 155, card_width, 260)
            pygame.draw.rect(self.screen, colors[index], card, border_radius=12)
            name = self.font.render(track["name"], True, (255, 255, 255))
            description = pygame.font.Font(None, 22).render(
                track["description"], True, (240, 240, 240)
            )
            self.screen.blit(name, name.get_rect(center=(card.centerx, card.y + 62)))
            self.screen.blit(description, description.get_rect(center=(card.centerx, card.y + 105)))
            selected = track["id"] == self.wallet.selected_track
            label = "SELECTED" if selected else "SELECT TRACK"
            button = pygame.Rect(card.x + 18, card.bottom - 70, card.width - 36, 48)
            self.draw_button(("track", track["id"]), label, button, selected)
        self.draw_message()

    # This draws the wallet balance and saved choices.
    def draw_wallet(self):
        self.draw_back_button()
        center_x = self.screen.get_width() // 2
        title = pygame.font.Font(None, 60).render("WALLET", True, (255, 255, 255))
        balance = pygame.font.Font(None, 52).render(
            f"{self.wallet.coins} Coins", True, (255, 220, 90)
        )
        self.screen.blit(title, title.get_rect(center=(center_x, 150)))
        self.screen.blit(balance, balance.get_rect(center=(center_x, 230)))
        car = self.get_car_name(self.wallet.selected_car)
        track = self.get_track_name(self.wallet.selected_track)
        car_text = self.font.render(f"Selected car: {car}", True, (255, 255, 255))
        track_text = self.font.render(f"Selected track: {track}", True, (255, 255, 255))
        self.screen.blit(car_text, car_text.get_rect(center=(center_x, 300)))
        self.screen.blit(track_text, track_text.get_rect(center=(center_x, 342)))

    # This returns the car name for the wallet page.
    def get_car_name(self, car_id):
        for car in config.CAR_OPTIONS:
            if car["id"] == car_id:
                return car["name"]
        return "Orange Car"

    # This returns the track name for the wallet page.
    def get_track_name(self, track_id):
        for track in config.TRACK_OPTIONS:
            if track["id"] == track_id:
                return track["name"]
        return "Green Valley"

    # This draws a short shop message.
    def draw_message(self):
        if self.message:
            text = self.font.render(self.message, True, (255, 230, 100))
            rect = text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() - 36))
            self.screen.blit(text, rect)

    # This checks menu clicks and saves choices.
    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return ""
        if self.page != "main" and self.back_button and self.back_button.collidepoint(event.pos):
            self.page = "main"
            self.message = ""
            return ""

        if self.page == "main":
            return self.handle_main_click(event.pos)
        if self.page == "cars":
            self.handle_car_click(event.pos)
        elif self.page == "tracks":
            self.handle_track_click(event.pos)
        return ""

    # This opens one page or starts a race.
    def handle_main_click(self, position):
        pages = {"cars": "cars", "tracks": "tracks", "wallet": "wallet"}
        for key, rect in self.buttons.items():
            if rect.collidepoint(position):
                if key == "start":
                    return "start"
                self.page = pages.get(key, "main")
                self.message = ""
                return ""
        return ""

    # This buys or selects one car.
    def handle_car_click(self, position):
        for car in config.CAR_OPTIONS:
            buy_key = ("buy", car["id"])
            select_key = ("select", car["id"])
            if buy_key in self.buttons and self.buttons[buy_key].collidepoint(position):
                if self.wallet.buy_car(car["id"], car["price"]):
                    self.message = f'{car["name"]} purchased.'
                else:
                    self.message = "You need more coins."
                return
            if select_key in self.buttons and self.buttons[select_key].collidepoint(position):
                self.wallet.select_car(car["id"])
                self.message = f'{car["name"]} selected.'
                return

    # This selects one track.
    def handle_track_click(self, position):
        for track in config.TRACK_OPTIONS:
            key = ("track", track["id"])
            if key in self.buttons and self.buttons[key].collidepoint(position):
                self.wallet.select_track(track["id"])
                self.message = f'{track["name"]} selected.'
                return
