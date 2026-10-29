#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_gtmp_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: m -> _m.
"""Lane 16P-R15B probe p05: G-TMP whole scope on #2360's heads, by #2360's own `literal_lines` and baseline.

For two composed trees (mt/M_inscope.txt: #2360 merged with main c5350c98; mt/T_inscope.txt: the same with the
Phase 16 freeze 216b4985 on main), prints what the whole-scope step would print in summary (files over the
baseline, files and literal lines in scope), and the figures a regenerated baseline would state: files, lines,
files under util/ad-hoc/, and dated ones (a name starting YYYY-MM-DD_), the convention doc's §4.6 shape. Also
prints the baseline's own figures in that shape as a control, and the over-baseline files that are not Phase 16's.
Writes mt/T_over.txt. No git.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catbatch import read_batch  # noqa: E402

DATED = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_")


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp96c5", HERE / "tools" / "tmp_path_literal_check_96c5.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rows(path):
    out = []
    for line in path.read_text().splitlines():
        _m, o, p = line.split(" ", 2)
        out.append((p, o))
    return out


def figures(counts):
    files = len(counts)
    lines = sum(counts.values())
    adhoc = [p for p in counts if p.startswith("util/ad-hoc/")]
    dated = [p for p in adhoc if DATED.match(p)]
    return files, lines, len(adhoc), len(dated)


def main():
    chk = load_checker()
    blobs = read_batch(HERE / "mt" / "inscope_blobs.bin")
    base = json.loads((HERE / "tools" / "baseline_96c5.json").read_text())["files"]
    print("baseline 96c54b9f: files %d, lines %d, util/ad-hoc %d, dated %d" % figures(base))
    branch = set((HERE / "mt" / "branch_paths.txt").read_text().split())
    for label, fname in (("#2360 + main c5350c98", "M_inscope.txt"), ("#2360 + main c5350c98 + Phase 16 216b4985", "T_inscope.txt")):
        counts = {}
        for p, o in rows(HERE / "mt" / fname):
            hits = chk.literal_lines(blobs[o])
            if hits:
                counts[p] = len(hits)
        over = sorted(p for p, n in counts.items() if n > base.get(p, 0))
        under = sorted(p for p, n in base.items() if counts.get(p, 0) < n)
        nfiles = len(rows(HERE / "mt" / fname))
        print(f"\n{label}: scope {nfiles} files, {sum(counts.values())} literal lines in {len(counts)} files")
        print(f"   over the baseline: {len(over)} files ({len([p for p in over if p in branch])} of them Phase 16's); under: {len(under)}")
        print("   regenerated-baseline figures: files %d, lines %d, util/ad-hoc %d, dated %d" % figures(counts))
        for p in [p for p in over if p not in branch]:
            print(f"   over, not Phase 16's: {p} {counts[p]} > {base.get(p, 0)}")
        for p in under[:10]:
            print(f"   under: {p} {counts.get(p, 0)} < {base[p]}")
        if fname == "T_inscope.txt":
            (HERE / "mt" / "T_over.txt").write_text("".join(f"{p} {counts[p]}\n" for p in over))
            p16 = {p: n for p, n in counts.items() if p in branch}
            print("   Phase 16's own: files %d, lines %d, util/ad-hoc %d, dated %d" % figures(p16))
    return 0


if __name__ == "__main__":
    sys.exit(main())
