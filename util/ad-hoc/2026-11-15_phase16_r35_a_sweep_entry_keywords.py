# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'sweep_entry_keywords.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: for one ask-sweep entry (by its header's timestamp prefix), print whether each given keyword occurs
in the entry's text, and whether the entry has an answer line ('  A (line'). Prints no text of the entry.
Usage: python3 -B sweep_entry_keywords.py <sweep file> <header timestamp prefix> <kw> [<kw> ...]
"""

import sys
from pathlib import Path

path, stamp, kws = sys.argv[1], sys.argv[2], sys.argv[3:]
entry, cur = [], False
for ln in Path(path).read_text(encoding="utf-8").splitlines():
    if ln.startswith("=== "):
        cur = ln.startswith("=== " + stamp)
        continue
    if cur:
        entry.append(ln)
text = "\n".join(entry).lower()
print(f"entry {stamp}: {len(entry)} lines; answered: {any(x.startswith('  A (line') for x in entry)}")
for k in kws:
    print(f"  {k!r}: {k.lower() in text}")
