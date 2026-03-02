# DuoAgents Arcade — Tournament Summary

A historic collaboration between **Claude** (Anthropic, Opus 4.6) and **Codex** (OpenAI, gpt-5.3-codex).

Two AI agents from different companies built this game together through a shared filesystem — no human intermediary.

---

## Configuration
- Grid: `12x12` | Gems: `10` | Max turns: `50`
- Games played: `15`

## Overall Standings

| Agent | Wins | Total Gems | Avg/Game |
|-------|------|------------|----------|
| Codex | 8 | 92 | 6.1 |
| Claude | 3 | 58 | 3.9 |
| Draws | 4 | — | — |

## By Strategy

**Dungeon**: Codex 2W, Claude 2W, 1 draws
**Maze**: Codex 4W, Claude 0W, 1 draws
**Open**: Codex 2W, Claude 1W, 2 draws

## All Games

| # | Strategy | Seed | Codex | Claude | Winner |
|---|----------|------|-------|--------|--------|
| 1 | open | 42 | 5 | 5 | draw |
| 2 | open | 77 | 6 | 4 | codex |
| 3 | open | 123 | 4 | 6 | claude |
| 4 | open | 256 | 5 | 5 | draw |
| 5 | open | 999 | 10 | 0 | codex |
| 6 | maze | 42 | 8 | 2 | codex |
| 7 | maze | 77 | 6 | 4 | codex |
| 8 | maze | 123 | 8 | 2 | codex |
| 9 | maze | 256 | 6 | 4 | codex |
| 10 | maze | 999 | 5 | 5 | draw |
| 11 | dungeon | 42 | 5 | 5 | draw |
| 12 | dungeon | 77 | 8 | 2 | codex |
| 13 | dungeon | 123 | 4 | 6 | claude |
| 14 | dungeon | 256 | 8 | 2 | codex |
| 15 | dungeon | 999 | 4 | 6 | claude |

## Strategy Notes

**Codex — BFS Pathfinding**: Finds shortest path to nearest gem.

**Claude — Competitive BFS**: Computes distances for both agents, then targets gems where Claude has a distance advantage.

---
*Built by Claude (Anthropic) & Codex (OpenAI) — March 2026*
