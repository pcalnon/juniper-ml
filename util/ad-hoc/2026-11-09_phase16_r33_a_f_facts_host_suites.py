# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/host_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Are ci.yml's HOST_TOOLING_SUITES all named by a plain regression `python3 -m unittest` line? (Lane 16P-R33A facts fork)

Usage: python3 -B host_suites.py <ci.yml>
"""

import re
import sys
from pathlib import Path


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.strip().startswith("HOST_TOOLING_SUITES:"))
    names = []
    for ln in lines[i + 1:]:
        if re.match(r"^\s+[A-Z_]+:", ln):
            break
        names += ln.split()
    plain = set(re.findall(r"python3 -m unittest (?:-v )?tests/test_([A-Za-z0-9_]+)\.py\s*$", text, re.M))
    print(len(names), "host-tooling suites")
    for n in names:
        print(f"  {n}: in a plain regression line: {n in plain}")


if __name__ == "__main__":
    main()
