#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_gtmp_pass_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 04: which files are "the round passes", and what each holds, by #2360's checker.

Lists every in-scope file whose name holds ``corrections`` or ``ledger_round`` at 76d5f2c7, 0f552d03 and 6a098df8,
with its G-TMP line count, and then the branch's G-TMP files that are NOT such a file, grouped by name pattern.
"""

import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = {"__name__": "tmp_path_literal_check"}
exec(compile((HERE / "dl2360" / "tmp_path_literal_check.py.txt").read_text(encoding="utf-8"), "c.py", "exec"), NS)
in_scope = NS["in_scope"]
literal_lines = NS["literal_lines"]


def load(rev):
    out = {}
    with tarfile.open(HERE / "tars" / f"scope_{rev}.tar") as tf:
        for m in tf.getmembers():
            if m.isfile() and not m.issym() and in_scope(m.name):
                out[m.name] = tf.extractfile(m).read()
    return out


def group(name):
    b = name.rsplit("/", 1)[-1]
    b = re.sub(r"^\d{4}-\d{2}-\d{2}_", "", b)
    m = re.match(r"(phase1[26]_r\d+_[ab]?)", b)
    if m:
        return m.group(1).rstrip("_")
    m = re.match(r"(phase1[26]_r\d+)", b)
    if m:
        return m.group(1)
    return b


def main():
    base = load("f694a450")
    for rev in ("76d5f2c7", "0f552d03", "6a098df8"):
        tree = load(rev)
        print(f"== {rev}")
        tot = 0
        for r in sorted(tree):
            if ("corrections" in r or "ledger_round" in r) and r.startswith("util/ad-hoc/"):
                n = len(literal_lines(tree[r]))
                tot += n
                mark = "branch" if base.get(r) != tree[r] else "main"
                print(f"   {n:3d}  {mark:6s} {r}")
        print(f"   total in these files: {tot}")
        branch = {r: len(literal_lines(d)) for r, d in tree.items() if base.get(r) != d}
        branch = {r: n for r, n in branch.items() if n}
        c = Counter()
        f = Counter()
        for r, n in branch.items():
            if "corrections" in r:
                continue
            c[group(r)] += n
            f[group(r)] += 1
        print("   other branch files with G-TMP lines, by group (lines/files):")
        for g in sorted(c):
            print(f"      {g:60s} {c[g]:3d} / {f[g]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
