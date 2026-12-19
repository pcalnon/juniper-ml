#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p22_headers_1010.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p22: the 182 probes archived on 2026-10-10 (util/ad-hoc/2026-10-10_phase12_r<N>_*.py at
216b4985, read from ext216/) carry an ``# ARCHIVED VERBATIM`` header block. Does any line of that block (the leading
run of comment lines, after any shebang and the G5 marker) name /tmp, by #2360's G-TMP pattern or as a substring?
Writes nothing.
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP_WORD = "/" + "tmp"


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp_checker", HERE / "gitobj" / "gtmp" / "tmp_path_literal_check.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    chk = load_checker()
    files = sorted(f for f in (HERE / "ext216" / "util" / "ad-hoc").iterdir() if re.match(r"2026-10-10_phase12_r\d+_.*\.py$", f.name))
    n_block, hits = 0, []
    for f in files:
        lines = f.read_text(encoding="utf-8").split("\n")
        block = []
        for ln in lines:
            if ln.startswith("#"):
                block.append(ln)
            else:
                break
        if any("ARCHIVED VERBATIM" in ln for ln in block):
            n_block += 1
        for ln in block:
            if chk.PATTERN.search(ln) or TMP_WORD in ln:
                hits.append((f.name, ln[:150]))
    print("files:", len(files), " with an ARCHIVED VERBATIM block:", n_block)
    print("header-block lines naming /tmp:", len(hits))
    for h in hits[:20]:
        print("   ", h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
