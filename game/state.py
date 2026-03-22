from constants import EMPTY, WALL, HEAD, BODY, GREEN, RED, UP, LEFT, DOWN, RIGHT


def build_vision_lines(head, snake_body, green_apples, red_apples, board_size):
    directions = {
        UP: (-1, 0),
        LEFT: (0, -1),
        DOWN: (1, 0),
        RIGHT: (0, 1),
    }

    snake_body_set = set(snake_body[1:])
    green_set = set(green_apples)
    red_set = set(red_apples)

    vision = {}

    for direction, (dr, dc) in directions.items():
        cells = []
        r, c = head.row, head.col

        while True:
            r += dr
            c += dc

            if r < 0 or r >= board_size or c < 0 or c >= board_size:
                cells.append(WALL)
                break

            pos = type(head)(r, c)

            if pos in snake_body_set:
                cells.append(BODY)
            elif pos in green_set:
                cells.append(GREEN)
            elif pos in red_set:
                cells.append(RED)
            else:
                cells.append(EMPTY)

        vision[direction] = tuple(cells)

    return vision


def encode_state(vision):
    return (
        vision[UP],
        vision[LEFT],
        vision[DOWN],
        vision[RIGHT],
    )


def format_vision_for_terminal(vision):
    lines = []
    for direction in (UP, LEFT, DOWN, RIGHT):
        lines.append(f"{direction:<5}: {' '.join(vision[direction])}")
    return "\n".join(lines)