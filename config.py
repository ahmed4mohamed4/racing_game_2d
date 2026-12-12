"""Simple game settings."""

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Racing Game 2D"

MENU = "MENU"
PLAYING = "PLAYING"
COUNTDOWN = "COUNTDOWN"
RACING = "RACING"
RACE_FINISHED = "RACE_FINISHED"
PAUSED = "PAUSED"
GAME_OVER = "GAME_OVER"

ROAD_WIDTH = 640
ROAD_EDGE_MARGIN = 8
ROAD_TILE = "assets/images/Levels/Summer_road (64 x 64).png"
PLAYER_IMAGE = "assets/images/PNG/Cars/car_orange_1.png"
RIVAL_IMAGE = "assets/images/PNG/Cars/car_blue_1.png"

CAR_OPTIONS = [
    {"id": "orange", "name": "Orange Car", "image": PLAYER_IMAGE, "price": 0},
    {"id": "blue", "name": "Blue Car", "image": "assets/images/PNG/Cars/car_blue_1.png", "price": 500},
    {"id": "red", "name": "Red Car", "image": "assets/images/PNG/Cars/car_red_1.png", "price": 1000},
    {"id": "purple", "name": "Purple Car", "image": "assets/images/PNG/Cars/car_purple_1.png", "price": 1500},
    {"id": "green", "name": "Green Car", "image": "assets/images/PNG/Cars/car_green_1.png", "price": 2000},
]

TRACK_OPTIONS = [
    {"id": "green_valley", "name": "Green Valley", "description": "Trees, rocks, and signs"},
    {"id": "city_rush", "name": "City Rush", "description": "Buildings and lights"},
    {"id": "desert_highway", "name": "Desert Highway", "description": "Sand, cactus, and rocks"},
]

DEFAULT_CAR_ID = "orange"
DEFAULT_TRACK_ID = "green_valley"
SCENERY_IMAGES = {
    "tree": "assets/images/PNG/Objects/tree_large.png",
    "rock": "assets/images/PNG/Objects/rock1.png",
    "sign": "assets/images/PNG/Scenery/road_sign.png",
    "building": "assets/images/PNG/Scenery/building_small.png",
}

PLAYER_MAX_SPEED = 260
PLAYER_SPEED_STEP = 5
PLAYER_SPEED_CAP = 275
PLAYER_ACCELERATION = 110
PLAYER_BRAKE = 180
PLAYER_FRICTION = 45
PLAYER_STEER_SPEED = 300
PLAYER_BOTTOM_MARGIN = 40
CAR_SCALE = 1.0
COIN_SIZE = 40
FUEL_MAX = 100
FUEL_USE_PER_SECOND = 2.0
FUEL_PICKUP_AMOUNT = 30
FUEL_PICKUP_MIN_SPAWN_TIME = 8
FUEL_PICKUP_MAX_SPAWN_TIME = 13
FUEL_PICKUP_SIZE = 40
FUEL_LOW_LEVEL = 25
FUEL_IMAGE = "assets/images/PNG/Pickups/fuel_can.png"
FUEL_BAR_IMAGE = "assets/images/UI/Fuel_bar (16 x 56).png"

ENEMY_IMAGES = [
    "assets/images/PNG/Cars/car_blue_1.png",
    "assets/images/PNG/Cars/car_green_1.png",
    "assets/images/PNG/Cars/car_yellow_1.png",
    "assets/images/PNG/Cars/car_black_1.png",
]
ENEMY_MIN_SPEED = 90
ENEMY_MAX_SPEED = 150
ENEMY_MIN_SPAWN_TIME = 2.2
ENEMY_MAX_SPAWN_TIME = 3.4
ENEMY_MIN_GAP = 260
ENEMY_MAX_ON_SCREEN = 2
LEVEL_START_DISTANCE = 9000
LEVEL_DISTANCE_STEP = 2000
LEVEL_UP_MESSAGE_TIME = 2.0
ENEMY_SPEED_STEP = 10
ENEMY_MIN_SPEED_CAP = 130
ENEMY_MAX_SPEED_CAP = 195
ENEMY_SPAWN_REDUCTION = 0.35
ENEMY_MIN_SPAWN_FLOOR = 1.4
ENEMY_MAX_SPAWN_FLOOR = 2.0
PLAYER_BOOST_DURATION = 5.0
PLAYER_BOOST_MULTIPLIER = 1.1
PLAYER_BOOST_MAX_SPEED = 286
LIGHTNING_BOOST_SIZE = 32
LEVEL_FINISH_LINE_DISTANCE = 1500
LEVEL_COMPLETE_TIME = 1.5
RACE_COUNTDOWN_TIME = 3.0
RACE_RESULT_TIME = 4.0
RACE_VIEW_SCALE = 0.25
RACE_START_LINE_DISTANCE = 80
FINISH_LINE_VISIBLE_PROGRESS = 0.9
RIVAL_BASE_SPEED = 250
RIVAL_SPEED_STEP = 5
RIVAL_SPEED_CAP = 270
RIVAL_SPEED_RANDOMNESS = 5
RIVAL_ACCELERATION = 65
RIVAL_SAFE_GAP = 230
RIVAL_LANE_CHANGE_SPEED = 500
RIVAL_SPEED_CHANGE_TIME = 2.5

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
