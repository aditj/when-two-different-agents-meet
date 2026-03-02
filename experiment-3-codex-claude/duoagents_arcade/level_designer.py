import random
from typing import Dict, List, Set, Tuple

Pos = Tuple[int, int]


def _empty_grid(size: int) -> List[List[str]]:
    return [["." for _ in range(size)] for _ in range(size)]


def _place_rooms(grid: List[List[str]], rng: random.Random) -> None:
    size = len(grid)
    for _ in range(max(3, size // 3)):
        h = rng.randint(2, max(2, size // 4))
        w = rng.randint(2, max(2, size // 4))
        r0 = rng.randint(1, max(1, size - h - 2))
        c0 = rng.randint(1, max(1, size - w - 2))
        for r in range(r0, r0 + h):
            for c in range(c0, c0 + w):
                grid[r][c] = "."


def _carve_maze_like(grid: List[List[str]], rng: random.Random) -> None:
    size = len(grid)
    for r in range(1, size - 1):
        for c in range(1, size - 1):
            grid[r][c] = "#"
    r, c = 1, 1
    grid[r][c] = "."
    for _ in range(size * size * 3):
        dr, dc = rng.choice([(0, 2), (0, -2), (2, 0), (-2, 0)])
        nr, nc = r + dr, c + dc
        if 1 <= nr < size - 1 and 1 <= nc < size - 1:
            grid[(r + nr) // 2][(c + nc) // 2] = "."
            grid[nr][nc] = "."
            r, c = nr, nc


def _open_field(grid: List[List[str]], rng: random.Random) -> None:
    size = len(grid)
    for r in range(1, size - 1):
        for c in range(1, size - 1):
            grid[r][c] = "#" if rng.random() < 0.14 else "."


def _collect_walls(grid: List[List[str]]) -> Set[Pos]:
    walls: Set[Pos] = set()
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == "#":
                walls.add((r, c))
    return walls


def _random_empty(size: int, walls: Set[Pos], rng: random.Random) -> List[Pos]:
    cells = [(r, c) for r in range(size) for c in range(size) if (r, c) not in walls]
    rng.shuffle(cells)
    return cells


def generate_level(
    size: int,
    seed: int,
    collectibles: int,
    strategy: str = "open",
) -> Dict[str, object]:
    rng = random.Random(seed)
    grid = _empty_grid(size)
    if strategy == "maze":
        _carve_maze_like(grid, rng)
    elif strategy == "dungeon":
        for r in range(1, size - 1):
            for c in range(1, size - 1):
                grid[r][c] = "#"
        _place_rooms(grid, rng)
        for _ in range(size):
            rr = rng.randint(1, size - 2)
            for c in range(1, size - 1):
                grid[rr][c] = "."
    else:
        _open_field(grid, rng)

    walls = _collect_walls(grid)
    empties = _random_empty(size, walls, rng)
    if len(empties) < collectibles + 2:
        raise ValueError("Not enough empty cells for starts + collectibles.")

    codex_start = empties.pop()
    claude_start = empties.pop()
    gems = set(empties[:collectibles])
    return {
        "size": size,
        "seed": seed,
        "strategy": strategy,
        "walls": walls,
        "codex_start": codex_start,
        "claude_start": claude_start,
        "gems": gems,
    }
