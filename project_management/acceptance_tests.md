# Acceptance test plan

Tests against the subject (v1.5), grouped by chapter. Run them from a fresh clone
into an empty folder. Fill in the result (+/-) and the date or commit. If a test fails, add the
Jira bug key; bug tickets reference the test ID (e.g. `AT-CFG-03`).

PAC-9 covers the UI checks for AT-UI-01, AT-UI-03, AT-PRG-02, AT-PRG-04, and AT-CHT-01.
Record results after the integrated run.

| ID | Scenario | Expected | Owner | Result | Date / bug |
|---|---|---|---|---|---|
| **III — General rules and Makefile** | | | | | |
| AT-GEN-01 | Run `make install`, `run`, `debug`, `clean`, `lint` | Every rule exists and works | Ainur | Local check: install, run with a temporary JSON file, and lint passed. Debug and clean are still to check. | 2026-12-07, PAC-2 |
| AT-GEN-02 | `make lint` | flake8 and mypy report no errors and no warnings | both | Passed locally after adding a newline at the end of `pac-man.py`. | 2026-12-07, PAC-2 |
| AT-GEN-03 | Watch every run in this table | Never a Python traceback | both | | |
| AT-GEN-04 | Several start → finish → menu cycles, close the window from each screen | No crash, no growing memory use | both | | |
| **V.1 — Usage** | | | | | |
| AT-CLI-01 | Run with 0 args and with 2 args | Clear usage message, no traceback | Ainur | Both runs printed the usage message and exited with code 2. | PAC-6, `66336fc` |
| AT-CLI-02 | Missing file, a directory, a non-JSON file | Clear message, no traceback | Ainur | All three runs asked for an existing `.json` file and exited with code 2. | PAC-6, `66336fc` |
| AT-CLI-03 | Read the Makefile, run `make run` | Runs `pac-man.py config.json` | Ainur | `make run` loaded the bundled `config.json`, drew one frame off-screen, and exited with code 0 on a quit event. | PAC-6, `66336fc` |
| **V.2–V.3 — Configuration** | | | | | |
| AT-CFG-01 | Config with `#` comment lines | Comments ignored, game starts | Ainur | The bundled config loaded with both plain and indented comment lines. The test window drew a frame off-screen. | PAC-6, `66336fc` |
| AT-CFG-02 | Add an unknown key | Ignored | Ainur | The loader ignored extra keys at the top level, in `scoring`, and in a level. It kept the valid values without warnings. | PAC-6, `66336fc` |
| AT-CFG-03 | Remove required keys | Defaults used, warning logged | Ainur | An empty object produced warnings and loaded the same settings as the bundled config, including ten levels. | PAC-6, `66336fc` |
| AT-CFG-04 | Wrong types, negative lives, huge or tiny maze size | Safe defaults used, warning logged, game continues | Ainur | With lives set to −1, a numeric cheat flag, and a 999 × 1 first level, the loader warned and used 3 lives, cheats off, and 15 × 11 cells. The test window drew a frame off-screen. | PAC-6, `66336fc` |
| AT-CFG-05 | Change lives, points, level time, seed | The game reflects the new values | Ainur | A custom config started a 30×30 first level with 5 lives and 73 seconds. Eating one pacgum awarded the configured 37 points. The CLI test also checked that the custom seed reached the session. | PAC-6, `66336fc`; 2026-12-15, PAC-14, `a9ba710` |
| **V.4 — Maze generator integration** | | | | | |
| AT-MAZE-01 | Re-install the wheel (`make install`), play | The game still works. The adapter calls `MazeGenerator(..., perfect=False)` | Tanya | In PAC-3, after `make install`, `build_maze` returned a 19×15 maze. Seed 42 repeated and seed `None` produced different mazes. In PAC-14, the CLI opened a generated maze using the existing installation. | 2026-12-08, PAC-3; 2026-12-15, PAC-14, `a9ba710` |
| AT-MAZE-02 | Force a generator failure (invalid size or generator error) | Clear message, back to the menu, no traceback | Tanya | Partial. In PAC-3, invalid sizes raised `MazeError` with a clear message. In PAC-14, a simulated generator failure at CLI startup printed a clear error and exited with status 1 without a traceback. Return to the main menu is pending under PAC-9. | 2026-12-08, PAC-3; 2026-12-15, PAC-14, `a9ba710` |
| **V.5 — Highscores** | | | | | |
| AT-HS-01 | No highscore file → play → enter name → quit → restart | The score appears in the menu's highscore view | Ainur | Partial. A new store instance loaded the saved score. The full game and menu flow remains to be tested. | 2026-12-23, PAC-10 |
| AT-HS-02 | Corrupt JSON, wrong structure, read-only folder | No crash. Board reset or kept, clear message | Ainur | Passed. Corrupt files produced a warning. Simulated permission errors preserved the original file. | 2026-12-23, PAC-10 |
| AT-HS-03 | Name with 11+ characters, symbols, empty name | Rejected or trimmed to ≤10 alphanumeric/space characters | Ainur | Passed. Empty, blank, oversized and invalid names were rejected, along with negative and boolean scores. | 2026-12-23, PAC-10 |
| AT-HS-04 | Save 11+ scores | Exactly 10 kept, sorted by score | Ainur | Passed. After adding 12 scores, only the ten highest remained. Equal scores kept their original order. | 2026-12-23, PAC-10 |
| **VI.1 — Level structure** | | | | | |
| AT-LVL-01 | Start two new games | Level 1 maze identical (fixed seed) | Tanya | Two CLI starts with the bundled config produced identical first-level wall grids. | 2026-12-15, PAC-14, `a9ba710` |
| AT-LVL-02 | Reach level 2 in two new games | Mazes differ | Tanya | Partial, without a window: two new games had the same level 1 maze and different level 2 mazes. | 2026-12-20, PAC-8 |
| AT-LVL-03 | Inspect level 1 | Walls and corridors, pacgums in most corridors, 4 super-pacgums and 4 ghosts in the corners, player in the middle | Tanya | Partial, without a window: the player starts on the open cell nearest the middle, pacgums are on every reachable cell, super-pacgums in the 4 corners. In PAC-7, one ghost starts in each of the 4 corners. | 2026-12-11, PAC-5; 2026-12-14, PAC-7 |
| **VI.2 — Player** | | | | | |
| AT-PLR-01 | Arrow keys (and WASD if supported), push into walls | Moves in 4 directions, never crosses a wall | Tanya | In PAC-5, the player stayed in corridors and stopped at walls on the test map and in 3000 random steps on 20 generated mazes. In the PAC-4 demo, arrow keys and WASD produced movement commands, and the player stopped at walls. In PAC-14, with SDL's dummy video driver, arrow keys and WASD moved the player in the generated maze. The player stopped at a wall. | 2026-12-11, PAC-5 and PAC-4; 2026-12-15, PAC-14, `a9ba710` |
| AT-PLR-02 | Get caught by a ghost | One life lost, respawn in the middle. 3 lives at start. Game over at 0 | Tanya | Partial, without a window: a new game had 3 lives. On the test map, a chasing ghost took one life, the player went back to the start cell and the ghosts to their corners, and the game ended with `LOST` at 0 lives. On level 1, a player standing still lost a life at 4.5 s, 9 s and 13.5 s, then the game was lost. After `LOST`, further ticks changed nothing and lives stayed at 0. | 2026-12-20, PAC-8; 2026-12-22, PAC-8 |
| AT-PLR-03 | Eat every pacgum | Level won, next level starts | Tanya | Partial, without a window: a script that walks to the nearest dot, with invincibility and speed on, ate every pacgum and super-pacgum on each level. Each cleared level returned `LEVEL_CLEARED` with the next level's maze, size and full timer in the same tick. | 2026-12-20, PAC-8 |
| **VI.3 — Ghosts** | | | | | |
| AT-GHO-01 | Watch the ghosts | They move through corridors on their own and chase the player | Tanya | Partial, without a window: on the seed-42 maze, every ghost was closer to a standing player after 3 s. On test maps, ghosts took the shortest way and turned back only at a dead end. | 2026-12-14, PAC-7 |
| AT-GHO-02 | Eat a super-pacgum, catch a ghost | Ghosts flee while edible. An eaten ghost respawns in its corner after a delay | Tanya | Partial, without a window: frightened ghosts moved further from the player. A met ghost (same or swapped cells) went to its corner, did not move or collide while eaten, and chased again after `ghost_respawn_s`. | 2026-12-14, PAC-7 |
| **VI.4 / VI.6 — Pacgums and scoring** | | | | | |
| AT-SCO-01 | Eat a pacgum, a super-pacgum, a ghost | Score shown in the HUD increases by X / Y / Z from the config | Tanya | Partial. Core tests verified the configured points for pacgums, super-pacgums, and eaten ghosts. In PAC-14, with SDL's dummy video driver, the renderer received the updated score after a pacgum was eaten. The score increased by 10 with the bundled config and by 37 with the custom config. Ainur verified in a desktop window that the maze and HUD were fully visible and the score was readable during play. | 2026-12-11, PAC-5; 2026-12-14, PAC-7; 2026-12-15, PAC-14, `a9ba710` |
| AT-SCO-02 | Eat a super-pacgum and wait | Ghosts return to chasing after the configured time | Tanya | Partial, without a window: ghosts became frightened in the tick the super-pacgum was eaten and chased again after `frightened_s`. | 2026-12-14, PAC-7 |
| AT-SCO-03 | Lose a life, lose a level | Score unchanged (never decreases) | Tanya | Partial, without a window: in a game without cheats the score never dropped while 3 lives were lost. A time-out kept the score and lives. | 2026-12-20, PAC-8 |
| **VI.5 — Cheat mode** | | | | | |
| AT-CHT-01 | Use each cheat: invincible, skip level, freeze, +lives, speed | Each works and is listed in the instructions | Tanya + Ainur | Partial, without a window: invincibility kept all lives for 10 s on the test map; skip level gave `LEVEL_CLEARED`; frozen ghosts did not move for 3 s; extra life added one life; speed moved the player 0.8 cells in 0.1 s instead of 0.4. Keys and instructions come with the UI. | 2026-12-20, PAC-8 |
| AT-CHT-02 | Skip the last level with the cheat | Real Victory screen and name entry | Tanya | Partial, without a window: nine level skips reached level 10 with the score kept, and the tenth returned `WON`. After that, further ticks and skips changed nothing. The Victory screen comes with PAC-15. | 2026-12-20, PAC-8; 2026-12-22, PAC-8 |
| **VI.7 — Game progression** | | | | | |
| AT-PRG-01 | New game → lose lives, eat pellets → win or lose → enter name → menu | Works end to end | Tanya | | |
| AT-PRG-02 | Clear levels | ≥10 levels. Score and lives kept between levels | Tanya | Partial, without a window: the script cleared all 10 levels by eating every dot and got 9 × `LEVEL_CLEARED`, then `WON`. The score only rose and the 3 lives were kept. | 2026-12-20, PAC-8 |
| AT-PRG-03 | Let the level timer run out | The documented time-out rule is applied | Tanya | Partial, without a window: the level timer counted down to 0 and the game ended with `LOST` (Game Over), the score kept. `LOST` came once, then further ticks changed nothing. | 2026-12-20, PAC-8; 2026-12-22, PAC-8 |
| AT-PRG-04 | Pause and resume during play | Game and timers stop, then continue | Tanya | | |
| **VI.8 — User interface** | | | | | |
| AT-UI-01 | Open the game | Start Game, View Highscores, Instructions (controls and rules), Exit all work | Ainur | | |
| AT-UI-02 | Play | Score, lives, level and remaining time always visible | Ainur | Partial. The test snapshot showed the score, lives, level, and remaining time. | 2026-12-11, PAC-4 |
| AT-UI-03 | Pause | Resume and Return to main menu both work | Ainur | | |
| AT-UI-04 | Lose, then win | Game Over: final score + name entry. Victory: final score, congratulations + name entry | Ainur | | |
| **IV — Architecture** | | | | | |
| AT-ARC-01 | Walk through the classes | One class per logic element, shared behaviour in base classes | Tanya | | |
| AT-ARC-02 | Compare the graphics calls in the code with our list of MLX equivalents | Every call has an MLX equivalent | Ainur | | |
| **VII — Packaging** | | | | | |
| AT-PKG-01 | Download from the gaming platform on a clean machine and play | Fully functional, instructions included | Ainur | | |
| AT-PKG-02 | Rebuild from the repo root with the packaging script | Build succeeds and runs | Ainur | | |
| **VIII — Project management** | | | | | |
| AT-PM-01 | Open `project_management/` | `team.md`, `timeline.md` and this file are up to date | both | | |
| **IX — README** | | | | | |
| AT-RDM-01 | Read `README.md` | Italic first line, Description, Instructions, Resources (with AI use), plus Configuration, Highscore, Maze Generation, Implementation, General Software Architecture, Project Management | both | | |

