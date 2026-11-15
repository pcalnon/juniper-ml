# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_fb_rebuild_lane_srcs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork, rebuild on ``9645cbbc``: write the two lane sources in round 34's two-part form. Part 1 is new
(``fb_lane{A,B}_part1.md``, one item per line); Part 2 is the first build's items (``orch/brief_build1/fb_lane{A,B}_src.md``)
renumbered after Part 1, with the exact substitutions below, each required to occur once in that part. Lane B's old
item 9 (the pre-launch conclusion on ``57ab577a``) is dropped, its matter being Part 1's item 3. In Lane A's old item 2,
whose sub-bullets must now nest under a two-digit item, the sub-bullets' indent goes from 3 to 4. Each title, entry
paragraph, Part heading and Part 2 preface is written here; each brief's first paragraph (its lines 3-9) is the first
build's. Writes ``fb_lane{A,B}_src.md`` in place; the first build's are kept in ``orch/brief_build1/``. Usage, from the
worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_rebuild_lane_srcs.py
"""

import re
import sys
from pathlib import Path

FB = Path("tmp/phase16-round35/orch/fork_briefs")
OLD = Path("tmp/phase16-round35/orch/brief_build1")

A_TITLE = "# Lane 16P-R35A — replay and re-derivation, on the freeze `9645cbbc`, of the two passes no lane has reviewed: round 35's pre-launch pass (its replay, its builder's check and spec, its values and fills, its four gate runs, the slip's evidence, its record against its sources, and its figures), then round 34's pass (its replay, its build, its two forks and the orchestrator's edits, its values and fills, its records, lane `o`'s archive, its banners and its figures) (Phase 16, round 35)"
A_ENTRY = "Your entry point is **the two passes no lane has reviewed, each against its sources**: round 35's pre-launch pass (`util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py`, from `57ab577a` to `9645cbbc`), whose text no lane has read and no other fork checked, and round 34's pass (`util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py`, from `1e5ac104` to `57ab577a`). For each: the spec builder and its test or check, the fills, the template assembly and the generator that wrote it, the forks that drafted and checked its sources, the orchestrator's later edits to those drafts, the rules that wrapped and grew its windows, the records it writes, its tools and, for round 34's, lane `o`'s archive and its banners. Show that each does what it says, and that every figure each pass introduces is true. Do Part 1 first and in full, then Part 2. Line numbers are `9645cbbc`'s unless dated; a window's are its pass's input's (`57ab577a`'s in Part 1, `1e5ac104`'s in Part 2), as each build printed them. Several items put to you a call an orchestrator or its fork made: judge each."
A_P1 = "## Part 1 — round 35's pre-launch pass (`57ab577a` to `9645cbbc`)"
A_P2 = "## Part 2 — round 34's pass (`1e5ac104` to `57ab577a`)"
A_PRE = "Round 34's pass, its tools, its probes and its lane `o` are archived in the freeze and unchanged at `9645cbbc`; of its eight files, the pre-launch pass changed three again (the ledger, h1025 and the PR body draft), so compare a replay with `57ab577a`'s copies, never `9645cbbc`'s. Where round 34's own text cites the ledger after its `:17763` or h1025 after its `:401`, those are `57ab577a`'s lines: add 6 (128 after the ledger's `:18181`) or 1 to read them at `9645cbbc`."

B_TITLE = "# Lane 16P-R35B — adversarial on round 35's pre-launch pass, which no lane has read, and on round 34's changes where they stand at `9645cbbc`: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved; then h1025's landing, the G-TMP step, step 2's pin, O13, C6 and item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next (Phase 16, round 35)"
B_ENTRY = "Your entry point is **what round 35's pre-launch pass and round 34's pass now state, what has moved since the freeze, and what lands next**. Weight Part 1: no lane has read the pre-launch pass's text, no lane's finding is behind any of it, and one fork drafted, built and gated it with no other fork checking it. Take it that it is wrong somewhere, and find where. Round 34's pass changed 56 places in eight files; one fork drafted and checked its sources, the orchestrator edited them afterwards, and a second fork checked those edits; no lane has reviewed it either. Its owed actions are the ones a later session carries out to land Phase 16 (h1025's Remaining step 1) and to stop or restart the trio (step 2), so read each as that session will, against `main` and the primaries as they stand when you read them (the common brief's \"Since the freeze\"). Line numbers below are `9645cbbc`'s unless dated. Several items put to you a call an orchestrator or its fork made: judge each."
B_P1 = "## Part 1 — round 35's pre-launch pass (`git diff 57ab577a 9645cbbc`)"
B_P2 = "## Part 2 — round 34's changes (`git diff 1e5ac104 57ab577a`), where they stand"
B_PRE = "Judge each change as round 34 made it, and say what stands of it at `9645cbbc`. Where round 34's own text cites the ledger after its `:17763` or h1025 after its `:401`, those are `57ab577a`'s lines: add 6 (128 after the ledger's `:18181`) or 1 to read them at `9645cbbc`. This brief's first build had an item on the pre-launch conclusion at `57ab577a`; it is Part 1's item 3 now."

A_SUBS = [
    ("**Replay the pass.**", "**Replay round 34's pass.**"),
    ("against the record's (the ledger, `:17891-18181`", "against the record's (the ledger, `:17897-18187`"),
    ("Round 34's record (the ledger, `:17891-18181` at `57ab577a`)", "Round 34's record (the ledger, `:17897-18187` at `9645cbbc`, `:17891-18181` at `57ab577a`)"),
    ("the pre-launch pass's record (`:17632-17890`, eleven blocks)", "the pre-launch pass's record (`:17632-17896` at `9645cbbc`, `:17632-17890` at `57ab577a`, eleven blocks)"),
]
B_SUBS = [
    ("the G-TMP step (item 2)", "the G-TMP step (item 9)"),
    ("**h1025's landing (`:358-453`), as the next session will run it.**", "**h1025's landing (`:358-454`), as the next session will run it.**"),
    ("push the signed commits, `:375-416`; open the PR, `:417-421`; message turing, `:422-437`; `update-branch`, `:438-439`; the baseline's own signed commit, `:440-442`), then the checks (`:443-452`), the owner, the merge (`:453`) and turing again (`:454-457`)", "push the signed commits, `:375-417`; open the PR, `:418-422`; message turing, `:423-438`; `update-branch`, `:439-440`; the baseline's own signed commit, `:441-443`), then the checks (`:444-453`), the owner, the merge (`:454`) and turing again (`:455-458`)"),
    ("**Step 2's pin (`:656-666`)", "**Step 2's pin (`:657-667`)"),
    ("item 29 (the ledger's `:18264-18474`", "item 29 (the ledger's `:18392-18602`"),
    ("does h1025's Git state (`:842-882`)", "does h1025's Git state (`:843-883`)"),
    ("Do h1025's Key context lines (`:799-825`)", "Do h1025's Key context lines (`:800-826`)"),
    ("h1025's pull history (`:887-937`) and item 37 (the ledger, `:18593-18634`)", "h1025's pull history (`:888-938`) and item 37 (the ledger, `:18721-18762`)"),
    ("whether h1025's Git state (`:931-935`)", "whether h1025's Git state (`:932-936`)"),
    ("**The record's account of itself (the ledger, `:17891-18181`).**", "**The record's account of itself (the ledger, `:17897-18187`).**"),
    ("It changed eight files in 56 places; everything else stands as round 33 and round 34's pre-launch pass left it.", "It changed eight files in 56 places; everything else stands as round 33 and round 34's pre-launch pass left it, but for the five places in three of those files that round 35's pre-launch pass changed (Part 1)."),
    ("(its lanes' probes, its tools, its report archive and briefs, h1115f with its banner, a pass if any)", "(its lanes' probes, its tools, the pre-launch pass's tools, its report archive and briefs, h1115f with its banner, a pass if any)"),
]


def build(lane, title, entry, p1_head, p2_head, preface, subs, drop):
    old = (OLD / f"fb_lane{lane}_src.md").read_text(encoding="utf-8").split("\n")
    first_para = old[2:9]
    if not old[2].startswith("First read the common brief") or old[9] != "" or not old[10].startswith("Your entry point is"):
        sys.exit(f"lane {lane}: the first build's layout is not as expected")
    body = old[12:]
    items, tail, cur = [], [], None
    for ln in body:
        m = re.match(r"^(\d+)\. ", ln)
        if m:
            cur = [int(m.group(1)), ln]
            items.append(cur)
        elif ln.startswith("   - ") and cur is not None:
            cur.append(ln)
        elif ln.strip():
            sys.exit(f"lane {lane}: an unexpected line in the items: {ln[:60]!r}")
        else:
            tail.append(ln)
    part1 = (FB / f"fb_lane{lane}_part1.md").read_text(encoding="utf-8").rstrip("\n").split("\n")
    n1 = len(part1)
    if [int(re.match(r"^(\d+)\. ", ln).group(1)) for ln in part1] != list(range(1, n1 + 1)):
        sys.exit(f"lane {lane}: Part 1's items are not numbered 1 to {n1}")
    kept = [it for it in items if it[0] not in drop]
    out2 = []
    for k, it in enumerate(kept, start=n1 + 1):
        head = re.sub(r"^\d+\. ", f"{k}. ", it[1], count=1)
        out2.append(head)
        out2.extend(("    - " + ln[5:]) if k >= 10 else ln for ln in it[2:])
    text2 = "\n".join(out2)
    for a, b in subs:
        if text2.count(a) != 1:
            sys.exit(f"lane {lane}: {a[:60]!r} occurs {text2.count(a)} times in Part 2")
        text2 = text2.replace(a, b)
    out = [title, ""] + first_para + ["", entry, "", p1_head, ""] + part1 + ["", p2_head, "", preface, ""] + text2.split("\n") + [""]
    (FB / f"fb_lane{lane}_src.md").write_text("\n".join(out), encoding="utf-8")
    print(f"lane {lane}: Part 1 {n1} items, Part 2 {len(kept)} items ({n1 + 1} to {n1 + len(kept)}), dropped {sorted(drop)}, {len(subs)} substitutions, title {len(title)} characters")


build("A", A_TITLE, A_ENTRY, A_P1, A_P2, A_PRE, A_SUBS, set())
build("B", B_TITLE, B_ENTRY, B_P1, B_P2, B_PRE, B_SUBS, {9})
