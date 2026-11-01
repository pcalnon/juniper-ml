# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_diff_z_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-derive Lane 16P-R22B's NIT 4: which trailing blanks this host's ``diff -q -Z`` counts as a difference, one to
four spaces, one or two tabs, a space and a tab, and a missing final newline, each pair run in both orders. Writes its
control files under ``tmp/phase16-round22/orch/dz/`` of the juniper-ml worktree it runs in, and prints only exit
codes. Run from the worktree root:
    python3 tmp/phase16-round22/o/r22_diff_z_controls.py
"""

import subprocess  # nosec B404 - runs diff with fixed argv on files this script writes
from pathlib import Path

CTL = Path("tmp/phase16-round22/orch/dz")
TAILS = [("one space", " "), ("two spaces", "  "), ("three spaces", "   "), ("four spaces", "    "),
         ("one tab", "\t"), ("two tabs", "\t\t"), ("a space and a tab", " \t"), ("a tab and a space", "\t ")]


def code(x, y):
    return subprocess.run(["diff", "-q", "-Z", str(x), str(y)], capture_output=True, check=False).returncode  # nosec B603 B607


def main():
    CTL.mkdir(parents=True, exist_ok=True)
    print(subprocess.run(["diff", "--version"], capture_output=True, text=True, check=False).stdout.splitlines()[0])  # nosec B603 B607
    plain = CTL / "plain.txt"
    plain.write_text("line one\nline two\n", encoding="utf-8")
    nonl = CTL / "no_final_newline.txt"
    nonl.write_text("line one\nline two", encoding="utf-8")
    print(f"missing final newline: plain,nonl {code(plain, nonl)} | nonl,plain {code(nonl, plain)}")
    for i, (name, tail) in enumerate(TAILS):
        p = CTL / f"{i}_tail.txt"
        p.write_text(f"line one\nline two{tail}\n", encoding="utf-8")
        print(f"{name:18s} on line 2: tailed first {code(p, plain)} | tailed second {code(plain, p)}")


if __name__ == "__main__":
    main()
