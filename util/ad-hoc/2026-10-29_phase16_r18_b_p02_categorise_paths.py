# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18B (adversarial on round 17's changes: the f008 and apply bars, the drivers' screenshots, the owner's five-option menu, the re-arm's read-back, the primaries pulled under the trio, and the kill rule's stops) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_categorise_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Group the branch's changed paths (git diff --name-only f694a450 8471c092) by kind, so each kind can be checked
against h1025's Changed list and the PR body draft's Files. Usage: python3 p02_categorise_paths.py <paths file>"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

paths = Path(sys.argv[1]).read_text(encoding="utf-8").split()
groups = defaultdict(list)
for p in paths:
    if p.startswith("util/ad-hoc/"):
        name = p[len("util/ad-hoc/"):]
        if re.match(r"2026-10-10_phase12_r\d", name):
            k = "adhoc 2026-10-10 lane probes"
        elif re.match(r"2026-10-10_phase12_ledger_round\d+_corrections", name):
            k = "adhoc 2026-10-10 passes"
        elif name.startswith("2026-10-10_"):
            k = "adhoc 2026-10-10 other"
        elif re.match(r"2026-10-\d\d_phase16_ledger_round\d+_corrections", name):
            k = "adhoc phase16 passes"
        elif re.match(r"2026-10-\d\d_phase16_r\d+_[ab]_", name):
            k = "adhoc phase16 lane probes"
        elif re.match(r"2026-10-\d\d_phase16_r\d+_o_", name):
            k = "adhoc phase16 orchestrator (lane o)"
        elif name.startswith("2026-10-26_phase16_orchestrator_"):
            k = "adhoc phase16 orchestrator gate helpers"
        else:
            k = "adhoc other: " + name
    elif p.startswith("reports/e2e-canopy-2026-09-02/"):
        rest = p[len("reports/e2e-canopy-2026-09-02/"):]
        k = "reports " + rest.split("/")[0]
    elif p.startswith("prompts/"):
        k = "prompts"
    elif p.startswith("notes/"):
        k = "notes: " + p
    else:
        k = "other: " + p
    groups[k].append(p)
for k in sorted(groups):
    print(f"{len(groups[k]):5d}  {k}")
print(f"{len(paths):5d}  TOTAL")
c = Counter()
for p in groups.get("adhoc phase16 lane probes", []):
    m = re.match(r"util/ad-hoc/2026-10-\d\d_phase16_(r\d+)_", p)
    c[m.group(1)] += 1
print("phase16 lane probes by round:", dict(sorted(c.items(), key=lambda kv: int(kv[0][1:]))))
