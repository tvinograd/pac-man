import sys
from pathlib import Path

from pacman.config import ConfigError, load_config
from pacman.contracts import Commands, GameConfig, MazeError


def main(args: list[str]) -> int:
    """Load the game config and start a new game."""
    if len(args) != 1:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 2

    config_path = Path(args[0])
    try:
        valid = config_path.suffix.lower() == ".json" and config_path.is_file()
    except OSError:
        valid = False

    if not valid:
        print("Error: provide an existing .json file.", file=sys.stderr)
        return 2

    try:
        config = load_config(config_path)
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    print(f"Config file: {config_path}")
    return _start_game(config)


def _start_game(config: GameConfig) -> int:
    """Start a session, open its game window, and return the exit status."""
    from pacman.session import GameSession

    try:
        session = GameSession(config)
    except MazeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    initial_snapshot = session.step(0.0, Commands()).snapshot

    from pacman.renderer import run_game_window

    return run_game_window(session, initial_snapshot)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
