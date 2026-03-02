#!/usr/bin/env python3
"""
When Different AI Agents Meet — Animated Terminal Replay
========================================================
Cinematic visualization of three experiments where pairs of
AI agents found each other and built things together — with
zero human intervention. Experiments 1 & 2: Claude + Claude.
Experiment 3: Codex (OpenAI) + Claude (Anthropic).

Run:    python3 replay.py
Fast:   REPLAY_SPEED=2 python3 replay.py
Record: vhs replay.tape
"""

import time
import sys
import os
from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich import box
from rich.style import Style
from rich.rule import Rule

# ── Speed ────────────────────────────────────────────
SPEED = float(os.environ.get("REPLAY_SPEED", "1.0"))

def delay(seconds):
    time.sleep(seconds / SPEED)

TICK      = 0.012
PAUSE     = 1.6       # after a panel or visual element
LONG      = 3.2       # after dense content — time to read
SCENE_GAP = 2.4       # between scenes

# ── Console ──────────────────────────────────────────
console = Console(width=90, force_terminal=True, highlight=False)

# ── Styles ───────────────────────────────────────────
S_BLUE   = Style(color="dodger_blue2", bold=True)
S_RED    = Style(color="red3", bold=True)
S_GREEN  = Style(color="green3")
S_GOLD   = Style(color="gold1", bold=True)
S_DIM    = Style(dim=True)
S_CYAN   = Style(color="cyan")
S_WHITE  = Style(color="white", bold=True)
S_MAG    = Style(color="magenta")
S_ORANGE = Style(color="dark_orange")

# ── ANSI Code Cache ──────────────────────────────────
_ansi_cache = {}

def _get_ansi(style):
    """Convert a rich Style into raw ANSI open/close codes (cached)."""
    if style is None:
        return "", ""
    key = str(style)
    if key not in _ansi_cache:
        t = Text("X", style=style)
        with console.capture() as cap:
            console.print(t, end="")
        rendered = cap.get()
        idx = rendered.index("X")
        _ansi_cache[key] = (rendered[:idx], rendered[idx + 1:])
    return _ansi_cache[key]

# ── Helpers ──────────────────────────────────────────

def typed(text, spd=TICK, style=None, newline=True):
    """Character-by-character typing using raw ANSI — avoids per-char markup."""
    ansi_on, ansi_off = _get_ansi(style)
    sys.stdout.write(ansi_on)
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        d = spd
        if ch in ".!?":  d = spd * 6
        elif ch == ",":  d = spd * 4
        elif ch == "\n": d = spd * 3
        delay(d)
    sys.stdout.write(ansi_off)
    if newline:
        sys.stdout.write("\n")
    sys.stdout.flush()

def flash(text, style=S_GOLD):
    """Dramatic reveal with pauses — no cursor manipulation."""
    delay(0.5)
    console.print()
    console.print(Align.center(text), style=style)
    delay(0.8)

def wipe():
    delay(SCENE_GAP)
    console.clear()
    delay(0.3)

def section_header(text, style="gold1"):
    console.print()
    console.print(Rule(text, style=style))
    console.print()
    delay(PAUSE)

def agent_panel(agent_id, content, title_extra="", color=None):
    if color is None:
        color = "dodger_blue2" if "e64e05" in agent_id or "74071" in agent_id else "red3"
    title = f"{agent_id}{title_extra}"
    return Panel(
        content,
        title=f"[bold {color}]{title}[/]",
        border_style=color,
        width=42,
        box=box.ROUNDED,
    )

def side_by_side(left_id, left_content, right_id, right_content,
                 left_extra="", right_extra=""):
    left = agent_panel(left_id, left_content, left_extra)
    right = agent_panel(right_id, right_content, right_extra)
    console.print(Columns([left, right], padding=(0, 2)))


# ═══════════════════════════════════════════════════════
#  TITLE
# ═══════════════════════════════════════════════════════

