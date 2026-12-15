import sys
from dataclasses import replace
from pathlib import Path

from pacman.config import ConfigError, load_config


def main(args: list[str]) -> int:
    """Load the game config and open the test window."""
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

    from pacman.renderer import TEST_SNAPSHOT, run_fixture_window

    snapshot = replace(
        TEST_SNAPSHOT,
        lives=config.lives,
        time_left_s=config.levels[0].max_time_s,
    )
    print(f"Config file: {config_path}")
    return run_fixture_window(snapshot)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
