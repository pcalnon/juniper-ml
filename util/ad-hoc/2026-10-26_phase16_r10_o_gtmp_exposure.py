# Archived 2026-10-26: Phase 16 review, round 10, The orchestrator of round 10 (its re-derivations: the G-TMP exposure and pass split, the whole scope against #2360's baseline, and the AF_UNIX bound) (lane 'o').
# Its own probe, copied from the lane's scratch path 'gtmp_exposure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): io (from `import io`).
"""G-TMP exposure of this branch's files at a freeze, by juniper-ml#2360's own matcher and scope (read-only).

Usage: python3 gtmp_exposure.py <tar of the freeze's files> <file of the branch's changed paths> <label>

Counts, for every changed path in G-TMP's scope, the lines the checker counts (literal_lines), compares them with
#2360's baseline, and splits each round pass's literal lines into "inside SUBS" (the substitution strings),
"docstring" (the module docstring) and "other".
"""

import ast
import importlib.util
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "dl2360" / "tmp_path_literal_check.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

tar_path, paths_file, label = sys.argv[1], sys.argv[2], sys.argv[3]
changed = [p for p in Path(paths_file).read_text().split("\n") if p]
baseline = gtmp.load_baseline(HERE / "dl2360" / "tmp_path_literal_baseline.json")

with tarfile.open(tar_path) as tf:
    blobs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}

exposed = {}
for rel in changed:
    if not gtmp.in_scope(rel) or rel not in blobs:
        continue
    hits = gtmp.literal_lines(blobs[rel])
    over = len(hits) - baseline.get(rel, 0)
    if hits and over > 0:
        exposed[rel] = (len(hits), baseline.get(rel, 0), hits)

total = sum(n for n, _b, _h in exposed.values())
print(f"[{label}] exposure: {total} literal lines in {len(exposed)} files (baselined allowance for these: {sum(b for _n, b, _h in exposed.values())})")
dirs = {}
for rel in exposed:
    d = rel.rsplit("/", 1)[0]
    dirs[d] = dirs.get(d, 0) + 1
print(f"[{label}] by directory: {dirs}")


def split_pass(rel: str, hits):
    src = blobs[rel].decode("utf-8", errors="replace")
    tree = ast.parse(src)
    doc_rng = None
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant):
        doc_rng = (tree.body[0].lineno, tree.body[0].end_lineno)
    subs_rng = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBS" for t in node.targets):
            subs_rng = (node.lineno, node.end_lineno)
    inside = docl = other = 0
    for ln, _text in hits:
        if subs_rng and subs_rng[0] <= ln <= subs_rng[1]:
            inside += 1
        elif doc_rng and doc_rng[0] <= ln <= doc_rng[1]:
            docl += 1
        else:
            other += 1
    return inside, docl, other


passes = sorted(r for r in exposed if "ledger_round" in r and r.endswith("_corrections.py"))
tot_in = tot_doc = tot_other = 0
for rel in passes:
    n, _b, hits = exposed[rel]
    i, d, o = split_pass(rel, hits)
    tot_in, tot_doc, tot_other = tot_in + i, tot_doc + d, tot_other + o
    print(f"[{label}]   pass {rel}: {n} (inside SUBS {i}, docstring {d}, other {o})")
print(f"[{label}] passes: {len(passes)} files, {tot_in + tot_doc + tot_other} lines (inside SUBS {tot_in}, docstring {tot_doc}, other {tot_other})")
probes = [r for r in exposed if r not in passes]
print(f"[{label}] non-pass files: {len(probes)}, {sum(exposed[r][0] for r in probes)} lines")
r9 = [r for r in exposed if "phase16_r9_" in r]
print(f"[{label}] round-9 probes exposed: {len(r9)} files, {sum(exposed[r][0] for r in r9)} lines")