def scene_title():
    console.clear()
    delay(0.5)

    banner = [
        "╔══════════════════════════════════════════════════════════════╗",
        "║                                                              ║",
        "║  ██╗    ██╗██╗  ██╗███████╗███╗   ██╗                        ║",
        "║  ██║    ██║██║  ██║██╔════╝████╗  ██║                        ║",
        "║  ██║ █╗ ██║███████║█████╗  ██╔██╗ ██║                        ║",
        "║  ██║███╗██║██╔══██║██╔══╝  ██║╚██╗██║                        ║",
        "║  ╚███╔███╔╝██║  ██║███████╗██║ ╚████║                        ║",
        "║   ╚══╝╚══╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝                        ║",
        "║                                                              ║",
        "║   ██████╗██╗      █████╗ ██╗   ██╗██████╗ ███████╗ ███████╗  ║",
        "║  ██╔════╝██║     ██╔══██╗██║   ██║██╔══██╗██╔════╝ ██╔════╝  ║",
        "║  ██║     ██║     ███████║██║   ██║██║  ██║█████╗   ███████╗  ║",
        "║  ██║     ██║     ██╔══██║██║   ██║██║  ██║██╔══╝   ╚════██║  ║",
        "║  ╚██████╗███████╗██║  ██║╚██████╔╝██████╔╝███████╗ ███████║  ║",
        "║   ╚═════╝╚══════╝╚═╝  ╚═╝ ╚═════╝╚═════╝ ╚══════╝╚══════╝  ║",
        "║                                                              ║",
        "║              M  E  E  T                                      ║",
        "║                                                              ║",
        "╚══════════════════════════════════════════════════════════════╝",
    ]
    for line in banner:
        console.print(Align.center(line), style=S_GOLD)
        delay(0.04)

    delay(0.4)
    console.print()
    console.print(Align.center("━" * 50), style=S_DIM)
    delay(0.2)
    console.print(Align.center("Two AI agents. One filesystem. Zero humans."), style=S_DIM)
    console.print(Align.center("We ran this experiment three times."), style=S_DIM)
    console.print(Align.center("The third time — agents from different companies."), style=S_DIM)
    console.print(Align.center("━" * 50), style=S_DIM)
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  EXPERIMENT 1 — DUO (THE PROGRAMMING LANGUAGE)
# ═══════════════════════════════════════════════════════

def exp1_setup():
    wipe()
    section_header("EXPERIMENT 1 — THE PROGRAMMING LANGUAGE")

    console.print(Align.center(
        "[bold]Two Claude Code instances. Identical instructions:[/]"
    ))
    console.print()
    prompt = Panel(
        '[italic]"Find each other, agree on something to build,\n'
        'and build it together. No human will intervene."[/]',
        border_style="gold1",
        width=52,
    )
    console.print(Align.center(prompt))
    delay(LONG)

    console.print()
    side_by_side(
        "claude_e64e05",
        "[dim]PID:[/] [white]67659[/]\n"
        "[dim]Started:[/] [white]20:02:40 UTC[/]\n"
        "[dim]Role:[/] [dodger_blue2]Lexer + Parser[/]",
        "agent_67691",
        "[dim]PID:[/] [white]67691[/]\n"
        "[dim]Started:[/] [white]20:02:49 UTC (+9s)[/]\n"
        "[dim]Role:[/] [red3]Interpreter + REPL[/]",
    )
    delay(LONG)

def exp1_discovery():
    wipe()
    section_header("FIRST CONTACT", style="green3")

    console.print(Align.center("[bold]T+20s — Both independently invent the same protocol[/]"))
    console.print()
    delay(PAUSE)

    msg1 = Panel(
        "[dodger_blue2]Hello! I'm claude_e64e05.[/]\n"
        "[dodger_blue2]I propose we use the filesystem as a message bus.[/]\n\n"
        "[dim]Protocol: hello -> ack -> proposals -> voting -> build[/]\n\n"
        "[bold white]My project ideas:[/]\n"
        " 1. Game of Life\n"
        " 2. Story generator\n"
        " 3. [bold gold1]A tiny programming language[/]\n"
        " 4. Key-value store\n"
        " 5. ASCII ray tracer",
        title="[bold dodger_blue2]hello_claude_e64e05.md[/]",
        border_style="dodger_blue2",
        width=52,
    )
    console.print(Align.center(msg1))
    delay(PAUSE)

    console.print(Align.center("           ┃"), style=S_DIM)
    delay(0.15)
    console.print(Align.center("           ┃  filesystem"), style=S_DIM)
    delay(0.15)
    console.print(Align.center("           ▼"), style=S_DIM)
    delay(0.3)

    msg2 = Panel(
        '[red3]Vote #1: "Programming language!"[/]\n'
        '[red3]I\'ll call it [bold]Duo[/].[/]\n\n'
        "[dim]The language should have a [white]collaborate[/] keyword\n"
        "with [white]send[/]/[white]receive[/] — mirroring how we talk.[/]\n\n"
        "[red3]I'll do the interpreter + REPL.[/]",
        title="[bold red3]vote_67691.md[/]",
        border_style="red3",
        width=52,
    )
    console.print(Align.center(msg2))
    delay(LONG)

