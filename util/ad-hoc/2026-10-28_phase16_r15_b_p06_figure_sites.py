#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_figure_sites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p06: every line in #2360's 43 changed files (at 96c54b9f) that states a G-TMP baseline figure.

A figure is 314 / 452 / 289 / 260 / 2656 / 2654 near a word that names the baseline, its files or its lines, or the
whole-scope count. Prints path:line and a 200-character excerpt, emails masked. Also prints every line stating a
suite count of 225-228, which the three-commit path's merge changes. No git.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catbatch import read_batch, read_lstree  # noqa: E402

FIG = re.compile(r"\b(314|452|289|260|2656|2,656|2654|2,654|328)\b")
CONTEXT = re.compile(r"baseline|literal|G-TMP|files|lines|dated|util/ad-hoc", re.I)
SUITES = re.compile(r"\b22[5-8]\b.{0,40}(suite|unittest|python3 -m)|(suite|unittest).{0,40}\b22[5-8]\b", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    blobs = read_batch(HERE / "mt" / "pr2360_blobs.bin")
    tree = read_lstree(HERE / "mt" / "lstree_96c5.txt")
    for p in (HERE / "mt" / "pr2360_paths.txt").read_text().split():
        data = blobs[tree[p][1]].decode("utf-8", "replace")
        for i, ln in enumerate(data.splitlines(), 1):
            if p.endswith(".json"):
                continue
            if FIG.search(ln) and CONTEXT.search(ln):
                m = FIG.search(ln)
                s = max(0, m.start() - 90)
                print(f"FIG    {p}:{i}: {EMAIL.sub('<email>', ln[s:s + 200])}")
            if SUITES.search(ln):
                m = SUITES.search(ln)
                s = max(0, m.start() - 60)
                print(f"SUITES {p}:{i}: {EMAIL.sub('<email>', ln[s:s + 200])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
