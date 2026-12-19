#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_dump_subs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 of Lane 16P-R36B: dump round 35's pass's 48 substitutions, each to its own pair of files.

Loads the pass from a scratch copy (x_f89a/pass_r35.py, extracted by git show from f89a60a2) as a module under a
name other than __main__, so that only its constants are defined, and writes subs/NN_old.txt and subs/NN_new.txt with
an index file giving each block's target file and lengths.  Prints counts only.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "x_f89a" / "pass_r35.py"


def main():
    spec = importlib.util.spec_from_file_location("pass_r35_copy", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = HERE / "subs"
    out.mkdir(exist_ok=True)
    lines = []
    for k, (path, old, new) in enumerate(mod.SUBS, 1):
        (out / f"{k:02d}_old.txt").write_text(old, encoding="utf-8")
        (out / f"{k:02d}_new.txt").write_text(new, encoding="utf-8")
        lines.append(f"{k:02d}\t{Path(path).name}\told {len(old)}\tnew {len(new)}")
    (out / "index.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(mod.SUBS)} substitutions dumped to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
