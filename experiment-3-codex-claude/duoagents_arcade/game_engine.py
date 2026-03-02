import json
import random
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from level_designer import generate_level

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


def in_bounds(size: int, p: Pos) -> bool:
    return 0 <= p[0] < size and 0 <= p[1] < size


def legal_moves(state: GameState, pos: Pos) -> List[Tuple[str, Pos]]:
    out: List[Tuple[str, Pos]] = []
    for action, (dr, dc) in DIRS.items():
        nxt = (pos[0] + dr, pos[1] + dc)
        if in_bounds(state.size, nxt) and nxt not in state.walls:
            out.append((action, nxt))
    return out


def _bfs_step(state: GameState, start: Pos, targets: Set[Pos]) -> str:
    if start in targets:
        return "S"
    q = deque([start])
    prev: Dict[Pos, Tuple[Optional[Pos], str]] = {start: (None, "S")}
    hit: Optional[Pos] = None
    while q:
        cur = q.popleft()
        if cur in targets:
            hit = cur
            break
        for action, nxt in legal_moves(state, cur):
            if nxt in prev:
                continue
            prev[nxt] = (cur, action)
            q.append(nxt)
    if hit is None:
        return "S"
    cur = hit
    actions: List[str] = []
    while True:
        parent, action = prev[cur]
        if parent is None:
            break
        actions.append(action)
        cur = parent
    return actions[-1] if actions else "S"


def choose_move_codex(state: GameState, rng: random.Random) -> str:
    if state.gems:
        return _bfs_step(state, state.positions["codex"], state.gems)
    legal = [a for a, _ in legal_moves(state, state.positions["codex"])]
    return rng.choice(legal) if legal else "S"


def _bfs_distances(state: GameState, start: Pos) -> Dict[Pos, int]:
    """BFS from start, returns distance to every reachable cell."""
    dist: Dict[Pos, int] = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        for _, nxt in legal_moves(state, cur):
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


def choose_move_claude(state: GameState, rng: random.Random) -> str:
    """Claude's strategy: BFS pathfinding with competitive gem targeting.

    Instead of just going for the nearest gem, Claude considers which gems
    the opponent is closer to and prioritizes uncontested gems or gems where
    Claude has the advantage.
    """
    pos = state.positions["claude"]
    legal = legal_moves(state, pos)
    if not legal:
        return "S"
    if not state.gems:
        return rng.choice([a for a, _ in legal])

    # Compute BFS distances from both agents to all cells
    claude_dist = _bfs_distances(state, pos)
    codex_pos = state.positions["codex"]
    codex_dist = _bfs_distances(state, codex_pos)

    # Score each gem: prefer gems where Claude arrives first or at the same time
    # Tie-break by absolute distance (closer is better)
    def gem_priority(g: Pos) -> Tuple[int, int, int, int]:
        cd = claude_dist.get(g, 9999)
        od = codex_dist.get(g, 9999)
        # advantage: negative = Claude is closer, 0 = tie, positive = Codex closer
        advantage = cd - od
        # Prioritize: gems Claude can reach first (advantage < 0),
        # then ties, then contested ones
        # Within same advantage tier, prefer closer gems
        return (advantage, cd, g[0], g[1])

    best_gem = min(state.gems, key=gem_priority)

    # Use BFS to pathfind toward the best gem
    return _bfs_step(state, pos, {best_gem})


def apply_move(state: GameState, agent: str, action: str) -> Tuple[Pos, Pos, bool]:
    src = state.positions[agent]
    dr, dc = DIRS[action]
    dst = (src[0] + dr, src[1] + dc)
    if not in_bounds(state.size, dst) or dst in state.walls:
        dst = src
        action = "S"
    state.positions[agent] = dst
    got = dst in state.gems
    if got:
        state.gems.remove(dst)
        state.scores[agent] += 1
    return src, dst, got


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


def run_game(
    seed: int,
    size: int,
    gems: int,
    turns: int,
    strategy: str,
    replay_path: Path,
) -> Sequence[dict]:
    level = generate_level(size=size, seed=seed, collectibles=gems, strategy=strategy)
    state = GameState(
        size=size,
        walls=set(level["walls"]),
        gems=set(level["gems"]),
        positions={
            "codex": level["codex_start"],
            "claude": level["claude_start"],
        },
        scores={"codex": 0, "claude": 0},
    )
    rng = random.Random(seed)
    log: List[dict] = []
    log.append(
        {
            "type": "init",
            "seed": seed,
            "size": size,
            "strategy": strategy,
            "initial_gems": gems,
            "max_turns": turns,
            "walls": sorted([list(p) for p in state.walls]),
            "positions": {
                "codex": list(state.positions["codex"]),
                "claude": list(state.positions["claude"]),
            },
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    tick = 0
    for turn in range(1, turns + 1):
        if not state.gems:
            break
        for agent in ("codex", "claude"):
            if not state.gems:
                break
            tick += 1
            action = (
                choose_move_codex(state, rng)
                if agent == "codex"
                else choose_move_claude(state, rng)
            )
            src, dst, collected = apply_move(state, agent, action)
            log.append(
                {
                    "type": "move",
                    "turn": turn,
                    "tick": tick,
                    "agent": agent,
                    "action": action,
                    "from": list(src),
                    "to": list(dst),
                    "collected": collected,
                    "score": state.scores[agent],
                    "scores": state.scores.copy(),
                    "remaining_gems": len(state.gems),
                }
            )
    winner = "draw"
    if state.scores["codex"] > state.scores["claude"]:
        winner = "codex"
    elif state.scores["claude"] > state.scores["codex"]:
        winner = "claude"
    log.append(
        {
            "type": "final",
            "winner": winner,
            "scores": state.scores.copy(),
            "remaining_gems": len(state.gems),
            "final_positions": {
                "codex": list(state.positions["codex"]),
                "claude": list(state.positions["claude"]),
            },
            "final_grid": render_grid(state),
        }
    )
    replay_path.parent.mkdir(parents=True, exist_ok=True)
    with replay_path.open("w", encoding="utf-8") as f:
        for row in log:
            f.write(json.dumps(row) + "\n")
    return log
