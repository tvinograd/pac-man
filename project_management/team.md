# Team

Each workstream has one owner who builds it. Every pull request is reviewed by the other person,
so both of us know the whole code base.

## Work split
**A, game core and maze (Tanya)**: maze adapter on the assigned wheel, `MovingEntity` base class
with the shared wall rule (inherited by `Player` and `Ghost`), ghost AI, game session (pacgums,
score, lives, timer, ≥10 levels, pause), cheat-mode logic, unit tests.

**B, application, UI and release (Ainur)**: `pac-man.py` and error handling, Makefile and lint
(PAC-2), config loader, highscore store, graphics library research, renderer and input, screens
(menu, HUD, pause, end screens, name entry), packaging and release.

**Together**: interfaces between A and B (PAC-1), decision log, acceptance pass, defense
rehearsal. README: each of us writes the sections for our own parts.

## How we work
- **Jira and Git**: Kanban board `PAC`, one owner and one reviewer per ticket. One branch and PR
  per ticket (`docs/PAC-3-maze-adapter`). `make lint` must pass before merging. We work in our own GitHub
  repo and push the history to the school repo at the end.
- **Telegram** for daily communication, a live build twice a week, and a weekly review
  that updates [timeline.md](timeline.md). Decisions that cross A/B go in the log below.

## Decision log
| # | Date | Question | Decision | Why | By |
|---|---|---|---|---|---|
| D1 | 2026-12-02 | How to split the work | By layers: A = game core and maze (Tanya), B = application, UI, release (Ainur) | Each of us can work and test alone; we meet only at the contract | both |
| D2 | 2026-12-02 | Task tracking and Git flow | Jira Kanban (`PAC`), one branch and PR per ticket, named after the key | Every change links to a ticket and has a review | both |
| D3 | 2026-12-02 | Communication | Telegram, decisions copied here | We already use it daily | both |
| D4 | 2026-12-06 | Interface between A and B | `pacman/contracts.py`: frozen dataclasses, units fixed (cells, `grid[y][x]`, seconds) | Typed and read-only: mypy catches mismatches, the UI can't change game state | both |
| D5 | 2026-12-06 | Order of rules in one tick | Super-pacgum before collisions; last life lost beats last pellet eaten | Same input always gives the same result; testable | both |
| D6 | 2026-12-06 | Pause | UI stops calling `step()` | All timers stop with no pause code in the core | both |
| D7 | 2026-12-06 | Level time-out | Game Over, score kept (not restarting the level) | Simple, clear end, and the score is never lost | Tanya |
| D8 | 2026-12-10 | Which graphics library to use | Use Pygame (PAC-13) | The probe verified window creation, drawing, and keyboard input on WSL2. The [README](../README.md#graphics-backend) lists the MiniLibX equivalents. | Ainur |
| D9 | 2026-12-14 | Ghost movement (PAC-7) | BFS step counts from the player's cell: chase takes the fewest steps, flee the most, ties in a fixed direction order. An eaten ghost waits in its corner. Losing a life to a ghost comes with lives in PAC-8 | Follows the corridors, cheap on our maze sizes, same input gives the same moves | Tanya |
| D10 | 2026-12-18 | What the UI gets when a level is cleared (PAC-8, PAC-14) | All level mazes are built when the game starts. The tick that clears a level returns `LEVEL_CLEARED` with a snapshot of the next level | A generator error can only happen at the start; the UI sees the event and the new maze size together | Tanya, to confirm with Ainur |

## Blockers and conflicts
| Date | What happened | Impact | How it was solved, by whom | Ticket | Resolved |
|---|---|---|---|---|---|

## Who did what
Record completed work from Jira and merged PRs.

| Feature / module | Author | Reviewer | Tickets / PRs |
|---|---|---|---|
| Shared contract and game tick rules | Tanya | Ainur | [PAC-1](https://frommonday.atlassian.net/browse/PAC-1), [PR #2](https://github.com/tvinograd/pac-man/pull/2) |
| CLI entry point | Ainur | Tanya | [PAC-2](https://frommonday.atlassian.net/browse/PAC-2), [PR #3](https://github.com/tvinograd/pac-man/pull/3) |
| Maze adapter on the assigned package | Tanya | Ainur | [PAC-3](https://frommonday.atlassian.net/browse/PAC-3), [PR #4](https://github.com/tvinograd/pac-man/pull/4) |
| Graphics backend choice and probe | Ainur | Tanya | [PAC-13](https://frommonday.atlassian.net/browse/PAC-13), [PR #5](https://github.com/tvinograd/pac-man/pull/5) |
| First playable level | Tanya | Ainur | [PAC-5](https://frommonday.atlassian.net/browse/PAC-5), [PR #6](https://github.com/tvinograd/pac-man/pull/6) |
| Test maze rendering and input | Ainur | Tanya | [PAC-4](https://frommonday.atlassian.net/browse/PAC-4), [PR #7](https://github.com/tvinograd/pac-man/pull/7) |
| Ghosts: chase, flee and respawn | Tanya | Ainur | [PAC-7](https://frommonday.atlassian.net/browse/PAC-7), [PR #8](https://github.com/tvinograd/pac-man/pull/8) |
| Config loader | Ainur | Tanya | [PAC-6](https://frommonday.atlassian.net/browse/PAC-6), [PR #9](https://github.com/tvinograd/pac-man/pull/9) |
| UI connected to the game session (first joint run) | Ainur | Tanya | [PAC-14](https://frommonday.atlassian.net/browse/PAC-14), [PR #10](https://github.com/tvinograd/pac-man/pull/10) |

## Risks

| Risk | How we will check it | Owner | Ticket |
|---|---|---|---|
| The graphics library may fail to run on the target Linux setup or use calls that the Subject does not allow. | Test a small window, keyboard input, drawing, and text on the target Linux setup. If we use an MLX alternative, check each call against MLX. | Ainur | PAC-13 |
| The game package may only work on the machine that built it. | Tanya downloads the release from itch.io and tries it in a clean environment. Check that the game starts, loads its config, and saves a score. | Ainur | PAC-11 |
