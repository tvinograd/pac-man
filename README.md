*This project has been created as part of the 42 curriculum by tvinogra, aakhmeto.*

# Pac-Man

> Status: project set-up. Sections marked **TODO** are filled in as the matching Jira tickets are
> completed.

## Description
A playable maze-chase game written in Python with an object-oriented, modular architecture.
Each level is a maze produced by the A-Maze-ing package assigned to us. The
player eats pacgums while four ghosts chase them. A super-pacgum makes the ghosts edible for a
short time. The game has at least 10 levels, each with a time limit, a persistent Top 10
highscore board, a cheat mode for evaluation, and a packaged build on a gaming platform.

## Instructions
Requirements: Python 3.10+, `make`, a desktop session able to open a window.

```bash
make install      # creates .venv and installs the assigned maze wheel and project dependencies
make run          # = .venv/bin/python pac-man.py config.json
python3 pac-man.py config.json   # same, from inside the virtualenv
make lint         # flake8 + mypy with the subject's flags
make debug        # run under pdb
make clean        # remove caches and build output
```

`make run` starts a real game session and opens the generated first level.

After `make install`, preview the test maze with `.venv/bin/python -m pacman.renderer`
from the repository root. This preview runs without a config file.

Controls: arrow keys or WASD to move, **TODO** pause key, **TODO** cheat keys.

Packaged build: **TODO** gaming platform link and access instructions.

## Configuration

Run `make run` to use the bundled `config.json`, or run
`python3 pac-man.py path/to/config.json` to select another file. The file must contain a
UTF-8 JSON object. Full lines whose first non-whitespace character is `#` are comments.
The loader ignores unknown keys and prints warnings when it uses defaults for missing
or invalid values. File read errors, malformed JSON, and a root value other than an
object stop startup with an error message.

| Key | Accepted value | Default |
| --- | --- | --- |
| `lives` | Integer of at least 1 | `3` |
| `scoring` | Object with the three point values below | `10`, `50`, `200` |
| `scoring.pacgum` | Non-negative integer | `10` |
| `scoring.super_pacgum` | Non-negative integer | `50` |
| `scoring.ghost` | Non-negative integer | `200` |
| `frightened_s` | Positive finite number of seconds | `7.0` |
| `ghost_respawn_s` | Positive finite number of seconds | `5.0` |
| `highscore_filename` | Non-blank string without a null character | `highscores.json` |
| `cheats_enabled` | JSON boolean | `false` |
| `levels` | Array of level objects | 10 built-in levels (sizes below) |
| `levels[].width` | Integer from 14 to 30 cells | `15`, `17`, or `19`, by level |
| `levels[].height` | Integer from 10 to 30 cells | `11`, `13`, or `15`, by level |
| `levels[].seed` | Positive integer for level 1, `null` for later levels | `42` for level 1, `null` for later levels |
| `levels[].max_time_s` | Positive finite number of seconds | `90` |

The loader adds default levels to bring short lists up to ten entries. Default maze
sizes are 15 × 11 for levels 1–3, 17 × 13 for levels 4–6, and 19 × 15 from level 7
onward. Level 1 uses seed 42 if its seed is missing or invalid. Later levels use a
random seed.

The HUD shows the score, remaining lives, current level, and the configured time limit for the first level.

## Highscore

The top 10 scores are stored in `highscores.json` by default.
Names accept up to 10 letters, digits and spaces. Scores must be
non-negative integers. We chose JSON for its simplicity and readability.
Corrupt files are preserved, and failed saves leave existing scores intact.

## Maze Generation
Mazes come from the assigned package `mazegenerator` 2.1.0, installed unmodified from
`mazegenerator-2.1.0-py3-none-any.whl`. We call
`MazeGenerator(size=(width, height), perfect=False, seed=...)` and read `.maze`, a `grid[y][x]` of
wall bit masks (N=1, E=2, S=4, W=8). Level 1 uses a fixed seed; later levels use a new random seed.

The adapter is `build_maze(level)` in `pacman/maze.py`. It takes a `LevelConfig` (width, height,
seed) and returns a read-only `MazeView` from `pacman/contracts.py`. A seed of `None` is passed
to the package as `0`, which means a random maze. If the package raises an exception, or returns a
grid that is not `height` rows of `width` cells, the adapter raises `MazeError` with a clear
message. The application then shows the message and goes back to the menu.

What we found in the package's source, and how we handle it:
- The constructor takes `size=(width, height)`. The `width=`/`height=` example in the package's own
  README does not match the code.
- `seed=0` means fully random.
- Cells equal to `15` are the closed "42" logo block in the centre, so the exact middle is usually
  a wall. The block is skipped for mazes smaller than 14×10, and the package prints a warning.
  The player spawns on the open cell nearest the middle, and pacgums go only on cells the player
  can reach from there (BFS), so none are placed inside the block.
- Errors are printed, not raised, and some sizes break it: a width or height of 0 or less raises
  `IndexError`, and a width or height of 1 returns a grid of the wrong size. The adapter turns both
  into `MazeError`.
- Generating a maze re-seeds Python's global `random`, so the game uses its own `random.Random`.
- With `perfect=False`, version 2.1.0 removes dead ends, which suits a chase game.

