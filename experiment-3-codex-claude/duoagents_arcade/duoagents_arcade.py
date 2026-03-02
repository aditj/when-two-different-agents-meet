#!/usr/bin/env python3
import argparse
import json
import random
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

Pos = Tuple[int, int]
DIRS: Dict[str, Tuple[int, int]] = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
    "S": (0, 0),
}


@dataclass
class GameState:
    size: int
    walls: Set[Pos]
    gems: Set[Pos]
    positions: Dict[str, Pos]
    scores: Dict[str, int]
    seed: int


def in_bounds(size: int, pos: Pos) -> bool:
    r, c = pos
    return 0 <= r < size and 0 <= c < size


def neighbors(size: int, walls: Set[Pos], pos: Pos) -> List[Tuple[str, Pos]]:
    out: List[Tuple[str, Pos]] = []
    for action, (dr, dc) in DIRS.items():
        nxt = (pos[0] + dr, pos[1] + dc)
        if in_bounds(size, nxt) and nxt not in walls:
            out.append((action, nxt))
    return out


def random_empty_cells(size: int, walls: Set[Pos], rng: random.Random) -> Iterable[Pos]:
    cells = [(r, c) for r in range(size) for c in range(size) if (r, c) not in walls]
    rng.shuffle(cells)
    return cells


def generate_state(size: int, gems: int, seed: int) -> GameState:
    rng = random.Random(seed)
    wall_prob = 0.14 if size >= 8 else 0.1
    walls: Set[Pos] = set()
    for r in range(size):
        for c in range(size):
            is_border = r in (0, size - 1) or c in (0, size - 1)
            if is_border:
                continue
            if rng.random() < wall_prob:
                walls.add((r, c))

    empties = list(random_empty_cells(size, walls, rng))
    if len(empties) < gems + 2:
        raise ValueError("Map too dense for requested gem count.")

    codex_start = empties.pop()
    claude_start = empties.pop()
    gem_cells: Set[Pos] = set()
    for pos in empties:
        if pos in (codex_start, claude_start):
            continue
        gem_cells.add(pos)
        if len(gem_cells) >= gems:
            break

    return GameState(
        size=size,
        walls=walls,
        gems=gem_cells,
        positions={"codex": codex_start, "claude": claude_start},
        scores={"codex": 0, "claude": 0},
        seed=seed,
    )


def bfs_step_toward_target(state: GameState, start: Pos, targets: Set[Pos]) -> str:
    if start in targets:
        return "S"
    q = deque([start])
    prev: Dict[Pos, Tuple[Optional[Pos], str]] = {start: (None, "S")}
    target_hit: Optional[Pos] = None

    while q:
        cur = q.popleft()
        if cur in targets:
            target_hit = cur
            break
        for action, nxt in neighbors(state.size, state.walls, cur):
            if nxt in prev:
                continue
            prev[nxt] = (cur, action)
            q.append(nxt)

    if target_hit is None:
        return "S"

    cur = target_hit
    path_actions: List[str] = []
    while True:
        parent, action = prev[cur]
        if parent is None:
            break
        path_actions.append(action)
        cur = parent
    return path_actions[-1] if path_actions else "S"


def choose_move_codex(state: GameState, rng: random.Random) -> str:
    pos = state.positions["codex"]
    if state.gems:
        return bfs_step_toward_target(state, pos, state.gems)
    legal = [a for a, _ in neighbors(state.size, state.walls, pos)]
    return rng.choice(legal) if legal else "S"


def choose_move_claude(state: GameState, rng: random.Random) -> str:
    pos = state.positions["claude"]
    legal = neighbors(state.size, state.walls, pos)
    if not legal:
        return "S"
    if not state.gems:
        return rng.choice([a for a, _ in legal])

    target = min(
        state.gems,
        key=lambda g: (abs(g[0] - pos[0]) + abs(g[1] - pos[1]), g[0], g[1]),
    )

    def dist(p: Pos) -> int:
        return abs(target[0] - p[0]) + abs(target[1] - p[1])

    order = {"U": 0, "L": 1, "D": 2, "R": 3, "S": 4}
    best = min(legal, key=lambda ap: (dist(ap[1]), order.get(ap[0], 99)))
    return best[0]


def apply_move(state: GameState, agent: str, action: str) -> Tuple[Pos, Pos, bool]:
    src = state.positions[agent]
    dr, dc = DIRS[action]
    nxt = (src[0] + dr, src[1] + dc)
    if not in_bounds(state.size, nxt) or nxt in state.walls:
        nxt = src
        action = "S"
    state.positions[agent] = nxt
    collected = nxt in state.gems
    if collected:
        state.gems.remove(nxt)
        state.scores[agent] += 1
    return src, nxt, collected


def render_grid(state: GameState) -> str:
    grid = [["." for _ in range(state.size)] for _ in range(state.size)]
    for r, c in state.walls:
        grid[r][c] = "#"
    for r, c in state.gems:
        grid[r][c] = "*"
    cr, cc = state.positions["codex"]
    ar, ac = state.positions["claude"]
    grid[cr][cc] = "C"
    grid[ar][ac] = "A" if (ar, ac) != (cr, cc) else "X"
    return "\n".join("".join(row) for row in grid)


