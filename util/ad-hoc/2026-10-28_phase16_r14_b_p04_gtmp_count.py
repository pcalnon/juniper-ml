#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_gtmp_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: typ -> _typ.
"""Lane 16P-R14B probe p04: G-TMP's whole-scope verdict on a tree, from a ``git cat-file --batch`` dump.

Usage: p04_gtmp_count.py <ids.paths file> <batch dump> <baseline json> [label]
Loads #2360's checker copy ``tools/tmp_path_literal_check_96c5.py`` as a module (it is this repository's own
code, read from git objects) and applies its ``literal_lines`` to each blob, then judges each count against
the baseline as its ``check`` does: FAIL when a file exceeds its allowance (absent = 0), NOTE when below.
Prints totals and every FAIL and NOTE path with counts, never a line's text.
"""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp_checker_96c5", HERE / "tools" / "tmp_path_literal_check_96c5.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker_96c5"] = mod
    spec.loader.exec_module(mod)
    return mod


def read_batch(dump):
    data = Path(dump).read_bytes()
    out = []
    i = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        header = data[i:nl].decode()
        sha, _typ, size = header.split(" ")
        size = int(size)
        body = data[nl + 1 : nl + 1 + size]
        out.append((sha, body))
        i = nl + 1 + size + 1
    return out


def main():
    paths_file, dump, baseline_file = sys.argv[1], sys.argv[2], sys.argv[3]
    label = sys.argv[4] if len(sys.argv) > 4 else ""
    mod = load_checker()
    rows = [ln.split(" ", 1) for ln in Path(paths_file).read_text(encoding="utf-8").splitlines()]
    blobs = read_batch(dump)
    assert len(blobs) == len(rows), (len(blobs), len(rows))
    counts = {}
    for (sha, path), (bsha, body) in zip(rows, blobs):
        assert sha == bsha
        n = len(mod.literal_lines(body))
        if n:
            counts[path] = n
    allowed = json.loads(Path(baseline_file).read_text(encoding="utf-8"))["files"]
    over = sorted((p, n, allowed.get(p, 0)) for p, n in counts.items() if n > allowed.get(p, 0))
    under = sorted((p, n, a) for p, a in allowed.items() if counts.get(p, 0) < a)
    print(f"[{label}] files with literal lines: {len(counts)}, lines: {sum(counts.values())}; baseline files {len(allowed)}, lines {sum(allowed.values())}")
    print(f"[{label}] FAIL (over baseline): {len(over)}")
    for p, n, a in over:
        print(f"   FAIL {p} {n} > {a}")
    print(f"[{label}] NOTE (below baseline): {len(under)}")
    for p, n, a in under[:40]:
        print(f"   NOTE {p} {counts.get(p, 0)} < {a}")
    adhoc = sum(n for p, n in counts.items() if p.startswith("util/ad-hoc/"))
    print(f"[{label}] lines under util/ad-hoc/: {adhoc} in {sum(1 for p in counts if p.startswith('util/ad-hoc/'))} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
