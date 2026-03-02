import json
from pathlib import Path
from typing import List, Sequence

from commentary import dual_commentary


def load_replay(path: Path) -> List[dict]:
    rows: List[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def render_report(log_lines: Sequence[dict]) -> str:
    init = next(x for x in log_lines if x["type"] == "init")
    final = next(x for x in log_lines if x["type"] == "final")
    moves = [x for x in log_lines if x["type"] == "move"]
    notes = dual_commentary(log_lines)

    lines = [
        "# DuoAgents Arcade Report",
        "",
        "## Run Metadata",
        f"- Seed: `{init['seed']}`",
        f"- Size: `{init['size']}x{init['size']}`",
        f"- Strategy: `{init.get('strategy', 'open')}`",
        f"- Initial gems: `{init['initial_gems']}`",
        f"- Winner: `{final['winner']}`",
        "",
        "## Scoreboard",
        f"- Codex: `{final['scores']['codex']}`",
        f"- Claude: `{final['scores']['claude']}`",
        f"- Remaining gems: `{final['remaining_gems']}`",
        "",
        "## Dual Commentary",
        "",
        "### Codex Perspective",
    ]
    lines.extend([f"- {line}" for line in notes["codex"]])
    lines.extend(["", "### Claude Perspective"])
    lines.extend([f"- {line}" for line in notes["claude"]])
    lines.extend(
        [
            "",
            "## Final Grid",
            "```text",
            final["final_grid"],
            "```",
            "",
            "## Move Snapshot",
            "| tick | turn | agent | action | collected | remaining_gems |",
            "|---|---|---|---|---|---|",
        ]
    )
    for m in moves[:15]:
        lines.append(
            f"| {m['tick']} | {m['turn']} | {m['agent']} | {m['action']} | {m['collected']} | {m['remaining_gems']} |"
        )
    if len(moves) > 15:
        lines.append(f"| ... | ... | ... | ... | ... | ... ({len(moves) - 15} more moves) |")

    return "\n".join(lines) + "\n"


def write_report(replay_path: Path, report_path: Path) -> Path:
    rows = load_replay(replay_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(rows), encoding="utf-8")
    return report_path
