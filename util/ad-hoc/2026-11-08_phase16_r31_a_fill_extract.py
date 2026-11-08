#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_extract.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Recover the values r30_fill_facts.py substituted: turn each template (orch/r30_{record,archive}_src_tmpl.txt)
into a regex whose @@KEY@@ placeholders (other than the builder's four, which stay literal) are named groups, the
same key a backreference, and match it against the filled source (orch/r30_{record,archive}_src.txt). Prints each
key's value (repr) and writes them, one KEY=value per line, to fill_values.txt, for a rerun of the tool.
Usage: fill_extract.py ORCH_DIR OUT_FILE
"""
import re
import sys
from pathlib import Path

BUILDER = {"PRPATHS", "LINKFILES", "ONUM", "OEXCL"}
orch = Path(sys.argv[1])
values = {}
for name in ("r30_record", "r30_archive"):
    tmpl = (orch / f"{name}_src_tmpl.txt").read_text(encoding="utf-8")
    filled = (orch / f"{name}_src.txt").read_text(encoding="utf-8")
    parts = re.split(r"@@([A-Z0-9_]+)@@", tmpl)
    pat = []
    seen = set()
    for k, part in enumerate(parts):
        if k % 2 == 0:
            pat.append(re.escape(part))
        elif part in BUILDER:
            pat.append(re.escape(f"@@{part}@@"))
        elif part in seen:
            pat.append(f"(?P={part})")
        else:
            seen.add(part)
            pat.append(f"(?P<{part}>.*?)")
    m = re.fullmatch("".join(pat), filled, re.S)
    if not m:
        sys.exit(f"{name}: template does not match the filled source")
    for key, val in m.groupdict().items():
        if key in values and values[key] != val:
            sys.exit(f"{key}: two values: {values[key]!r} vs {val!r}")
        values[key] = val
    print(f"{name}: {len(seen)} keys, {sum(1 for k in range(1, len(parts), 2) if parts[k] not in BUILDER)} placeholder uses")
for key in sorted(values):
    print(f"{key} = {values[key]!r}")
Path(sys.argv[2]).write_text("".join(f"{k}={v}\n" for k, v in sorted(values.items())), encoding="utf-8")
