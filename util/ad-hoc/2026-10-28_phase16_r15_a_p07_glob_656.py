#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_glob_656.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p07: which shell glob over 216b4985's util/ad-hoc/ gives 656 files (round 14's "656 archived
probes")? Tries plausible globs with fnmatch on gitobj/adhoc_216b4985.tar's member names, and lists what a matching
glob holds beyond the 630 lane and orchestrator probes. Writes nothing.
"""

import fnmatch
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    with tarfile.open(HERE / "gitobj" / "adhoc_216b4985.tar") as tf:
        names = sorted(m.name for m in tf.getmembers() if m.isfile())
    probes = {n for n in names if fnmatch.fnmatch(n, "util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py") or re.match(r"util/ad-hoc/2026-10-2\d_phase16_r\d+_[a-z]_.*\.py$", n)}
    globs = [
        "util/ad-hoc/2026-10-*_phase1*_r*.py",
        "util/ad-hoc/2026-10-*_phase1[26]_*.py",
        "util/ad-hoc/2026-10-*_phase1[26]_r*.py",
        "util/ad-hoc/2026-10-2*_phase16_*.py",
        "util/ad-hoc/2026-10-10_phase12_*.py",
        "util/ad-hoc/2026-10-*phase1*.py",
        "util/ad-hoc/*_r[0-9]*_*.py",
        "util/ad-hoc/2026-*_r[0-9]*_*.py",
        "util/ad-hoc/2026-10-*_r[0-9]*_*.py",
        "util/ad-hoc/2026-10-*_r[0-9]*_[a-z]*_*.py",
        "util/ad-hoc/2026-10-*_r[0-9]*_[abco]*_*.py",
        "util/ad-hoc/*_phase1[26]_r[0-9]*_*.py",
    ]
    for g in globs:
        hit = [n for n in names if fnmatch.fnmatch(n, g)]
        extra = sorted(set(hit) - probes)
        print(f"{g:45} {len(hit):4}  beyond the probes: {len(extra)}")
        if len(hit) == 656:
            for e in extra:
                print("     ", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
