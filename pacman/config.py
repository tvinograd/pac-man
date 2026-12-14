"""Read and validate the game's JSON configuration."""

import json
from pathlib import Path
import sys

from pacman.contracts import GameConfig, LevelConfig, ScoringRules


DEFAULT_SCORING = ScoringRules(pacgum=10, super_pacgum=50, ghost=200)
DEFAULT_LEVEL_TIME = 90.0
FIRST_LEVEL_SEED = 42
# The minimum leaves room for the generator's central "42" pattern.
MIN_WIDTH = 14
MIN_HEIGHT = 10
MAX_MAZE_SIDE = 30
DEFAULT_LEVEL_SIZES = (
    (15, 11), (15, 11), (15, 11),
    (17, 13), (17, 13), (17, 13),
    (19, 15), (19, 15), (19, 15), (19, 15),
)


class ConfigError(Exception):
    """The config file could not be read as a JSON object."""


def read_config_data(path: Path) -> dict[str, object]:
    """Read a UTF-8 JSON object with full-line # comments.

    Raise ConfigError if reading or parsing the file fails.
    """
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeError) as error:
        raise ConfigError(f"Cannot read config '{path}': {error}") from error

    # Keep the newlines so JSON errors point to the source file's line numbers.
    for index, line in enumerate(lines):
        if line.lstrip().startswith("#"):
            lines[index] = ""

    try:
        data: object = json.loads(
            "\n".join(lines), parse_constant=_reject_json_constant
        )
    except (ValueError, RecursionError) as error:
        raise ConfigError(f"Invalid JSON in '{path}': {error}") from error

    if not isinstance(data, dict):
        raise ConfigError(f"Config '{path}' must contain a JSON object.")
    return data


def load_config(path: Path) -> GameConfig:
    """Read the config and replace missing or invalid values with defaults."""
    data = read_config_data(path)

    filename = data.get("highscore_filename")
    filename = filename.strip() if isinstance(filename, str) else ""
    if not filename or "\0" in filename:
        filename = "highscores.json"
        _warn_default("highscore_filename", filename)

    cheats = data.get("cheats_enabled")
    if not isinstance(cheats, bool):
        cheats = False
        _warn_default("cheats_enabled", cheats)

    return GameConfig(
        levels=_read_levels(data.get("levels")),
        lives=_read_int(data.get("lives"), "lives", 3, minimum=1),
        scoring=_read_scoring(data.get("scoring")),
        frightened_s=_read_seconds(
            data.get("frightened_s"), "frightened_s", 7.0
        ),
        ghost_respawn_s=_read_seconds(
            data.get("ghost_respawn_s"), "ghost_respawn_s", 5.0
        ),
        highscore_filename=filename,
        cheats_enabled=cheats,
    )


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"{value} is not valid JSON")


def _warn_default(field: str, default: object) -> None:
    print(
        f"Config warning: missing or invalid '{field}'; using {default!r}.",
        file=sys.stderr,
    )


def _read_int(
    value: object,
    field: str,
    default: int,
    minimum: int,
    maximum: int | None = None,
) -> int:
    if type(value) is int and value >= minimum:
        if maximum is None or value <= maximum:
            return value

    _warn_default(field, default)
    return default


def _read_seconds(value: object, field: str, default: float) -> float:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if 0 < value <= sys.float_info.max:
            return float(value)

    _warn_default(field, default)
    return default


def _read_scoring(value: object) -> ScoringRules:
    if not isinstance(value, dict):
        _warn_default("scoring", DEFAULT_SCORING)
        return DEFAULT_SCORING

    return ScoringRules(
        pacgum=_read_int(
            value.get("pacgum"), "scoring.pacgum", DEFAULT_SCORING.pacgum, 0
        ),
        super_pacgum=_read_int(
            value.get("super_pacgum"),
            "scoring.super_pacgum",
            DEFAULT_SCORING.super_pacgum,
            0,
        ),
        ghost=_read_int(
            value.get("ghost"), "scoring.ghost", DEFAULT_SCORING.ghost, 0
        ),
    )


def _read_levels(value: object) -> tuple[LevelConfig, ...]:
    if not isinstance(value, list):
        value = []

    levels = [_read_level(entry, index) for index, entry in enumerate(value)]
    if len(levels) < len(DEFAULT_LEVEL_SIZES):
        print(
            "Config warning: 'levels' needs at least 10 entries; "
            "adding default levels.",
            file=sys.stderr,
        )
        for index in range(len(levels), len(DEFAULT_LEVEL_SIZES)):
            levels.append(_default_level(index))

    return tuple(levels)


def _default_level(index: int) -> LevelConfig:
    size_index = min(index, len(DEFAULT_LEVEL_SIZES) - 1)
    width, height = DEFAULT_LEVEL_SIZES[size_index]
    seed = FIRST_LEVEL_SEED if index == 0 else None
    return LevelConfig(width, height, seed, DEFAULT_LEVEL_TIME)


def _read_level(value: object, index: int) -> LevelConfig:
    field = f"levels[{index + 1}]"
    default = _default_level(index)
    if not isinstance(value, dict):
        _warn_default(field, default)
        return default

    seed = None
    if index == 0:
        seed = _read_int(
            value.get("seed"), f"{field}.seed", FIRST_LEVEL_SEED, minimum=1
        )
    elif "seed" not in value or value["seed"] is not None:
        _warn_default(f"{field}.seed", None)

    return LevelConfig(
        width=_read_int(
            value.get("width"), f"{field}.width", default.width,
            MIN_WIDTH, MAX_MAZE_SIDE,
        ),
        height=_read_int(
            value.get("height"), f"{field}.height", default.height,
            MIN_HEIGHT, MAX_MAZE_SIDE,
        ),
        seed=seed,
        max_time_s=_read_seconds(
            value.get("max_time_s"), f"{field}.max_time_s", DEFAULT_LEVEL_TIME
        ),
    )
