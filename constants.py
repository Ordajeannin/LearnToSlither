BOARD_SIZE = 20

GREEN_APPLE_COUNT = 2
RED_APPLE_COUNT = 1
INITIAL_SNAKE_LENGTH = 3

EMPTY = "0"
WALL = "W"
HEAD = "H"
BODY = "S"
GREEN = "G"
RED = "R"

UP = "UP"
LEFT = "LEFT"
DOWN = "DOWN"
RIGHT = "RIGHT"

ACTIONS = [UP, LEFT, DOWN, RIGHT]

OPPOSITE_ACTION = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT,
}

DIRECTION_VECTORS = {
    UP: (-1, 0),
    LEFT: (0, -1),
    DOWN: (1, 0),
    RIGHT: (0, 1),
}

REWARD_GREEN = 10.0
REWARD_RED = -10.0
REWARD_EMPTY = -0.1
REWARD_DEAD = -100.0
REWARD_MOVE_CLOSER = 0.5
REWARD_MOVE_AWAY = -0.5
REWARD_SAME_DISTANCE = -0.05


CELL_SIZE = 50
GRID_MARGIN = 20
SIDE_PANEL_WIDTH = 360

WINDOW_WIDTH = BOARD_SIZE * CELL_SIZE + GRID_MARGIN * 2 + SIDE_PANEL_WIDTH
WINDOW_HEIGHT = max(BOARD_SIZE * CELL_SIZE + GRID_MARGIN * 2, 620)

FPS_PLAY = 8
FPS_MANUAL = 8

# State encoding indices, 11 bools:

# danger_front
# danger_left
# danger_right

# dir_up
# dir_down
# dir_left
# dir_right

# apple_up
# apple_down
# apple_left
# apple_right

# alpha = 0.1 -> learning rate
# gamma = 0.9 -> long-term factor
# epsilon = 1.0 -> exploration rate
# epsilon_decay = 0.995 -> decay rate for exploration
# epsilon_min = 0.01 -> minimum exploration rate