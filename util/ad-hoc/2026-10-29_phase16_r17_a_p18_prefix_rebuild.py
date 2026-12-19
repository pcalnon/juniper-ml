# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_prefix_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 18: rebuild round 16's 13 lane probes as the archiver wrote them, before the CodeQL fixer ran.

Each archived file's header gives its label, lane and scratch path; its source is read from the lane's directory and
written, under the archiver's three header lines, to <out>/<archived name>, so the prescreen can be run on the
archive as it stood before the fixer (the record says 1 predicted alert in 1 file).

Usage: python3 p18_prefix_rebuild.py <a_dir> <b_dir> <out dir> <archived file> [...]
"""

import re
import sys
from pathlib import Path

dirs = {"a": Path(sys.argv[1]), "b": Path(sys.argv[2])}
out = Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
for f in sys.argv[4:]:
    lines = Path(f).read_text(encoding="utf-8").split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    m1 = re.match(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w)'\)\.$", lines[k])
    m2 = re.match(r"^# Its own probe, copied from the lane's scratch path '([^']+)';", lines[k + 1])
    date, rnd, label, lane = m1.groups()
    rel = m2.group(1)
    src = (dirs[lane] / rel).read_text(encoding="utf-8")
    shebang = ""
    if src.startswith("#!"):
        first, _, src = src.partition("\n")
        shebang = first + "\n"
    head = (
        f"# Archived {date}: Phase 16 review, round {rnd}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )
    (out / Path(f).name).write_text(shebang + head + src, encoding="utf-8")
print("rebuilt", len(sys.argv) - 4, "files under", out)
