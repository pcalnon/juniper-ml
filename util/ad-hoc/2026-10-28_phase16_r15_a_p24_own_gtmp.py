#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p24_own_gtmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p24: count the G-TMP literal lines in this lane's own probes (p*.py and show_lines.py in this
directory, the pass copy pass_r14.py left out) with #2360's checker's ``literal_lines`` (gitobj/gtmp/), so the
orchestrator knows which archived files will carry such lines. Writes nothing.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    spec = importlib.util.spec_from_file_location("gtmp_checker", HERE / "gitobj" / "gtmp" / "tmp_path_literal_check.py")
    chk = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = chk
    spec.loader.exec_module(chk)
    files = sorted(p for p in HERE.glob("*.py") if p.name != "pass_r14.py")
    total = 0
    for p in files:
        hits = chk.literal_lines(p.read_bytes())
        if hits:
            total += len(hits)
            print(p.name, [n for n, _t in hits])
    print(f"{len(files)} files, {total} G-TMP lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
