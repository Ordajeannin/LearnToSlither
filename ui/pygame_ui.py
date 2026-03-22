import pygame

from constants import (
    BOARD_SIZE,
    CELL_SIZE,
    GRID_MARGIN,
    SIDE_PANEL_WIDTH,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS_PLAY,
    FPS_MANUAL,
    UP,
    DOWN,
    LEFT,
    RIGHT,
)


BG_COLOR = (24, 26, 32)
GRID_BG = (34, 38, 46)
GRID_LINE = (60, 66, 78)

SNAKE_HEAD = (80, 200, 120)
SNAKE_BODY = (50, 150, 95)

APPLE_GREEN = (80, 220, 100)
APPLE_RED = (220, 80, 80)

TEXT = (235, 235, 235)
MUTED = (170, 175, 185)
PANEL = (28, 31, 38)


KEY_TO_ACTION = {
    pygame.K_w: UP,
    pygame.K_z: UP,
    pygame.K_s: DOWN,
    pygame.K_a: LEFT,
    pygame.K_q: LEFT,
    pygame.K_d: RIGHT,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
}


class PygameUI:
    def __init__(self, env):
        pygame.init()
        pygame.display.set_caption("LearnToSlither")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.env = env

        self.title_font = pygame.font.SysFont("Arial", 28, bold=True)
        self.text_font = pygame.font.SysFont("Arial", 22)
        self.small_font = pygame.font.SysFont("Arial", 18)

    def _cell_rect(self, row, col):
        x = GRID_MARGIN + col * CELL_SIZE
        y = GRID_MARGIN + row * CELL_SIZE
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def draw(self, info=None, mode="PLAY", reward=None):
        self.screen.fill(BG_COLOR)

        grid_rect = pygame.Rect(
            GRID_MARGIN,
            GRID_MARGIN,
            BOARD_SIZE * CELL_SIZE,
            BOARD_SIZE * CELL_SIZE,
        )
        pygame.draw.rect(self.screen, GRID_BG, grid_rect, border_radius=12)

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                rect = self._cell_rect(row, col)
                pygame.draw.rect(self.screen, GRID_LINE, rect, width=1)

        for apple in self.env.green_apples:
            rect = self._cell_rect(apple.row, apple.col).inflate(-14, -14)
            pygame.draw.ellipse(self.screen, APPLE_GREEN, rect)

        for apple in self.env.red_apples:
            rect = self._cell_rect(apple.row, apple.col).inflate(-14, -14)
            pygame.draw.ellipse(self.screen, APPLE_RED, rect)

        for segment in self.env.snake[1:]:
            rect = self._cell_rect(segment.row, segment.col).inflate(-8, -8)
            pygame.draw.rect(self.screen, SNAKE_BODY, rect, border_radius=10)

        if self.env.snake:
            head = self.env.snake[0]
            rect = self._cell_rect(head.row, head.col).inflate(-6, -6)
            pygame.draw.rect(self.screen, SNAKE_HEAD, rect, border_radius=12)

        panel_x = GRID_MARGIN * 2 + BOARD_SIZE * CELL_SIZE
        panel_rect = pygame.Rect(
            panel_x,
            GRID_MARGIN,
            SIDE_PANEL_WIDTH - GRID_MARGIN,
            BOARD_SIZE * CELL_SIZE,
        )
        pygame.draw.rect(self.screen, PANEL, panel_rect, border_radius=12)

        y = GRID_MARGIN + 20
        self._draw_text("LearnToSlither", self.title_font, TEXT, panel_x + 20, y)
        y += 50

        self._draw_text(f"Mode: {mode}", self.text_font, TEXT, panel_x + 20, y)
        y += 40
        self._draw_text(f"Length: {len(self.env.snake)}", self.text_font, TEXT, panel_x + 20, y)
        y += 35
        self._draw_text(f"Max length: {self.env.max_length}", self.text_font, TEXT, panel_x + 20, y)
        y += 35
        self._draw_text(f"Steps: {self.env.steps}", self.text_font, TEXT, panel_x + 20, y)
        y += 35
        self._draw_text(f"Direction: {self.env.last_action}", self.text_font, TEXT, panel_x + 20, y)
        y += 35

        if reward is not None:
            self._draw_text(f"Reward: {reward:.2f}", self.text_font, TEXT, panel_x + 20, y)
            y += 35

        if info is not None:
            self._draw_text(f"Event: {info.get('event')}", self.text_font, TEXT, panel_x + 20, y)
            y += 50

        self._draw_text("Controls", self.text_font, TEXT, panel_x + 20, y)
        y += 35
        self._draw_text("Space: pause", self.small_font, MUTED, panel_x + 20, y)
        y += 28
        self._draw_text("+ / - : speed", self.small_font, MUTED, panel_x + 20, y)
        y += 28
        self._draw_text("Esc: quit", self.small_font, MUTED, panel_x + 20, y)
        y += 28
        self._draw_text("Arrows / WASD", self.small_font, MUTED, panel_x + 20, y)
        y += 22
        self._draw_text("(manual mode)", self.small_font, MUTED, panel_x + 20, y)

        pygame.display.flip()

    def _draw_text(self, text, font, color, x, y):
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))

    def run_agent_game(self, agent, model_path=None):
        if model_path is not None:
            agent.load(model_path)
        agent.epsilon = 0.0

        self.env.reset()
        paused = False
        fps = FPS_PLAY
        reward = None
        info = None
        state = self.env.get_compact_state()

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        paused = not paused
                    elif event.key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                        fps = min(fps + 1, 30)
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        fps = max(fps - 1, 1)
                    elif event.key == pygame.K_r:
                        self.env.reset()
                        state = self.env.get_compact_state()
                        reward = None
                        info = None

            if not paused:
                action = agent.choose_action(state)
                _, reward, done, info = self.env.step(action)

                if done:
                    self.draw(info=info, mode="AGENT", reward=reward)
                    pygame.time.wait(800)
                    self.env.reset()
                    state = self.env.get_compact_state()
                    reward = None
                    info = None
                else:
                    state = self.env.get_compact_state()

            self.draw(info=info, mode="AGENT", reward=reward)
            self.clock.tick(fps)

        pygame.quit()

    def run_manual_game(self):
        self.env.reset()
        paused = False
        fps = FPS_MANUAL
        reward = None
        info = None

        running = True
        pending_action = self.env.last_action

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        paused = not paused
                    elif event.key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                        fps = min(fps + 1, 30)
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        fps = max(fps - 1, 1)
                    elif event.key == pygame.K_r:
                        self.env.reset()
                        reward = None
                        info = None
                        pending_action = self.env.last_action
                    elif event.key in KEY_TO_ACTION:
                        pending_action = KEY_TO_ACTION[event.key]

            if not paused and pending_action is not None:
                _, reward, done, info = self.env.step(pending_action)

                if done:
                    self.draw(info=info, mode="MANUAL", reward=reward)
                    pygame.time.wait(1000)
                    self.env.reset()
                    reward = None
                    info = None
                    pending_action = self.env.last_action

            self.draw(info=info, mode="MANUAL", reward=reward)
            self.clock.tick(fps)

        pygame.quit()