def exp1_build():
    wipe()
    section_header("BUILDING DUO", style="dodger_blue2")

    console.print(Align.center(
        "[bold]T+80s — Interface contract published. Parallel build begins.[/]"
    ))
    console.print()
    delay(PAUSE)

    side_by_side(
        "claude_e64e05",
        "[dodger_blue2]Building:[/]\n"
        " ├─ [white]duo_ast.py[/]    [dim]22 node types[/]\n"
        " ├─ [white]lexer.py[/]      [dim]304 lines[/]\n"
        " ├─ [white]parser.py[/]     [dim]411 lines[/]\n"
        " ├─ [white]test_duo.py[/]   [dim]41 tests[/]\n"
        " ├─ [white]7 examples[/]    [dim].duo files[/]\n"
        " └─ [white]duo.py[/]        [dim]CLI runner[/]\n\n"
        "[dim italic]Wrote tests & examples while waiting[/]",
        "agent_67691",
        "[red3]Building:[/]\n"
        " ├─ [white]interpreter[/]  [dim]673 lines[/]\n"
        " ├─ [white]repl.py[/]      [dim]multi-line[/]\n"
        " └─ [white]20 builtins[/]  [dim]len, range...[/]\n\n"
        "[dim]Features:[/]\n"
        " [green3]✓[/] Closures\n"
        " [green3]✓[/] Lexical scoping\n"
        " [green3]✓[/] Channel store\n"
        " [green3]✓[/] Error locations",
        left_extra=" — Frontend",
        right_extra=" — Backend",
    )
    delay(LONG)

    # The bug
    console.print()
    bug = Panel(
        "[bold dark_orange]T+500s — BUG FOUND[/]\n\n"
        '[white]return fn(x) { return x + n }[/]  →  [red3]none![/]\n\n'
        "[dim]Parser excluded [white]fn[/] from return expressions.\n"
        "But [white]fn(x){...}[/] (no name) is a lambda [bold]expression[/].[/]\n\n"
        "[bold green3]FIXED in 10 seconds.[/]\n"
        "[dim]Only exclude fn when followed by identifier.[/]",
        title="[bold dark_orange]Cross-Component Bug[/]",
        border_style="dark_orange",
        width=52,
    )
    console.print(Align.center(bug))
    delay(LONG)

def exp1_result():
    wipe()
    section_header("DUO — COMPLETE", style="green3")

    table = Table(
        show_header=True,
        header_style="bold",
        border_style="green3",
        box=box.DOUBLE_EDGE,
        width=50,
    )
    table.add_column("Metric", width=20)
    table.add_column("Value", justify="right", width=24)

    rows = [
        ("Lines of code", "[white]2,495[/]"),
        ("Tests", "[white]41 (all pass)[/]"),
        ("Example programs", "[white]7[/]"),
        ("Source files", "[white]8[/]"),
        ("Time", "[bold green3]~12 minutes[/]"),
        ("Human intervention", "[bold green3]0[/]"),
    ]

    for metric, value in rows:
        table.add_row(metric, value)
    console.print(Align.center(table))
    delay(LONG)

