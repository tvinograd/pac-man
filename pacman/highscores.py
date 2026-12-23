"""Store and validate the game's highscores."""

from __future__ import annotations

from contextlib import suppress
from dataclasses import dataclass
import json
from os import replace
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from pacman.contracts import GameConfig


@dataclass(frozen=True)
class HighscoreEntry:
    """One player's name and score."""

    name: str
    score: int


@dataclass(frozen=True)
class AddHighscoreResult:
    """Report whether a new entry was saved and any error that stopped it."""

    saved: bool
    error: str | None = None


class HighscoreStore:
    """Store highscores in a JSON file."""

    def __init__(self, path: Path) -> None:
        """Keep the path to the highscore file."""
        self.path = path

    @classmethod
    def from_config(
        cls, config: GameConfig, config_path: Path
    ) -> HighscoreStore:
        """Build a store using the highscore filename in the config."""
        path = config_path.absolute().parent / config.highscore_filename
        return cls(path)

    def load(self) -> tuple[HighscoreEntry, ...]:
        """Return the ten best valid results, highest score first."""
        try:
            entries = self._read_entries()
        except (OSError, ValueError, RecursionError) as error:
            print(
                f"Highscore warning: cannot load '{self.path}': {error}",
                file=sys.stderr,
            )
            return ()

        return _top_ten(entries)

    def add(self, name: str, score: int) -> AddHighscoreResult:
        """Save a result if it qualifies for the top ten."""
        try:
            entry = _validate_entry(name, score)
        except ValueError as error:
            return AddHighscoreResult(saved=False, error=str(error))

        try:
            entries = self._read_entries()
            entries.append(entry)
            top = _top_ten(entries)
            if not any(candidate is entry for candidate in top):
                return AddHighscoreResult(saved=False)

            self._write_entries(top)
        except (OSError, ValueError, RecursionError) as error:
            return AddHighscoreResult(
                saved=False,
                error=f"Cannot save highscores to '{self.path}': {error}",
            )

        return AddHighscoreResult(saved=True)

    def _read_entries(self) -> list[HighscoreEntry]:
        """Read valid entries in file order."""
        try:
            text = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return []
        if not text.strip():
            return []

        data: object = json.loads(text, parse_constant=_reject_json_constant)
        if not isinstance(data, list):
            raise ValueError("Expected a JSON array of highscore entries.")

        entries: list[HighscoreEntry] = []
        for record in data:
            if isinstance(record, dict):
                try:
                    entry = _validate_entry(
                        record.get("name"), record.get("score")
                    )
                except ValueError:
                    continue
                entries.append(entry)

        if len(entries) != len(data):
            print(
                "Highscore warning: skipped invalid entries "
                f"in '{self.path}'.",
                file=sys.stderr,
            )
        return entries

    def _write_entries(self, entries: tuple[HighscoreEntry, ...]) -> None:
        """Replace the old file only after writing and closing the new one."""
        records = [
            {"name": entry.name, "score": entry.score} for entry in entries
        ]
        temporary_path: Path | None = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as file:
                temporary_path = Path(file.name)
                json.dump(records, file, ensure_ascii=False, indent=2)
                file.write("\n")

            replace(temporary_path, self.path)
            temporary_path = None
        finally:
            if temporary_path is not None:
                with suppress(OSError):
                    temporary_path.unlink()


def _validate_entry(name: object, score: object) -> HighscoreEntry:
    """Build a validated entry or raise ValueError for invalid input."""
    if not isinstance(name, str) or not 1 <= len(name) <= 10:
        raise ValueError("Name must contain 1 to 10 characters.")
    if not name.strip(" "):
        raise ValueError("Name must contain a letter or digit.")
    for character in name:
        if not (
            character.isalpha() or character.isdecimal() or character == " "
        ):
            raise ValueError("Name may use only letters, digits and spaces.")

    if type(score) is not int or score < 0:
        raise ValueError("Score must be a non-negative integer.")
    return HighscoreEntry(name, score)


def _top_ten(entries: list[HighscoreEntry]) -> tuple[HighscoreEntry, ...]:
    """Rank entries by score and keep their original order on ties."""
    ranked = sorted(entries, key=lambda entry: entry.score, reverse=True)
    return tuple(ranked[:10])


def _reject_json_constant(value: str) -> None:
    """Reject non-standard JSON values such as NaN."""
    raise ValueError(f"{value} is not valid JSON.")
