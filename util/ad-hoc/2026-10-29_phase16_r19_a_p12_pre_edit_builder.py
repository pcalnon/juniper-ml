# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_pre_edit_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 12: rebuild round 17's archived common-brief builder as it was before its G5 hand edit.

Writes <out root>/util/ad-hoc/2026-10-29_phase16_r17_o_r17_build_common_brief.py = the archiver's header (its date,
round, lane and label parsed from the frozen copy's first line, the scratch path from its second) + the source
tmp/phase16-round17/o/r17_build_common_brief.py, as util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py writes it.
Also prints whether the frozen copy minus its line 4 and with line 24 restored would equal it (not used for the
check; the check is running the archived edit script on the output).

Usage: python3 p12_pre_edit_builder.py <frozen builder> <source> <out root>
"""

import re
import sys
from pathlib import Path

frozen, src, out_root = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
fl = frozen.read_text(encoding="utf-8").split("\n")
m1 = re.match(r"^# Archived (?P<date>\d{4}-\d{2}-\d{2}): Phase 16 review, round (?P<round>\d+), (?P<label>.*) \(lane '(?P<lane>[a-z0-9]+)'\)\.$", fl[0])
m2 = re.match(r"^# Its own probe, copied from the lane's scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$", fl[1])
assert m1 and m2, "frozen header not parsed"
header = (
    f"# Archived {m1['date']}: Phase 16 review, round {m1['round']}, {m1['label']} (lane '{m1['lane']}').\n"
    f"# Its own probe, copied from the lane's scratch path '{m2['rel']}'; content unchanged below this header.\n"
    "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
)
body = src.read_text(encoding="utf-8")
assert not body.startswith("#!")
out = out_root / "util" / "ad-hoc" / "2026-10-29_phase16_r17_o_r17_build_common_brief.py"
out.write_text(header + body, encoding="utf-8")
print(f"wrote {out} ({len(header + body)} chars) from {src.name}, scratch path {m2['rel']!r}")
