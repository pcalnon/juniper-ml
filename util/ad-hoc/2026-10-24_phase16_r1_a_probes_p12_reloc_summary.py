# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p12_reloc_summary.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 12: summarise the relocator output: per file, per status, shifts of MOVED rows; and the diff's
hunks per file (to check the "changed only in one line each" and "+2 to +16" claims)."""
import collections
import json
import re
import sys
from pathlib import Path

rows = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
by = collections.defaultdict(list)
for r in rows:
    by[(r["file"], r["status"])].append(r)
for (f, s), rs in sorted(by.items()):
    shifts = sorted(set(r["new"][0] - r["old"][0] for r in rs if "new" in r))
    print(f"{s:10} {f:40} n={len(rs):3} shifts={shifts}")
print()
for r in rows:
    if r["status"] == "MOVED":
        print(f"MOVED {r['file']}:{r['old'][0]}-{r['old'][1]} -> {r['new'][0]}-{r['new'][1]} (+{r['new'][0]-r['old'][0]})  ctx: {r['context'][:150]}")
print()
for r in rows:
    if r["status"] == "SKIPPED":
        print(f"SKIPPED {r['file']}:{r['old'][0]}-{r['old'][1]} rev {r['rev']}  ctx: {r['context'][:130]}")
print()
for r in rows:
    if r["status"] == "UNCHANGED":
        print(f"UNCHANGED {r['file']}:{r['old'][0]}-{r['old'][1]} path {r.get('path','(not in diff)')}  ctx: {r['context'][:110]}")

# the diff's hunks
diff = Path(sys.argv[2]).read_text().splitlines()
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
cur = None
hunks = collections.defaultdict(list)
for line in diff:
    if line.startswith("+++ b/"):
        cur = line[6:]
    m = HUNK.match(line)
    if m:
        a, b, c, d = m.groups()
        hunks[cur].append((int(a), 1 if b is None else int(b), int(c), 1 if d is None else int(d)))
print()
for f in ("src/canopy_constants.py", "src/settings.py", "docs/USER_MANUAL.md", "CHANGELOG.md", "src/frontend/dashboard_manager.py"):
    print(f, hunks.get(f))
