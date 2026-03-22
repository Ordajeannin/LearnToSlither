import pygame

from game.state import format_vision_for_terminal

from constants import (
    BOARD_SIZE,
    CELL_SIZE,
    DOWN,
    FPS_MANUAL,
    FPS_PLAY,
    GRID_MARGIN,
    LEFT,
    RIGHT,
    SIDE_PANEL_WIDTH,
    UP,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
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
ACCENT = (100, 170, 255)
WARNING = (255, 190, 90)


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
        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )
        self.clock = pygame.time.Clock()
        self.env = env

        self.title_font = pygame.font.SysFont("Arial", 28, bold=True)
        self.section_font = pygame.font.SysFont("Arial", 22, bold=True)
        self.text_font = pygame.font.SysFont("Arial", 20)
        self.small_font = pygame.font.SysFont("Arial", 17)

    def _cell_rect(self, row, col):
        x = GRID_MARGIN + col * CELL_SIZE
        y = GRID_MARGIN + row * CELL_SIZE
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def _draw_text(self, text, font, color, x, y):
        surface = font.render(str(text), True, color)
        self.screen.blit(surface, (x, y))

    def _draw_line(self, x, y, width):
        pygame.draw.line(
            self.screen,
            GRID_LINE,
            (x, y),
            (x + width, y),
            1,
        )

    def _draw_grid(self):
        grid_rect = pygame.Rect(
            GRID_MARGIN,
            GRID_MARGIN,
            BOARD_SIZE * CELL_SIZE,
            BOARD_SIZE * CELL_SIZE,
        )
        pygame.draw.rect(
            self.screen,
            GRID_BG,
            grid_rect,
            border_radius=12,
        )

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                rect = self._cell_rect(row, col)
                pygame.draw.rect(self.screen, GRID_LINE, rect, width=1)

        for apple in self.env.green_apples:
            rect = self._cell_rect(
                apple.row,
                apple.col,
            ).inflate(-14, -14)
            pygame.draw.ellipse(self.screen, APPLE_GREEN, rect)

        for apple in self.env.red_apples:
            rect = self._cell_rect(
                apple.row,
                apple.col,
            ).inflate(-14, -14)
            pygame.draw.ellipse(self.screen, APPLE_RED, rect)

        for segment in self.env.snake[1:]:
            rect = self._cell_rect(
                segment.row,
                segment.col,
            ).inflate(-8, -8)
            pygame.draw.rect(
                self.screen,
                SNAKE_BODY,
                rect,
                border_radius=10,
            )

        if self.env.snake:
            head = self.env.snake[0]
            rect = self._cell_rect(
                head.row,
                head.col,
            ).inflate(-6, -6)
            pygame.draw.rect(
                self.screen,
                SNAKE_HEAD,
                rect,
                border_radius=12,
            )

    def _draw_panel(
        self,
        mode,
        reward=None,
        info=None,
        fps=0,
        paused=False,
        step_mode=False,
        pending_action=None,
        episode=None,
    ):
        panel_x = GRID_MARGIN * 2 + BOARD_SIZE * CELL_SIZE
        panel_width = SIDE_PANEL_WIDTH - GRID_MARGIN
        panel_rect = pygame.Rect(
            panel_x,
            GRID_MARGIN,
            panel_width,
            BOARD_SIZE * CELL_SIZE,
        )
        pygame.draw.rect(self.screen, PANEL, panel_rect, border_radius=12)

        x = panel_x + 18
        y = GRID_MARGIN + 18
        width = panel_width - 36

        self._draw_text("LearnToSlither", self.title_font, TEXT, x, y)
        y += 42

        status = "PAUSED" if paused else "RUNNING"
        if mode == "MANUAL" and pending_action is None:
            status = "WAITING INPUT"
        if step_mode:
            status += " | STEP"

        self._draw_text(f"Mode: {mode}", self.text_font, TEXT, x, y)
        y += 28
        self._draw_text(f"Status: {status}", self.text_font, ACCENT, x, y)
        y += 32

        if episode is not None:
            self._draw_text(
                f"Episode: {episode}",
                self.text_font,
                TEXT,
                x,
                y,
            )
            y += 28

        self._draw_text(
            f"Length: {len(self.env.snake)}",
            self.text_font,
            TEXT,
            x,
            y,
        )
        y += 28
        self._draw_text(
            f"Max length: {self.env.max_length}",
            self.text_font,
            TEXT,
            x,
            y,
        )
        y += 28
        self._draw_text(
            f"Steps: {self.env.steps}",
            self.text_font,
            TEXT,
            x,
            y,
        )
        y += 28
        self._draw_text(
            f"Direction: {self.env.last_action}",
            self.text_font,
            TEXT,
            x,
            y,
        )
        y += 28
        self._draw_text(f"FPS: {fps}", self.text_font, TEXT, x, y)
        y += 28

        if pending_action is not None:
            self._draw_text(
                f"Action: {pending_action}",
                self.text_font,
                TEXT,
                x,
                y,
            )
            y += 28

        if reward is not None:
            color = TEXT if reward >= 0 else WARNING
            self._draw_text(
                f"Reward: {reward:.2f}",
                self.text_font,
                color,
                x,
                y,
            )
            y += 28

        if info is not None:
            self._draw_text(
                f"Event: {info.get('event')}",
                self.text_font,
                TEXT,
                x,
                y,
            )
            y += 28

        y += 8
        self._draw_line(x, y, width)
        y += 16

        self._draw_text("Controls", self.section_font, TEXT, x, y)
        y += 34

        self._draw_text("Esc : quit", self.small_font, MUTED, x, y)
        y += 24
        self._draw_text("R : reset", self.small_font, MUTED, x, y)
        y += 24
        self._draw_text("Space : pause", self.small_font, MUTED, x, y)
        y += 24
        self._draw_text(
            "T : step mode on/off",
            self.small_font,
            MUTED,
            x,
            y,
        )
        y += 24
        self._draw_text("N : next step", self.small_font, MUTED, x, y)
        y += 24
        self._draw_text("+ / - : speed", self.small_font, MUTED, x, y)
        y += 24
        self._draw_text(
            "Arrows / WASD : move",
            self.small_font,
            MUTED,
            x,
            y,
        )

    def draw(
        self,
        mode="PLAY",
        reward=None,
        info=None,
        fps=0,
        paused=False,
        step_mode=False,
        pending_action=None,
        episode=None,
    ):
        self.screen.fill(BG_COLOR)
        self._draw_grid()
        self._draw_panel(
            mode=mode,
            reward=reward,
            info=info,
            fps=fps,
            paused=paused,
            step_mode=step_mode,
            pending_action=pending_action,
            episode=episode,
        )
        pygame.display.flip()

    def _common_keydown(self, event, fps, paused, step_mode):
        if event.key == pygame.K_ESCAPE:
            return fps, paused, step_mode, "quit"

        if event.key == pygame.K_SPACE:
            paused = not paused

        elif event.key in (
            pygame.K_PLUS,
            pygame.K_KP_PLUS,
            pygame.K_EQUALS,
        ):
            fps = min(fps + 1, 30)

        elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            fps = max(fps - 1, 1)

        elif event.key == pygame.K_t:
            step_mode = not step_mode
            if step_mode:
                paused = True

        return fps, paused, step_mode, None

    def run_agent_game(self, agent, model_path=None):
        if model_path is not None:
            agent.load(model_path)
        agent.epsilon = 0.0

        self.env.reset()
        state = self.env.get_compact_state()

        labels = [
            "danger_front",
            "danger_left",
            "danger_right",
            "dir_up",
            "dir_down",
            "dir_left",
            "dir_right",
            "apple_up",
            "apple_down",
            "apple_left",
            "apple_right",
        ]

        fps = FPS_PLAY
        paused = False
        step_mode = False
        reward = None
        info = None
        action = None

        running = True
        while running:
            do_one_step = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    fps, paused, step_mode, command = (
                        self._common_keydown(
                            event,
                            fps,
                            paused,
                            step_mode,
                        )
                    )

                    if command == "quit":
                        running = False

                    elif event.key == pygame.K_r:
                        self.env.reset()
                        state = self.env.get_compact_state()
                        reward = None
                        info = None
                        action = None

                    elif event.key == pygame.K_n and step_mode:
                        do_one_step = True

            if step_mode:
                should_advance = do_one_step
            else:
                should_advance = not paused

            if should_advance:
                print()
                print(self.env.render_ascii())

                vision = self.env.get_vision()
                print(format_vision_for_terminal(vision))

                state = self.env.get_compact_state()
                print("STATE:", state)

                for name, value in zip(labels, state):
                    print(f"{name}: {value}")

                action = agent.choose_action(state)
                print(f"Action: {action}")

                _, reward, done, info = self.env.step(action)

                if done:
                    self.draw(
                        mode="AGENT",
                        reward=reward,
                        info=info,
                        fps=fps,
                        paused=paused,
                        step_mode=step_mode,
                        pending_action=action,
                    )
                    pygame.time.wait(900)
                    self.env.reset()
                    state = self.env.get_compact_state()
                    reward = None
                    info = None
                    action = None
                else:
                    state = self.env.get_compact_state()

            self.draw(
                mode="AGENT",
                reward=reward,
                info=info,
                fps=fps,
                paused=paused,
                step_mode=step_mode,
                pending_action=action,
            )
            self.clock.tick(fps)

        pygame.quit()

    def run_manual_game(self):
        self.env.reset()

        fps = FPS_MANUAL
        paused = False
        step_mode = False
        reward = None
        info = None
        pending_action = None

        running = True
        while running:
            do_one_step = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    fps, paused, step_mode, command = (
                        self._common_keydown(
                            event,
                            fps,
                            paused,
                            step_mode,
                        )
                    )

                    if command == "quit":
                        running = False

                    elif event.key == pygame.K_r:
                        self.env.reset()
                        reward = None
                        info = None
                        pending_action = None

                    elif event.key == pygame.K_n and step_mode:
                        do_one_step = True

                    elif event.key in KEY_TO_ACTION:
                        pending_action = KEY_TO_ACTION[event.key]

            if step_mode:
                should_advance = (
                    do_one_step and
                    pending_action is not None
                )
            else:
                should_advance = (
                    (not paused) and
                    pending_action is not None
                )

            if should_advance:
                _, reward, done, info = self.env.step(pending_action)

                if done:
                    self.draw(
                        mode="MANUAL",
                        reward=reward,
                        info=info,
                        fps=fps,
                        paused=paused,
                        step_mode=step_mode,
                        pending_action=pending_action,
                    )
                    pygame.time.wait(900)
                    self.env.reset()
                    reward = None
                    info = None
                    pending_action = None

            self.draw(
                mode="MANUAL",
                reward=reward,
                info=info,
                fps=fps,
                paused=paused,
                step_mode=step_mode,
                pending_action=pending_action,
            )
            self.clock.tick(fps)

        pygame.quit()
