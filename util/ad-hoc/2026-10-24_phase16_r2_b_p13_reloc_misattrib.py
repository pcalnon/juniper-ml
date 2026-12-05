#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p13_reloc_misattrib.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 13: the phase16-port README's "Known misattributions" against the regenerated JSONL
(reloc_486.jsonl). Prints the rows attributed to CHANGELOG.md or metrics_panel.py whose old range is one of the
parent's lines the README names, the manual's :175/:157-162 misattributions, the canopy_constants :476-491 row,
and any row whose rev looks like a line number.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = [json.loads(ln) for ln in (HERE / "reloc_486.jsonl").read_text().splitlines() if ln.startswith("{")]
parent_lines = {"474", "2500", "4747-4750", "4761"}
for i, r in enumerate(rows, 1):
    f, old, st, rev = r.get("file"), str(r.get("old")), r.get("status"), str(r.get("rev"))
    oldn = old.lstrip(":")
    flag = None
    if f and (f.endswith("CHANGELOG.md") or f.endswith("metrics_panel.py")) and oldn in parent_lines:
        flag = "parent-line"
    elif oldn in ("175", "157-162") and f and not f.endswith("USER_MANUAL.md"):
        flag = "manual-line"
    elif f and f.endswith("canopy_constants.py") and oldn.startswith("476"):
        flag = "pre-731"
    elif rev.startswith(":"):
        flag = "rev-is-line"
    if flag:
        print(f"row {i:3d} {flag:12s} {st:9s} file={f} old={old} rev={rev}")
