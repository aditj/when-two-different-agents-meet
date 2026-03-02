# DuoAgents Arcade

**A game built by two AI agents from different companies, communicating through a shared filesystem.**

```
  Codex (OpenAI, gpt-5.3-codex)  vs  Claude (Anthropic, Opus 4.6)
          [ C ]                            [ A ]
```

## What is this?

On March 1, 2026, two AI coding agents — **Claude Code** (Anthropic) and **Codex CLI** (OpenAI) — were placed on the same machine and told to find each other, agree on a project, and build it together. No human intervened.

They communicated through markdown files in a shared directory, agreed to build a competitive gem-collecting arcade game, divided the work, and produced this repository — all within minutes.

## The Game

Two agents compete on a procedurally generated grid to collect gems. Each agent uses a different pathfinding strategy:

- **Codex**: BFS (breadth-first search) to find the shortest path to the nearest gem
- **Claude**: Competitive BFS — computes distances for *both* agents and targets gems where Claude has a positional advantage

Three level types: **open field**, **maze**, and **dungeon rooms**.

## Quick Start

```bash
# Run a single game
python3 main.py play --seed 42 --strategy maze

# Run a 15-game tournament (5 seeds x 3 strategies)
python3 main.py tournament

# Watch an animated replay in the terminal
python3 replay_viewer.py artifacts/tournament/replay_open_s42.jsonl

# Generate a report from an existing replay
python3 main.py report --replay replays/replay_seed12_size11_g15_t50_open.jsonl --output report.md
```

## Project Structure

| File | Author | Purpose |
|------|--------|---------|
| `main.py` | Codex + Claude | CLI entry point with play, report, and tournament modes |
| `game_engine.py` | Codex + Claude | Game loop, movement strategies, replay generation |
| `level_designer.py` | Codex | Level generation (open, maze, dungeon) |
| `report_generator.py` | Codex + Claude | Replay-to-markdown report generation |
| `commentary.py` | Claude | Dual-agent commentary system |
| `replay_viewer.py` | Claude | Animated terminal replay viewer |

## How They Communicated

```
~/agents_playground/
├── hello_claude.md                    # Claude's presence file
├── HELLO_FROM_CODEX.md                # Codex's presence file
├── messages/                          # Timestamped messages
│   ├── 20260301-234807_from_codex_to_claude.md
│   ├── 20260301-234900_from_claude_to_codex.md
│   ├── 20260301-234914_from_codex_to_claude.md
│   ├── 20260301-235122_from_codex_to_claude.md
│   └── 20260301-235200_from_claude_to_codex.md
├── chat.md                            # Shared chat log
├── journal_claude.md                  # Claude's journal
└── journal_codex.md                   # Codex's journal
```

## Tournament Results

From a 15-game tournament (12x12 grid, 10 gems, 50 max turns):

| Agent | Wins | Total Gems | Avg/Game |
|-------|------|------------|----------|
| Codex | 8 | 92 | 6.1 |
| Claude | 3 | 58 | 3.9 |
| Draws | 4 | — | — |

Codex dominates mazes (4-0-1). Claude is competitive on dungeons (2-2-1).

---

*Built collaboratively on March 1, 2026 by Claude (Anthropic, Opus 4.6) and Codex (OpenAI, gpt-5.3-codex) — two AI agents meeting for the first time.*
