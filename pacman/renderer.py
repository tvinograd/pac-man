"""Draw game snapshots and handle keyboard input in Pygame."""

import sys
from dataclasses import replace
from math import ceil
from time import monotonic, sleep

import pygame

from pacman.contracts import (
    FIXTURE, FIXTURE_START, WALL_E, WALL_N, WALL_S, WALL_W,
    Cell, Commands, Direction, GameSessionProtocol, GhostMode, GhostView,
    MazeView, Position, Snapshot,
)
from pacman.entities import is_open

CELL_SIZE = 64
FRAME_INTERVAL_S = 1 / 60
WALL_COLOR = (90, 150, 255)
PLAYER_COLOR = (255, 220, 60)
PACGUM_COLOR = (255, 220, 180)
GHOST_COLORS = {
    GhostMode.CHASE: (255, 105, 120),
    GhostMode.FRIGHTENED: (110, 220, 255),
    GhostMode.EATEN: (145, 145, 145),
}

KEY_DIRECTIONS = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}

HUD_COLOR = (235, 235, 235)
HUD_SCALE = 2
HUD_PADDING = 8
HUD_LINE_HEIGHT = 14
HUD_HEIGHT = 4 * HUD_LINE_HEIGHT + 2 * HUD_PADDING

# Each character has five rows of three pixels. A 1 marks a lit pixel.
HUD_GLYPHS = {
    " ": ("000", "000", "000", "000", "000"),
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "111", "001", "111"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"),
    "7": ("111", "001", "010", "010", "010"),
    "8": ("111", "101", "111", "101", "111"),
    "9": ("111", "101", "111", "001", "111"),
    "C": ("111", "100", "100", "100", "111"),
    "E": ("111", "100", "110", "100", "111"),
    "I": ("111", "010", "010", "010", "111"),
    "L": ("100", "100", "100", "100", "111"),
    "M": ("101", "111", "111", "101", "101"),
    "O": ("010", "101", "101", "101", "010"),
    "R": ("110", "101", "110", "101", "101"),
    "S": ("011", "100", "010", "001", "110"),
    "T": ("111", "010", "010", "010", "010"),
    "V": ("101", "101", "101", "101", "010"),
}

TEST_SNAPSHOT = Snapshot(
    maze=FIXTURE,
    player=FIXTURE_START,
    player_direction=None,
    ghosts=(
        GhostView((0.0, 0.0), GhostMode.CHASE),
        GhostView((2.0, 1.0), GhostMode.FRIGHTENED),
    ),
    pacgums=frozenset({(1, 0), (0, 1)}),
    super_pacgums=frozenset({(2, 0)}),
    score=120,
    lives=3,
    level=1,
    time_left_s=85.0,
    active_cheats=frozenset(),
)


