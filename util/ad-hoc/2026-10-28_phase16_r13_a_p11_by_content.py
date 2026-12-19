#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_by_content.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 11: re-derive round 12's by-content split of the archive runs' EXCLUDED files.

Reads (read-only) tmp/phase16-round12/r12_archive_run.txt and o/r12_archive_run.txt, hashes each excluded file in its
lane directory as a git blob, and looks the id up in the 23 blob listings in tmp/phase16-round12/blobs/. Also counts
the .py files under each lane directory now, against the run's total, in case the scratch moved since.
"""

import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
R12 = HERE.parent.parent / "phase16-round12"
known = set()
listings = sorted((R12 / "blobs").glob("*.txt"))
for p in listings:
    for ln in p.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            known.add(ln.split(" ", 1)[0])
print("listings", len(listings), "ids", len(known))


def blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def split(run, roots):
    rec, notrec, missing, n = 0, [], [], 0
    for ln in run.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^EXCLUDED\s+(\w+): (.+)$", ln)
        if not m:
            continue
        n += 1
        f = roots[m.group(1)] / m.group(2)
        if not f.exists():
            missing.append((m.group(1), m.group(2)))
            continue
        if blob(f.read_bytes()) in known:
            rec += 1
        else:
            notrec.append((m.group(1), m.group(2)))
    return n, rec, notrec, missing


n, rec, notrec, missing = split(R12 / "r12_archive_run.txt", {"a": R12 / "lane16PR12A", "b": R12 / "lane16PR12B"})
print(f"lanes: excluded {n}, recognised {rec}, not recognised {len(notrec)} {notrec[:5]}, missing now {len(missing)} {missing[:5]}")
n, rec, notrec, missing = split(R12 / "o" / "r12_archive_run.txt", {"o": R12})
print(f"orchestrator: excluded {n}, recognised {rec}, not recognised {len(notrec)}, missing now {len(missing)}")
nr = sorted({p[1].split("/")[0] if "/" in p[1] else p[1] for p in notrec})
print("   orchestrator's not-recognised, by top entry:", nr[:40])
for lane, d in (("a", R12 / "lane16PR12A"), ("b", R12 / "lane16PR12B")):
    now = [p for p in d.rglob("*.py") if "__pycache__" not in p.parts]
    print(f"lane {lane}: .py files now {len(now)}")
now_o = [p for p in R12.rglob("*.py") if "__pycache__" not in p.parts]
print(f"tmp/phase16-round12 .py files now (all): {len(now_o)}")
