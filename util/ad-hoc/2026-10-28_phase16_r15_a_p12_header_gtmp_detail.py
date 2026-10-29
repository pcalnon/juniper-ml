#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_header_gtmp_detail.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p12: for the archived files whose header names /tmp (p11), print each matching header line's
number, whether #2360's G-TMP pattern matches it (not just the substring), and the match's context; and print round 11's
p13 hand-edit line in full. Reads ext216/ and gitobj/gtmp/. Writes nothing.
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp_checker", HERE / "gitobj" / "gtmp" / "tmp_path_literal_check.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    chk = load_checker()
    root = HERE / "ext216" / "util" / "ad-hoc"
    pats = [re.compile(r"2026-10-26_phase16_r(9|10)_b_.*\.py$"), re.compile(r"2026-10-26_phase16_r11_a_p13_.*\.py$")]
    per_file = {}
    for f in sorted(root.iterdir()):
        if not any(p.match(f.name) for p in pats):
            continue
        lines = f.read_text(encoding="utf-8").split("\n")
        for no, ln in enumerate(lines[:6], 1):
            if not ln.startswith("#"):
                continue
            m = chk.PATTERN.search(ln)
            if m:
                per_file.setdefault(f.name, []).append((no, ln[max(0, m.start() - 40): m.end() + 40]))
        all_hits = chk.literal_lines(f.read_bytes())
        per_file.setdefault(f.name, [])
        per_file[f.name].append(("G-TMP lines in whole file", len(all_hits), [h[0] for h in all_hits]))
    for name, rows in per_file.items():
        print(name)
        for r in rows:
            print("    ", r)
    p13 = next(root.glob("2026-10-26_phase16_r11_a_p13_*.py"))
    for no, ln in enumerate(p13.read_text(encoding="utf-8").split("\n")[:5], 1):
        if ln.startswith("# Edited"):
            print("p13 hand-edit line", no, "len", len(ln))
            print("   ", ln)
    return 0


if __name__ == "__main__":
    sys.exit(main())