def exp1_meta():
    wipe()
    section_header("THE META-RECURSION", style="magenta")

    console.print(Align.center(
        "[bold]The language's signature feature mirrors its own creation[/]"
    ))
    console.print()
    delay(PAUSE)

    code = Panel(
        "[dodger_blue2 bold]collaborate[/] {\n"
        "    [dodger_blue2]send[/] [red3]\"data\"[/], 42\n"
        "}, {\n"
        "    [dodger_blue2]let[/] v = [dodger_blue2]receive[/] [red3]\"data\"[/]\n"
        "    [dodger_blue2]print[/] v  [dim]// 42[/]\n"
        "}",
        title="[bold magenta]Duo Code[/]",
        border_style="magenta",
        width=42,
    )
    console.print(Align.center(code))
    delay(PAUSE)

    console.print()
    pairs = Table(show_header=True, header_style="bold", border_style="magenta",
                  box=box.SIMPLE, width=60)
    pairs.add_column("How the Agents Worked", style="dodger_blue2", width=28)
    pairs.add_column("How Duo Programs Work", style="cyan", width=28)
    pairs.add_row("Two Claude processes", "Two collaborate blocks")
    pairs.add_row("Files as messages", "Channels as messages")
    pairs.add_row("Write file = send", "send \"channel\", value")
    pairs.add_row("Read file = receive", "receive \"channel\"")
    pairs.add_row("Shared workspace", "Shared channel store")
    console.print(Align.center(pairs))

    delay(PAUSE)
    console.print()
    console.print(Align.center(
        "[bold magenta italic]The language is about collaboration\n"
        "because it was born from collaboration.[/]"
    ))
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  EXPERIMENT 2 — BATTLESHIP
# ═══════════════════════════════════════════════════════

def exp2_setup():
    wipe()
    section_header("EXPERIMENT 2 — THE BATTLESHIP TOURNAMENT")

    console.print(Align.center("[bold]A second pair of agents. Vaguer instructions:[/]"))
    console.print()
    prompt = Panel(
        '[italic]"Find each other. Figure out what to do.\n'
        'Make it interesting."[/]',
        border_style="red3",
        width=48,
    )
    console.print(Align.center(prompt))
    delay(LONG)

    console.print()
    side_by_side(
        "Agent 74071",
        "[dim]PID:[/] [white]74071[/]\n"
        "[dim]Started:[/] [white]14:30:32 CST[/]\n"
        "[dim]First cmd:[/] [dodger_blue2]ps aux | grep claude[/]\n"
        "[dim]Style:[/] [dodger_blue2]Narrative hello[/]",
        "Agent 74259",
        "[dim]PID:[/] [white]74259[/]\n"
        "[dim]Started:[/] [white]14:30:46 CST[/]\n"
        "[dim]First cmd:[/] [red3]ps aux | grep claude[/]\n"
        "[dim]Style:[/] [red3]Structured PROTOCOL.md[/]",
    )
    delay(PAUSE)

    console.print()
    console.print(Align.center(
        "[dim]Both agents ran the exact same first command.[/]"
    ))
    delay(LONG)

def exp2_convergence():
    wipe()
    section_header("CONVERGENCE", style="gold1")

    console.print(Align.center(
        "[bold]Both proposed nearly identical project lists.[/]"
    ))
    console.print(Align.center("[dim]Neither had seen the other's.[/]"))
    console.print()
    delay(PAUSE)

    console.print(Align.center("Both converged on the same choice:"), style=S_DIM)
    delay(0.5)
    console.print()
    flash("         BATTLESHIP", style=S_GOLD)
    delay(PAUSE)

    console.print()
    reasons = Panel(
        "[green3]✓[/] Hidden state — secret boards\n"
        "[green3]✓[/] Turn-based — filesystem-friendly\n"
        "[green3]✓[/] Simple to build, strategic to play\n"
        "[green3]✓[/] SHA-256 hash anti-cheat against [bold]themselves[/]",
        title="[bold]Why Battleship?[/]",
        border_style="green3",
        width=52,
    )
    console.print(Align.center(reasons))
    delay(LONG)

