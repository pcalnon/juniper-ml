# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p25_reloc_reclassify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 25: reclassify the relocator's 121 rows by where each reference was actually read, using the
hand findings: rows whose context is the parent's code or a release tag, mis-attributed by the paragraph heuristic.

Known by hand (each checked against the port source's sentence and the code at that revision):
  * CHANGELOG.md :474, :2500, :4747-4750 (MOVED)         -> dashboard_manager.py at 4f69524b
  * dashboard_manager.py :3527-3529, :3748-3750 (MOVED)   -> dashboard_manager.py at v0.7.0 / v0.8.0
  * metrics_panel.py :474, :2500, :4747-4750, :4761 (UNCHANGED) -> dashboard_manager.py at 4f69524b
  * dashboard_manager.py :175 (UNCHANGED)                 -> docs/USER_MANUAL.md:175 at 25c5c887 (result unaffected)
  * docs/demo/DEMO_MODE_QUICK_START.md :157-162 (UNCHANGED) -> docs/USER_MANUAL.md:157-162 (result unaffected)
"""
import collections
import json
import sys
from pathlib import Path

rows = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
elsewhere = {("CHANGELOG.md", 474), ("CHANGELOG.md", 2500), ("CHANGELOG.md", 4747),
             ("dashboard_manager.py", 3527), ("dashboard_manager.py", 3748),
             ("metrics_panel.py", 474), ("metrics_panel.py", 2500), ("metrics_panel.py", 4747), ("metrics_panel.py", 4761)}
wrongfile_ok = {("dashboard_manager.py", 175), ("docs/demo/DEMO_MODE_QUICK_START.md", 157)}
c = collections.Counter()
for r in rows:
    key = (r["file"], r["old"][0])
    if r["status"] == "SKIPPED":
        c["renderer" if r["file"].endswith(".js") else "elsewhere(skipped)"] += 1
    elif key in elsewhere:
        c[f"elsewhere(tool said {r['status']})"] += 1
    else:
        c[f"merge {r['status']}" + (" (wrong file, right result)" if key in wrongfile_ok else "")] += 1
for k, v in sorted(c.items()):
    print(f"{v:4}  {k}")
print("total", sum(c.values()))
