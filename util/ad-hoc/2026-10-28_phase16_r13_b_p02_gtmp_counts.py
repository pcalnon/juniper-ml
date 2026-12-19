#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_gtmp_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: typ -> _typ.
"""Lane 16P-R13B probe p02: gate G-TMP counts on #2360 merged with main, on main's own changes, and on the branch.

Inputs (all written by plain git commands into mt/):
  lstree_<tag>.txt   `git ls-tree -r --format='%(objectname) %(path)' <rev>`
  gtmp_blobs.batch   `git cat-file --batch` over mt/gtmp_objids.txt (p01)
  baseline_96c5.json `git show 96c54b9f:conf/tmp_path_literal_baseline.json`
  ../branch_paths.txt `git diff --name-only f694a450 cc2bd0ba`
Counting uses juniper-ml#2360's checker at its head 96c54b9f (tools/), its in_scope() and literal_lines().
Prints counts only, never a line's text.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "tmp_path_literal_check_96c54b9f.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)


def read_batch(path: Path) -> dict:
    data = path.read_bytes()
    out, i = {}, 0
    while i < len(data):
        nl = data.index(b"\n", i)
        oid, _typ, size = data[i:nl].decode().split()
        size = int(size)
        out[oid] = data[nl + 1 : nl + 1 + size]
        i = nl + 1 + size + 1
    return out


def listing(tag: str) -> dict:
    res = {}
    for line in (HERE / "mt" / f"lstree_{tag}.txt").read_text(encoding="utf-8").splitlines():
        oid, _, p = line.partition(" ")
        if gtmp.in_scope(p):
            res[p] = oid
    return res


blobs = read_batch(HERE / "mt" / "gtmp_blobs.batch")
base = json.loads((HERE / "mt" / "baseline_96c5.json").read_text(encoding="utf-8"))
base_counts = base.get("files", base) if isinstance(base, dict) else {}
if not all(isinstance(v, int) for v in base_counts.values()):
    raise SystemExit(f"unexpected baseline shape: keys {list(base)[:5]}")


def counts(tag: str) -> dict:
    return {p: len(gtmp.literal_lines(blobs[o])) for p, o in listing(tag).items()}


trees = {t: counts(t) for t in ["merged_1f59", "c77b", "96c5", "cc2b", "ff6c"]}
print(f"baseline at 96c5: {len(base_counts)} files, {sum(base_counts.values())} lines")

for tag in ["96c5", "merged_1f59"]:
    over = {p: (n, base_counts.get(p, 0)) for p, n in trees[tag].items() if n > base_counts.get(p, 0)}
    under = {p: (n, base_counts.get(p, 0)) for p, n in trees[tag].items() if 0 < n < base_counts.get(p, 0) or (n == 0 and p in base_counts)}
    tot = {p: n for p, n in trees[tag].items() if n}
    print(f"[{tag}] literal files {len(tot)}, lines {sum(tot.values())}; over baseline: {len(over)}; under baseline: {len(under)}")
    for p, (n, b) in sorted(over.items()):
        print(f"   OVER  {p}: {n} > {b}")
    for p, (n, b) in sorted(under.items()):
        print(f"   UNDER {p}: {n} < {b}")
missing = sorted(p for p in base_counts if p not in trees["merged_1f59"])
print(f"baseline entries absent from the merged tree's scope: {len(missing)} {missing[:5]}")

# main's own in-scope changes since #2360's merge base
ch = sorted(p for p in set(trees["c77b"]) | set(trees["ff6c"]) if listing("c77b").get(p) != listing("ff6c").get(p))
print(f"main ff6c..c77b in-scope paths changed: {len(ch)}")
for p in ch:
    print(f"   {p}: ff6c={trees['ff6c'].get(p, '-')} c77b={trees['c77b'].get(p, '-')} baseline={base_counts.get(p, 0)}")

# the branch's own in-scope paths (Phase 16), at cc2bd0ba
bp = [l for l in (HERE / "branch_paths.txt").read_text(encoding="utf-8").splitlines() if gtmp.in_scope(l)]
bl = {p: trees["cc2b"].get(p, 0) for p in bp}
bl_nz = {p: n for p, n in bl.items() if n}
print(f"branch in-scope paths: {len(bp)}; with literal lines: {len(bl_nz)} files, {sum(bl_nz.values())} lines; in #2360's baseline: {sum(1 for p in bp if p in base_counts)}")
# what a regenerated baseline would hold once main has the branch and #2360 is merged with it
regen = {p: n for p, n in trees["merged_1f59"].items() if n}
regen.update(bl_nz)
print(f"regenerated baseline estimate (merged tree + branch): {len(regen)} files, {sum(regen.values())} lines")
adhoc = [p for p in regen if p.startswith("util/ad-hoc/")]
print(f"   of them under util/ad-hoc/: {len(adhoc)}")
