# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rl_build_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's relaunch (fork of session 07e7105d, phase 3): write the two lane briefs for the relaunch from this
directory's ``rl_laneA_new.md`` and ``rl_laneB_new.md`` and the first launch's lane briefs as kept in
``tmp/phase16-round34/launch1_ratelimited/briefs/``.

Each new file holds the relaunch's title, first paragraph, entry point and Part 1 (round 34's pre-launch pass), each
list item on one line, and a line ``%%PART2%%`` where the first launch's items on round 33's pass are carried over as
Part 2. Those items are taken from the kept brief from its line ``1. **`` to its end, each item and sub-bullet joined
to one line, and then changed only by the exact replacements below, each of which must match once: the items' numbers
and titles (Part 2 follows Part 1's numbering, and its sub-bullets' titles say "Round 33's" so that no two items of a
brief open alike), the words that made session ``4d06bd18`` "this round's session", and the sentences that the
pre-launch pass's freeze dates or overtakes. ``r34_rewrap_briefs.py`` wraps the result. Refuses to overwrite a brief
unless ``--replace`` is given. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_relaunch/rl_build_lanes.py [--replace]
"""

import re
import sys
from pathlib import Path

R = Path("tmp/phase16-round34")
KEPT = R / "launch1_ratelimited/briefs"
NEW = R / "orch/fork_relaunch"
D = Path("reports/e2e-canopy-2026-09-02/drafts")
REPLACE = "--replace" in sys.argv[1:]

A_REPL = [
    ("1. **Replay the pass.** Materialise", "7. **Replay round 33's pass.** Materialise"),
    ("2. **The spec builder, its test, the fill, the template and the generator.**", "8. **Round 33's spec builder, its test, the fill, the template and the generator.**"),
    ("   - **The fork's drafts and the orchestrator's edits.**", "   - **Round 33's fork's drafts and the orchestrator's edits.**"),
    ("   - **The fill.**", "   - **Round 33's fill.**"),
    ("   - **The builder and its test.**", "   - **Round 33's builder and its test.**"),
    ("   - **The windows**", "   - **Round 33's windows**"),
    ("   - **The appends.**", "   - **Round 33's appends.**"),
    ("   - **The in-place changes**", "   - **Round 33's in-place changes**"),
    ("3. **The banners.** The new SUPERSEDED banner", "9. **Round 33's banners.** The new SUPERSEDED banner"),
    ("4. **Re-derive every figure, quote and source line the pass adds**", "10. **Re-derive every figure, quote and source line round 33's pass adds**"),
    ("the call at line 418 of this round's session's transcript by", "the call at line 418 of session `4d06bd18`'s transcript by"),
    ("every session's AskUserQuestion answers (the common brief reports the sweep)", "every session's AskUserQuestion answers (round 33's kept sweeps)"),
    (
        "with eight `.bash` besides: say what each part counts now)",
        "with eight `.bash` besides: say what each part counts at `4963cb52`, and at `1e5ac104`, where the pre-launch pass adds one file)",
    ),
    ("5. **The G5 account.**", "11. **The G5 account.**"),
    ("Count the G5 markers at `4963cb52`: does every statement", "Count the G5 markers at `4963cb52` and at `1e5ac104`: does every statement"),
    ("and what is it at `4963cb52`?", "and what is it at `4963cb52` and at `1e5ac104`?"),
    ("6. **Round 33's probes, lane `o` and the gate script.**", "12. **Round 33's probes, lane `o` and the gate script.**"),
    (
        "Is each right? The gate script",
        "Is each right, the first now that #2360 has merged without them and this PR's own baseline commit is to list them (the pre-launch pass's G-TMP step)? The gate script",
    ),
    ("7. **Shape.** Count the cells", "13. **Round 33's shape.** Count the cells"),
    (
        "does each still point at what it names, or is it dated?",
        "does each point at what it names there, or is it dated? Say which of them the pre-launch pass moved at `1e5ac104` (item 6).",
    ),
    ("8. **The counts.** Run", "14. **Round 33's counts.** Run"),
    (
        "Expect 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.",
        "Expect 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2, as at `1e5ac104` (item 6).",
    ),
]

B_REPL = [
    ("1. **Did round 33 get answered?**", "8. **Did round 33 get answered?**"),
    (
        "Name any finding taken wrongly and any new error a correction introduced.",
        "Name any finding taken wrongly and any new error a correction introduced. Where the pre-launch pass has since rewritten the text a finding or its correction stood in (the common brief), judge the correction as round 33 made it, at `4963cb52`, and say what stands of it at `1e5ac104`.",
    ),
    ("2. **O13 and its date rule.**", "9. **O13's date rule, as round 33 stated it.**"),
    (
        "(the question at line 418 of this round's session's transcript, which the common brief lets you print with its options;",
        "(the question at line 418 of session `4d06bd18`'s transcript, which the common brief lets you print with its options;",
    ),
    (
        "still state another scope, or contradict the rule?",
        "still state another scope, or contradict the rule? The pre-launch pass carries the list on under that rule and closes it (item 3): judge here the rule's statement and the list to 2026-11-09 14:19:32Z.",
    ),
    ("3. **The bound at the final re-read.**", "10. **Round 33's bound at its final re-read.**"),
    (
        "and the freeze followed at 15:19:43Z (the common brief).",
        "and the freeze followed at 15:19:43Z (the pre-launch pass's record gives the merge, the reflogs the fetch).",
    ),
    (
        "Does any statement in the freeze read as current at the freeze where it held only at the re-read?",
        "Does any statement round 33 wrote read as current at its freeze where it held only at the re-read, and does any such statement still stand at `1e5ac104`?",
    ),
    (
        "and does step 2's route still hold with the primary on `main` at `a03680c8`?",
        "and did step 2's route hold with the primary on `main` at `a03680c8` (where that checkout stands now is item 5's)?",
    ),
    (
        "4. **h1025's landing and G-TMP step.** The landing now reads",
        "11. **h1025's landing, as round 33 rewrote it.** Since round 33 the landing reads",
    ),
    (
        "; and it gives the ledger's size at `36ef1019`.",
        "; and it gave the ledger's size at `36ef1019`, to which the pre-launch pass adds its own tree's figures (item 2).",
    ),
    (
        "is the count right for the branch as it now stands (`git diff --name-only f694a450 4963cb52` and the script's grouping),",
        "was the count right at `36ef1019`, and is the pre-launch pass's 4,765 right at `4963cb52` (`git diff --name-only f694a450 <commit>` and the script's grouping),",
    ),
    (
        "The G-TMP step now names the Security Scan job for `ci.yml`'s `-k RealEngine` line: is that true at `f85fbc8b`?",
        "Round 33's sentence naming the Security Scan job for `ci.yml`'s `-k RealEngine` line (h1025's `:210` at `4963cb52`) went with the procedure the pre-launch pass replaced: was it true at `f85fbc8b`, and does anything it corrected still stand at `1e5ac104`?",
    ),
    ("5. **The ask sweep's mechanism.**", "12. **The ask sweep's mechanism.**"),
    (
        "and does any record still present a sweep as proof that no question is pending?",
        "and does any record still present a sweep as proof that no question is pending? The pre-launch pass's record now finds round 33's sentence false both ways (a pending call can stand in its session's transcript, and a sweep can miss one), gives a case of each, and leaves that sentence and its echoes in rounds 31's and 32's records as each round's own: is its account of the two cases true (`tmp/phase16-round34/orch/pass_facts/r34_ask_sweep_gtmp_gate_pre1.txt`; `tmp/phase16-round34/orch/r34_ask_sweep_all_1107_launch{,2}.txt`), and is a correction that stands only in the later record the right form?",
    ),
    ("6. **The G5 account at 123.**", "13. **The G5 account at 123.**"),
    (
        "match the probes that carry the G5 markers at `4963cb52`?",
        "match the probes that carry the G5 markers at `4963cb52` and at `1e5ac104`?",
    ),
    ("7. **The banners.** The six banners round 33 wrote or changed", "14. **Round 33's six banners.** The six banners round 33 wrote or changed"),
    (
        "r33rp's banner states what r33rp got wrong at its writing and what was overtaken since: check each statement.",
        "r33rp's banner states what r33rp got wrong at its writing and what was overtaken since: check each statement. The pre-launch pass touched none of the six: does any state as current, with no date, what #2360's merge or the owner's rulings of 2026-11-12 have since made false?",
    ),
    ("8. **The records, the citations and the landing.**", "15. **Round 33's records and citations.**"),
    (
        "Grep `4963cb52`'s files for every line number the artifact cites into a file round 33 changed: does each still point at what it names, or is it dated?",
        "Grep `1e5ac104`'s files for every line number the artifact cites into a file either pass changed: does each still point at what it names, or is it dated?",
    ),
    (
        "Check h1025's Supersedes line (thirty-three round handoffs), recipe and Changed list, and the PR body draft's Files and `util/ad-hoc/` entry, against `git diff --name-only f694a450 4963cb52`.",
        "Check h1025's Supersedes line (thirty-three round handoffs in the branch, and the relaunch handoff on `main`), recipe and Changed list, and the PR body draft's Files and `util/ad-hoc/` entry, against `git diff --name-only f694a450 1e5ac104`: do they cover the pre-launch pass's own file, and the baseline's commit in which the landing now ends?",
    ),
    (
        "Then read h1025's Remaining step 1 (the landing, from `:110`) and #2360's G-TMP step (from `:161`) as the next session will run them on `main` (`f85fbc8b` at the launch): is every step runnable in its order, does any step depend on a fact that has moved since the freeze, and does the landing take the branch's unsigned local commits, 2,196 paths with the ledger alone and last, in a form that `required_signatures` admits?",
        "The landing as the next session will run it is items 1 and 2's.",
    ),
]

ITEM = re.compile(r"^(\d+\. |   - )")


def joined_items(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    start = [i for i, ln in enumerate(lines) if ln.startswith("1. **")]
    if len(start) != 1:
        sys.exit(f"{path}: the first item is not found once")
    items = []
    for ln in lines[start[0] :]:
        if not ln.strip():
            continue
        if ITEM.match(ln):
            items.append(ln.rstrip())
        else:
            items[-1] += " " + ln.strip()
    return items


def build(lane, repl):
    kept = KEPT / f"lane16PR34{lane}_phase16_port_brief.md"
    text = "\n".join(joined_items(kept))
    for old, new in repl:
        if text.count(old) != 1:
            sys.exit(f"lane {lane}: the old phrase occurs {text.count(old)} times: {old[:70]!r}")
        text = text.replace(old, new)
    for stale in ("this round's session", "the common brief reports"):
        if stale in text:
            sys.exit(f"lane {lane}: Part 2 still says {stale!r}")
    new = (NEW / f"rl_lane{lane}_new.md").read_text(encoding="utf-8")
    if new.count("%%PART2%%\n") != 1:
        sys.exit(f"lane {lane}: the PART2 marker is not there once")
    out = new.replace("%%PART2%%\n", text + "\n")
    if "%%" in out:
        sys.exit(f"lane {lane}: a %% marker is left")
    dest = D / f"lane16PR34{lane}_phase16_port_brief.md"
    if dest.exists() and not REPLACE:
        sys.exit(f"refusing to overwrite {dest} (give --replace)")
    dest.write_text(out, encoding="utf-8")
    nums = re.findall(r"^(\d+)\. \*\*", out, re.MULTILINE)
    print(f"wrote {dest}: {len(out.splitlines())} lines before wrapping; items {', '.join(nums)}; {len(repl)} replacements in Part 2")


build("A", A_REPL)
build("B", B_REPL)
