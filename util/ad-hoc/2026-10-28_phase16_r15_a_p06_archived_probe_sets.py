#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_archived_probe_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p06: which set of util/ad-hoc/ files is "the 656 archived probes" of round 14's record (and
round 13's 597)? Counts candidate sets at 216b4985 (gitobj/adhoc_216b4985.tar) and at c5bb0300 (the same minus the
paths round 14 added, from r14_diff_namestatus.txt), then runs the G5 tool's rewrite (no --reverse) on the 656-set
candidates in memory and reports anything it would rewrite or refuse. Writes nothing.
"""

import fnmatch
import importlib.util
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_tool():
    spec = importlib.util.spec_from_file_location("g5_tool_216", HERE / "g5" / "g5_tool_216.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["g5_tool_216"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    files = {}
    with tarfile.open(HERE / "gitobj" / "adhoc_216b4985.tar") as tf:
        for m in tf.getmembers():
            if m.isfile():
                files[m.name] = tf.extractfile(m).read()
    added = set()
    for line in (HERE / "r14_diff_namestatus.txt").read_text(encoding="utf-8").splitlines():
        st, path = line.split("\t", 1)
        if st == "A":
            added.add(path)
    names = sorted(files)
    c5 = [n for n in names if n not in added]
    cands = {
        "10-10 lane probes phase12_r[0-9]*": lambda n: fnmatch.fnmatch(n, "util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py"),
        "phase16 r[0-9]* (lanes + o)": lambda n: re.match(r"util/ad-hoc/2026-10-2\d_phase16_r\d+_[a-z]_.*\.py$", n) is not None,
        "phase12 r* + phase16 r*": lambda n: fnmatch.fnmatch(n, "util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py") or re.match(r"util/ad-hoc/2026-10-2\d_phase16_r\d+_[a-z]_.*\.py$", n) is not None,
        "phase1[26] any _r*": lambda n: re.match(r"util/ad-hoc/2026-10-\d\d_phase1[26]_r.*\.py$", n) is not None,
        "all 2026-10-* phase1[26] .py": lambda n: re.match(r"util/ad-hoc/2026-10-\d\d_phase1[26]_.*\.py$", n) is not None,
        "all 2026-10-* .py": lambda n: re.match(r"util/ad-hoc/2026-10-\d\d_.*\.py$", n) is not None,
    }
    for label, pred in cands.items():
        a = [n for n in names if pred(n)]
        b = [n for n in c5 if pred(n)]
        print(f"{label:40} at 216b4985: {len(a):4}   at c5bb0300: {len(b):4}")
    tool = load_tool()
    target = [n for n in names if cands["phase12 r* + phase16 r*"](n)]
    rewrites, refusals = [], []
    for n in target:
        text = files[n].decode("utf-8")
        try:
            _new, changes = tool.rewrite(text)
        except ValueError as e:
            refusals.append((n, str(e)))
            continue
        if changes:
            rewrites.append((n, len(changes)))
    print(f"G5 rewrite (no --reverse) over 'phase12 r* + phase16 r*' ({len(target)} files): {len(rewrites)} to rewrite, {len(refusals)} refused")
    for r in rewrites + refusals:
        print("   ", r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
