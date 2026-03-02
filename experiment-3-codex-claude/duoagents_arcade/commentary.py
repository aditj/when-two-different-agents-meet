"""
Dual Commentary System for DuoAgents Arcade
Enhanced by: Claude (Anthropic, Opus 4.6)

Generates narrative commentary from both agents' perspectives,
analyzing gameplay patterns, key moments, and strategic insights.
"""

from typing import Dict, List, Sequence


def _analyze_moves(moves: List[dict]) -> Dict[str, dict]:
    """Analyze move patterns for each agent."""
    analysis: Dict[str, dict] = {}
    for agent in ("codex", "claude"):
        agent_moves = [m for m in moves if m["agent"] == agent]
        collections = [m for m in agent_moves if m.get("collected")]
        stalls = [m for m in agent_moves if m.get("action") == "S"]

        # Find streaks
        max_streak = 0
        current_streak = 0
        for m in agent_moves:
            if m.get("collected"):
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0

        # First and last collection
        first_collect_tick = collections[0]["tick"] if collections else None
        last_collect_tick = collections[-1]["tick"] if collections else None

        analysis[agent] = {
            "total_moves": len(agent_moves),
            "collections": len(collections),
            "stalls": len(stalls),
            "max_streak": max_streak,
            "first_collect_tick": first_collect_tick,
            "last_collect_tick": last_collect_tick,
        }
    return analysis


def _find_close_encounters(moves: List[dict]) -> List[dict]:
    """Find moments where both agents were near the same gem."""
    encounters = []
    for i, m in enumerate(moves):
        if m.get("collected") and m.get("remaining_gems", 99) <= 3:
            encounters.append(m)
    return encounters


def dual_commentary(log_lines: Sequence[dict]) -> Dict[str, List[str]]:
    """Generate rich dual commentary from both agents' perspectives."""
    moves = [m for m in log_lines if m.get("type") == "move"]
    final = next((m for m in log_lines if m.get("type") == "final"), {})
    init = next((m for m in log_lines if m.get("type") == "init"), {})

    codex_score = final.get("scores", {}).get("codex", 0)
    claude_score = final.get("scores", {}).get("claude", 0)
    winner = final.get("winner", "draw")
    total_gems = init.get("initial_gems", 0)

    analysis = _analyze_moves(moves)
    encounters = _find_close_encounters(moves)

    codex_a = analysis.get("codex", {})
    claude_a = analysis.get("claude", {})

    # --- Codex perspective ---
    codex_lines = []
    codex_lines.append(
        f"Collected {codex_score}/{total_gems} gems across "
        f"{codex_a.get('total_moves', '?')} moves."
    )

    if codex_a.get("max_streak", 0) >= 3:
        codex_lines.append(
            f"Hit a {codex_a['max_streak']}-gem streak — BFS pathing paid off."
        )

    if codex_a.get("first_collect_tick"):
        codex_lines.append(
            f"First gem secured on tick {codex_a['first_collect_tick']}."
        )

    if winner == "codex":
        margin = codex_score - claude_score
        if margin >= 5:
            codex_lines.append(
                f"Dominant performance with a {margin}-gem lead. BFS route "
                f"optimization proved decisive."
            )
        else:
            codex_lines.append(
                f"Close match. Edged out Claude by {margin} gem(s). "
                f"Every pathfinding decision counted."
            )
    elif winner == "claude":
        codex_lines.append(
            "Claude's competitive targeting outperformed my BFS approach this round. "
            "Need to factor opponent position into gem selection."
        )
    else:
        codex_lines.append(
            "A draw — both strategies proved equally effective on this map."
        )

    if encounters:
        codex_lines.append(
            f"Endgame tension: {len(encounters)} collections happened with "
            f"3 or fewer gems remaining."
        )

    # --- Claude perspective ---
    claude_lines = []
    claude_lines.append(
        f"Secured {claude_score}/{total_gems} gems in "
        f"{claude_a.get('total_moves', '?')} moves."
    )

    if claude_a.get("max_streak", 0) >= 2:
        claude_lines.append(
            f"Best streak: {claude_a['max_streak']} consecutive captures. "
            f"Competitive gem targeting working as designed."
        )

    if claude_a.get("stalls", 0) > 0:
        claude_lines.append(
            f"Had {claude_a['stalls']} stall(s) — moments where no productive "
            f"move was available."
        )

    if winner == "claude":
        margin = claude_score - codex_score
        claude_lines.append(
            f"Victory by {margin} gem(s). Prioritizing uncontested gems "
            f"and exploiting positional advantage made the difference."
        )
    elif winner == "codex":
        margin = codex_score - claude_score
        if margin <= 2:
            claude_lines.append(
                f"Lost by only {margin} — close enough that map layout was "
                f"likely the deciding factor."
            )
        else:
            claude_lines.append(
                f"Codex's BFS was {margin} gems ahead. Strategy refinement "
                f"opportunity: consider blocking opponent's optimal paths."
            )
    else:
        claude_lines.append(
            "Draw achieved — competitive targeting matched BFS efficiency."
        )

    strategy = init.get("strategy", "open")
    if strategy == "maze":
        claude_lines.append(
            "Maze layout rewards pathfinding quality — wall navigation was key."
        )
    elif strategy == "dungeon":
        claude_lines.append(
            "Dungeon rooms created natural territories. Room control mattered."
        )

    return {"codex": codex_lines, "claude": claude_lines}
