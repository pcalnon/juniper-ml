# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p21_diff_z.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 21: GNU diff's -q -Z (and -Z alone) on known-answer pairs, in both orders.

Writes pairs under this lane's p21_dz/ (never /tmp): a base 'a\\nx\\nb\\n' against the same with trailing blanks on the
middle line, and a missing final newline. Prints each case's exit status with the variant first and second.
    python3 p21_diff_z.py
"""

import subprocess  # nosec B404 - runs diff with fixed argv
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "p21_dz"
D.mkdir(exist_ok=True)
base = D / "base.txt"
base.write_text("a\nx\nb\n", encoding="utf-8")
CASES = {
    "1 space": "a\nx \nb\n",
    "2 spaces": "a\nx  \nb\n",
    "3 spaces": "a\nx   \nb\n",
    "4 spaces": "a\nx    \nb\n",
    "1 tab": "a\nx\t\nb\n",
    "2 tabs": "a\nx\t\t\nb\n",
    "space+tab": "a\nx \t\nb\n",
    "tab+space": "a\nx\t \nb\n",
    "no final newline": "a\nx\nb",
    "2 spaces, last line": "a\nx\nb  \n",
    "2 spaces, no final newline": "a\nx\nb  ",
}
ver = subprocess.run(["diff", "--version"], capture_output=True, text=True, check=False).stdout.splitlines()[0]  # nosec B603 B607
print(ver)
print(f"{'case':28s} {'-q -Z var first':>16s} {'-q -Z var second':>17s} {'-Z var first':>13s} {'-Z var second':>14s}")
for k, (name, text) in enumerate(CASES.items()):
    v = D / f"v{k:02d}.txt"
    v.write_bytes(text.encode())
    r = []
    for flags in (["-q", "-Z"], ["-Z"]):
        for order in ((v, base), (base, v)):
            r.append(subprocess.run(["diff", *flags, str(order[0]), str(order[1])], capture_output=True, check=False).returncode)  # nosec B603 B607
    print(f"{name:28s} {r[0]:>16d} {r[1]:>17d} {r[2]:>13d} {r[3]:>14d}")