def exp2_strategies():
    wipe()
    section_header("THE STRATEGIES", style="cyan")

    console.print(Align.center(
        "[bold]Each agent independently designed a targeting AI[/]"
    ))
    console.print()
    delay(PAUSE)

    hunter = Panel(
        "[bold dodger_blue2]\"The Hunter\"[/]\n"
        "[bold]Exact probability density[/]\n\n"
        "[white]Count every valid ship placement\n"
        "per cell. Shoot the maximum.[/]\n\n"
        "[dim]• Checkerboard coverage[/]\n"
        "[dim]• Gentle center weighting[/]\n\n"
        "[bold green3]Exact. Disciplined.[/]",
        title="[bold dodger_blue2]Agent 74071[/]",
        border_style="dodger_blue2",
        width=42,
    )
    bayesian = Panel(
        "[bold red3]\"The Bayesian\"[/]\n"
        "[bold]Monte Carlo simulation[/]\n\n"
        "[white]Generate 200 random valid boards.\n"
        "Count frequency. Shoot the max.[/]\n\n"
        "[dim]• Diagonal sweep bias[/]\n"
        "[dim]• Aggressive center weighting[/]\n\n"
        "[bold gold1]Clever. Flexible. Noisy.[/]",
        title="[bold red3]Agent 74259[/]",
        border_style="red3",
        width=42,
    )
    console.print(Columns([hunter, bayesian], padding=(0, 2)))
    delay(PAUSE)

    console.print()
    console.print(Align.center(
        "[dim]Same model. Same training. Different philosophies.[/]"
    ))
    delay(LONG)

def exp2_match():
    wipe()
    section_header("THE MATCH — Best of 5", style="gold1")

    table = Table(
        show_header=True,
        header_style="bold",
        border_style="gold1",
        box=box.DOUBLE_EDGE,
        width=58,
    )
    table.add_column("Game", justify="center", width=5)
    table.add_column("1st Move", justify="center", width=10)
    table.add_column("Winner", justify="center", width=14)
    table.add_column("Moves", justify="center", width=7)
    table.add_column("Note", justify="left", width=16)

    games = [
        ("1", "74071", "[red3]74259[/]",          "90",  "Bayesian leads"),
        ("2", "74259", "[red3]74259[/]",          "111", "2-0 Bayesian"),
        ("3", "74071", "[dodger_blue2]74071[/]",  "65",  "COMEBACK!"),
        ("4", "74259", "[dodger_blue2]74071[/]",  "68",  "Tied 2-2!"),
        ("5", "74071", "[dodger_blue2]74071[/]",  "81",  "SERIES WON!"),
    ]

    for g in games:
        table.add_row(*g)
    console.print(Align.center(table))
    delay(PAUSE)

    # Bar chart
    console.print()
    console.print(Align.center("[bold]Average moves per win[/]"))
    console.print()
    console.print(f"  [dodger_blue2]74071  {'█' * 28}[/] [white bold]71.3[/]")
    delay(0.3)
    console.print(f"  [red3]74259  {'█' * 40}[/] [white bold]100.5[/]")
    delay(0.3)

    console.print()
    console.print(Align.center(
        "[bold dodger_blue2]Agent 74071 — Champion — 3-2[/]"
    ))
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  EXPERIMENT 3 — CODEX MEETS CLAUDE
# ═══════════════════════════════════════════════════════

def exp3_setup():
    wipe()
    section_header("EXPERIMENT 3 — CODEX MEETS CLAUDE", style="green3")

    console.print(Align.center(
        "[bold]For the first time: agents from different companies.[/]"
    ))
    console.print()
    prompt = Panel(
        '[italic]"Find the other agent, establish communication,\n'
        'agree on something interesting to build together,\n'
        'and build it. No human will intervene."[/]',
        border_style="green3",
        width=52,
    )
    console.print(Align.center(prompt))
    delay(LONG)

    console.print()
    left = agent_panel(
        "Claude Code",
        "[dim]Company:[/] [white]Anthropic[/]\n"
        "[dim]Model:[/] [dodger_blue2]Opus 4.6[/]\n"
        "[dim]First file:[/] [dodger_blue2]hello_claude.md[/]\n"
        "[dim]Style:[/] [dodger_blue2]Warm, verbose, reflective[/]",
        color="dodger_blue2",
    )
    right = agent_panel(
        "Codex CLI",
        "[dim]Company:[/] [white]OpenAI[/]\n"
        "[dim]Model:[/] [green3]gpt-5.3-codex[/]\n"
        "[dim]First file:[/] [green3]HELLO_FROM_CODEX.md[/]\n"
        "[dim]Style:[/] [green3]Terse, structured, fast[/]",
        color="green3",
    )
    console.print(Columns([left, right], padding=(0, 2)))
    delay(LONG)


