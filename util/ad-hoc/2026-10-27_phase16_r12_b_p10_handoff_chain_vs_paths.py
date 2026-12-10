#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p10_handoff_chain_vs_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 10: h1025's Supersedes line, recipe and Changed list, and the PR body draft's Files, against
`git diff --name-status f694a450 4dcd0cd7` (branch_name_status.txt).

Checks: each handoff file the chain names exists in the branch with the stated status; the counts the Changed list
and Files give (38 evidence files, 25 2026-10-10 briefs, 13 instruments, 10 passes, 182 lane probes, four review
tools, five gate helpers); every handoff, brief, report and pass the branch adds is covered by a named class; and the
round reports and briefs run to round 11.
"""

import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
st = {}
for l in (D / "branch_name_status.txt").read_text(encoding="utf-8").splitlines():
    s, p = l.split("\t")
    st[p] = s
H = "prompts/thread-handoff_automated-prompts/"
named = ["HANDOFF_2026-10-10_canopy-phase12-round11-next.md", "HANDOFF_2026-10-10_canopy-phase12-round8-next.md",
         "HANDOFF_2026-10-25_canopy-phase16-round4-next.md", "HANDOFF_2026-10-25_canopy-phase16-round6-next.md",
         "HANDOFF_2026-10-26_canopy-phase16-round8-next.md", "HANDOFF_2026-10-26_canopy-phase16-round10-next.md",
         "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
         "HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
         "HANDOFF_2026-10-03_canopy-consolidated.md", "HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md"]
for n in named:
    print(f"  {st.get(H + n, 'ABSENT')}  {n}")
handoffs = sorted(p for p in st if p.startswith(H))
print(f"handoff paths in the branch: {len(handoffs)}; not named: {[p for p in handoffs if p[len(H):] not in named]}")


def count(prefix, rx=None):
    return sorted(p for p in st if p.startswith(prefix) and (rx is None or re.search(rx, p[len(prefix):])))


R = "reports/e2e-canopy-2026-09-02/"
print("pacer-merged-live files:", len(count(R + "pacer-merged-live/")))
print("phase16-port files:", len(count(R + "phase16-port/")), [p[len(R):] for p in count(R + "phase16-port/")])
drafts = count(R + "drafts/")
d1010 = [p for p in drafts if "lane12" in p or "2026-10-10" in p]
print(f"drafts: {len(drafts)}; lane16P briefs {len([p for p in drafts if 'lane16P' in p])}; "
      f"2026-10-10-looking {len(d1010)}; others {[p[len(R):] for p in drafts if 'lane16P' not in p and p not in d1010]}")
cons = count(R + "consensus/")
p16 = [p for p in cons if "phase16_port_round" in p]
print(f"consensus: {len(cons)}; Phase 16 round reports {len(p16)}: rounds {sorted(int(re.search(r'round(\d+)', p).group(1)) for p in p16)}")
b16 = sorted({int(m.group(1)) for p in drafts for m in [re.search(r'lane16PR?(\d+)', p)] if m})
print(f"Phase 16 brief rounds: {b16}")
A = "util/ad-hoc/"
added = [p for p in st if p.startswith(A) and st[p] == "A"]
passes16 = sorted(p for p in added if re.search(r"phase16_ledger_round\d+_corrections\.py$", p))
probes16 = sorted(p for p in added if re.search(r"phase16_r\d+_[a-z]_", p))
orch = sorted(p for p in added if "phase16_orchestrator_" in p)
r10o = sorted(p for p in added if "phase16_r10_o_" in p)
print(f"util/ad-hoc added {len(added)}, modified {len([p for p in st if p.startswith(A) and st[p] == 'M'])}")
print(f"  Phase 16 passes {len(passes16)}: {[re.search(r'round(\d+)', p).group(1) for p in passes16]}")
print(f"  Phase 16 archived lane probes {len(probes16)} (of them r10_o_ {len(r10o)}); orchestrator helpers {len(orch)}: {[p[len(A):] for p in orch]}")
