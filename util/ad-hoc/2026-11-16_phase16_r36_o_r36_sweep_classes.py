# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator): run the citation sweep, ``r36_para_sweep.py``, once per phrase class that round 36's pass
changes, over the five living documents (``orch/r36_living_docs.txt``) and the thirty-nine round handoffs
(``orch/r36_round_handoffs.txt``), each class's output kept as ``orch/r36_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Round 35's ``r35_sweep_classes.py`` with its forty-seven classes replaced by round 36's forty, those of the drafting
fork's ``tmp/phase16-round36/orch/fork_rd/rd_sweep.py``, which drafted the pass from them, their block copied from
that file unchanged by ``sed`` and ``cat``; the rest written whole by the session that writes round 36's pass (the
copied form is ``tmp/phase16-round36/orch/pre_hand/r36_sweep_classes.py.copied.txt``).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
ORCH = Path("tmp/phase16-round36/orch")
LISTS = {"living": ORCH / "r36_living_docs.txt", "handoffs": ORCH / "r36_round_handoffs.txt"}
CLASSES = {
    # a script written outside o/ and archived nowhere (Lane 16P-R36A's MAJOR 1)
    "tailscript": r"r35_tail_transcript|r35_pre_grep_rev\.py`",
    # the gates clause's credit (Lane 16P-R36A's MINOR 1, Lane 16P-R36B's MINOR 1)
    "credit": r"the session's finding|a clause of round 35's gates paragraph|Also consider",
    # a gate run's values file (Lane 16P-R36A's MINOR 2, Lane 16P-R36B's NIT 2)
    "trialvals": r"on those values again|on the final values but for",
    # what no fork checked (Lane 16P-R36A's MINOR 3, Lane 16P-R36B's MINOR 3)
    "nofork": r"no fork checked what",
    # dead paths the copy tool moved; a builder copied unmoved (Lane 16P-R36A's MINOR 5, Lane 16P-R36B's NIT 9)
    "deadpath": r"a path that the copy tool had moved|copied unmoved|builder unmoved",
    # undated cites of an earlier tree (Lane 16P-R36A's MINOR 6, Lane 16P-R36B's MINOR 5)
    "oldcites": r"`:17632-17647`|`:18192`",
    # the drafting fork's run span (Lane 16P-R36A's MINOR 7)
    "runspan": r"13:09:43Z",
    # a cite's direction (Lane 16P-R36A's NIT 1)
    "below": r"the same count \(below\)",
    # the open PRs' count (Lane 16P-R36A's NIT 2)
    "openprs": r"open PRs numbered",
    # a squash commit's time given as the merge's (Lane 16P-R36A's NIT 3)
    "squash": r"juniper-ml#2591, 13:33:42Z",
    # the siblings' heads at a final read (Lane 16P-R36A's NIT 4)
    "siblings": r"stood where round 35's final read found it|By the first read canopy's",
    # the fork's helpers (Lane 16P-R36A's NIT 5)
    "forkpre": r"fork's helpers in",
    # a sweep's run time (Lane 16P-R36A's NIT 9)
    "sweeptime": r"run again at 2026-11-15 13:42:53Z",
    # the check fork as "a second fork" (Lane 16P-R36B's MINOR 2, Lane 16P-R36A's NIT 11)
    "secondfork": r"second fork|session's other fork",
    # the inline-commands file's writing (Lane 16P-R36A's NIT 11)
    "inlinecmds": r"written after this freeze",
    # a cite holding half its figures (Lane 16P-R36A's NIT 11)
    "sweepbytes": r"rd_sweep_bytes\.txt",
    # what is outside the pass (Lane 16P-R36A's NIT 11)
    "outsidepass": r"outside the pass:",
    # a lane-o script not placed (Lane 16P-R36A's NIT 11)
    "buildlanes": r"r35_build_lanes\.py|r35_fp_extract_tree\.py",
    # "neither took up" (Lane 16P-R36B's MINOR 4)
    "neither": r"neither took up",
    # the trio restart's probe and its record (Lane 16P-R36B's MINOR 6)
    "probe": r"probe record|re-runs the probe|Sentry DSN",
    # the trio primaries' pulls of 2026-11-15 (Lane 16P-R36B's MINOR 7)
    "pulls1115": r"02:05:(1[0-9]|[2-5][0-9])Z|`528efa3c`|`f97ea0c5`|`706f14a2`|`27b5f2f5`|as read at 2026-11-15 01:54:04Z",
    # the gates clause's sizes and their cite (Lane 16P-R36B's NIT 1)
    "eightbytes": r"r35_gate_final_first\.txt|five-run form|eight bytes",
    # the G-TMP count lists (Lane 16P-R36B's NIT 3)
    "gtmpcount": r"recount on the|its pass holding none|180 and 1,353",
    # what waits for round 36 (Lane 16P-R36B's NIT 4)
    "waitsfor": r"stay for round 36's archive|wait for round 36's freeze|_pre_rebuild_and_gate\.bash",
    # the resume's head read (Lane 16P-R36B's NIT 5)
    "jqhead": r"\.commit\.commit\.message",
    # the precedent's margin (Lane 16P-R36B's NIT 6)
    "precedent": r"1,872,592",
    # the 8211 rule (Lane 16P-R36B's NIT 8)
    "port8211": r"for `:8211` first",
    # "no frozen text" (Lane 16P-R36B's NIT 11)
    "nofrozen": r"no frozen text",
    # GitHub's merge times unlabelled (Lane 16P-R36B's NIT 12)
    "mergetimes": r"01:57:40Z|02:15:25Z|02:29:06Z",
    # a fork's stop and resumption (Lane 16P-R36B's NIT 13, Lane 16P-R36A's NIT 11)
    "turnlimit": r"200-turn|turn limit|compacted",
    # who a later pull binds (Lane 16P-R36B's NIT 14)
    "anylater": r"any later pull",
    # the Fable limit's date (Lane 16P-R36B's NIT 15)
    "fable": r"ask if it no longer fits|2026-11-19 03:00Z",
    # item 29's deferral (Lane 16P-R36B's NIT 16)
    "item29": r"item 29, which defers|defers to O13 and",
    # the G5 account (the orchestrator's, from round 36's archive)
    "g5": r"account (stays |becomes |at )?(14[0-6])\b|\b(14[0-6]) (archived )?probes|makes (14[0-6]) files|\((13[0-3]) by|tool's 13[0-3]|thirteen (hand edits|by hand)",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"thirty(-seven|-eight|-nine)? round",
    # the two handoffs new to the tree (the orchestrator's)
    "h1115gs": r"round35-frozen-round36-next|round36-prelaunch-frozen-reports-in-archive-next",
    # the landing's figures on round 36's pre-launch tree (the orchestrator's)
    "figures": r"5,923|2,736|1,735,483|2,313,980|3,187",
    # a handoff's "about" time and the launch time (the orchestrator's; Lane 16P-R36B's NIT 7)
    "about": r"about 13:56Z|about 23:59Z|22:55:18Z",
    # the builder test's max-end stops (the tools fork's)
    "maxend": r"T2b|stop: max end|only one .* max end",
    # the docstring's pointing and the sizes' place (Lane 16P-R36B's NIT 7)
    "nit7": r"docstring point|sizes are only in h1025|only in h1025",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r36_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r36_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
