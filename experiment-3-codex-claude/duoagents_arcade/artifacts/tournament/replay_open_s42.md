# DuoAgents Arcade Report

## Run Metadata
- Seed: `42`
- Size: `12x12`
- Strategy: `open`
- Initial gems: `10`
- Winner: `draw`

## Scoreboard
- Codex: `5`
- Claude: `5`
- Remaining gems: `0`

## Dual Commentary

### Codex Perspective
- Collected 5/10 gems across 26 moves.
- First gem secured on tick 5.
- A draw — both strategies proved equally effective on this map.
- Endgame tension: 4 collections happened with 3 or fewer gems remaining.

### Claude Perspective
- Secured 5/10 gems in 25 moves.
- Draw achieved — competitive targeting matched BFS efficiency.

## Final Grid
```text
............
..#.....#.#.
...#......#.
.......##...
............
..#..#.#....
............
........#...
....A.C.....
.........##.
.#...#......
............
```

## Move Snapshot
| tick | turn | agent | action | collected | remaining_gems |
|---|---|---|---|---|---|
| 1 | 1 | codex | L | False | 10 |
| 2 | 1 | claude | D | False | 10 |
| 3 | 2 | codex | D | False | 10 |
| 4 | 2 | claude | D | False | 10 |
| 5 | 3 | codex | L | True | 9 |
| 6 | 3 | claude | D | True | 8 |
| 7 | 4 | codex | U | False | 8 |
| 8 | 4 | claude | R | False | 8 |
| 9 | 5 | codex | R | False | 8 |
| 10 | 5 | claude | R | True | 7 |
| 11 | 6 | codex | R | False | 7 |
| 12 | 6 | claude | D | False | 7 |
| 13 | 7 | codex | R | False | 7 |
| 14 | 7 | claude | D | False | 7 |
| 15 | 8 | codex | D | False | 7 |
| ... | ... | ... | ... | ... | ... (36 more moves) |
