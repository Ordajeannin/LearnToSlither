import random

from constants import (
    BOARD_SIZE,
    GREEN_APPLE_COUNT,
    RED_APPLE_COUNT,
    INITIAL_SNAKE_LENGTH,
    EMPTY,
    HEAD,
    BODY,
    GREEN,
    RED,
    ACTIONS,
    DIRECTION_VECTORS,
    OPPOSITE_ACTION,
    UP,
    LEFT,
    DOWN,
    RIGHT,
    REWARD_GREEN,
    REWARD_RED,
    REWARD_EMPTY,
    REWARD_DEAD,
    REWARD_MOVE_CLOSER,
    REWARD_MOVE_AWAY,
    REWARD_SAME_DISTANCE,
)
from game.entities import Position
from game.state import build_vision_lines, encode_state


class SnakeEnvironment:
    def __init__(self, board_size=BOARD_SIZE, rng=None):
        self.board_size = board_size
        self.rng = rng or random.Random()

        self.snake = []
        self.green_apples = set()
        self.red_apples = set()

        self.done = False
        self.steps = 0
        self.max_length = 0
        self.last_action = None

    def reset(self):
        self.done = False
        self.steps = 0
        self.green_apples = set()
        self.red_apples = set()

        self.snake = self._spawn_snake()
        self._spawn_apples()

        self.max_length = len(self.snake)
        self.last_action = self._infer_initial_direction()

        return self.get_state()

    def _all_empty_positions(self):
        occupied = set(self.snake) | self.green_apples | self.red_apples
        cells = []

        for row in range(self.board_size):
            for col in range(self.board_size):
                pos = Position(row, col)
                if pos not in occupied:
                    cells.append(pos)
        return cells

    def _spawn_one_item(self):
        choices = self._all_empty_positions()
        if not choices:
            return None
        return self.rng.choice(choices)

    def _spawn_apples(self):
        while len(self.green_apples) < GREEN_APPLE_COUNT:
            pos = self._spawn_one_item()
            if pos is not None:
                self.green_apples.add(pos)

        while len(self.red_apples) < RED_APPLE_COUNT:
            pos = self._spawn_one_item()
            if pos is not None:
                self.red_apples.add(pos)

    def _spawn_snake(self):
        directions = [
            (0, 1),
            (0, -1),
            (1, 0),
            (-1, 0),
        ]

        while True:
            head = Position(
                self.rng.randint(0, self.board_size - 1),
                self.rng.randint(0, self.board_size - 1),
            )
            self.rng.shuffle(directions)

            for dr, dc in directions:
                body = [head]
                valid = True

                current = head
                for _ in range(INITIAL_SNAKE_LENGTH - 1):
                    current = Position(current.row - dr, current.col - dc)
                    if not self._in_bounds(current):
                        valid = False
                        break
                    body.append(current)

                if valid and len(set(body)) == INITIAL_SNAKE_LENGTH:
                    return body

    def _infer_initial_direction(self):
        if len(self.snake) < 2:
            return None

        head = self.snake[0]
        neck = self.snake[1]

        dr = head.row - neck.row
        dc = head.col - neck.col

        for action, (adr, adc) in DIRECTION_VECTORS.items():
            if (dr, dc) == (adr, adc):
                return action

        return None

    def _in_bounds(self, pos):
        return (
            0 <= pos.row < self.board_size and
            0 <= pos.col < self.board_size
        )

    def get_head(self):
        return self.snake[0]

    def get_state(self):
        vision = build_vision_lines(
            head=self.get_head(),
            snake_body=self.snake,
            green_apples=self.green_apples,
            red_apples=self.red_apples,
            board_size=self.board_size,
        )
        return encode_state(vision)

    def get_vision(self):
        return build_vision_lines(
            head=self.get_head(),
            snake_body=self.snake,
            green_apples=self.green_apples,
            red_apples=self.red_apples,
            board_size=self.board_size,
        )

    def step(self, action):
        if self.done:
            raise RuntimeError("Cannot call step() on a finished game. Call reset().")

        if action not in ACTIONS:
            raise ValueError(f"Invalid action: {action}")

        if self.last_action is not None and action == OPPOSITE_ACTION[self.last_action]:
            action = self.last_action

        self.steps += 1

        head = self.get_head()
        closest_green_before = self._get_closest_green_apple()
        distance_before = None
        if closest_green_before is not None:
            distance_before = self._manhattan_distance(head, closest_green_before)

        move = DIRECTION_VECTORS[action]
        new_head = head + move

        if not self._in_bounds(new_head):
            self.done = True
            return self.get_state(), REWARD_DEAD, True, {
                "event": "wall",
                "length": len(self.snake),
                "steps": self.steps,
                "action": action,
            }

        ate_green = new_head in self.green_apples
        ate_red = new_head in self.red_apples

        future_snake = [new_head] + self.snake

        if ate_green:
            pass
        elif ate_red:
            future_snake = future_snake[:-2]
        else:
            future_snake = future_snake[:-1]

        if len(future_snake) == 0:
            self.done = True
            self.snake = []
            return None, REWARD_DEAD, True, {
                "event": "zero_length",
                "length": 0,
                "steps": self.steps,
                "action": action,
            }

        if new_head in future_snake[1:]:
            self.done = True
            self.snake = future_snake
            return self.get_state(), REWARD_DEAD, True, {
                "event": "self_collision",
                "length": len(self.snake),
                "steps": self.steps,
                "action": action,
            }

        self.snake = future_snake
        self.last_action = action

        reward = REWARD_EMPTY
        event = "move"

        if ate_green:
            self.green_apples.remove(new_head)
            self._spawn_apples()
            reward = REWARD_GREEN
            event = "green"

        elif ate_red:
            self.red_apples.remove(new_head)
            self._spawn_apples()
            reward = REWARD_RED
            event = "red"

        else:
            closest_green_after = self._get_closest_green_apple()
            distance_after = None
            if closest_green_after is not None:
                distance_after = self._manhattan_distance(new_head, closest_green_after)

            if distance_before is not None and distance_after is not None:
                if distance_after < distance_before:
                    reward += REWARD_MOVE_CLOSER
                elif distance_after > distance_before:
                    reward += REWARD_MOVE_AWAY
                else:
                    reward += REWARD_SAME_DISTANCE

        self.max_length = max(self.max_length, len(self.snake))

        return self.get_state(), reward, False, {
            "event": event,
            "length": len(self.snake),
            "steps": self.steps,
            "action": action,
        }

    def render_ascii(self):
        grid = [[EMPTY for _ in range(self.board_size)] for _ in range(self.board_size)]

        for pos in self.green_apples:
            grid[pos.row][pos.col] = GREEN

        for pos in self.red_apples:
            grid[pos.row][pos.col] = RED

        for pos in self.snake[1:]:
            grid[pos.row][pos.col] = BODY

        if self.snake:
            head = self.snake[0]
            grid[head.row][head.col] = HEAD

        lines = []
        border = "+" + "---+" * self.board_size
        lines.append(border)

        for row in grid:
            lines.append("| " + " | ".join(row) + " |")
            lines.append(border)

        return "\n".join(lines)
    

    def get_compact_state(self):
        head = self.get_head()

        # direction actuelle
        dir_up = self.last_action == "UP"
        dir_down = self.last_action == "DOWN"
        dir_left = self.last_action == "LEFT"
        dir_right = self.last_action == "RIGHT"

        def next_pos(action):
            dr, dc = DIRECTION_VECTORS[action]
            return Position(head.row + dr, head.col + dc)

        def is_danger(pos):
            if not self._in_bounds(pos):
                return True
            if pos in self.snake[1:]:
                return True
            return False

        # directions relatives
        if dir_up:
            front = "UP"
            left = "LEFT"
            right = "RIGHT"
        elif dir_down:
            front = "DOWN"
            left = "RIGHT"
            right = "LEFT"
        elif dir_left:
            front = "LEFT"
            left = "DOWN"
            right = "UP"
        else:  # RIGHT
            front = "RIGHT"
            left = "UP"
            right = "DOWN"

        danger_front = is_danger(next_pos(front))
        danger_left = is_danger(next_pos(left))
        danger_right = is_danger(next_pos(right))

        # pomme verte la plus proche
        if self.green_apples:
            apple = min(
                self.green_apples,
                key=lambda p: abs(p.row - head.row) + abs(p.col - head.col)
            )
        else:
            apple = head

        apple_up = apple.row < head.row
        apple_down = apple.row > head.row
        apple_left = apple.col < head.col
        apple_right = apple.col > head.col

        return (
            danger_front,
            danger_left,
            danger_right,
            dir_up,
            dir_down,
            dir_left,
            dir_right,
            apple_up,
            apple_down,
            apple_left,
            apple_right,
        )
    
    def _is_danger(self, pos):
        if not self._in_bounds(pos):
            return True
        if pos in self.snake[1:]:
            return True
        return False

    def _get_relative_directions(self):
        if self.last_action == UP:
            return UP, LEFT, RIGHT
        if self.last_action == DOWN:
            return DOWN, RIGHT, LEFT
        if self.last_action == LEFT:
            return LEFT, DOWN, UP
        return RIGHT, UP, DOWN

    def _get_closest_green_apple(self):
        head = self.get_head()

        if not self.green_apples:
            return None

        return min(
            self.green_apples,
            key=lambda apple: abs(apple.row - head.row) + abs(apple.col - head.col)
        )

    def get_compact_state(self):
        head = self.get_head()

        dir_up = self.last_action == UP
        dir_down = self.last_action == DOWN
        dir_left = self.last_action == LEFT
        dir_right = self.last_action == RIGHT

        front_action, left_action, right_action = self._get_relative_directions()

        front_move = DIRECTION_VECTORS[front_action]
        left_move = DIRECTION_VECTORS[left_action]
        right_move = DIRECTION_VECTORS[right_action]

        front_pos = head + front_move
        left_pos = head + left_move
        right_pos = head + right_move

        danger_front = self._is_danger(front_pos)
        danger_left = self._is_danger(left_pos)
        danger_right = self._is_danger(right_pos)

        apple = self._get_closest_green_apple()

        if apple is None:
            apple_up = False
            apple_down = False
            apple_left = False
            apple_right = False
        else:
            apple_up = apple.row < head.row
            apple_down = apple.row > head.row
            apple_left = apple.col < head.col
            apple_right = apple.col > head.col

        return (
            danger_front,
            danger_left,
            danger_right,
            dir_up,
            dir_down,
            dir_left,
            dir_right,
            apple_up,
            apple_down,
            apple_left,
            apple_right,
        )
    
    def _manhattan_distance(self, pos1, pos2):
        return abs(pos1.row - pos2.row) + abs(pos1.col - pos2.col)