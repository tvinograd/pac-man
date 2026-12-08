"""Maze adapter: calls the assigned mazegenerator wheel, returns a MazeView."""

from mazegenerator import MazeGenerator

from pacman.contracts import LevelConfig, MazeError, MazeView


def build_maze(level: LevelConfig) -> MazeView:
    """Generate the maze of one level, or raise MazeError."""
    width, height = level.width, level.height
    seed = 0 if level.seed is None else level.seed
    try:
        grid = MazeGenerator(
            size=(width, height),
            perfect=False,
            seed=seed).maze
    except Exception as error:
        raise MazeError(
            f"Maze generator failed for size {width}x{height}: {error}"
        ) from error
    if len(grid) != height or any(len(row) != width for row in grid):
        raise MazeError(
            f"Maze generator returned a wrong grid for size {width}x{height}"
        )
    return MazeView(width, height, tuple(tuple(row) for row in grid))