## PAC-13 — Graphics probe

- **Python run:** On Ubuntu 24.04.3 LTS under WSL2 (x86_64), the window showed a
  square and `OK`. Space changed the square colour. Escape and the close button
  both exited with code `0`.
- **Packaged run:** On the same WSL2 setup, the executable opened from a separate
  temporary directory. The square and `OK` were visible. Escape exited with code
  `0`.
- **Lint:** `make lint` passed.

## Lessons from our peers
- Pause in the middle of frightened mode for longer than its remaining time. After Resume the
  effect is still active.
- Freeze ghosts, then eat a super-pacgum. Frozen ghosts become edible and can be eaten.
- Last pellet eaten and last life lost on the same tick: the game is lost.
- Run the packaged binary from another folder with a relative config path. The config loads,
  assets load and the score is saved.
- Cheat flags are reset when a new game starts.

## Bugs found / fixed
| Bug key | Test ID | Date | Description (config, seed, steps) | Found by | Fixed in PR | Verified |
|---|---|---|---|---|---|---|
| — | AT-GHO-01 | 2026-12-20 | Bundled config, random level 2, ticks of 1/60 s: a ghost chose twice at one cell centre and treated a wall as its way back, so the game crashed with `ValueError`. | Tanya | PAC-8 | Full-game script, 3 runs without a crash |
| — | AT-PLR-02 | 2026-12-22 | Bundled config, no input: after `LOST` at 0 lives (13.5 s) the game kept running. At 18 s a ghost took another life, lives became −1 and the HUD crashed with `KeyError: '-'`. The same could happen after a time-out or `WON`. Fix: after `LOST` or `WON`, `step()` returns the last snapshot and changes nothing. | Ainur | PAC-8 | Script: `LOST` once and lives stay 0 for 30 s; time-out and `WON` once, then no change |
