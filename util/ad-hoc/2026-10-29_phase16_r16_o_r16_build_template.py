# Archived 2026-10-29: Phase 16 review, round 16, The orchestrator of round 16 (its assembly of the round-16 common brief and pass template, its check of archived probes against their sources, and its printer of the paragraphs the pass spec's windows join) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r16_build_template.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 16's pass template from round 15's header and main(), and round 16's docstring, constants and texts.

Placeholders @@PRPATHS@@, @@LINKFILES@@ and @@OEXCL@@ are filled from the arguments, once the gates have given them.
"""

import sys
from pathlib import Path

orch = Path(sys.argv[1])
prpaths, linkfiles, oexcl = sys.argv[2:5]
head = (orch / "template_head.txt").read_text(encoding="utf-8").replace("# Created     : 2026-10-28", "# Created     : 2026-10-29")
mid = (orch / "template_mid.txt").read_text(encoding="utf-8")
for key, val in (("@@PRPATHS@@", prpaths), ("@@LINKFILES@@", linkfiles), ("@@OEXCL@@", oexcl)):
    if mid.count(key) != 1:
        sys.exit(f"{key} occurs {mid.count(key)} times")
    mid = mid.replace(key, val)
tail = (orch / "template_tail.txt").read_text(encoding="utf-8")
(orch / "pass_r16_template.py.txt").write_text(head + mid + "\n" + tail, encoding="utf-8")
print("wrote", orch / "pass_r16_template.py.txt")
