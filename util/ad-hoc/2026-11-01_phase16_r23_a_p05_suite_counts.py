# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_suite_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 5: count the unittest suites ci.yml runs at #2360's merge base, its head and main.

Run from tmp/phase16-round23/lane16PR23A:
    python3 p05_suite_counts.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAT = re.compile(r"python3? -m unittest(?:\s+-v)?\s+(\S+)")


def suites(name):
    text = (HERE / name).read_text(encoding="utf-8")
    found = PAT.findall(text)
    return found


base, h, m50, m117 = (suites(n) for n in ("ci_base.yml", "ci_2360.yml", "ci_m50.yml", "ci_m117.yml"))
for label, s in (("base ff6cc37d", base), ("#2360 96c54b9f", h), ("main 50d2b229", m50), ("main 117d20d5", m117)):
    print(f"{label}: {len(s)} invocations, {len(set(s))} distinct")
add_h = set(h) - set(base)
add_m = set(m50) - set(base)
gone_h = set(base) - set(h)
gone_m = set(base) - set(m50)
print(f"#2360 adds {sorted(add_h)}; removes {sorted(gone_h)}")
print(f"main 50d2b229 adds {sorted(add_m)}; removes {sorted(gone_m)}")
merged = (set(base) - gone_h - gone_m) | add_h | add_m
print(f"merged distinct suites: {len(merged)}")
print(f"main 117d20d5 == main 50d2b229 suites: {m117 == m50}")
