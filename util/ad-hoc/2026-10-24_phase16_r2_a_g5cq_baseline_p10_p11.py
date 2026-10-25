#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/baseline_p10_p11.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): which Phase 10 / Phase 11 archived probes the G5 baseline (486e05ba) keeps, and at what count."""
import json
import re
from collections import Counter
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
bl = json.loads((BASE / "scope486" / "conf" / "home_path_literal_baseline.json").read_text())["files"]
p10 = {k: v for k, v in bl.items() if re.match(r"util/ad-hoc/2026-10-04_phase10_", k)}
p11 = {k: v for k, v in bl.items() if re.match(r"util/ad-hoc/2026-10-08_phase11_", k)}
p10r = {k: v for k, v in p10.items() if re.match(r"util/ad-hoc/2026-10-04_phase10_r\d", k)}
p11r = {k: v for k, v in p11.items() if re.match(r"util/ad-hoc/2026-10-08_phase11_r\d", k)}
print("baseline entries: phase10", len(p10), "(lane probes", len(p10r), ") phase11", len(p11), "(lane probes", len(p11r), ")")
print("counts:", Counter(list(p10.values()) + list(p11.values())))
print("phase12 (2026-10-10_phase12_*) entries:", sum(1 for k in bl if "2026-10-10_phase12_" in k))
print("phase16 entries:", sum(1 for k in bl if "phase16" in k))
