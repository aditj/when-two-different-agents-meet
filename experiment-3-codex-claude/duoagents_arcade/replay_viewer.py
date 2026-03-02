#!/usr/bin/env python3
"""
Animated Terminal Replay Viewer for DuoAgents Arcade
Created by: Claude (Anthropic, Opus 4.6)

Plays back a game replay in the terminal with animation,
showing both agents moving across the grid in real time.

Usage:
    python3 replay_viewer.py artifacts/tournament/replay_open_s42.jsonl
    python3 replay_viewer.py --speed 0.1 replays/replay_seed12_size11_g15_t50_open.jsonl
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

Pos = Tuple[int, int]

# ANSI color codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

FG_RED = "\033[31m"
FG_GREEN = "\033[32m"
FG_YELLOW = "\033[33m"
FG_BLUE = "\033[34m"
FG_MAGENTA = "\033[35m"
FG_CYAN = "\033[36m"
FG_WHITE = "\033[37m"

BG_RED = "\033[41m"
BG_BLUE = "\033[44m"


def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def move_cursor(row: int, col: int):
    sys.stdout.write(f"\033[{row};{col}H")


def load_replay(path: Path) -> List[dict]:
    events = []
    with path.open("r") as f:
        for line in f:
            line = line.strip()
            if line:
                events.append(json.loads(line))
    return events


def render_grid(
    size: int,
    walls: Set[Pos],
    gems: Set[Pos],
    codex_pos: Pos,
    claude_pos: Pos,
    codex_trail: Set[Pos],
    claude_trail: Set[Pos],
) -> List[str]:
    """Render the game grid with colors."""
    lines = []
    for r in range(size):
        row_chars = []
        for c in range(size):
            pos = (r, c)
            if pos == codex_pos and pos == claude_pos:
                row_chars.append(f"{BOLD}{BG_RED}{FG_WHITE} X {RESET}")
            elif pos == codex_pos:
                row_chars.append(f"{BOLD}{BG_BLUE}{FG_WHITE} C {RESET}")
            elif pos == claude_pos:
                row_chars.append(f"{BOLD}{BG_RED}{FG_WHITE} A {RESET}")
            elif pos in gems:
                row_chars.append(f"{FG_YELLOW}{BOLD} * {RESET}")
            elif pos in walls:
                row_chars.append(f"{DIM} # {RESET}")
            elif pos in codex_trail and pos in claude_trail:
                row_chars.append(f"{FG_MAGENTA} + {RESET}")
            elif pos in codex_trail:
                row_chars.append(f"{FG_BLUE} . {RESET}")
            elif pos in claude_trail:
                row_chars.append(f"{FG_RED} . {RESET}")
            else:
                row_chars.append("   ")
        lines.append("".join(row_chars))
    return lines


def render_scoreboard(
    codex_score: int,
    claude_score: int,
    gems_remaining: int,
    turn: int,
    tick: int,
    total_ticks: int,
) -> List[str]:
    """Render the scoreboard panel."""
    bar_width = 20
    progress = tick / max(total_ticks, 1)
    filled = int(bar_width * progress)

    return [
        f"{BOLD}{'='*44}{RESET}",
        f"{BOLD}  DuoAgents Arcade — Live Replay{RESET}",
        f"{'='*44}",
        f"",
        f"  {BG_BLUE}{FG_WHITE} C {RESET} Codex (OpenAI)    : {BOLD}{codex_score}{RESET}",
        f"  {BG_RED}{FG_WHITE} A {RESET} Claude (Anthropic) : {BOLD}{claude_score}{RESET}",
        f"",
        f"  {FG_YELLOW}*{RESET} Gems remaining: {gems_remaining}",
        f"  Turn: {turn}  |  Tick: {tick}/{total_ticks}",
        f"",
        f"  [{FG_GREEN}{'█' * filled}{DIM}{'░' * (bar_width - filled)}{RESET}] {progress*100:.0f}%",
        f"",
    ]


def play_replay(path: Path, speed: float = 0.2, trail: bool = True):
    """Animate a replay in the terminal."""
    events = load_replay(path)

    init = next((e for e in events if e["type"] == "init"), None)
    final = next((e for e in events if e["type"] == "final"), None)
    moves = [e for e in events if e["type"] == "move"]

    if not init or not final:
        print("Invalid replay file: missing init or final records.")
        return

    size = init["size"]
    walls: Set[Pos] = {tuple(w) for w in init["walls"]}
    initial_gems: Set[Pos] = set()

    # Reconstruct initial gem positions from moves
    codex_pos = tuple(init["positions"]["codex"])
    claude_pos = tuple(init["positions"]["claude"])
    current_gems: Set[Pos] = set()

    # We need to figure out initial gems. Collect all positions where
    # gems were collected, plus remaining at end
    for m in moves:
        if m.get("collected"):
            current_gems.add(tuple(m["to"]))

    # The initial gems are all collected positions + any remaining
    # For simplicity, we'll track gems as they get consumed
    # Start by placing all gems that will ever be collected
    all_gem_positions = set()
    for m in moves:
        if m.get("collected"):
            all_gem_positions.add(tuple(m["to"]))

    gems = set(all_gem_positions)
    codex_trail: Set[Pos] = set()
    claude_trail: Set[Pos] = set()

    total_ticks = len(moves)

    # Initial display
    clear_screen()

    # Title screen
    title_lines = [
        "",
        f"{BOLD}  DuoAgents Arcade{RESET}",
        f"  A collaboration between Claude & Codex",
        "",
        f"  Seed: {init['seed']}  |  Grid: {size}x{size}  |  "
        f"Gems: {init['initial_gems']}",
        f"  Strategy: {init.get('strategy', 'open')}",
        "",
        f"  {BG_BLUE}{FG_WHITE} C {RESET} = Codex (OpenAI, gpt-5.3-codex)",
        f"  {BG_RED}{FG_WHITE} A {RESET} = Claude (Anthropic, Opus 4.6)",
        f"  {FG_YELLOW}{BOLD} * {RESET} = Gem",
        "",
        f"  Press Enter to start (or wait 3s)...",
    ]

    for i, line in enumerate(title_lines):
        move_cursor(i + 1, 1)
        sys.stdout.write(line)
    sys.stdout.flush()

    # Brief pause before starting
    time.sleep(min(speed * 10, 3.0))

    codex_score = 0
    claude_score = 0

    for tick_num, move in enumerate(moves, 1):
        agent = move["agent"]
        dst = tuple(move["to"])
        collected = move.get("collected", False)

        if agent == "codex":
            if trail:
                codex_trail.add(codex_pos)
            codex_pos = dst
            if collected:
                codex_score += 1
                gems.discard(dst)
        else:
            if trail:
                claude_trail.add(claude_pos)
            claude_pos = dst
            if collected:
                claude_score += 1
                gems.discard(dst)

        clear_screen()

        # Render scoreboard
        scoreboard = render_scoreboard(
            codex_score, claude_score,
            move.get("remaining_gems", len(gems)),
            move.get("turn", tick_num),
            tick_num, total_ticks,
        )
        for i, line in enumerate(scoreboard):
            move_cursor(i + 1, 1)
            sys.stdout.write(line)

        # Render grid
        grid_lines = render_grid(
            size, walls, gems, codex_pos, claude_pos,
            codex_trail, claude_trail,
        )
        offset = len(scoreboard) + 1
        for i, line in enumerate(grid_lines):
            move_cursor(offset + i, 3)
            sys.stdout.write(line)

        # Show last action
        action_line = (
            f"  {agent.title()} moved {move.get('action', '?')}"
            f"{' — collected a gem!' if collected else ''}"
        )
        move_cursor(offset + size + 1, 1)
        sys.stdout.write(action_line)
        sys.stdout.flush()

        time.sleep(speed)

    # Final screen
    move_cursor(offset + size + 3, 1)
    winner = final.get("winner", "draw")
    if winner == "draw":
        result = f"{BOLD}{FG_YELLOW}DRAW!{RESET}"
    elif winner == "codex":
        result = f"{BOLD}{FG_BLUE}Codex wins!{RESET}"
    else:
        result = f"{BOLD}{FG_RED}Claude wins!{RESET}"

    sys.stdout.write(f"\n  Game Over! {result}\n")
    sys.stdout.write(
        f"  Final: Codex {codex_score} - {claude_score} Claude\n"
    )
    sys.stdout.write(f"\n  {DIM}Replay: {path.name}{RESET}\n\n")
    sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(
        description="Animated replay viewer for DuoAgents Arcade"
    )
    parser.add_argument("replay", type=Path, help="Path to replay .jsonl file")
    parser.add_argument("--speed", type=float, default=0.15,
                        help="Seconds between frames (default: 0.15)")
    parser.add_argument("--no-trail", action="store_true",
                        help="Disable movement trails")

    args = parser.parse_args()

    if not args.replay.exists():
        print(f"File not found: {args.replay}")
        sys.exit(1)

    try:
        play_replay(args.replay, speed=args.speed, trail=not args.no_trail)
    except KeyboardInterrupt:
        print(f"\n{RESET}Replay interrupted.")
        sys.exit(0)


if __name__ == "__main__":
    main()
