"""Things that move through the maze: the shared wall rule and the player."""

import math

from pacman.contracts import (
    WALL_E, WALL_N, WALL_S, WALL_W, Cell, Direction, GhostMode, MazeView,
    Position
)

WALL_BIT = {
    Direction.UP: WALL_N,
    Direction.RIGHT: WALL_E,
    Direction.DOWN: WALL_S,
    Direction.LEFT: WALL_W,
}


def is_open(maze: MazeView, cell: Cell, direction: Direction) -> bool:
    """Return True if there is no wall on that side of the cell."""
    x, y = cell
    return not maze.walls[y][x] & WALL_BIT[direction]


class MovingEntity:
    """Moves along corridors and may change direction only at cell centres.

    Player and Ghost share this wall rule. A subclass decides where to go
    by overriding choose_direction().
    """

    def __init__(self, start: Cell, speed: float) -> None:
        self.x, self.y = float(start[0]), float(start[1])
        self.direction: Direction | None = None
        self.speed = speed

    @property
    def position(self) -> Position:
        return (self.x, self.y)

    def choose_direction(self, maze: MazeView, cell: Cell) -> None:
        """At a cell centre: keep going if the way ahead is open, else stop."""
        if self.direction and not is_open(maze, cell, self.direction):
            self.direction = None

    def move(self, maze: MazeView, dt_s: float) -> list[Cell]:
        """Move for dt_s seconds; return the cell centres reached, in order.

        Each sub-step ends at the next cell centre at the latest, so the
        entity checks the walls in every cell and never passes through one.
        """
        reached: list[Cell] = []
        distance = self.speed * dt_s
        while distance > 0:
            if self.x.is_integer() and self.y.is_integer():
                self.choose_direction(maze, (int(self.x), int(self.y)))
            if self.direction is None:
                break
            dx, dy = self.direction.value
            along = self.x if dx else self.y
            sign = dx or dy
            if sign > 0:
                centre = math.floor(along) + 1
            else:
                centre = math.ceil(along) - 1
            to_centre = abs(centre - along)
            if distance >= to_centre:
                new, distance = float(centre), distance - to_centre
            else:
                new, distance = along + sign * distance, 0.0
            if dx:
                self.x = new
            else:
                self.y = new
            if self.x.is_integer() and self.y.is_integer():
                reached.append((int(self.x), int(self.y)))
        return reached


class Player(MovingEntity):
    """The player turns into the requested direction when it is open."""

    def __init__(self, start: Cell, speed: float) -> None:
        super().__init__(start, speed)
        self.wanted: Direction | None = None

    def choose_direction(self, maze: MazeView, cell: Cell) -> None:
        if self.wanted and is_open(maze, cell, self.wanted):
            self.direction = self.wanted
        super().choose_direction(maze, cell)


class Ghost(MovingEntity):
    """A ghost steps along the BFS distances to the player.

    The session fills in distances (steps from each cell to the player)
    before every move. A ghost turns back only at a dead end.
    """

    def __init__(self, home: Cell, speed: float) -> None:
        super().__init__(home, speed)
        self.home = home
        self.mode = GhostMode.CHASE
        self.respawn_left = 0.0
        self.distances: dict[Cell, int] = {}

    def send_home(self, wait_s: float) -> None:
        """Eaten: go back to the home corner and wait there wait_s seconds."""
        self.x, self.y = float(self.home[0]), float(self.home[1])
        self.direction = None
        self.mode = GhostMode.EATEN
        self.respawn_left = wait_s

    def choose_direction(self, maze: MazeView, cell: Cell) -> None:
        """Take the open neighbour nearest the player, or furthest if
        frightened. Ties go to the first one in Direction order."""
        options = [d for d in Direction if is_open(maze, cell, d)]
        if self.direction and len(options) > 1:
            dx, dy = self.direction.value
            back = Direction((-dx, -dy))
            if back in options:
                options.remove(back)

        def steps(direction: Direction) -> int:
            dx, dy = direction.value
            return self.distances[(cell[0] + dx, cell[1] + dy)]

        if self.mode is GhostMode.FRIGHTENED:
            self.direction = max(options, key=steps)
        else:
            self.direction = min(options, key=steps)
