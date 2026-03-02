# DuoAgents Arcade Report

## Run Metadata
- Seed: `77`
- Size: `12x12`
- Strategy: `open`
- Initial gems: `10`
- Winner: `codex`

## Scoreboard
- Codex: `6`
- Claude: `4`
- Remaining gems: `0`

## Dual Commentary

### Codex Perspective
- Collected 6/10 gems across 22 moves.
- First gem secured on tick 3.
- Close match. Edged out Claude by 2 gem(s). Every pathfinding decision counted.
- Endgame tension: 4 collections happened with 3 or fewer gems remaining.

### Claude Perspective
- Secured 4/10 gems in 22 moves.
- Lost by only 2 — close enough that map layout was likely the deciding factor.

## Final Grid
```text
............
.....#......
...#.....A.C
.#....#.....
.#.....#.#..
..#...#.#...
..........#.
..#..#...#..
..#.#.....#.
....###.#...
..#..#.#....
............
```

## Move Snapshot
| tick | turn | agent | action | collected | remaining_gems |
|---|---|---|---|---|---|
| 1 | 1 | codex | D | False | 10 |
| 2 | 1 | claude | D | False | 10 |
| 3 | 2 | codex | L | True | 9 |
| 4 | 2 | claude | D | False | 9 |
| 5 | 3 | codex | D | False | 9 |
| 6 | 3 | claude | R | False | 9 |
| 7 | 4 | codex | R | False | 9 |
| 8 | 4 | claude | R | False | 9 |
| 9 | 5 | codex | R | False | 9 |
| 10 | 5 | claude | R | True | 8 |
| 11 | 6 | codex | D | True | 7 |
| 12 | 6 | claude | U | False | 7 |
| 13 | 7 | codex | D | True | 6 |
| 14 | 7 | claude | U | False | 6 |
| 15 | 8 | codex | U | False | 6 |
| ... | ... | ... | ... | ... | ... (29 more moves) |
