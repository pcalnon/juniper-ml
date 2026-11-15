#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_excluded_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: class each of the 452 lane .py sources round 33's archive excluded.

For each (lane, rel) in g_excluded_sources.txt (written by g_rebuild_check.py from the driver's globs): its git blob
id against the union of round 33's 44 blob listings (tmp/phase16-round33/blobs/); if not there, against the blobs of
#2360's heads 96c54b9f and 0b256139 (`git ls-tree -r` outputs made beforehand); if not there, byte equality with the
scratch file at the path after its first '/tmp/' (the lanes' buildroot/moveroot/testroot copies of
tmp/phase16-roundNN/o/ tools), read from the worktree's tmp/; else UNRECOGNISED. Also every other suffix under the
lanes' directories is counted, since the archiver takes .py only.

usage: g_excluded_classes.py <tmp/phase16-round33 dir> <excluded list> <lstree 96c5> <lstree 0b25> <worktree root>
"""
import collections
import hashlib
import sys
from pathlib import Path

R33, LIST, L96, L0B, WT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
LANES = {"a": R33 / "lane16PR33A", "b": R33 / "lane16PR33B"}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


known = set()
n_list = 0
for p in sorted((R33 / "blobs").glob("*.txt")):
    n_list += 1
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            known.add(line.split(" ", 1)[0])


def tree_ids(path):
    ids = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        meta, _, name = raw.partition("\t")
        ids[meta.split()[2]] = name
    return ids


t96, t0b = tree_ids(L96), tree_ids(L0B)
classes = collections.Counter()
per_lane = collections.Counter()
rows = []
for line in LIST.read_text(encoding="utf-8").splitlines():
    lane, _, rel = line.partition(": ")
    data = (LANES[lane] / rel).read_bytes()
    bid = blob_id(data)
    if bid in known:
        cls = "recognised by a blob listing"
    elif bid in t96:
        cls = f"copy of 96c54b9f:{t96[bid]}"
    elif bid in t0b:
        cls = f"copy of 0b256139:{t0b[bid]}"
    else:
        cls = "UNRECOGNISED"
        if "/tmp/" in "/" + rel:
            tail = ("/" + rel).split("/tmp/", 1)[1]
            cand = WT / "tmp" / tail
            if cand.is_file():
                cls = "byte copy of scratch tmp/" + tail if cand.read_bytes() == data else "DIFFERS from scratch tmp/" + tail
    classes[cls.split(":")[0] if cls.startswith("copy of") else cls.split(" tmp/")[0]] += 1
    per_lane[lane] += 1
    if not cls.startswith("recognised"):
        rows.append((lane, rel, cls))
print(f"{n_list} listings, {len(known)} distinct blob ids; excluded {sum(per_lane.values())} ({dict(per_lane)})")
for k, v in sorted(classes.items()):
    print(f"  {v:4d}  {k}")
print("not recognised by a listing:")
for lane, rel, cls in rows:
    print(f"   {lane}: {rel}: {cls}")
# other suffixes under the lanes' directories (never candidates: the archiver takes *.py only)
for lane, root in LANES.items():
    suff = collections.Counter()
    for f in root.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts:
            suff[f.suffix or "(none)"] += 1
    print(f"lane {lane}: files by suffix (not under __pycache__): {dict(sorted(suff.items(), key=lambda kv: -kv[1])[:12])}; .py {suff['.py']}")
