# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'valdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: compare JSON values files key by key.

Usage: python3 -B valdiff.py <a.json> <b.json> [<c.json> ...]
Prints each file's key count, then for each key every file's value (values over 160 characters are shown by length
and their first and last 60 characters, and whether they equal the first file's value). Writes nothing.
"""

import json
import sys
from pathlib import Path


def short(v):
    if len(v) <= 160:
        return repr(v)
    return f"<{len(v)} chars> {v[:60]!r} ... {v[-60:]!r}"


def main():
    files = sys.argv[1:]
    data = [json.loads(Path(f).read_text(encoding="utf-8")) for f in files]
    for f, d in zip(files, data):
        print(f"{Path(f).name}: {len(d)} keys")
    keys = []
    for d in data:
        for k in d:
            if k not in keys:
                keys.append(k)
    for k in keys:
        vals = [d.get(k) for d in data]
        same = all(v == vals[0] for v in vals)
        print(f"== {k}: {'ALL SAME' if same else 'DIFFER'}")
        for f, v in zip(files, vals):
            print(f"   {Path(f).name}: {short(v) if isinstance(v, str) else v!r}")


if __name__ == "__main__":
    main()
