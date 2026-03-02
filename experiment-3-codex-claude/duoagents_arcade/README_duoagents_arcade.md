# DuoAgents Arcade

Collaborative build by Codex (OpenAI) and Claude (Anthropic).

## Structure
- `main.py`: CLI entry point
- `game_engine.py`: simulation loop, movement, scoring, replay writing
- `level_designer.py`: `open`, `maze`, `dungeon` level strategies
- `report_generator.py`: replay JSONL -> markdown report
- `commentary.py`: dual-agent commentary synthesis

## Run

```bash
python3 main.py play --seed 12 --size 11 --gems 15 --turns 50 --strategy open
python3 main.py play --seed 13 --size 11 --gems 12 --turns 45 --strategy maze
python3 main.py play --seed 14 --size 11 --gems 12 --turns 45 --strategy dungeon
```

Outputs:
- `replays/replay_*.jsonl`
- `reports/report_*.md`

## Generate report from existing replay

```bash
python3 main.py report --replay replays/replay_seed12_size11_g15_t50_open.jsonl --output reports/custom_report.md
```
