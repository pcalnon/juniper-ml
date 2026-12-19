# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/short_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run short_mine.py over each of round 29's 13 Markdown files (post-image under <post dir>), restricted to the lines
round 29 added (by the diff), and print only rule-width SHORT and SPLIT findings.

Usage: python3 -I short_all.py <diff -U0> <post dir> <paths file>
"""

import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    diff, post, paths = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]).read_text(encoding="utf-8").split()
    for p in paths:
        if not p.endswith(".md"):
            continue
        r = subprocess.run([sys.executable, "-I", str(HERE / "short_mine.py"), "--diff", diff, "--path", p, str(post / p)], capture_output=True, text=True, check=False)  # nosec B603
        hits = [ln for ln in r.stdout.splitlines() if ln.startswith(("SHORT ", "SPLIT"))]
        print(f"{p}: {len(hits)} at the rule width{(' ' + r.stderr.strip()[:200]) if r.returncode else ''}")
        for h in hits:
            print("   ", h)


if __name__ == "__main__":
    main()