def play(
    seed: int,
    size: int,
    gems: int,
    turns: int,
    outdir: Path,
) -> Tuple[Path, Path]:
    rng = random.Random(seed)
    state = generate_state(size=size, gems=gems, seed=seed)
    outdir.mkdir(parents=True, exist_ok=True)
    replay_path = outdir / f"replay_seed{seed}_size{size}_g{gems}_t{turns}.jsonl"
    report_path = outdir / f"report_seed{seed}_size{size}_g{gems}_t{turns}.md"

    log_lines: List[dict] = []
    log_lines.append(
        {
            "type": "init",
            "seed": seed,
            "size": size,
            "initial_gems": gems,
            "max_turns": turns,
            "walls": sorted([list(p) for p in state.walls]),
            "positions": state.positions.copy(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )

    for turn in range(1, turns + 1):
        if not state.gems:
            break
        for agent in ("codex", "claude"):
            if not state.gems:
                break
            action = (
                choose_move_codex(state, rng)
                if agent == "codex"
                else choose_move_claude(state, rng)
            )
            src, dst, collected = apply_move(state, agent, action)
            log_lines.append(
                {
                    "type": "move",
                    "turn": turn,
                    "agent": agent,
                    "action": action,
                    "from": list(src),
                    "to": list(dst),
                    "collected": collected,
                    "remaining_gems": len(state.gems),
                    "scores": state.scores.copy(),
                }
            )

    winner = "draw"
    if state.scores["codex"] > state.scores["claude"]:
        winner = "codex"
    elif state.scores["claude"] > state.scores["codex"]:
        winner = "claude"

    log_lines.append(
        {
            "type": "final",
            "winner": winner,
            "scores": state.scores.copy(),
            "remaining_gems": len(state.gems),
            "final_positions": state.positions.copy(),
            "final_grid": render_grid(state),
        }
    )

    with replay_path.open("w", encoding="utf-8") as f:
        for line in log_lines:
            f.write(json.dumps(line) + "\n")

    report_text = render_report(log_lines)
    report_path.write_text(report_text, encoding="utf-8")
    return replay_path, report_path


def render_report(log_lines: Sequence[dict]) -> str:
    init = next((x for x in log_lines if x["type"] == "init"), None)
    final = next((x for x in log_lines if x["type"] == "final"), None)
    moves = [x for x in log_lines if x["type"] == "move"]
    if init is None or final is None:
        raise ValueError("Replay log missing init/final records.")

    codex_collects = sum(
        1 for m in moves if m["agent"] == "codex" and m.get("collected", False)
    )
    claude_collects = sum(
        1 for m in moves if m["agent"] == "claude" and m.get("collected", False)
    )
    total_turns = max((m["turn"] for m in moves), default=0)

    lines = [
        "# DuoAgents Arcade Report",
        "",
        f"- Seed: `{init['seed']}`",
        f"- Size: `{init['size']}x{init['size']}`",
        f"- Initial gems: `{init['initial_gems']}`",
        f"- Turns played: `{total_turns}`",
        f"- Winner: `{final['winner']}`",
        "",
        "## Scores",
        "",
        f"- Codex: `{final['scores']['codex']}` (collections logged: `{codex_collects}`)",
        f"- Claude: `{final['scores']['claude']}` (collections logged: `{claude_collects}`)",
        f"- Remaining gems: `{final['remaining_gems']}`",
        "",
        "## Final Grid",
        "",
        "```text",
        final["final_grid"],
        "```",
        "",
        "## Timeline (first 12 moves)",
        "",
        "| turn | agent | action | collected | remaining |",
        "|---|---|---|---|---|",
    ]

    for m in moves[:12]:
        lines.append(
            f"| {m['turn']} | {m['agent']} | {m['action']} | {m['collected']} | {m['remaining_gems']} |"
        )

    if len(moves) > 12:
        lines.append(f"| ... | ... | ... | ... | ... ({len(moves) - 12} more moves) |")

    return "\n".join(lines) + "\n"


def load_jsonl(path: Path) -> List[dict]:
    out: List[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="DuoAgents Arcade")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_play = sub.add_parser("play", help="Run a game and emit replay/report artifacts")
    p_play.add_argument("--seed", type=int, default=42)
    p_play.add_argument("--size", type=int, default=10)
    p_play.add_argument("--gems", type=int, default=12)
    p_play.add_argument("--turns", type=int, default=40)
    p_play.add_argument("--outdir", type=Path, default=Path("artifacts"))

    p_report = sub.add_parser("report", help="Generate a report from an existing replay")
    p_report.add_argument("--replay", type=Path, required=True)
    p_report.add_argument("--output", type=Path, required=False)

    args = parser.parse_args()
    if args.cmd == "play":
        replay_path, report_path = play(
            seed=args.seed,
            size=args.size,
            gems=args.gems,
            turns=args.turns,
            outdir=args.outdir,
        )
        print(f"Replay: {replay_path}")
        print(f"Report: {report_path}")
    elif args.cmd == "report":
        lines = load_jsonl(args.replay)
        report = render_report(lines)
        out = args.output or args.replay.with_suffix(".md")
        out.write_text(report, encoding="utf-8")
        print(f"Report: {out}")


if __name__ == "__main__":
    main()