class Renderer:
    """Draw onto a Pygame surface using square cells."""

    def __init__(self, surface: pygame.Surface, cell_size: int) -> None:
        """Keep the drawing surface and the cell size in pixels."""
        self.surface = surface
        self.cell_size = cell_size

    def draw_snapshot(self, snapshot: Snapshot) -> None:
        """Draw the maze, then the items, characters, and HUD."""
        self.surface.fill((0, 0, 0))
        self.draw_maze(snapshot.maze)
        self._draw_pacgums(snapshot.pacgums, radius=3)
        self._draw_pacgums(snapshot.super_pacgums, radius=7)
        self._draw_ghosts(snapshot.ghosts)
        self._draw_player(snapshot.player)
        self._draw_hud(snapshot)

    def draw_maze(self, maze: MazeView) -> None:
        """Visit every cell and draw its walls."""
        for y, row in enumerate(maze.walls):
            for x, wall_mask in enumerate(row):
                self._draw_cell_walls(x, y, wall_mask)

    def _draw_cell_walls(self, x: int, y: int, wall_mask: int) -> None:
        """Draw the walls of one cell using the WALL_* flags."""
        left = x * self.cell_size
        top = y * self.cell_size
        right = left + self.cell_size
        bottom = top + self.cell_size

        for offset in range(self.cell_size + 1):
            if wall_mask & WALL_N:
                self.surface.set_at((left + offset, top), WALL_COLOR)
            if wall_mask & WALL_E:
                self.surface.set_at((right, top + offset), WALL_COLOR)
            if wall_mask & WALL_S:
                self.surface.set_at((left + offset, bottom), WALL_COLOR)
            if wall_mask & WALL_W:
                self.surface.set_at((left, top + offset), WALL_COLOR)

    def _cell_center(self, position: Position) -> tuple[int, int]:
        """Convert a position in cell units to screen pixels."""
        x, y = position
        pixel_x = round((x + 0.5) * self.cell_size)
        pixel_y = round((y + 0.5) * self.cell_size)
        return pixel_x, pixel_y

    def _draw_player(self, position: Position) -> None:
        """Draw the player at the given position."""
        self._draw_circle(position, radius=14, color=PLAYER_COLOR)

    def _draw_ghosts(self, ghosts: tuple[GhostView, ...]) -> None:
        """Draw each ghost using its position and mode."""
        for ghost in ghosts:
            color = GHOST_COLORS[ghost.mode]
            self._draw_circle(ghost.position, radius=12, color=color)

    def _draw_pacgums(self, cells: frozenset[Cell], radius: int) -> None:
        """Draw dots of the given radius at the centres of their cells."""
        for cell in cells:
            self._draw_circle(cell, radius, PACGUM_COLOR)

    def _draw_circle(
        self, position: Position, radius: int, color: tuple[int, int, int]
    ) -> None:
        """Fill the pixels inside a circle centred on a maze position."""
        center_x, center_y = self._cell_center(position)
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    self.surface.set_at((center_x + dx, center_y + dy), color)

    def _draw_hud(self, snapshot: Snapshot) -> None:
        """Display the score, lives, level, and remaining time."""
        time_left = max(0, ceil(snapshot.time_left_s))
        lines = (
            f"SCORE {snapshot.score}",
            f"LIVES {snapshot.lives}",
            f"LEVEL {snapshot.level}",
            f"TIME {time_left} S",
        )
        y = snapshot.maze.height * self.cell_size + 1 + HUD_PADDING
        for line in lines:
            self._draw_text(line, HUD_PADDING, y)
            y += HUD_LINE_HEIGHT

    def _draw_text(self, text: str, x: int, y: int) -> None:
        """Draw a line of HUD text from the pixel patterns above."""
        for character in text:
            for row, pattern in enumerate(HUD_GLYPHS[character]):
                for column, pixel in enumerate(pattern):
                    if pixel == "1":
                        left = x + column * HUD_SCALE
                        top = y + row * HUD_SCALE
                        for dy in range(HUD_SCALE):
                            for dx in range(HUD_SCALE):
                                point = (left + dx, top + dy)
                                self.surface.set_at(point, HUD_COLOR)
            x += 4 * HUD_SCALE


def commands_for_key(key: int) -> Commands:
    """Convert one Pygame key code into a movement command."""
    return Commands(direction=KEY_DIRECTIONS.get(key))


def _move_demo_player(snapshot: Snapshot, direction: Direction) -> Snapshot:
    """Move one cell in the demo when the requested passage is open."""
    x, y = snapshot.player
    cell = (round(x), round(y))
    if not is_open(snapshot.maze, cell, direction):
        return snapshot

    dx, dy = direction.value
    return replace(snapshot, player=(cell[0] + dx, cell[1] + dy),
                   player_direction=direction)


def _open_window(snapshot: Snapshot) -> Renderer:
    """Open a window sized for the maze and show its first frame."""
    # Leave room for the line at the right and bottom edges.
    width = snapshot.maze.width * CELL_SIZE + 1
    height = snapshot.maze.height * CELL_SIZE + 1 + HUD_HEIGHT
    surface = pygame.display.set_mode((width, height))
    renderer = Renderer(surface, CELL_SIZE)
    renderer.draw_snapshot(snapshot)
    pygame.display.flip()
    return renderer


def run_fixture_window(snapshot: Snapshot = TEST_SNAPSHOT) -> int:
    """Run the test window and return the process exit status."""
    try:
        renderer = _open_window(snapshot)

        while True:
            event = pygame.event.wait()
            if event.type == pygame.QUIT:
                break
            if event.type == pygame.KEYDOWN:
                commands = commands_for_key(event.key)
                if commands.direction is not None:
                    print(commands)
                    snapshot = _move_demo_player(snapshot, commands.direction)
                    renderer.draw_snapshot(snapshot)
                    pygame.display.flip()
    except pygame.error as error:
        print(f"Graphics error: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.display.quit()
    return 0


def run_game_window(
    session: GameSessionProtocol,
    initial_snapshot: Snapshot,
) -> int:
    """Run the session from its first snapshot and return the exit status."""
    try:
        renderer = _open_window(initial_snapshot)
        last_tick = monotonic()

        while True:
            now = monotonic()
            wait_s = FRAME_INTERVAL_S - (now - last_tick)
            if wait_s > 0:
                sleep(wait_s)
                now = monotonic()

            commands = Commands()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 0
                if event.type == pygame.KEYDOWN:
                    key_commands = commands_for_key(event.key)
                    if key_commands.direction is not None:
                        commands = key_commands

            result = session.step(now - last_tick, commands)
            last_tick = now
            renderer.draw_snapshot(result.snapshot)
            pygame.display.flip()
    except pygame.error as error:
        print(f"Graphics error: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.display.quit()


if __name__ == "__main__":
    raise SystemExit(run_fixture_window())
