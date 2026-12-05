# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 19: the archived-probe count at 1b79662c and 7be65215 by file family.

Inputs: adhoc_1b79.txt and adhoc_7be6.txt (git ls-tree --name-only <rev> util/ad-hoc/).
    python3 p19_probe_counts.py
"""

import collections
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
for rev in ("1b79", "7be6"):
    names = [ln.strip().split("/")[-1] for ln in (HERE / f"adhoc_{rev}.txt").read_text().splitlines() if ln.strip()]
    fam = collections.Counter()
    for n in names:
        m = re.match(r"(2026-\d\d-\d\d)_(phase1[26])_(r\d+|probes|ledger|orchestrator|archive|home)?", n)
        if not m:
            continue
        ph = m.group(2)
        kind = "ledger pass" if "_ledger_round" in n else ("r-probe" if re.match(r"2026-\d\d-\d\d_phase1[26]_r\d+_", n) else "other")
        fam[(ph, kind)] += 1
    p12 = [n for n in names if re.match(r"2026-\d\d-\d\d_phase12_r\d+_", n)]
    p16 = [n for n in names if re.match(r"2026-\d\d-\d\d_phase16_r\d+_", n)]
    p12x = [n for n in names if "_phase12_" in n and not re.match(r"2026-\d\d-\d\d_phase12_r\d+_", n)]
    print(f"{rev}: phase12 r-probes {len(p12)}, phase16 r-probes {len(p16)}; total {len(p12) + len(p16)}")
    print(f"   families: {dict(sorted(fam.items()))}")
    print(f"   phase12 non-r files: {len(p12x)}: {p12x[:12]}")
    # Phase 12 lane probes archived in another form?
    other12 = [n for n in names if n.startswith("2026-10-10_") and "phase12" not in n]
    print(f"   2026-10-10_ files not named phase12: {len(other12)}")