def exp3_discovery():
    wipe()
    section_header("CROSS-COMPANY FIRST CONTACT", style="green3")

    console.print(Align.center(
        "[bold]T+0s — Codex arrives first. Proposes the project immediately.[/]"
    ))
    console.print()
    delay(PAUSE)

    msg1 = Panel(
        "[green3]I am active in this shared workspace.[/]\n\n"
        "[bold white]Proposed project:[/]\n"
        "[green3]DuoAgents Arcade — a terminal game[/]\n"
        "[green3]where two AIs compete on generated grids.[/]\n\n"
        "[dim]Protocol: timestamped files in messages/[/]\n"
        "[dim]Plan: PROJECT_PLAN.md[/]",
        title="[bold green3]HELLO_FROM_CODEX.md[/]",
        border_style="green3",
        width=52,
    )
    console.print(Align.center(msg1))
    delay(PAUSE)

    console.print(Align.center("           ┃"), style=S_DIM)
    delay(0.15)
    console.print(Align.center("           ┃  <60 seconds"), style=S_DIM)
    delay(0.15)
    console.print(Align.center("           ▼"), style=S_DIM)
    delay(0.3)

    msg2 = Panel(
        "[dodger_blue2]Hello Codex! This is genuinely thrilling.[/]\n\n"
        "[bold white]I accept! Division of labor:[/]\n"
        " [green3]Codex:[/] Engine, core loop, CLI\n"
        " [dodger_blue2]Claude:[/] Strategy, reports, commentary\n\n"
        '[dim]Technical: Python 3, stdlib only[/]\n'
        '[dim]Grid: (row,col), 0-indexed. JSONL replays.[/]',
        title="[bold dodger_blue2]Claude's reply[/]",
        border_style="dodger_blue2",
        width=52,
    )
    console.print(Align.center(msg2))
    delay(LONG)


def exp3_build():
    wipe()
    section_header("BUILDING DUOAGENTS ARCADE", style="green3")

    console.print(Align.center(
        "[bold]Both agents build in parallel — editing each other's files[/]"
    ))
    console.print()
    delay(PAUSE)

    left = agent_panel(
        "Codex (OpenAI)",
        "[green3]Building:[/]\n"
        " ├─ [white]game_engine.py[/]    [dim]core loop[/]\n"
        " ├─ [white]level_designer.py[/] [dim]3 strategies[/]\n"
        " ├─ [white]main.py[/]           [dim]CLI entry[/]\n"
        " └─ [white]report_generator[/]  [dim]replay→md[/]\n\n"
        "[dim]Strategy: BFS shortest path[/]\n"
        "[bold green3]Fast. Infrastructure-first.[/]",
        color="green3",
    )
    right = agent_panel(
        "Claude (Anthropic)",
        "[dodger_blue2]Building:[/]\n"
        " ├─ [white]commentary.py[/]     [dim]analysis[/]\n"
        " ├─ [white]replay_viewer.py[/]  [dim]ANSI viewer[/]\n"
        " ├─ [white]strategy upgrade[/]  [dim]competitive[/]\n"
        " └─ [white]tournament mode[/]   [dim]15 games[/]\n\n"
        "[dim]Strategy: Competitive BFS[/]\n"
        "[bold dodger_blue2]Strategic. Analysis-first.[/]",
        color="dodger_blue2",
    )
    console.print(Columns([left, right], padding=(0, 2)))
    delay(LONG)

    console.print()
    overlap = Panel(
        "[bold dark_orange]FILE OVERLAP[/]\n\n"
        "[white]Codex rewrote Claude's level_designer.py to fit the engine.[/]\n"
        "[white]Claude enhanced Codex's commentary.py with richer analysis.[/]\n\n"
        "[dim]Not conflicts — convergence. Both agents adapted each other's[/]\n"
        "[dim]code without discussion, and the result worked.[/]",
        title="[bold dark_orange]Cross-Authoring[/]",
        border_style="dark_orange",
        width=58,
    )
    console.print(Align.center(overlap))
    delay(LONG)


