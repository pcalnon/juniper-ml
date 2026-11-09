# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count ``python3 -m unittest`` lines in ci.yml copies and the suite-count statements in AGENTS.md copies.

Usage: python3 -B counts.py <file> [...]
For a .yml file: the number of lines containing ``python3 -m unittest``.
For a .md file: every line that states the count of ``python3 -m unittest`` commands ("full ordered list of N"),
printed with its line number (cut to 160 chars), plus conflict markers if any.
"""

import re
import sys
from pathlib import Path


def main():
    for p in sys.argv[1:]:
        t = Path(p).read_text(encoding="utf-8").splitlines()
        if p.endswith(".yml"):
            n = sum(1 for ln in t if "python3 -m unittest" in ln)
            cm = sum(1 for ln in t if ln.startswith(("<<<<<<<", ">>>>>>>", "=======")))
            print(f"{p}: unittest lines {n}; conflict-marker lines {cm}")
        else:
            hits = [(i + 1, ln) for i, ln in enumerate(t) if re.search(r"ordered list of \d+", ln)]
            cm = sum(1 for ln in t if ln.startswith(("<<<<<<<", ">>>>>>>", "=======")))
            print(f"{p}: conflict-marker lines {cm}")
            for i, ln in hits:
                print(f"   :{i}: {ln.strip()[:160]}")


if __name__ == "__main__":
    main()
