"""Contract between the game core (A, Tanya) and the application (B, Ainur).

Both sides import this file. It holds only data, no game logic.
Change it only in a PR that both of us review.

Units:
- A cell is (x, y): x grows to the right, y grows down, grids are grid[y][x].
- Positions of moving things are floats in cell units. The centre of
  cell (x, y) is the point (x, y), so (2.5, 1.0) is halfway between
  cells (2, 1) and (3, 1). B turns cells into pixels.
- Time is in seconds (float). Scores are integers >= 0.

Who does what:
- B writes load_config(path) -> GameConfig. A only reads GameConfig.
- A writes the maze adapter and GameSession. Only GameSession changes
  score, lives and entities. B reads Snapshot and never changes it.
- B calls GameSession.step() only while the game is being played. While
  paused, B does not call step(), so every timer stops.

Tick order, one call to GameSession.step(dt_s, commands):
1. Apply cheat commands. A level skip ends the tick with LEVEL_CLEARED,
   or WON on the last level.
2. Store the requested direction. The player turns at the next cell
   centre where that direction is open.
3. Advance the level, frightened and respawn timers by dt_s.
4. Move the player in small sub-steps, so nothing jumps through a wall.
   Eat the pacgum or super-pacgum in the cell entered. A super-pacgum
   makes every ghost not EATEN become FRIGHTENED right away, before step 6.
5. Move the ghosts (not while frozen).
6. Player meets ghost (same cell, or they swapped cells):
   frightened ghost -> eaten, +points;
   chasing ghost -> lose a life (not while invincible);
   eaten ghost -> nothing.
7. End of tick, first match wins:
   no lives left -> LOST, even if the last dot was eaten this tick;
   no dots left  -> LEVEL_CLEARED, or WON after the last level;
   time is up    -> LOST (Game Over, the score is kept).
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol

Cell = tuple[int, int]
Position = tuple[float, float]

WALL_N = 1
WALL_E = 2
WALL_S = 4
WALL_W = 8


class MazeError(Exception):
    """The maze generator failed or returned an unusable grid."""


class Direction(Enum):
    """A move of one cell. The value is the (dx, dy) step."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class Cheat(Enum):
    """Cheat commands. B sends them only when cheats are enabled."""

    SKIP_LEVEL = auto()
    TOGGLE_INVINCIBLE = auto()
    TOGGLE_FREEZE = auto()
    ADD_LIFE = auto()
    TOGGLE_SPEED = auto()


class GhostMode(Enum):
    """CHASE -> FRIGHTENED -> CHASE, or FRIGHTENED -> EATEN -> CHASE."""

    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


class Event(Enum):
    """Things that happened during one tick, in the order they happened."""

    PACGUM_EATEN = auto()
    SUPER_PACGUM_EATEN = auto()
    GHOST_EATEN = auto()
    LIFE_LOST = auto()
    LEVEL_CLEARED = auto()
    WON = auto()
    LOST = auto()


@dataclass(frozen=True)
class LevelConfig:
    """Settings of one level, already validated by B."""

    width: int
    height: int
    seed: int | None
    max_time_s: float


@dataclass(frozen=True)
class ScoringRules:
    """Points per item, from the config."""

    pacgum: int
    super_pacgum: int
    ghost: int


@dataclass(frozen=True)
class GameConfig:
    """Everything load_config() returns. All values are already safe."""

    levels: tuple[LevelConfig, ...]
    lives: int
    scoring: ScoringRules
    frightened_s: float
    ghost_respawn_s: float
    highscore_filename: str
    cheats_enabled: bool


@dataclass(frozen=True)
class MazeView:
    """Read-only maze for drawing: walls[y][x] is a sum of WALL_* bits."""

    width: int
    height: int
    walls: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Commands:
    """Input for one tick, built by B from the keys pressed."""

    direction: Direction | None = None
    cheats: frozenset[Cheat] = frozenset()


@dataclass(frozen=True)
class GhostView:
    """One ghost as the renderer needs it."""

    position: Position
    mode: GhostMode


@dataclass(frozen=True)
class Snapshot:
    """Everything B draws: maze, entities and HUD values."""

    maze: MazeView
    player: Position
    player_direction: Direction | None
    ghosts: tuple[GhostView, ...]
    pacgums: frozenset[Cell]
    super_pacgums: frozenset[Cell]
    score: int
    lives: int
    level: int
    time_left_s: float
    active_cheats: frozenset[Cheat]


@dataclass(frozen=True)
class TickResult:
    """What step() returns. After WON or LOST, snapshot.score is final."""

    snapshot: Snapshot
    events: tuple[Event, ...]


class GameSessionProtocol(Protocol):
    """What B may call on A's GameSession(config)."""

    def step(self, dt_s: float, commands: Commands) -> TickResult:
        """Advance the game by dt_s seconds."""
        ...


# Shared test map, 3 x 2 cells. A tests movement on it, B draws it.
#
#     x=0 x=1 x=2
#   +---+---+---+
#   |   |       |   y=0
#   +   +---+   +
#   |     P     |   y=1    P = start cell (1, 1)
#   +---+---+---+
#
# The only path: (0,0) -> (0,1) -> (1,1) -> (2,1) -> (2,0) -> (1,0).

FIXTURE = MazeView(
    width=3,
    height=2,
    walls=(
        (11, 13, 3),
        (12, 5, 6),
    ),
)
FIXTURE_START: Cell = (1, 1)
