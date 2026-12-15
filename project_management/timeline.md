# Timeline

Planned on 2026-12-02. At each weekly review: fill in the actual end date and add one log line.

## Plan vs actual
| Milestone | Tickets | Planned | Actual end | Demo result | Gap / reason |
|---|---|---|---|---|---|
| M0 Set-up & contracts | PAC-1, PAC-2, PAC-13 | 2026-12-03 → 12-05 | 2026-12-11 | `make install`, graphics library chosen, contracts agreed | PAC-2 and the graphics check took a little longer |
| M1 Joint slice | PAC-3 … PAC-5, PAC-14 | 12-06 → 12-12 | 2026-12-15 | The CLI opened the generated first level. Movement and scoring were verified with SDL's dummy video driver. Ainur verified in a desktop window that the maze and HUD were fully visible and the score was readable during play. | |
| M2 Rules | PAC-6 … PAC-8 | 12-13 → 12-19 | | Ghosts, lives, level timer, progression, cheat rules, and config | |
| M3 Full loop | PAC-9, PAC-10, PAC-11 (trial), PAC-15 | 12-20 → 12-28 | | Start a real game from the menu, pause and resume, verify level transitions and cheat controls, enter a name, return to the menu, and verify score persistence and the trial package. | |
| M4 Release | PAC-11 (release) | 12-29 → 2027-01-04 | | Build on the gaming platform, README complete, full acceptance pass | |
| M5 Defense rehearsal | PAC-12 | 01-05 → 01-08 | | Two clean-clone rehearsals, each explains the other's code | |

## Weekly log
| Week of | Done | Next | Forecast change |
|---|---|---|---|
| 2026-11-30 | Subject analysed, wheel inspected, work split, tools agreed, D1-D3. Repo set up (PR #1 merged), Jira live. PAC-1 drafted: contracts, tick rules, D4-D7 | PAC-2, graphics library choice, start PAC-3 | M0 late, ~12-09 |
| 2026-12-07 | PAC-1 ... PAC-5, PAC-13 merged | first PAC-14 run, PAC-7 | M0 closed 12-11. M1 late |
