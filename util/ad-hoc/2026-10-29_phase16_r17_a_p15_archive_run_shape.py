# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_archive_run_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 15: the shape of round 16's archive run output, against the lanes' directories.

From the archiver's output: EXCLUDED lines grouped by lane and first path component (a directory 'x/' or a top-level
file), COPY (left out), REFUSED and ARCHIVE lines counted. Then, for each lane directory, every .py file (outside
__pycache__) is classified as archived, excluded, or neither, so an exclude that matched nothing, or a file that fell
through, shows up.

Usage: python3 p15_archive_run_shape.py <archive run output> a=<lane dir> b=<lane dir>
"""

import re
import sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
lanes = dict(a.split("=", 1) for a in sys.argv[2:])
excl, arch = Counter(), []
excluded_paths, archived_paths, copies = set(), set(), []
for line in out:
    m = re.match(r"^EXCLUDED\s+(\w+): (.+)$", line)
    if m:
        lane, rel = m.groups()
        top = rel.split("/", 1)[0] + ("/" if "/" in rel else "")
        excl[(lane, top)] += 1
        excluded_paths.add((lane, rel))
        continue
    m = re.match(r"^ARCHIVE\s+(\w+): (.+) -> (.+)$", line)
    if m:
        arch.append(m.groups())
        archived_paths.add((m.group(1), m.group(2)))
        continue
    m = re.match(r"^COPY \(left out\)\s+(\w+): (.+)$", line)
    if m:
        copies.append(m.groups())
print("ARCHIVE lines:", len(arch), Counter(a[0] for a in arch))
print("COPY lines:", len(copies))
print("EXCLUDED by lane and top component:")
for (lane, top), n in sorted(excl.items()):
    print(f"   {lane} {top:40s} {n}")
for lane, d in lanes.items():
    root = Path(d)
    allpy = [f.relative_to(root).as_posix() for f in sorted(root.rglob("*.py")) if "__pycache__" not in f.parts]
    neither = [p for p in allpy if (lane, p) not in excluded_paths and (lane, p) not in archived_paths and (lane, p) not in set(copies)]
    print(f"lane {lane}: {len(allpy)} .py outside __pycache__; neither archived nor excluded nor a copy: {neither[:10]}")
    pyc = [f for f in root.rglob('*.py') if '__pycache__' in f.parts]
    print(f"   .py files under __pycache__: {len(pyc)}")
