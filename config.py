"""Simple game settings."""

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Racing Game 2D"

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
GAME_OVER = "GAME_OVER"

ROAD_WIDTH = 512
ROAD_TILE = "assets/images/Levels/Summer_road (64 x 64).png"
PLAYER_IMAGE = "assets/images/PNG/Cars/car_red_1.png"

PLAYER_MAX_SPEED = 260
PLAYER_ACCELERATION = 110
PLAYER_BRAKE = 180
PLAYER_FRICTION = 45
PLAYER_STEER_SPEED = 300
PLAYER_BOTTOM_MARGIN = 40

ENEMY_IMAGES = [
    "assets/images/PNG/Cars/car_blue_1.png",
    "assets/images/PNG/Cars/car_green_1.png",
    "assets/images/PNG/Cars/car_yellow_1.png",
    "assets/images/PNG/Cars/car_black_1.png",
]
ENEMY_MIN_SPEED = 90
ENEMY_MAX_SPEED = 150
ENEMY_MIN_SPAWN_TIME = 1.2
ENEMY_MAX_SPAWN_TIME = 2.2
ENEMY_MIN_GAP = 210

COIN_IMAGES = {
    1: "assets/images/PNG/Pickups/coin_bronze.png",
    5: "assets/images/PNG/Pickups/coin_silver.png",
    10: "assets/images/PNG/Pickups/coin_gold.png",
}
COIN_VALUES = [1, 5, 10]
COIN_MIN_SPEED = 45
COIN_MIN_SPAWN_TIME = 0.7
COIN_MAX_SPAWN_TIME = 1.5
COIN_MIN_GAP = 180
COIN_ENEMY_GAP = 170
COIN_MAX_ON_SCREEN = 5
WALLET_FILE = "wallet.json"
