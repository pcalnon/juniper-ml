# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator): run the citation sweep, ``r35_para_sweep.py``, once per phrase class that round 35's pass
changes, over the five living documents (``orch/r35_living_docs.txt``) and the thirty-seven round handoffs
(``orch/r35_round_handoffs.txt``), each class's output kept as ``orch/r35_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Round 34's ``r34_sweep_classes.py`` with its thirty-nine classes replaced by round 35's forty-seven, those of the
drafting fork's ``tmp/phase16-round35/orch/fork_rd/rd_sweep.py``, which drafted the pass from them, their block copied
from that file unchanged by ``sed`` and ``cat``; the rest written whole by the session that writes round 35's pass
(the copied form is ``tmp/phase16-round35/orch/pre_hand/r35_sweep_classes.py.copied.txt``).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round35/o")
ORCH = Path("tmp/phase16-round35/orch")
LISTS = {"living": ORCH / "r35_living_docs.txt", "handoffs": ORCH / "r35_round_handoffs.txt"}
CLASSES = {
    # the landing's resume, its head read and its group labels (Lane 16P-R35B's MAJOR 1)
    "resume": r"push that group and each later|--jq \.commit\.sha`|signed upload N/N|signed upload k/N",
    # the REST budget's count and start (Lane 16P-R35B's NIT 11)
    "budget": r"that many remaining|start with that many|5,000 calls",
    # the larger commit of juniper-ml#2054 (Lane 16P-R35B's MINOR 8)
    "fits": r"`41e58f90`|`cba09c0b`",
    # update-branch's head (Lane 16P-R35B's NIT 10)
    "updatebranch": r"expected_head_sha=",
    # what _BASELINE_ takes (Lane 16P-R35B's MINOR 9)
    "baselinefill": r"_BASELINE_|baseline: wrote",
    # one merged tree (Lane 16P-R35B's NIT 12)
    "mergedtree": r"on real trees|real merged tree",
    # step 2's pin failing (Lane 16P-R35B's NIT 13)
    "pinfail": r"`cmp -s` of each copy|run neither command",
    # the pre-launch passes' freezes in the Git state (Lane 16P-R35B's NIT 5)
    "gitstate": r"pre-launch pass(es)?, never pushed",
    # data-client's pull of 2026-11-13 (Lane 16P-R35B's NIT 14)
    "datacl": r"09:50:1[0-9]Z|`3cd855d1`|`b45aafbb`|juniper-data-client#260",
    # who may move the juniper-ml primary (Lane 16P-R35B's NIT 14, its fork F2's NIT 11.3)
    "anypull": r"any pull of the juniper-ml primary|moves? the juniper-ml primary|pull the juniper-ml primary",
    # the trio's restart gate (Lane 16P-R35B's MINOR 10)
    "restart": r"waits? for P3-05|restart \(P3-05",
    # "Probe per environment" in its option's words (Lane 16P-R35B's NIT 14, its fork F2's NIT 11.2)
    "probeenv": r"Probe per environment|re-runs the probe in each|probe record",
    # A4 for A5 (Lane 16P-R35B's MINOR 7)
    "a5": r"here and in A[45]",
    # O13's commands and step 2's pin (Lane 16P-R35B's MINOR 11)
    "o13cmds": r"run from the juniper-ml primary checkout",
    # the recipe's words for the pre-launch pass (Lane 16P-R35B's MINOR 12)
    "recipe": r"known to make it false|that it gets wrong|when nothing is known|nothing is known",
    # the owner's ruling on models and agents (Lane 16P-R35B's MINOR 13)
    "opus": r"Opus now|2 at a time|two (agents|forks) (running )?at (a time|once)",
    # a_reflogs's docstring path (Lane 16P-R35B's MINOR 14)
    "reflogsdoc": r"`a_reflogs`|r33_a_reflogs",
    # the hand edits' markers (Lane 16P-R35B's MINOR 15)
    "markers": r"line (29|73)'s|marker lines|by their marker",
    # the re-pointed cite's comparison (Lane 16P-R35B's MINOR 1)
    "repointed": r"a comparison made while those outputs stood|content survives|relaunch brief records",
    # the pre-launch grep (Lane 16P-R35B's MINOR 2, Lane 16P-R35A's NIT 2)
    "grepfinal": r"r35_pre_grep_final_files|In the tracked tree only that record",
    # trial 2's figures (Lane 16P-R35B's MINOR 3, Lane 16P-R35A's MINOR 1)
    "trial2": r"four of the landing's figures|those four measured",
    # gh pr list's default limit taken for a count (Lane 16P-R35A's MINOR 4, Lane 16P-R35B's MINOR 4)
    "openprs30": r"\b30 open PRs|its 30 open",
    # what the second fork checked (Lane 16P-R35A's MINOR 2, Lane 16P-R35B's MINOR 5)
    "checked": r"this clause alone left unchecked|three times on the final values|which no fork checked",
    # h1025's :438 (Lane 16P-R35B's MINOR 6, Lane 16P-R35A's MINOR 11)
    "line438": r"`:438`",
    # tools cited as frozen and rewritten later (Lane 16P-R35A's MINOR 3, Lane 16P-R35B's NIT 3)
    "asrun": r"builder unmoved|copied unmoved|as-run form",
    # #2360's runner (Lane 16P-R35A's MINOR 5)
    "runner": r"four times as `tmp/pr2360|run_regression_step_local\.py` in worktree",
    # the probes changed (Lane 16P-R35A's MINOR 6)
    "of75": r"four of the 75|of the 75 by hand",
    # main's moves in round 34's record (Lane 16P-R35A's MINOR 7)
    "mainmoves34": r"`ae801a70`",
    # the orchestrator's additions (Lane 16P-R35A's MINOR 8)
    "addition": r"two additions named below|r34_pre_banner\.py",
    # either trial values file (Lane 16P-R35A's MINOR 9)
    "eithertrial": r"either trial values file",
    # the banners' last insertion (Lane 16P-R35A's MINOR 10)
    "lastfill": r"again at the last fill",
    # slip (f) (Lane 16P-R35B's NIT 1)
    "slipf": r"a second before GitHub's merge|`91e16a50`",
    # the glob of the overwritten outputs (Lane 16P-R35B's NIT 2, Lane 16P-R35A's NIT 4)
    "glob": r"pass_facts/\*_final\.txt|r34_pre_pack_sim_final",
    # the gate script's G-TMP lines (Lane 16P-R35B's NIT 6)
    "lineadded": r"a line added that counts|lines? added that count",
    # the sweep's one answer (Lane 16P-R35B's NIT 8, Lane 16P-R35A's NIT 1)
    "oneanswer": r"one answer, to another arc's|runs one answer",
    # a missing space (Lane 16P-R35B's NIT 9)
    "typo": r";round \d",
    # the reports' lengths (Lane 16P-R35A's NIT 13)
    "lengths": r"30,458 and 34,825",
    # the primary's path to main (Lane 16P-R35A's NIT 14)
    "primarypath": r"`feat/backup-phase-d-acceptance-probe-and-finish-tool`|10:03:32Z",
    # credits of Lane 16P-R34B's NITs (Lane 16P-R35A's NIT 12)
    "credit": r"three rulings|NITs 1 and 2\)",
    # read suffixes (slip (e) and its like)
    "suffix": r"suffix `final`|read suffix|reused? (a|the) (read )?suffix|`prefinal`",
    # the G5 account (the orchestrator's, from round 35's archive)
    "g5": r"account (stays |becomes |at )?(13[7-9]|14[0-3])\b|\b(13[7-9]|14[0-3]) (archived )?probes|makes (13[7-9]|14[0-3]) files|\((12[6-9]|130) by|(eleven|twelve|thirteen) (hand edits|by hand)",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"thirty(-five|-six|-seven)? round",
    # the juniper-ml primary's pull of 2026-11-15 (the orchestrator's)
    "eeb5": r"`eeb5c694`|02:04:55Z",
    # the juniper-harcot primary's pull of 2026-11-15 and its actor (the orchestrator's)
    "harcotpull": r"11:54:34Z|`0fee39b8`|`ad7a1b2c`",
    # the landing's figures and the G-TMP count on round 35's pre-launch tree (the orchestrator's)
    "figures": r"5,419|2,499|1,685,504|2,247,340|1,317",
    # the two handoffs new to the tree (the orchestrator's)
    "h1115": r"round34-frozen-round35-next|round35-prelaunch-frozen-reports-in-archive-next",
    # a handoff's "about" time (the orchestrator's; Lane 16P-R35B's NIT 7)
    "about": r"about 06:35Z|about 02:40Z",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r35_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r35_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
