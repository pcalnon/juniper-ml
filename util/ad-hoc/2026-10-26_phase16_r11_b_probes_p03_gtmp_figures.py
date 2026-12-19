#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p03_gtmp_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p03: gate G-TMP's figures for this branch at 76d5f2c7, 0f552d03 and 6a098df8.

Uses juniper-ml#2360's own checker (downloaded at its head 8563b535 as a .txt file and loaded with
SourceFileLoader, never executed as a script) and its baseline (also a .txt download). Reads tars made by
plain ``git archive`` commands and the branch's changed-path lists made by plain ``git diff --name-only``.

Prints, per freeze: the branch files over #2360's baseline (lines, files), the passes' split (inside the
SUBS assignment, in the module docstring, elsewhere), the probes by round, and whether #2360's baseline
lists any of this branch's files. At 6a098df8 it also runs the whole-scope comparison (non-branch files over
or under the baseline, baseline entries absent from the tree), and simulates Order B's regeneration: the
baseline #2360 would write on a tree that holds its own counts plus this branch's files.
"""
import ast
import importlib.machinery
import importlib.util
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
DL = SCR / "dl2360"
loader = importlib.machinery.SourceFileLoader("gtmp2360", str(DL / "tmp_path_literal_check.py.txt"))
spec = importlib.util.spec_from_loader("gtmp2360", loader)
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp2360"] = gtmp
loader.exec_module(gtmp)

baseline = gtmp.load_baseline(DL / "tmp_path_literal_baseline.json.txt")
print("baseline entries:", len(baseline), "lines:", sum(baseline.values()))


def blobs_of(tar):
    out = {}
    with tarfile.open(tar) as tf:
        for m in tf.getmembers():
            if m.isfile():
                out[m.name] = tf.extractfile(m).read()
    return out


def split_pass(src_bytes, hits):
    src = src_bytes.decode("utf-8", errors="replace")
    tree = ast.parse(src)
    doc = None
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant):
        doc = (tree.body[0].lineno, tree.body[0].end_lineno)
    subs = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBS" for t in node.targets):
            subs = (node.lineno, node.end_lineno)
    i = d = o = 0
    for ln, _ in hits:
        if subs and subs[0] <= ln <= subs[1]:
            i += 1
        elif doc and doc[0] <= ln <= doc[1]:
            d += 1
        else:
            o += 1
    return i, d, o, subs is not None


def report(label, tar, names_file):
    blobs = blobs_of(tar)
    branch = [p for p in Path(names_file).read_text().split("\n") if p]
    listed = [p for p in branch if p in baseline]
    print(f"\n[{label}] branch paths {len(branch)}; in G-TMP scope {sum(1 for p in branch if gtmp.in_scope(p))}; listed in #2360's baseline: {listed}")
    exposed = {}
    for rel in branch:
        if not gtmp.in_scope(rel) or rel not in blobs:
            continue
        hits = gtmp.literal_lines(blobs[rel])
        if len(hits) > baseline.get(rel, 0):
            exposed[rel] = hits
    tot = sum(len(h) for h in exposed.values())
    dirs = defaultdict(int)
    for rel in exposed:
        dirs[rel.rsplit("/", 1)[0]] += 1
    print(f"[{label}] exposure: {tot} lines in {len(exposed)} files; by directory {dict(dirs)}")
    passes = sorted(r for r in exposed if re.search(r"_ledger_round\d+_corrections\.py$", r))
    ti = td = to = 0
    for rel in passes:
        i, d, o, has = split_pass(blobs[rel], exposed[rel])
        ti, td, to = ti + i, td + d, to + o
        print(f"[{label}]   {rel}: {len(exposed[rel])} (inside SUBS {i}, docstring {d}, other {o}{'' if has else ', NO SUBS'})")
    print(f"[{label}] passes: {len(passes)} files, {ti + td + to} lines (inside SUBS {ti}, docstring {td}, other {to})")
    p16 = sorted(r for r in passes if "phase16" in r)
    p12 = sorted(r for r in passes if "phase12" in r)
    print(f"[{label}]   of which phase16 passes {len(p16)} ({sum(len(exposed[r]) for r in p16)} lines), 2026-10-10 passes {len(p12)} ({sum(len(exposed[r]) for r in p12)} lines)")
    rest = [r for r in exposed if r not in passes]
    byround = defaultdict(lambda: [0, 0])
    for rel in rest:
        m = re.search(r"phase16_r(\d+)_", rel)
        key = f"phase16 r{m.group(1)} probes" if m else ("2026-10-10 lane probes" if re.search(r"2026-10-10_phase12_r\d", rel) else "other: " + rel.rsplit("/", 1)[1])
        byround[key][0] += 1
        byround[key][1] += len(exposed[rel])
    print(f"[{label}] non-pass files: {len(rest)}, {sum(len(exposed[r]) for r in rest)} lines")
    for k in sorted(byround):
        print(f"[{label}]   {k}: {byround[k][0]} files, {byround[k][1]} lines")
    return blobs, branch, exposed


report("76d5f2c7", SCR / "t76_adhoc.tar", SCR / "branch_names_76.txt")
report("0f552d03", SCR / "t0f_adhoc.tar", SCR / "branch_names_0f.txt")
blobs, branch, exposed = report("6a098df8", SCR / "t6a_scope.tar", SCR / "branch_names.txt")

# round 10's probes alone
r10 = sorted(r for r in branch if "phase16_r10_" in r)
held = {r: len(gtmp.literal_lines(blobs[r])) for r in r10 if r in blobs}
print(f"\n[6a098df8] round-10 probes: {len(r10)} files; holding G-TMP lines: {sum(1 for n in held.values() if n)} files, {sum(held.values())} lines")
for r, n in sorted(held.items()):
    if n:
        print(f"    {n}  {r}")
p10 = "util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py"
if p10 in blobs:
    h = gtmp.literal_lines(blobs[p10])
    i, d, o, _ = split_pass(blobs[p10], h)
    print(f"[6a098df8] round 10's pass: {len(h)} lines (inside SUBS {i}, docstring {d}, other {o})")

# whole scope at 6a098df8 against #2360's baseline
bset = set(branch)
counts = {rel: len(gtmp.literal_lines(data)) for rel, data in blobs.items() if gtmp.in_scope(rel)}
over = sorted((r, n, baseline.get(r, 0)) for r, n in counts.items() if r not in bset and n > baseline.get(r, 0))
under = sorted((r, n, baseline.get(r, 0)) for r, n in counts.items() if r not in bset and n < baseline.get(r, 0))
missing = sorted(r for r in baseline if r not in counts)
print(f"\n[6a098df8 whole scope] non-branch files OVER #2360's baseline: {len(over)}")
for r, n, b in over:
    print(f"    {r}: {n} against {b}")
print(f"[6a098df8 whole scope] non-branch files UNDER #2360's baseline: {len(under)}")
for r, n, b in under:
    print(f"    {r}: {n} against {b}")
print(f"[6a098df8 whole scope] baseline entries absent from the tree: {len(missing)}")
for r in missing:
    print(f"    {r}: {baseline[r]}")

# Order B simulation: #2360's tree is assumed to match its own baseline (its test asserts it); add the branch's files.
sim = dict(baseline)
for rel in branch:
    if gtmp.in_scope(rel) and rel in blobs:
        n = len(gtmp.literal_lines(blobs[rel]))
        if n:
            sim[rel] = n
added = sorted(set(sim) - set(baseline))
print(f"\n[Order B simulation] regenerated baseline: {len(sim)} entries, {sum(sim.values())} lines; added {len(added)} entries ({sum(sim[r] for r in added)} lines); changed non-branch entries: 0 by construction")
text = gtmp.render_baseline(sim)
print("[Order B simulation] rendered form round-trips:", gtmp.render_baseline(__import__('json').loads(text)["files"]) == text)
