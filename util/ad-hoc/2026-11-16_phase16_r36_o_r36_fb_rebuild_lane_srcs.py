# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_rebuild_lane_srcs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's brief fork (the fork of session 6d72d0f4 that drafted round 36's pre-launch pass), on ``b35c3e5e``:
write the two lane sources in round 35's two-part form. Both parts are new this round: Part 1 is round 36's pre-launch
pass (``tmp/phase16-round36/orch/fork_briefs/fb_lane{A,B}_part1.md``) and Part 2 round 35's pass
(``fb_lane{A,B}_part2.md``), each one item per line, numbered on from Part 1. Each title, first paragraph, entry
paragraph, Part heading and Part 2 preface is written here; the first paragraph's two long paths are built from
``Path.home()``, so that no home-directory path stands in a script (gate G5). Round 35's form of this tool (the
copy tool's copy, which renumbered a first build's items as Part 2) is kept as
``tmp/phase16-round36/orch/pre_hand/r36_fb_rebuild_lane_srcs.py.copied.txt``. Refuses a part whose items are not
numbered on without a gap. Writes ``fb_lane{A,B}_src.md`` in that directory. Usage, from the worktree root:
    python3 -B tmp/phase16-round36/o/r36_fb_rebuild_lane_srcs.py
"""

import re
import sys
from pathlib import Path

FB = Path("tmp/phase16-round36/orch/fork_briefs")
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"

A_TITLE = "# Lane 16P-R36A — replay and re-derivation, on the freeze `b35c3e5e`, of the two passes no lane has reviewed: round 36's pre-launch pass (replay, builder check, values, four gate runs, the slip's and the clause's evidence, record, figures), then round 35's pass (replay, the tools fork's move, the drafting and check forks and the edits after them, values, five gate runs and the size prediction, build and windows, records, lane `o`'s archive, banners, figures) (Phase 16, round 36)"
A_ENTRY = "Your entry point is **the two passes no lane has reviewed, each against its sources**: round 36's pre-launch pass (`util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py`, from `f89a60a2` to `b35c3e5e`), whose text no lane has read and no other fork checked, and round 35's pass (`util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py`, from `9645cbbc` to `f89a60a2`). For each: the spec builder and its test or check, the fills, the template assembly and the generator that wrote it, the forks that moved its tools and drafted and checked its sources, the orchestrator's later edits to those drafts, the rules that wrapped and grew its windows, the records it writes, its tools and, for round 35's, lane `o`'s archive, the archive's accounting and its banners. Show that each does what it says, and that every figure each pass introduces is true. Do Part 1 first and in full, then Part 2. Line numbers are `b35c3e5e`'s unless dated; a window's are its pass's input's (`f89a60a2`'s in Part 1, `9645cbbc`'s in Part 2), as each build printed them. Several items put to you a call an orchestrator or its fork made: judge each."
A_P1 = "## Part 1 — round 36's pre-launch pass (`f89a60a2` to `b35c3e5e`)"
A_P2 = "## Part 2 — round 35's pass (`9645cbbc` to `f89a60a2`)"
A_PRE = "Round 35's pass, its tools, its probes and its lane `o` are archived in the freeze and unchanged at `b35c3e5e`; of its six files, round 36's pre-launch pass changed four again (the ledger, h1025, the PR body draft and the probe-archive record), so compare a replay with `f89a60a2`'s copies, never `b35c3e5e`'s. Where round 35's own text cites the ledger after its `:18575` or h1025 after its `:430`, those are `f89a60a2`'s lines: add 1 (3 after the ledger's `:18609`) or 2 (3 after h1025's `:894`) to read them at `b35c3e5e`."

B_TITLE = "# Lane 16P-R36B — adversarial on round 36's pre-launch pass, which no lane has read, and on round 35's changes where they stand at `b35c3e5e`: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved; then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record (Phase 16, round 36)"
B_ENTRY = "Your entry point is **what round 36's pre-launch pass and round 35's pass now state, what has moved since the freeze, and what lands next**. Weight Part 1: no lane has read the pre-launch pass's text, no lane's finding is behind any of it, and one fork drafted, built and gated it with no other fork checking it. Take it that it is wrong somewhere, and find where. Round 35's pass changed 48 places in six files; one fork moved its tools, a second drafted its sources, the orchestrator edited them afterwards, and a third checked those edits; no lane has reviewed it either. Its owed actions are the ones a later session carries out to land Phase 16 (h1025's Remaining step 1) and to stop or restart the trio (step 2), so read each as that session will, against `main` and the primaries as they stand when you read them (the common brief's \"Since the freeze\"). Line numbers below are `b35c3e5e`'s unless dated. Several items put to you a call an orchestrator or its fork made: judge each."
B_P1 = "## Part 1 — round 36's pre-launch pass (`git diff f89a60a2 b35c3e5e`)"
B_P2 = "## Part 2 — round 35's changes (`git diff 9645cbbc f89a60a2`), where they stand"
B_PRE = "Judge each change as round 35 made it, and say what stands of it at `b35c3e5e`. Where round 35's own text cites the ledger after its `:18575` or h1025 after its `:430`, those are `f89a60a2`'s lines: add 1 (3 after the ledger's `:18609`) or 2 (3 after h1025's `:894`) to read them at `b35c3e5e`."


def first_para(lane, rounds):
    return [
        "First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at",
        f"`{WT}/reports/e2e-canopy-2026-09-02/drafts/lane16PR36_common_brief.md`,",
        "which, with this brief and the round-36 handoff it names, are the only working-tree files you may read, apart from",
        f"round 35's sources and this round's files named in it, rounds {rounds} to 34's `tmp/phase16-round{rounds}/` to",
        "`tmp/phase16-round34/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the",
        "handoffs it names. Your scratch directory, which you create, is",
        f"`{WT}/tmp/phase16-round36/lane16PR36{lane}/`.",
    ]


def items(path, start):
    lines = path.read_text(encoding="utf-8").rstrip("\n").split("\n")
    nums = [int(m.group(1)) if (m := re.match(r"^(\d+)\. \*\*", ln)) else None for ln in lines]
    if nums != list(range(start, start + len(lines))):
        sys.exit(f"{path}: its items are not numbered {start} to {start + len(lines) - 1}, one per line")
    return lines


def build(lane, title, rounds, entry, p1_head, p2_head, preface):
    part1 = items(FB / f"fb_lane{lane}_part1.md", 1)
    part2 = items(FB / f"fb_lane{lane}_part2.md", len(part1) + 1)
    out = [title, ""] + first_para(lane, rounds) + ["", entry, "", p1_head, ""] + part1 + ["", p2_head, "", preface, ""] + part2 + [""]
    (FB / f"fb_lane{lane}_src.md").write_text("\n".join(out), encoding="utf-8")
    print(f"lane {lane}: Part 1 {len(part1)} items, Part 2 {len(part2)} items ({len(part1) + 1} to {len(part1) + len(part2)}), title {len(title)} characters")


build("A", A_TITLE, 19, A_ENTRY, A_P1, A_P2, A_PRE)
build("B", B_TITLE, 25, B_ENTRY, B_P1, B_P2, B_PRE)
