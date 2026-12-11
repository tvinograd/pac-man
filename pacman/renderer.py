"""Draw the PAC-4 test maze in a Pygame window."""

import pygame

from pacman.contracts import FIXTURE, WALL_E, WALL_N, WALL_S, WALL_W, MazeView

CELL_SIZE = 64
WALL_COLOR = (90, 150, 255)


class Renderer:
    """Draw onto a Pygame surface using square cells."""

    def __init__(self, surface: pygame.Surface, cell_size: int) -> None:
        """Keep the drawing surface and the cell size in pixels."""
        self.surface = surface
        self.cell_size = cell_size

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


def run_fixture_window(maze: MazeView = FIXTURE) -> None:
    """Open a window, draw the maze, and wait for the user to close it."""
    # Leave room for the line at the right and bottom edges.
    width = maze.width * CELL_SIZE + 1
    height = maze.height * CELL_SIZE + 1
    surface = pygame.display.set_mode((width, height))
    try:
        renderer = Renderer(surface, CELL_SIZE)
        renderer.draw_maze(maze)
        pygame.display.flip()

        while True:
            event = pygame.event.wait()
            if event.type == pygame.QUIT:
                break
    finally:
        pygame.display.quit()


if __name__ == "__main__":
    run_fixture_window()
