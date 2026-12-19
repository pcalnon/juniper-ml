#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_tree36ef.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: do the files of tmp/phase16-round34/orch/tree_36ef/ equal 36ef1019's?

usage: a1_tree36ef.py   (from forkA1/)

Lists every file under the kept tree, computes each one's git blob sha and compares it with the blob that
`git ls-tree -r 36ef1019` gives for that path (the lane's lstree_full_36ef.txt), and with the lane's ref_36ef/ copy.
Also lists the members of orch/tree_36ef.tar (names, sizes and times only) and compares each member's bytes with the
extracted file, and says whether the ten are exactly round 33's ten file constants.
"""
import hashlib
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
TREE = WT / "tmp/phase16-round34/orch/tree_36ef"
TAR = WT / "tmp/phase16-round34/orch/tree_36ef.tar"


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


listing = {}
for raw in (LANE / "lstree_full_36ef.txt").read_bytes().split(b"\n"):
    if raw:
        meta, path = raw.split(b"\t", 1)
        listing[path.decode()] = meta.decode().split()[2]

files = sorted(p for p in TREE.rglob("*") if p.is_file())
consts = dict(re.findall(r'^(\w+) = "([^"]+)"$', (WT / "tmp/phase16-round33/orch/template_mid_consts.txt").read_text(encoding="utf-8"), re.MULTILINE))
ok = 0
for p in files:
    rel = str(p.relative_to(TREE))
    data = p.read_bytes()
    sha = blob_sha(data)
    want = listing.get(rel)
    ref = (LANE / "ref_36ef" / rel)
    same_ref = ref.is_file() and ref.read_bytes() == data
    good = sha == want and same_ref
    ok += good
    print(f"{'EQUAL ' if good else 'DIFFER'} {sha[:8]} (36ef1019: {str(want)[:8]}) ref_36ef equal: {same_ref} {len(data):8d} {rel}")
print(f"{len(files)} files under tree_36ef; {ok} equal 36ef1019's blob; the set is round 33's {len(consts)} file constants: {sorted(str(p.relative_to(TREE)) for p in files) == sorted(consts.values())}")
with tarfile.open(TAR) as tf:
    members = [m for m in tf.getmembers() if m.isfile()]
    eq = 0
    for m in members:
        data = tf.extractfile(m).read()
        target = TREE / m.name
        same = target.is_file() and target.read_bytes() == data
        eq += same
    print(f"tree_36ef.tar: {len(members)} file members; {eq} equal the extracted files; names equal: {sorted(m.name for m in members) == sorted(str(p.relative_to(TREE)) for p in files)}")
