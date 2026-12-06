# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 10: rebuild each of round 16's archived files from its source under the archiver's header.

For each archived file given: parse its header (the label, the lane, the scratch path), take the source from the
lane's directory, rebuild it exactly as util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py writes a target (its
shebang first, then the three header lines, then the rest), and compare byte for byte. A difference is printed as a
unified diff. Also prints each header's first line's label start, and whether any header line names /tmp.

Usage: python3 p10_rebuild.py <a_dir> <b_dir> <o_dir> <archived file> [...]
"""

import difflib
import re
import sys
from pathlib import Path

dirs = {"a": Path(sys.argv[1]), "b": Path(sys.argv[2]), "o": Path(sys.argv[3])}
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's {'tmpfs ' if int(str(round_no).lstrip('r')) <= 7 else ''}scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


same = differ = 0
for f in sys.argv[4:]:
    data = Path(f).read_text(encoding="utf-8")
    lines = data.split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    m1 = re.match(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w)'\)\.$", lines[k])
    m2 = re.match(r"^# Its own probe, copied from the lane's (?:tmpfs )?scratch path '([^']+)'; content unchanged below this header\.$", lines[k + 1])
    if not (m1 and m2):
        print("UNPARSED HEADER", Path(f).name, lines[k][:120])
        differ += 1
        continue
    date, rnd, label, lane = m1.groups()
    rel = m2.group(1)
    src = (dirs[lane] / rel).read_text(encoding="utf-8")
    body, shebang = src, ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    rebuilt = shebang + header(date, rnd, lane, label, rel) + body
    tmp_in_header = any("/tmp" in ln for ln in lines[k:k + 3])
    tag = "SAME" if rebuilt == data else "DIFF"
    print(f"{tag} {Path(f).name}  <- {lane}:{rel}  label starts {label[:28]!r}  header names /tmp: {tmp_in_header}")
    if rebuilt == data:
        same += 1
    else:
        differ += 1
        for d in difflib.unified_diff(rebuilt.split("\n"), lines, "rebuilt", "archived", n=1, lineterm=""):
            print("    " + d[:160])
print(f"same {same}, different {differ}")
