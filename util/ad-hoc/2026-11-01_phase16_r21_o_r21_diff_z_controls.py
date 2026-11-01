# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_diff_z_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-derive Lane 16P-R21B's MINOR 2: what this host's ``diff -q -Z`` counts as a difference, each known-answer pair
run in both orders, with ``diff -q -b`` beside it. Writes its control files under ``tmp/phase16-round21/orch/dz/`` of
the juniper-ml worktree it runs in, and prints only exit codes. Run from the worktree root:
    python3 tmp/phase16-round21/o/r21_diff_z_controls.py
"""

import subprocess  # nosec B404 - runs diff with fixed argv on files this script writes
from pathlib import Path

CTL = Path("tmp/phase16-round21/orch/dz")
PAIRS = [
    ("final newline missing in the second", "line one\nline two\n", "line one\nline two"),
    ("two trailing spaces on line 2 of the first", "line one\nline two  \n", "line one\nline two\n"),
    ("round 20 lane B's pair: trailing spaces and no final newline", "line one\nline two  \n", "line one\nline two"),
    ("one trailing tab on line 1 of the first", "a\t\nb\n", "a\nb\n"),
]


def code(flag, x, y):
    return subprocess.run(["diff", "-q", flag, str(x), str(y)], capture_output=True, check=False).returncode  # nosec B603 B607


def main():
    CTL.mkdir(parents=True, exist_ok=True)
    print(subprocess.run(["diff", "--version"], capture_output=True, text=True, check=False).stdout.splitlines()[0])  # nosec B603 B607
    for i, (name, a, b) in enumerate(PAIRS):
        pa, pb = CTL / f"{i}_a.txt", CTL / f"{i}_b.txt"
        pa.write_text(a, encoding="utf-8")
        pb.write_text(b, encoding="utf-8")
        print(f"{name}: -Z a,b {code('-Z', pa, pb)} | -Z b,a {code('-Z', pb, pa)} | -b a,b {code('-b', pa, pb)} | -b b,a {code('-b', pb, pa)}")


if __name__ == "__main__":
    main()