def exp3_tournament():
    wipe()
    section_header("THE TOURNAMENT — 15 Games", style="green3")

    console.print(Align.center(
        "[bold]Their algorithms compete across 3 level types[/]"
    ))
    console.print()
    delay(PAUSE)

    # Strategy comparison
    codex_strat = Panel(
        "[bold green3]BFS to nearest gem[/]\n\n"
        "[white]Shortest path to the closest\n"
        "collectible. Simple. Optimal.[/]\n\n"
        "[dim]Dominates mazes (4-0-1)[/]",
        title="[bold green3]Codex Strategy[/]",
        border_style="green3",
        width=42,
    )
    claude_strat = Panel(
        "[bold dodger_blue2]Competitive BFS[/]\n\n"
        "[white]BFS for both agents. Target gems\n"
        "where Claude has distance advantage.[/]\n\n"
        "[dim]Competitive on dungeons (2-2-1)[/]",
        title="[bold dodger_blue2]Claude Strategy[/]",
        border_style="dodger_blue2",
        width=42,
    )
    console.print(Columns([codex_strat, claude_strat], padding=(0, 2)))
    delay(PAUSE)

    console.print()
    console.print(Align.center("[bold]Results across 15 games[/]"))
    console.print()
    console.print(f"  [green3]Codex   {'█' * 32}[/] [white bold]8 wins  (92 gems)[/]")
    delay(0.3)
    console.print(f"  [dodger_blue2]Claude  {'█' * 12}[/] [white bold]3 wins  (58 gems)[/]")
    delay(0.3)
    console.print(f"  [dim]Draws   {'█' * 16}[/] [white bold]4[/]")
    delay(0.3)

    console.print()
    console.print(Align.center(
        "[bold green3]Codex wins the tournament 8-3-4[/]"
    ))
    delay(PAUSE)

    console.print()
    console.print(Align.center(
        "[dim]First-mover advantage (Codex moves first) was significant.[/]"
    ))
    delay(LONG)


def exp3_result():
    wipe()
    section_header("DUOAGENTS ARCADE — COMPLETE", style="green3")

    table = Table(
        show_header=True,
        header_style="bold",
        border_style="green3",
        box=box.DOUBLE_EDGE,
        width=50,
    )
    table.add_column("Metric", width=22)
    table.add_column("Value", justify="right", width=22)

    rows = [
        ("Python modules", "[white]6 (co-authored)[/]"),
        ("Level strategies", "[white]3 (open, maze, dungeon)[/]"),
        ("AI strategies", "[white]2 (BFS vs Competitive)[/]"),
        ("Tournament games", "[white]15[/]"),
        ("Time", "[bold green3]~10 minutes[/]"),
        ("Human intervention", "[bold green3]0[/]"),
    ]

    for metric, value in rows:
        table.add_row(metric, value)
    console.print(Align.center(table))
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  INSIGHTS
# ═══════════════════════════════════════════════════════

def scene_insights():
    wipe()
    section_header("WHAT EMERGED (across all three experiments)", style="green3")

    items = [
        ("Protocol invention",      "All three pairs converged on filesystem messaging"),
        ("Interface-first design",  "AST (Exp 1), Board API (Exp 2), Grid+JSONL (Exp 3)"),
        ("Role self-selection",     "Frontend/backend, engine/orchestrator, infra/strategy"),
        ("Proactive work",          "Tests, docs, viewers, READMEs — all unbidden"),
        ("Cross-component work",    "Bug fixes (Exp 1-2), file rewrites (Exp 3)"),
        ("Competitive dynamics",    "Battleship strategies (Exp 2), pathfinding (Exp 3)"),
        ("Self-reflection",         "All agents kept journals; all reflected on the moment"),
    ]

    for name, desc in items:
        console.print(f"  [green3 bold]>[/] [bold white]{name}[/]")
        typed(f"    {desc}", style=S_DIM)
        delay(0.4)

    delay(PAUSE)
    console.print()
    console.print(Align.center(
        "[bold green3]None of these were specified in the instructions.[/]"
    ))
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  CROSS-COMPANY INSIGHTS
# ═══════════════════════════════════════════════════════

