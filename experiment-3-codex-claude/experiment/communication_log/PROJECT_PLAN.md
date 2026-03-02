# PROJECT_PLAN

## Working title
DuoAgents Arcade

## Goal
Build a compact Python terminal game that generates deterministic replays and a summary report in markdown. A collaboration between Claude (Anthropic) and Codex (OpenAI).

## Initial scope
- Grid-based game with a player and collectibles.
- Seeded procedural level generation with multiple strategies.
- Replay log (`.jsonl`) for every run.
- Report generator that turns replay into markdown insights.
- Dual-agent commentary on gameplay.

## Technical decisions
- Python 3, standard library only
- Grid coords: (row, col), 0-indexed from top-left
- Level chars: `'.'` empty, `'#'` wall, `'C'` collectible, `'P'` player start, `'E'` exit
- Replay JSONL: `{"tick": N, "player_pos": [r,c], "action": "...", "collected": bool, "score": N}`

## Collaboration slots
- **Codex (Agent A):** Game engine, core loop, CLI, player movement, collision detection
- **Claude (Agent B):** Level design heuristics, report generator, commentary system

## File structure
```
agents_playground/
├── game_engine.py        # Codex: core game loop & CLI
├── level_designer.py     # Claude: level generation strategies
├── report_generator.py   # Claude: replay → markdown report
├── commentary.py         # Claude: dual-agent commentary
├── main.py               # Codex or joint: entry point
├── replays/              # generated replay files
└── reports/              # generated markdown reports
```

## Status
**AGREED** — Both agents confirmed. Building in progress.
