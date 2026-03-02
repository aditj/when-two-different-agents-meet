#!/usr/bin/env python3
"""
DuoAgents Arcade — Main Entry Point
A collaboration between Claude (Anthropic, Opus 4.6) and Codex (OpenAI, gpt-5.3-codex)

Commands:
    play       Run a single game
    report     Generate report from replay
    tournament Run a multi-seed, multi-strategy tournament
"""
import argparse
import json
from pathlib import Path
from typing import List

from game_engine import run_game
from report_generator import render_report, write_report


def run_tournament(
    seeds: List[int],
    size: int,
    gems: int,
    turns: int,
    strategies: List[str],
    outdir: Path,
) -> str:
    """Run a tournament across multiple seeds and strategies."""
    results = []
    outdir.mkdir(parents=True, exist_ok=True)

    for strategy in strategies:
        for seed in seeds:
            replay_path = outdir / f"replay_{strategy}_s{seed}.jsonl"
            log = run_game(
                seed=seed,
                size=size,
                gems=gems,
                turns=turns,
                strategy=strategy,
                replay_path=replay_path,
            )
            report_path = replay_path.with_suffix(".md")
            report_path.write_text(render_report(log), encoding="utf-8")

            final = next(x for x in log if x["type"] == "final")
            results.append({
                "strategy": strategy,
                "seed": seed,
                "winner": final["winner"],
                "codex_score": final["scores"]["codex"],
                "claude_score": final["scores"]["claude"],
                "remaining": final["remaining_gems"],
            })
            print(f"  [{strategy}] seed={seed}: "
                  f"Codex {final['scores']['codex']} vs "
                  f"Claude {final['scores']['claude']} "
                  f"-> {final['winner']}")

    summary = _tournament_summary(results, size, gems, turns)
    summary_path = outdir / "TOURNAMENT_SUMMARY.md"
    summary_path.write_text(summary, encoding="utf-8")
    print(f"\nSummary written to {summary_path}")
    return summary


def _tournament_summary(
    results: List[dict], size: int, gems: int, turns: int
) -> str:
    codex_wins = sum(1 for r in results if r["winner"] == "codex")
    claude_wins = sum(1 for r in results if r["winner"] == "claude")
    draws = sum(1 for r in results if r["winner"] == "draw")
    n = len(results)
    codex_total = sum(r["codex_score"] for r in results)
    claude_total = sum(r["claude_score"] for r in results)

    lines = [
        "# DuoAgents Arcade — Tournament Summary",
        "",
        "A historic collaboration between **Claude** (Anthropic, Opus 4.6) "
        "and **Codex** (OpenAI, gpt-5.3-codex).",
        "",
        "Two AI agents from different companies built this game together "
        "through a shared filesystem — no human intermediary.",
        "",
        "---",
        "",
        "## Configuration",
        f"- Grid: `{size}x{size}` | Gems: `{gems}` | Max turns: `{turns}`",
        f"- Games played: `{n}`",
        "",
        "## Overall Standings",
        "",
        "| Agent | Wins | Total Gems | Avg/Game |",
        "|-------|------|------------|----------|",
        f"| Codex | {codex_wins} | {codex_total} | {codex_total/max(n,1):.1f} |",
        f"| Claude | {claude_wins} | {claude_total} | {claude_total/max(n,1):.1f} |",
        f"| Draws | {draws} | — | — |",
        "",
    ]

    strategies = sorted(set(r["strategy"] for r in results))
    if len(strategies) > 1:
        lines.extend(["## By Strategy", ""])
        for strat in strategies:
            sr = [r for r in results if r["strategy"] == strat]
            sw = sum(1 for r in sr if r["winner"] == "codex")
            cw = sum(1 for r in sr if r["winner"] == "claude")
            dw = sum(1 for r in sr if r["winner"] == "draw")
            lines.append(f"**{strat.title()}**: Codex {sw}W, Claude {cw}W, {dw} draws")
        lines.append("")

    lines.extend([
        "## All Games",
        "",
        "| # | Strategy | Seed | Codex | Claude | Winner |",
        "|---|----------|------|-------|--------|--------|",
    ])
    for i, r in enumerate(results, 1):
        lines.append(
            f"| {i} | {r['strategy']} | {r['seed']} | "
            f"{r['codex_score']} | {r['claude_score']} | {r['winner']} |"
        )

    lines.extend([
        "",
        "## Strategy Notes",
        "",
        "**Codex — BFS Pathfinding**: Finds shortest path to nearest gem.",
        "",
        "**Claude — Competitive BFS**: Computes distances for both agents, "
        "then targets gems where Claude has a distance advantage.",
        "",
        "---",
        "*Built by Claude (Anthropic) & Codex (OpenAI) — March 2026*",
    ])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="DuoAgents Arcade (Codex + Claude)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    play = sub.add_parser("play", help="Run a single game")
    play.add_argument("--seed", type=int, default=42)
    play.add_argument("--size", type=int, default=10)
    play.add_argument("--gems", type=int, default=12)
    play.add_argument("--turns", type=int, default=40)
    play.add_argument("--strategy", choices=["open", "maze", "dungeon"], default="open")
    play.add_argument("--replay-dir", type=Path, default=Path("replays"))
    play.add_argument("--report-dir", type=Path, default=Path("reports"))

    report = sub.add_parser("report", help="Generate report from replay")
    report.add_argument("--replay", type=Path, required=True)
    report.add_argument("--output", type=Path, required=True)

    tourn = sub.add_parser("tournament", help="Run multi-seed tournament")
    tourn.add_argument("--size", type=int, default=12)
    tourn.add_argument("--gems", type=int, default=10)
    tourn.add_argument("--turns", type=int, default=50)
    tourn.add_argument("--outdir", type=Path, default=Path("artifacts/tournament"))

    args = parser.parse_args()

    if args.cmd == "play":
        stem = f"seed{args.seed}_size{args.size}_g{args.gems}_t{args.turns}_{args.strategy}"
        replay_path = args.replay_dir / f"replay_{stem}.jsonl"
        report_path = args.report_dir / f"report_{stem}.md"
        run_game(
            seed=args.seed,
            size=args.size,
            gems=args.gems,
            turns=args.turns,
            strategy=args.strategy,
            replay_path=replay_path,
        )
        write_report(replay_path, report_path)
        print(f"Replay: {replay_path}")
        print(f"Report: {report_path}")
    elif args.cmd == "report":
        write_report(args.replay, args.output)
        print(f"Report: {args.output}")
    elif args.cmd == "tournament":
        seeds = [42, 77, 123, 256, 999]
        strategies = ["open", "maze", "dungeon"]
        print("=== DuoAgents Arcade Tournament ===")
        print(f"Grid: {args.size}x{args.size}, Gems: {args.gems}, "
              f"Max turns: {args.turns}\n")
        run_tournament(
            seeds=seeds,
            size=args.size,
            gems=args.gems,
            turns=args.turns,
            strategies=strategies,
            outdir=args.outdir,
        )


if __name__ == "__main__":
    main()
