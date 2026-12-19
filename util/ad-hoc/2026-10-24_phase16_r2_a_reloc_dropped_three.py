#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/dropped_three.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re.
"""Lane 16P-R2A (reloc fork): confirm the relocator's scan writes no row for the three references in the port
source's line-136 paragraph that sit after a double backtick, and map them through the archived diff by hand."""
import importlib.util
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reloc486", D / "relocator_486.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["reloc486"] = mod
spec.loader.exec_module(mod)

text = (D / "port" / "port_source_2026-10-10_text.md").read_text(encoding="utf-8")
hunks = mod.parse_diff((D / "port" / "canopy_diff_U0_25c5c887_afed03f0.txt").read_text(encoding="utf-8"))
start = text.index("- **The canopy text Phase 11 listed as contradicted is corrected**")
end = text.index("- **Unreleased.**", start)
para = text[start:end]
rows = mod.scan(para, hunks, "25c5c887")
print("rows the relocator writes for this paragraph:", [(r["file"], r["old"], r["status"]) for r in rows])
print("spans it pairs:", [m.group(1)[:40] for m in mod.SPAN.finditer(para)])
for path, a, b in [("src/tests/unit/frontend/test_poll_gating.py", 228, 230),
                   ("src/frontend/dashboard_manager.py", 2645, 2645),
                   ("CHANGELOG.md", 244, 252)]:
    print(path, (a, b), "->", mod.map_range(hunks.get(path, []), a, b))
# The whole-text count with the double backtick replaced by single ones: what the scan would emit.
fixed = text.replace("``True``", "`True`")
r_all = mod.scan(text, hunks, "25c5c887")
r_fix = mod.scan(fixed, hunks, "25c5c887")
print("rows on the archived text:", len(r_all), " rows with ``True`` written `True`:", len(r_fix))
extra = [(r["file"], r["old"], r["status"], r.get("new")) for r in r_fix if r not in r_all]
print("the extra rows:", extra)
