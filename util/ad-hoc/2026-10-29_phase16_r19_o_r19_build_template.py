# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_build_template.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 19's pass template from round 15's header and main(), and round 19's docstring, constants and texts.

The mid is ``template_mid_static.txt`` (the docstring and file constants) followed by ``R19_RECORD`` and
``R19_ARCHIVE``, the texts ``r19_wrap_items.py`` wrapped (``r19_record_wrapped.txt``, ``r19_archive_wrapped.txt``);
it is also written as ``template_mid.txt``. Placeholders @@PRPATHS@@, @@LINKFILES@@ and @@OEXCL@@ are filled from the
arguments, once the gates have given them.
Usage: python3 r19_build_template.py <orch dir> <PR paths> <link-checked files> <lane o's excluded count>
"""

import sys
from pathlib import Path

orch = Path(sys.argv[1])
prpaths, linkfiles, oexcl = sys.argv[2:5]
head = (orch / "template_head.txt").read_text(encoding="utf-8").replace("# Created     : 2026-10-28", "# Created     : 2026-10-29")
record = (orch / "r19_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
archive = (orch / "r19_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
mid = (orch / "template_mid_static.txt").read_text(encoding="utf-8")
mid += 'R19_RECORD = """\n' + record + '"""\n\nR19_ARCHIVE = """\n' + archive + '"""\n'
(orch / "template_mid.txt").write_text(mid, encoding="utf-8")
for key, val in (("@@PRPATHS@@", prpaths), ("@@LINKFILES@@", linkfiles), ("@@OEXCL@@", oexcl)):
    if mid.count(key) != 1:
        sys.exit(f"{key} occurs {mid.count(key)} times")
    mid = mid.replace(key, val)
tail = (orch / "template_tail.txt").read_text(encoding="utf-8")
(orch / "pass_r19_template.py.txt").write_text(head + mid + "\n" + tail, encoding="utf-8")
print("wrote", orch / "pass_r19_template.py.txt")
