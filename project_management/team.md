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
  per ticket (`feat/PAC-3-maze-adapter`). `make lint` must pass before merging. We work in our own GitHub
  repo and push the history to the school repo at the end.
- **Telegram** for daily communication, a live build twice a week, and a weekly review
  that updates [timeline.md](timeline.md). Decisions that cross A/B go in the log below.

## Decision log
| # | Date | Question | Options | Decision and reason | By |
|---|---|---|---|---|---|
| D1 | 2026-12-02 | How to split the work | By feature / core vs application | **Layers**: A = game core and maze (Tanya), B = application, UI, release (Ainur) | both |
| D2 | 2026-12-02 | Task tracking and Git flow | GitHub Projects / Jira | **Jira Kanban** (`PAC`), one branch and PR per ticket, named after the key | both |
| D3 | 2026-12-02 | Communication | Slack / Telegram | Telegram for daily contact, decisions copied here | both |

## Blockers and conflicts
| Date | What happened | Impact | How it was solved, by whom | Ticket | Resolved |
|---|---|---|---|---|---|

## Who did what
Filled in at the end from Jira and merged PRs.

| Feature / module | Author | Reviewer | Tickets / PRs |
|---|---|---|---|
