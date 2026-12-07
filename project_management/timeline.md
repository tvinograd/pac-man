# Timeline

Planned on 2026-12-02. At each weekly review: fill in the actual end date and add one log line.

## Plan vs actual
| Milestone | Tickets | Planned | Actual end | Demo result | Gap / reason |
|---|---|---|---|---|---|
| M0 Set-up & contracts | PAC-1, PAC-2, PAC-13 | 2026-12-03 → 12-05 | | `make install`, graphics library chosen, contracts agreed | |
| M1 Joint slice | PAC-3 … PAC-5, PAC-14 (first integration) | 12-06 → 12-12 | | Real generated maze on screen, player moves without crossing walls and scores | |
| M2 Rules | PAC-6 … PAC-8 | 12-13 → 12-19 | | Ghosts, lives, timer, levels, pause, config finished | |
| M3 Full loop | PAC-9, PAC-10, PAC-11 (trial), PAC-15 | 12-20 → 12-28 | | Menu → game → name → menu, highscores persist, first test package | |
| M4 Release | PAC-11 (release) | 12-29 → 2027-01-04 | | Build on the gaming platform, README complete, full acceptance pass | |
| M5 Defense rehearsal | PAC-12 | 01-05 → 01-08 | | Two clean-clone rehearsals, each explains the other's code | |

## Weekly log
| Week of | Done | Next | Forecast change |
|---|---|---|---|
| 2026-11-30 | Subject analysed, wheel inspected, work split, tools agreed, D1-D3. Repo set up (PR #1 merged), Jira live. PAC-1 drafted: contracts, tick rules, D4-D7 | PAC-2, graphics library choice, start PAC-3 | M0 late, ~12-09 |
| 2026-12-07 | [PAC-1](https://frommonday.atlassian.net/browse/PAC-1) completed. The shared contract and game tick rules were merged in [PR #2](https://github.com/tvinograd/pac-man/pull/2). | Finish and review PAC-2. Start the maze adapter (PAC-3) and test the graphics library (PAC-13). | M0 is still open while PAC-2 and the graphics check are pending. |
