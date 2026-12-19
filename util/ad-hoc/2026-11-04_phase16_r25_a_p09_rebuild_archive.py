#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 09: rebuild each of round 24's 50 archived files from its scratch source under the
archiver's header (util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py's header() and shebang rule), and diff the
rebuild against the archived copy. Lane labels for a and b are taken from round 24's wrapper (o/r24_archive_lanes.py);
lane o's from its archived header (and checked against r24_o_archive_run.txt's label when present).
Usage: python3 p09_rebuild_archive.py <arch_dir> <round24 tmp dir>"""
import difflib
import re
import sys
from pathlib import Path

arch, r24 = Path(sys.argv[1]), Path(sys.argv[2])
wrapper = (r24 / "o/r24_archive_lanes.py").read_text(encoding="utf-8")
labels = {}
for m in re.finditer(r'"([ab])=lane16PR24[AB]=(.*?)",\n', wrapper):
    labels[m.group(1)] = m.group(2)
SRC = {"a": r24 / "lane16PR24A", "b": r24 / "lane16PR24B", "o": r24 / "o"}
H1 = re.compile(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '([abo])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '(.+)'; content unchanged below this header\.$")
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"


def header(date, rnd, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {rnd}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


same = differ = 0
olabels = set()
for f in sorted(arch.glob("*.py")):
    text = f.read_text(encoding="utf-8")
    lines = text.split("\n")
    off = 1 if lines[0].startswith("#!") else 0
    m1, m2 = H1.match(lines[off]), H2.match(lines[off + 1])
    if not (m1 and m2):
        print(f"{f.name}: header not parsed")
        continue
    date, rnd, label, lane = m1.groups()
    rel = m2.group(1)
    if lane in labels and label != labels[lane]:
        print(f"{f.name}: label differs from the wrapper's")
    if lane == "o":
        olabels.add(label)
    src = SRC[lane] / rel
    want_name = f"{date}_phase16_r{rnd}_{lane}_{rel.replace('/', '_')}"
    if f.name != want_name:
        print(f"{f.name}: name differs from the archiver's target {want_name}")
    if not src.exists():
        print(f"{f.name}: SOURCE MISSING {src}")
        continue
    body = src.read_text(encoding="utf-8")
    shebang = ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    expect = shebang + header(date, rnd, lane, label, rel) + body
    if expect == text:
        same += 1
    else:
        differ += 1
        print(f"--- {f.name} differs from its rebuild:")
        for d in difflib.unified_diff(expect.split("\n"), text.split("\n"), "rebuild", "archived", n=0, lineterm=""):
            print("   " + d[:200])
print(f"same {same}, differ {differ}; lane-o labels: {len(olabels)}")
for lab in olabels:
    print(f"   o label ({len(lab)} chars)")