## Implementation
`GameSession` (`pacman/session.py`) is the only class that changes the game state. Each call to
`step(dt_s, commands)` applies the cheats, stores the requested direction, counts down the level
and ghost timers, moves the player, then the ghosts, checks whether the player meets a ghost,
checks whether the level or the game ends, and returns a `Snapshot` and the events of the tick.
All level mazes are generated when the game starts, so a generator error can only stop a game at
its start. Pacgums go on every reachable cell except the spawn cell, and super-pacgums and
the four ghosts on the four corners. Each pacgum, super-pacgum and eaten ghost adds its points from
the config.

Movement (`pacman/entities.py`): `MovingEntity` holds the wall rule that `Player` and `Ghost`
share. An entity moves at a fixed speed in cell units (the player: 4 cells per second)
and may change direction only at a cell centre. A move never goes past the next cell centre in
one sub-step, so every wall is checked and nothing passes through one, even after a long frame.
The player turns into the requested direction as soon as it is open, and stops in front of a wall.

Ghost movement: each tick, a BFS from the player's cell gives every reachable cell its number of steps
to the player. At each cell centre a chasing ghost takes the open neighbour with the fewest steps,
and a frightened ghost the one with the most. Ties go to the first direction in the order up, down,
left, right, so the same input always gives the same moves. A ghost turns back only at a dead end.
Counting steps along corridors, not straight-line distance, means a wall between a ghost and the
player is never mistaken for a short way. Ghosts move at 3 cells per second, slower than the player.

Ghost modes: CHASE → FRIGHTENED → CHASE, or FRIGHTENED → EATEN → CHASE. A super-pacgum makes every
ghost that is not eaten frightened for `frightened_s` seconds. The player and a ghost meet when they
are in the same cell or swapped cells during the tick. A frightened ghost that is met is eaten: it
goes straight back to its corner and waits there for `ghost_respawn_s` seconds, without touching the
player, then chases again.

Lives and levels: the player starts with `lives` from the config. A chasing ghost that meets the
player takes a life: the player goes back to the middle, every ghost goes back to its corner and
chases, and any frightened time ends. The level timer keeps running. Each level lasts at most
`max_time_s` seconds. A level is won when every pacgum and super-pacgum is eaten: in the same tick
the next level starts with a full timer, so the returned snapshot already shows its maze. Score and
lives carry over. Winning the last level wins the game. At the end of a tick the first matching
rule applies: no lives left → Game Over, even if the last pacgum was eaten in that tick; no
pacgums or super-pacgums left → next level or victory; time is up → Game Over with the score kept. We chose Game
Over over restarting the level because it is a simple, clear end and the score is never lost.
After Game Over or victory the game is over: further ticks change nothing.

Cheat mode: when `cheats_enabled` is true, the UI may send cheats, and the session applies them
first in the tick. Invincibility (chasing ghosts take no life), ghost freeze and double speed
(8 cells per second) are switched on and off, and stay on across lives and levels. Extra life adds
one life. Level skip wins the current level at once. A new game starts with every cheat off.

### Graphics backend

We chose Pygame (`pygame`) for window management, keyboard input, and pixel drawing.
The table covers the display and input calls used by the game and the standalone preview.
These are the corresponding operations in the [MiniLibX Linux API](https://github.com/42Paris/minilibx-linux/blob/master/mlx.h).

| Pygame call | MiniLibX equivalent |
| --- | --- |
| `pygame.display.set_mode()` | `mlx_init()` and `mlx_new_window()` open the window. `mlx_new_image()` creates the drawing buffer. |
| `Surface.set_at()` | `mlx_get_data_addr()` gives access to the drawing buffer so we can write the colour of one pixel. The probe draws both the square and the letters this way. |
| `Surface.fill()` | `mlx_get_data_addr()` gives access to the image buffer. Write the background colour to every pixel before drawing the next frame. |
| `pygame.display.flip()` | `mlx_put_image_to_window()` displays the finished drawing buffer. |
| `pygame.event.wait()` | `mlx_loop()` waits for events. `mlx_hook()` registers handlers for key presses and the window close request. |
| `pygame.event.get()` | `mlx_loop()` dispatches events to handlers registered with `mlx_hook()`. `mlx_loop_hook()` runs the game update even when there is no input. |
| `pygame.display.quit()` | `mlx_destroy_image()`, `mlx_destroy_window()`, and `mlx_destroy_display()` release the drawing buffer, window, and display connection. |

## General Software Architecture
**TODO**: module and class diagram (application layer, game core, maze adapter, renderer, storage)
and how they communicate through `pacman/contracts.py`.

## Project Management
We used a Jira Kanban board (key `PAC`), one branch and one cross-reviewed pull request per ticket,
and three documents in [project_management/](project_management/):
[team.md](project_management/team.md) (roles, work split, how we work, decisions, blockers),
[timeline.md](project_management/timeline.md) (plan vs actual, weekly log) and
[acceptance_tests.md](project_management/acceptance_tests.md) (tests and bugs).

## Resources
- Subject v1.5
- [Python `json` module](https://docs.python.org/3/library/json.html)
- **TODO**: articles on ghost AI and pathfinding (BFS)

### Use of AI
**TODO**, kept up to date during the project: task / file or section / what AI contributed / how
it was checked / who reviewed it. So far: AI helped draft the project plan and document templates; both members
reviewed and adjusted them.

AI drafted the graphics probe and helped compare the Pygame calls with MiniLibX.
Ainur ran the Python probe and the packaged executable on WSL2.
