#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_archived_are_own.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: is any of round 33's 107 archived lane probes a copy that the archiver could not recognise?

For each archived lane source (the ARCHIVE lines of tmp/phase16-round33/r33_archive_run.txt): (1) its git blob id
against the 44 blob listings (the archiver's own test; expect none), (2) its bytes against every .py file under the
worktree's tmp/phase16-round14 .. round32 scratch and round 33's o/ and orch/ (a lane's unrenamed or renamed copy of
an earlier round's scratch tool), and (3) its bytes against the body, below the header lines, of every archived
util/ad-hoc/*_phase16_r*_*.py file at 36ef1019 (a copy of an archived probe with its header stripped). Reads only.

usage: g_archived_are_own.py <tmp dir of the worktree> <ref_36ef root>
"""
import hashlib
import sys
from pathlib import Path

TMP, REF = Path(sys.argv[1]), Path(sys.argv[2])
R33 = TMP / "phase16-round33"
LANES = {"a": R33 / "lane16PR33A", "b": R33 / "lane16PR33B"}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


known = set()
for p in (R33 / "blobs").glob("*.txt"):
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            known.add(line.split(" ", 1)[0])
scratch = {}
n_scratch = 0
roots = [TMP / f"phase16-round{n}" for n in range(14, 33)] + [R33 / "o", R33 / "orch"]
for root in roots:
    if not root.is_dir():
        continue
    for f in root.rglob("*.py"):
        if "__pycache__" in f.parts or not f.is_file():
            continue
        n_scratch += 1
        scratch.setdefault(hashlib.sha256(f.read_bytes()).hexdigest(), f.relative_to(TMP).as_posix())
bodies = {}
for f in (REF / "util" / "ad-hoc").glob("*_phase16_r*_*.py"):
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    j = k
    while j < len(lines) and lines[j].startswith(("# Archived", "# Its own probe", "# Paths and ports", "# CodeQL fixes", "# Rewritten", "# Edited")):
        j += 1
    body = "\n".join(([lines[0]] if k else []) + lines[j:])
    bodies.setdefault(hashlib.sha256(body.encode("utf-8")).hexdigest(), f.name)
print(f"{len(known)} listed blob ids; {n_scratch} scratch .py files ({len(scratch)} distinct); {len(bodies)} archived bodies at 36ef1019")
hits = 0
total = 0
for ln in (R33 / "r33_archive_run.txt").read_text(encoding="utf-8").splitlines():
    if not ln.startswith("ARCHIVE"):
        continue
    lane, _, tail = ln[len("ARCHIVE          "):].partition(": ")
    rel = tail.split(" -> ")[0]
    data = (LANES[lane] / rel).read_bytes()
    total += 1
    why = []
    if blob_id(data) in known:
        why.append("blob in a listing")
    h = hashlib.sha256(data).hexdigest()
    if h in scratch:
        why.append("bytes == " + scratch[h])
    if h in bodies:
        why.append("bytes == body of " + bodies[h])
    if why:
        hits += 1
        print(f"  {lane}: {rel}: {'; '.join(why)}")
print(f"archived lane sources checked: {total}; copies found: {hits}")