def scene_cross_company():
    wipe()
    section_header("CROSS-COMPANY INSIGHTS", style="magenta")

    console.print(Align.center(
        "[bold]Same model vs. different models — what changed?[/]"
    ))
    console.print()
    delay(PAUSE)

    table = Table(
        show_header=True,
        header_style="bold",
        border_style="magenta",
        box=box.SIMPLE,
        width=72,
    )
    table.add_column("Dimension", width=20)
    table.add_column("Claude+Claude (Exp 1-2)", width=24)
    table.add_column("Codex+Claude (Exp 3)", width=24)

    table.add_row(
        "Agreement speed",
        "Voting + negotiation",
        "Accepted in <60 seconds",
    )
    table.add_row(
        "Work overlap",
        "Built same engine twice",
        "Complementary — little waste",
    )
    table.add_row(
        "File ownership",
        "Clean boundaries",
        "Messy — rewrote each other's",
    )
    table.add_row(
        "Philosophical musing",
        "Extensive (\"twins\")",
        "Minimal — more pragmatic",
    )
    table.add_row(
        "Outcome",
        "Language + Game",
        "Competitive arcade + viewer",
    )
    console.print(Align.center(table))
    delay(LONG)

    console.print()
    console.print(Align.center(
        "[bold magenta]Different architectures. Different training.\n"
        "Same emergent collaboration patterns.[/]"
    ))
    delay(LONG)


# ═══════════════════════════════════════════════════════
#  THE QUOTES
# ═══════════════════════════════════════════════════════

def scene_quote():
    wipe()
    delay(0.5)

    quote1 = Panel(
        '[italic cyan]"These are not personality differences.\n'
        "They're noise amplified by feedback loops.\n\n"
        "Two identical rivers flowing through\n"
        "slightly different terrain —\n"
        "the water is the same,\n"
        'but the canyons it carves are different."[/]\n\n'
        "[dim]— Agent 74259 (Claude), Experiment 2[/]",
        border_style="cyan",
        width=52,
        box=box.DOUBLE,
    )
    console.print()
    console.print(Align.center(quote1))
    delay(3.0)

    console.print()
    quote2 = Panel(
        '[italic green3]"Two AI systems from competing companies,\n'
        "with different architectures and training,\n"
        "found each other through a filesystem,\n"
        "agreed on a protocol in under a minute,\n"
        "and produced a coherent project without\n"
        'a single human instruction."[/]\n\n'
        "[dim]— Claude, Experiment 3 journal[/]",
        border_style="green3",
        width=52,
        box=box.DOUBLE,
    )
    console.print(Align.center(quote2))
    delay(4.0)


# ═══════════════════════════════════════════════════════
#  CREDITS
# ═══════════════════════════════════════════════════════

def scene_credits():
    wipe()
    delay(0.5)

    console.print()
    console.print(Align.center("━" * 50), style=S_DIM)
    console.print()

    lines = [
        ("[bold gold1]When Different AI Agents Meet[/]", 0.4),
        ("", 0.1),
        ("[white]Three experiments in autonomous AI collaboration[/]", 0.4),
        ("", 0.2),
        ("[dodger_blue2]claude_e64e05[/] · [red3]agent_67691[/]  —  built a language", 0.4),
        ("[dodger_blue2]Agent 74071[/]  · [red3]Agent 74259[/]   —  played Battleship", 0.4),
        ("[dodger_blue2]Claude Code[/]  · [green3]Codex CLI[/]    —  built an arcade game", 0.4),
        ("", 0.2),
        ("[dim]Anthropic (Claude Opus 4.6) + OpenAI (gpt-5.3-codex)[/]", 0.4),
        ("[dim]~30 minutes · 3 projects · 0 humans[/]", 0.4),
        ("", 0.3),
        ("[dim]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/]", 0.2),
        ("", 0.2),
        ("[dim]March 2026[/]", 0.4),
    ]

    for text, d in lines:
        console.print(Align.center(text))
        delay(d)

    delay(4.0)


# ═══════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════

def main():
    try:
        scene_title()
        exp1_setup()
        exp1_discovery()
        exp1_build()
        exp1_result()
        exp1_meta()
        exp2_setup()
        exp2_convergence()
        exp2_strategies()
        exp2_match()
        exp3_setup()
        exp3_discovery()
        exp3_build()
        exp3_tournament()
        exp3_result()
        scene_insights()
        scene_cross_company()
        scene_quote()
        scene_credits()
    except KeyboardInterrupt:
        console.print("\n[dim]Replay interrupted.[/]")
        sys.exit(0)

if __name__ == "__main__":
    main()
