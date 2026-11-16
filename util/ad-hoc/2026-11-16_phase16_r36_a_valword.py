# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'valword.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: word-level diff of one key's value between two JSON values files, and the keys that differ.

Usage: python3 -B valword.py <a.json> <b.json> [KEY]
Prints the keys whose values differ; for KEY (default GATES), a word diff of the two values. Writes nothing.
"""

import difflib
import json
import sys
from pathlib import Path


def main():
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    b = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    key = sys.argv[3] if len(sys.argv) > 3 else "GATES"
    print("keys differing:", [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)])
    wa, wb = a.get(key, "").split(), b.get(key, "").split()
    sm = difflib.SequenceMatcher(a=wa, b=wb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        print(f"{op}: -[{' '.join(wa[i1:i2])}] +[{' '.join(wb[j1:j2])}]")


if __name__ == "__main__":
    main()
