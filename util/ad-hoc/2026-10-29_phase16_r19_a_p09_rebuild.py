# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 09: rebuild round 18's 27 new archived files from their sources under the archiver's header.

For each archived file in <archived dir>: parse its archiver header (after any shebang), take the scratch path it
names, find the source in the lane's directory (lane a: lane16PR18A/, lane b: lane16PR18B/, lane o of round 18: o/,
lane o of round 17: tmp/phase16-round17/orch/), rebuild shebang + the archiver's header + the source's body exactly as
util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py writes it, and compare. Prints, per file, whether it is equal
byte for byte, and otherwise every differing line (archived vs rebuilt), so an edit other than the expected ones
shows.

Usage: python3 p09_rebuild.py <archived dir> <tmp/phase16-round18> <tmp/phase16-round17>
"""

import difflib
import re
import sys
from pathlib import Path

arch_dir, r18, r17 = (Path(x) for x in sys.argv[1:4])
HDR1 = re.compile(r"^# Archived (?P<date>\d{4}-\d{2}-\d{2}): Phase 16 review, round (?P<round>\d+), (?P<label>.*) \(lane '(?P<lane>[a-z0-9]+)'\)\.$")
HDR2 = re.compile(r"^# Its own probe, copied from the lane's (?:tmpfs )?scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's {'tmpfs ' if int(str(round_no).lstrip('r')) <= 7 else ''}scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )


equal = 0
for f in sorted(arch_dir.glob("*.py")):
    text = f.read_text(encoding="utf-8")
    lines = text.split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    m1, m2 = HDR1.match(lines[k]), HDR2.match(lines[k + 1])
    if not (m1 and m2):
        print(f"{f.name}: HEADER NOT PARSED: {lines[k][:100]!r}")
        continue
    lane, rnd, rel = m1["lane"], int(m1["round"]), m2["rel"]
    if rnd == 18 and lane == "a":
        src = r18 / "lane16PR18A" / rel
    elif rnd == 18 and lane == "b":
        src = r18 / "lane16PR18B" / rel
    elif rnd == 18 and lane == "o":
        src = r18 / "o" / rel
    elif rnd == 17 and lane == "o":
        src = r17 / "orch" / rel
    else:
        print(f"{f.name}: unexpected round/lane {rnd}/{lane}")
        continue
    if not src.is_file():
        print(f"{f.name}: SOURCE MISSING {src}")
        continue
    body = src.read_text(encoding="utf-8")
    shebang = ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    rebuilt = shebang + header(m1["date"], m1["round"], lane, m1["label"], rel) + body
    if rebuilt == text:
        equal += 1
        print(f"{f.name}: EQUAL to rebuild from {src.relative_to(src.parents[2]) if len(src.parents) > 2 else src}")
        continue
    print(f"{f.name}: DIFFERS from rebuild from {src}")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, rebuilt.split("\n"), lines, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for ln in rebuilt.split("\n")[i1:i2]:
            print(f"    rebuilt -{i1 + 1}: {ln[:220]!r}")
        for ln in lines[j1:j2]:
            print(f"    archived +{j1 + 1}: {ln[:220]!r}")
print(f"equal: {equal} of {len(list(arch_dir.glob('*.py')))}")
