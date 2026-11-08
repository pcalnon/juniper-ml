# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): run the citation sweep, ``r31_para_sweep.py``, once per phrase class that round 31's pass
changes, over the five living documents (``orch/r31_living_docs.txt``) and the thirty round handoffs
(``orch/r31_round_handoffs.txt``), each class's output kept as ``orch/r31_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round31/o/r31_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round31/o")
ORCH = Path("tmp/phase16-round31/orch")
LISTS = {"living": ORCH / "r31_living_docs.txt", "handoffs": ORCH / "r31_round_handoffs.txt"}
CLASSES = {
    # the count #2360 owes and where main's figure is read (Lane 16P-R31A's MAJOR 1, Lane 16P-R31B's MAJOR 1)
    "count": r"owes?[^.;]{0,120}\b2[23][0-9]\b|\b2[23][0-9]\b[^.;]{0,60}\bowe|full ordered list",
    # the pulls and the primaries' HEADs, unbounded (Lane 16P-R31A's MAJOR 2, Lane 16P-R31B's MINOR 1)
    "pulls": r"no primary'?s? HEAD moved|within (two|three) minutes|where it stays|stands on|af650373` since",
    # what the ask sweep found on who made the pulls (Lane 16P-R31B's MINOR 3)
    "asks": r"none on the trio's restart|no answer on the trio's restart|who made the pulls",
    # what a transcript count can show (Lane 16P-R31A's NIT 9)
    "ranbyname": r"ran by name|invoked by name",
    # the fetches and the sweep's keywords (Lane 16P-R31A's NIT 8, Lane 16P-R31B's NIT 4)
    "fetchkeys": r"with the fetch since|selected by its keywords|keywords of their own",
    # merge times given as commit times (Lane 16P-R31A's NIT 2, Lane 16P-R31B's NIT 1)
    "mergetimes": r"01:16:30Z|01:30:37Z|00:26:53Z|00:58:45Z|00:37:59Z|00:46:32Z",
    # the consolidated plan's O13 lines, undated (Lane 16P-R31A's MINOR 2, Lane 16P-R31B's NIT 5)
    "planlines": r"now `:61[56]`|every living cite of those lines",
    # the G5 account (the orchestrator's, from round 31's archive)
    "g5": r"\b9[6-9]\b (archived )?probes|makes 9[6-9] files|account (stays |becomes |at )?9[6-9]|9[6-9] \(9[0-2] by",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"twenty-(six|seven|eight|nine)|thirty round",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r31_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r31_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
