#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p08_counts_and_reloc.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 08: (1) the glob counts Phase 16 cites; (2) the regenerated relocation JSONL's tally;
(3) round-1 probe archive counts (26/7/22).

Inputs in this directory: tree_486.txt (ls-tree of 486e05ba), reloc_486.jsonl (git show of the archived JSONL).
"""
import fnmatch
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
tree = (HERE / "tree_486.txt").read_text().splitlines()


def n(pat):
    return sum(1 for p in tree if fnmatch.fnmatchcase(p, pat))


print("phase12_r[0-9]*_*.py :", n("util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py"))
print("phase12_r*_*.py      :", n("util/ad-hoc/2026-10-10_phase12_r*_*.py"))
print("phase12 passes       :", n("util/ad-hoc/2026-10-10_phase12_ledger_round*_corrections.py"))
print("phase16 r1 a/b/c     :", n("util/ad-hoc/2026-10-24_phase16_r1_a_*.py"), n("util/ad-hoc/2026-10-24_phase16_r1_b_*.py"), n("util/ad-hoc/2026-10-24_phase16_r1_c_*.py"))
print("phase16 r1 all       :", n("util/ad-hoc/2026-10-24_phase16_r1_*.py"))
print("pacer-merged-live    :", n("reports/e2e-canopy-2026-09-02/pacer-merged-live/*"))
print("10-10 briefs         :", n("reports/e2e-canopy-2026-09-02/drafts/lane12*"))
print("10-10 reports        :", n("reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round*.md"))

rows = [json.loads(ln) for ln in (HERE / "reloc_486.jsonl").read_text().splitlines() if ln.strip().startswith("{")]
non_json = [ln for ln in (HERE / "reloc_486.jsonl").read_text().splitlines() if ln.strip() and not ln.strip().startswith("{")]
keys = Counter()
for r in rows:
    keys.update(r.keys())
st = Counter(r.get("status") for r in rows)
print(f"relocation rows: {len(rows)}; non-JSON lines: {len(non_json)}; status tally: {dict(st)}")
print("keys:", dict(keys))
