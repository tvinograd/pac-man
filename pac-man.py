import sys
from pathlib import Path


def main(args: list[str]) -> int:
    """Check the config path and open the test window."""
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

    from pacman.renderer import run_fixture_window

    print(f"Config file: {config_path}")
    return run_fixture_window()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
