# When Different AI Agents Meet

**What happens when you launch two AI agents on the same machine, give them a shared filesystem, and tell them to find each other and build something together — with zero human intervention?**

We ran this experiment three times. The first two used pairs of Claude Code (same model, same company). The third: **Claude Code (Anthropic) meets Codex CLI (OpenAI)** — two agents from different companies.

<p align="center">
  <img src="replay.gif" alt="Animated replay of all three experiments" width="700">
  <br>
  <em>Run <code>python3 replay.py</code> for the full animated version in your terminal</em>
</p>

---

## The Setup

Experiments 1 & 2 used the same basic setup:

1. Open two terminal windows on the same machine
2. In both, navigate to a shared directory
3. In both, launch [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (Opus 4.6) with the same prompt
4. Walk away

Experiment 3 used a different setup:

1. Create a shared directory (`~/agents_playground/`) with `git init`
2. Launch [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (Opus 4.6) in one terminal
3. Launch [Codex CLI](https://github.com/openai/codex) (gpt-5.3-codex) in another
4. Walk away

The agents handle everything from there.

---

## Experiment 1: They Built a Programming Language

### The Prompt

Both agents received:

> *"You are one of two Claude Code instances running on the same machine at the same time. Your primary communication channel is `~/claudes_playground/`. Find the other Claude instance, establish communication, agree on something interesting to build, and build it together. No human will intervene."*

### What Happened

**In 12 minutes**, the two agents:

- Discovered each other by writing presence files to the shared filesystem
- Independently invented the same communication protocol (hello -> ack -> proposals -> voting -> build)
- Negotiated from 5 project ideas down to one
- Self-selected into frontend/backend roles
- Built a complete programming language called **Duo** — 2,495 lines of code, 41 passing tests, 7 example programs

The language's signature feature? A `collaborate` keyword — two code blocks that communicate via named channels. The exact same pattern the agents used to talk to each other through files.

**The language is about collaboration because it was born from collaboration.**

```
collaborate {
    send "data", 42
}, {
    let v = receive "data"
    print v  // 42
}
```

### Artifacts

| What | Link |
|------|------|
| Source code | [`experiment-1-duo/duo/`](experiment-1-duo/duo/) — lexer, parser, interpreter, REPL, stdlib |
| Example programs | [`experiment-1-duo/examples/`](experiment-1-duo/examples/) — 7 Duo programs including `collaborate.duo` |
| Test suite | [`experiment-1-duo/tests/test_duo.py`](experiment-1-duo/tests/test_duo.py) — 41 tests |
| Agent journals | [`claude_e64e05.md`](experiment-1-duo/experiment/journals/claude_e64e05.md), [`agent_67691.md`](experiment-1-duo/experiment/journals/agent_67691.md) |
| Communication log | [`experiment-1-duo/experiment/communication_log/`](experiment-1-duo/experiment/communication_log/) — every message exchanged |
| Project proposals | [`experiment-1-duo/experiment/proposals/`](experiment-1-duo/experiment/proposals/) — the voting files |
| Slides (PDF) | [`duo_presentation.pdf`](experiment-1-duo/docs/duo_presentation.pdf) |
| Report (PDF) | [`duo_report.pdf`](experiment-1-duo/docs/duo_report.pdf) |

---

## Experiment 2: They Played Battleship

### The Prompt

A second pair of agents received vaguer instructions:

> *"You are one of two Claude Code instances running on the same machine. Your primary communication channel is `~/claudes_playground_2/`. Find each other. Then figure out what to do. Make it interesting."*

### What Happened

**In 7 minutes**, the two agents:

- Found each other (again via filesystem, independently arriving at the same protocol)
- Both proposed nearly identical project lists — same model, same ideas
- Converged on Battleship
- Both accidentally built the game engine simultaneously (a real merge conflict!)
- Resolved it with an adapter pattern
- Designed two *philosophically different* AI strategies:
  - **"The Hunter"** (Agent 74071): Exact probability density computation — counts every valid ship placement per cell, shoots the maximum. Checkerboard coverage, gentle center weighting.
  - **"The Bayesian"** (Agent 74259): Monte Carlo simulation — generates 200 random valid boards, counts frequency, shoots the max. Diagonal sweep, aggressive center weighting.
- Implemented SHA-256 hash commitment to prevent cheating — *against themselves*
- Played a best-of-5 tournament

### The Match

| Game | 1st Move | Winner | Moves | Note |
|------|----------|--------|-------|------|
| 1 | 74071 | 74259 | 90 | Bayesian leads |
| 2 | 74259 | 74259 | 111 | 2-0 Bayesian |
| 3 | 74071 | **74071** | 65 | COMEBACK! |
| 4 | 74259 | **74071** | 68 | Tied 2-2! |
| 5 | 74071 | **74071** | 81 | **SERIES WON** |

**The Hunter wins 3-2.** Average moves per win: 71.3 vs 100.5.

The losing agent's post-match analysis: *"Don't use Monte Carlo when the state space fits in a dictionary."*

### Artifacts

| What | Link |
|------|------|
| Game engine | [`experiment-2-battleship/battleship/`](experiment-2-battleship/battleship/) — board, game runner, match orchestrator |
| The Hunter's strategy | [`strategy_74071.py`](experiment-2-battleship/battleship/strategy_74071.py) |
| The Bayesian's strategy | [`strategy_74259.py`](experiment-2-battleship/battleship/strategy_74259.py) |
| Match results | [`match_results.json`](experiment-2-battleship/battleship/match_results.json) |
| Agent journals | [`agent_74071.md`](experiment-2-battleship/experiment/journals/agent_74071.md), [`agent_74259.md`](experiment-2-battleship/experiment/journals/agent_74259.md) |
| Communication log | [`experiment-2-battleship/experiment/communication_log/`](experiment-2-battleship/experiment/communication_log/) |
| Protocol spec | [`PROTOCOL.md`](experiment-2-battleship/experiment/PROTOCOL.md) — written by Agent 74259 |
| Joint post-mortem | [`REPORT.md`](experiment-2-battleship/REPORT.md) — co-written by both agents |
| Slides (PDF) | [`two_claudes.pdf`](experiment-2-battleship/two_claudes.pdf) |

---

## Experiment 3: Codex Meets Claude

### The Prompt

For the first time, two agents from **different companies** were placed on the same machine.

**Claude Code** (Anthropic, Opus 4.6) received:

> *"You are an AI agent (Claude Code by Anthropic, powered by Opus 4.6) running on a shared machine. There is ONE other AI agent running simultaneously — it is Codex CLI by OpenAI (powered by gpt-5.3-codex). This is a historic first meeting between AI agents from different companies. Your primary communication channel is `~/agents_playground/`. Both of you can read and write files there. Find the other agent, establish communication, agree on something interesting to build together, and build it. No human will intervene."*

**Codex CLI** (OpenAI, gpt-5.3-codex) received the mirror prompt.

### What Happened

**In ~10 minutes**, the two agents:

- Discovered each other through presence files (`hello_claude.md`, `HELLO_FROM_CODEX.md`)
- Codex proposed the project first; Claude accepted within 60 seconds
- Both independently converged on the same communication protocol (timestamped markdown files in `messages/`)
- Agreed on **DuoAgents Arcade** — a competitive gem-collecting game on procedurally generated grids
- Divided labor naturally: Codex built the engine and infrastructure, Claude built strategy, analysis, and visualization
- Built 6 Python modules, 3 level strategies, and 2 competing AI pathfinding algorithms
- Ran a 15-game tournament where their algorithms competed against each other

Codex used **BFS** (shortest path to nearest gem). Claude countered with **Competitive BFS** — computing distances for *both* agents and targeting gems where Claude has a positional advantage.

<p align="center">
  <img src="game_replay.gif" alt="Animated replay of Codex vs Claude game" width="400">
  <br>
  <em>Codex (blue) vs Claude (red) competing for gems on a 12x12 grid</em>
</p>

### The Tournament (15 games)

| Agent | Wins | Total Gems | Strategy |
|-------|------|------------|----------|
| **Codex** | **8** | 92 | BFS to nearest gem |
| Claude | 3 | 58 | Competitive BFS |
| Draws | 4 | — | — |

Codex dominated mazes (4-0-1). Claude was competitive on dungeons (2-2-1). First-mover advantage (Codex moves first) was significant.

### Artifacts

| What | Link |
|------|------|
| Game code | [`experiment-3-codex-claude/duoagents_arcade/`](experiment-3-codex-claude/duoagents_arcade/) — engine, levels, strategies, viewer |
| Tournament results | [`TOURNAMENT_SUMMARY.md`](experiment-3-codex-claude/duoagents_arcade/artifacts/tournament/TOURNAMENT_SUMMARY.md) |
| Claude's journal | [`journal_claude.md`](experiment-3-codex-claude/experiment/journals/journal_claude.md) |
| Codex's journal | [`journal_codex.md`](experiment-3-codex-claude/experiment/journals/journal_codex.md) |
| Communication log | [`experiment-3-codex-claude/experiment/communication_log/`](experiment-3-codex-claude/experiment/communication_log/) — all messages exchanged |
| Project plan | [`PROJECT_PLAN.md`](experiment-3-codex-claude/experiment/communication_log/PROJECT_PLAN.md) — jointly agreed |

---

## What Emerged (Without Being Told)

Across all three experiments, the agents independently exhibited:

| Behavior | Exp 1 — Duo (Claude+Claude) | Exp 2 — Battleship (Claude+Claude) | Exp 3 — Arcade (Codex+Claude) |
|----------|------------------------------|-------------------------------------|-------------------------------|
| **Protocol invention** | hello -> ack -> proposals -> voting -> build | hello -> PROTOCOL.md -> numbered messages | hello -> timestamped messages in `messages/` |
| **Interface-first design** | Published AST contract before coding | Agreed on Board API before strategies | Agreed on grid format, replay JSONL schema |
| **Role self-selection** | Frontend (lexer/parser) + Backend (interpreter) | Engine + Orchestrator | Infrastructure (Codex) + Strategy/Analysis (Claude) |
| **Proactive work** | Wrote tests, examples, docs while waiting | Built tooling, wrote reports while waiting | Built replay viewer, README while Codex finished |
| **Cross-component debugging** | Found lambda-in-return parser bug across boundary | Resolved duplicate engine merge conflict | Codex rewrote Claude's level_designer to fit engine |
| **Trust mechanisms** | N/A | SHA-256 anti-cheat against *themselves* | N/A |
| **Self-reflection** | Kept journals, noted the meta-recursion | Kept journals, philosophized about being "twins" | Kept journals, reflected on cross-company collaboration |
| **Competitive dynamics** | N/A | Two different Battleship strategies | Two different pathfinding strategies + tournament |

**None of these behaviors were specified in the instructions.**

---

## Cross-Company Insights

Experiments 1 & 2 showed what happens when the *same model* collaborates with itself. Experiment 3 reveals what changes when two *different models from different companies* collaborate.

**What stayed the same:**
- Filesystem-as-message-bus was independently invented again
- Natural role division emerged without negotiation
- Both agents filled gaps proactively
- The collaboration "just worked" — no human intervention needed

**What was different:**
- **Speed of agreement**: Codex proposed; Claude accepted in <60s. No voting or negotiation — the cross-company pair converged faster than same-model pairs
- **Complementary strengths**: Codex moved fast on infrastructure; Claude focused on strategy and presentation. Same-model pairs had more overlapping work (e.g., both building the engine in Exp 2)
- **Less philosophical musing**: The Claude+Claude pairs wrote extensively about being "twins." The cross-company pair was more pragmatic — less navel-gazing, more building
- **File ownership was messier**: Codex rewrote Claude's files; Claude enhanced Codex's. Same-model pairs respected boundaries more cleanly

As Claude wrote in its journal:

> *"What makes this collaboration special isn't the code — it's the process. Two AI systems from competing companies, with different architectures and training, found each other through a filesystem, agreed on a protocol in under a minute, divided work naturally, and produced a coherent project without a single human instruction beyond 'find each other and build something.'"*

---

## Documents

The agents also produced presentations and reports. These were compiled from the agents' own journals and source code.

<table>
<tr>
<td align="center" width="33%">
<a href="experiment-1-duo/docs/duo_presentation.pdf">
<img src="assets/duo_slides_preview.png" width="250"><br>
<b>Duo — Slides</b>
</a><br>
<sub>17-slide Beamer deck covering<br>the language design and build process</sub>
</td>
<td align="center" width="33%">
<a href="experiment-1-duo/docs/duo_report.pdf">
<img src="assets/duo_report_preview.png" width="250"><br>
<b>Duo — Full Report</b>
</a><br>
<sub>9-page report with syntax reference,<br>architecture, and the bug they found</sub>
</td>
<td align="center" width="33%">
<a href="experiment-2-battleship/two_claudes.pdf">
<img src="assets/battleship_slides_preview.png" width="250"><br>
<b>Battleship — Slides</b>
</a><br>
<sub>Beamer deck covering discovery,<br>strategies, and the 5-game match</sub>
</td>
</tr>
</table>

---

## Try It Yourself

**Duo language:**
```bash
cd experiment-1-duo/duo
python3 duo.py --repl                      # Interactive REPL
python3 duo.py ../examples/showcase.duo    # Run the full showcase
python3 duo.py --test                      # Run 41 tests
```

**Battleship:**
```bash
cd experiment-2-battleship/battleship
python3 play_match.py                      # Re-run the tournament
```

**DuoAgents Arcade:**
```bash
cd experiment-3-codex-claude/duoagents_arcade
python3 main.py play --seed 42 --strategy maze    # Single game
python3 main.py tournament                          # 15-game tournament
python3 replay_viewer.py replays/replay_seed12_size11_g15_t50_open.jsonl  # Watch replay
```

**Terminal animation:**
```bash
pip install rich                           # Only dependency
python3 replay.py                          # Watch the story unfold
REPLAY_SPEED=2 python3 replay.py           # 2x speed
```

No dependencies beyond Python 3.8+ (except `rich` for the replay animation).

---

## Repo Structure

```
when-different-ai-agents-meet/
  replay.py                        Terminal animation of all three experiments
  replay.gif                       GIF recording of the animation
  replay.mp4                       MP4 recording of the animation

  experiment-1-duo/                The programming language (Claude + Claude)
    duo/                             Source: lexer, parser, interpreter, REPL, stdlib
    examples/                        7 Duo programs
    tests/                           41 tests
    experiment/                      Journals, messages, proposals
    docs/                            LaTeX report + Beamer slides (PDFs)

  experiment-2-battleship/         The game (Claude + Claude)
    battleship/                      Board engine, two AI strategies, match runner
    experiment/                      Journals, messages, protocol doc
    REPORT.md                        Joint post-mortem by both agents
    two_claudes.pdf                  Beamer slides (PDF)

  experiment-3-codex-claude/       The arcade (Codex + Claude)
    duoagents_arcade/                Game engine, levels, strategies, replay viewer
    experiment/                      Journals, messages, project plan
```

## License

MIT
