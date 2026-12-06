#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_g5_r8_assignments.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p10: what the G5 rewrite changed in round 8's six rewritten probes.

For each archived round-8 probe carrying the rewrite's marker, compares reverse(archived) with the archived text line
by line and counts: rewritten assignments (str form, Path form), the added import line, and the marker line.
Usage: p10_g5_r8_assignments.py TOOLS FROZEN_PROBES
"""
import importlib.util
import sys
from pathlib import Path


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main(tools, frozen):
    g5 = load("p16_g5_p10", Path(tools) / "2026-10-24_phase16_home_path_literal_rewrite.py")
    tot = {"str": 0, "path": 0, "import": 0, "marker": 0}
    for p in sorted(Path(frozen).glob("2026-10-26_phase16_r8_*.py")):
        text = p.read_text(encoding="utf-8")
        if g5.MARKER not in text:
            continue
        c = {"str": 0, "path": 0, "import": 0, "marker": 0}
        for line in text.splitlines(keepends=True):
            if line == g5.MARKER:
                c["marker"] += 1
            elif line == g5.ADDED:
                c["import"] += 1
            elif g5.REV_STR.match(line.rstrip("\n")):
                c["str"] += 1
            elif g5.REV_PATH.match(line.rstrip("\n")):
                c["path"] += 1
        for k in tot:
            tot[k] += c[k]
        print(f"{p.name}: {c}")
    print(f"TOTAL {tot}; assignments {tot['str'] + tot['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
