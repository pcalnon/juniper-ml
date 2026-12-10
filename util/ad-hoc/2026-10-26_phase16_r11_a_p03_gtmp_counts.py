#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_gtmp_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 03: gate G-TMP's figures, by juniper-ml#2360's own checker, at 76d5f2c7, 0f552d03 and 6a098df8.

Loads ``dl2360/tmp_path_literal_check.py.txt`` (#2360's checker at its head ``8563b535``, downloaded by ``gh api``)
and uses its ``in_scope`` and ``literal_lines`` on the in-scope files of ``tars/scope_<rev>.tar`` (``git archive`` of
the checker's ``SCOPE_DIRS`` at each commit). A symlink is skipped, as the checker skips one.

- "This branch's files": in-scope files absent at ``f694a450`` or whose bytes differ from ``f694a450``'s.
- The round passes: ``util/ad-hoc/*_phase16_ledger_round<N>_corrections.py``. Each literal line of a pass is classed
  by ``ast`` as inside the module docstring, inside a string of the ``SUBS`` list, or elsewhere.
- Against #2360's baseline (``dl2360/tmp_path_literal_baseline.json.txt``): this tree's other files over or under it,
  and baseline entries absent from the tree.
"""

import ast
import json
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = {"__name__": "tmp_path_literal_check"}
SRC = (HERE / "dl2360" / "tmp_path_literal_check.py.txt").read_text(encoding="utf-8")
exec(compile(SRC, "tmp_path_literal_check.py", "exec"), NS)
in_scope = NS["in_scope"]
literal_lines = NS["literal_lines"]
PASS_RE = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_ledger_round(\d+)_corrections\.py$")
R10_PROBE_RE = re.compile(r"^util/ad-hoc/2026-10-26_phase16_r10_[ab]_.*\.py$")


def load(rev):
    out = {}
    with tarfile.open(HERE / "tars" / f"scope_{rev}.tar") as tf:
        for m in tf.getmembers():
            if m.issym() or m.islnk() or not m.isfile():
                continue
            if in_scope(m.name):
                out[m.name] = tf.extractfile(m).read()
    return out


def classify(data):
    tree = ast.parse(data.decode("utf-8"))
    doc = None
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant) and isinstance(tree.body[0].value.value, str):
        doc = (tree.body[0].lineno, tree.body[0].end_lineno)
    subs = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBS" for t in node.targets):
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    subs.append((sub.lineno, sub.end_lineno))
    res = {"doc": 0, "subs": 0, "other": 0}
    other_lines = []
    for number, text in literal_lines(data):
        if doc and doc[0] <= number <= doc[1]:
            res["doc"] += 1
        elif any(a <= number <= b for a, b in subs):
            res["subs"] += 1
        else:
            res["other"] += 1
            other_lines.append((number, text[:100]))
    return res, other_lines


def main():
    base = load("f694a450")
    baseline = json.loads((HERE / "dl2360" / "tmp_path_literal_baseline.json.txt").read_text(encoding="utf-8"))["files"]
    print(f"f694a450: in-scope files {len(base)}; conf/tmp_path_literal_baseline.json present: {'conf/tmp_path_literal_baseline.json' in base}")
    print(f"#2360 baseline: {len(baseline)} entries, {sum(baseline.values())} lines")
    for rev in ("76d5f2c7", "0f552d03", "6a098df8"):
        tree = load(rev)
        branch = sorted(r for r in tree if base.get(r) != tree[r])
        hits = {r: literal_lines(tree[r]) for r in branch}
        hits = {r: h for r, h in hits.items() if h}
        n_lines = sum(len(h) for h in hits.values())
        outside_adhoc = [r for r in hits if not r.startswith("util/ad-hoc/")]
        print(f"\n== {rev}: branch in-scope files {len(branch)}; with G-TMP lines: {len(hits)} files, {n_lines} lines; outside util/ad-hoc/: {outside_adhoc}")
        print(f"   branch files the baseline lists: {sorted(set(branch) & set(baseline))}")
        passes = sorted((int(PASS_RE.match(r).group(1)), r) for r in tree if PASS_RE.match(r))
        tot = {"doc": 0, "subs": 0, "other": 0}
        per = []
        for n, r in passes:
            c, other = classify(tree[r])
            for k in tot:
                tot[k] += c[k]
            per.append((n, c["subs"], c["doc"], c["other"]))
            for o in other:
                print(f"   OTHER in round {n} pass: {o}")
        print(f"   passes: {len(passes)} (rounds {[n for n, _ in passes]}); lines {sum(tot.values())} = subs {tot['subs']} + doc {tot['doc']} + other {tot['other']}")
        print(f"   per pass (round, subs, doc, other): {per}")
        probes = [r for r in tree if R10_PROBE_RE.match(r)]
        if probes:
            ph = {r: literal_lines(tree[r]) for r in probes}
            ph = {r: h for r, h in ph.items() if h}
            print(f"   round-10 probes: {len(probes)}; with G-TMP lines: {len(ph)} files, {sum(len(h) for h in ph.values())} lines")
        # Against the baseline: the whole scope.
        counts = {r: len(literal_lines(d)) for r, d in tree.items()}
        counts = {r: n for r, n in counts.items() if n}
        others = {r: n for r, n in counts.items() if r not in branch}
        over_other = sorted((r, n, baseline.get(r, 0)) for r, n in others.items() if n > baseline.get(r, 0))
        under_other = sorted((r, others.get(r, 0), n) for r, n in baseline.items() if r not in branch and others.get(r, 0) < n)
        absent = sorted(r for r in baseline if r not in tree)
        print(f"   other files over the baseline: {len(over_other)}")
        for x in over_other:
            print(f"      OVER {x}")
        print(f"   baseline entries under (this tree's count < baseline), incl. absent: {len(under_other)}")
        for x in under_other:
            print(f"      UNDER {x}")
        print(f"   baseline entries absent from this tree: {absent}")
        print(f"   whole scope: {len(counts)} files, {sum(counts.values())} lines; branch {len(hits)}/{n_lines}; other {len(others)}/{sum(others.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
