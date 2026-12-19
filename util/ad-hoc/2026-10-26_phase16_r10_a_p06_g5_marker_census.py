#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_g5_marker_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: at each freeze (tree76/, tree0f/ extractions), count util/ad-hoc files that carry the G5
rewrite tool's marker line (and its added import), the rewritten assignments in them (the tool's REV_* forms), and
files that carry a hand-edit G5 marker; grouped by phase12 (2026-10-10) and Phase 16 round."""
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

S = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    rw = load("rewrite_tool", S / "rewrite_0f.py")
    for tag in ("tree76", "tree0f"):
        files = Counter()
        assigns = Counter()
        names = {}
        hand = []
        for f in sorted((S / tag / "util" / "ad-hoc").glob("*.py")):
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            if any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines[:3]):
                hand.append(f.name)
            if rw.MARKER not in lines:
                continue
            m = re.search(r"_phase16_(r\d+)_([ab])_", f.name)
            key = f"phase16 {m.group(1)} lane {m.group(2)}" if m else ("2026-10-10 " + ("phase12 probe" if "_phase12_r" in f.name else "other"))
            files[key] += 1
            assigns[key] += sum(1 for ln in lines if rw.REV_STR.match(ln.rstrip("\n")) or rw.REV_PATH.match(ln.rstrip("\n")))
            names.setdefault(key, []).append(re.sub(r"^.*_(p\d+[a-z]?)_.*$", r"\1", f.name) if m else f.name)
        print(f"== {tag}: marker files {sum(files.values())}; by group:")
        for k in sorted(files):
            extra = f" {names[k]}" if k.startswith("phase16") else ""
            print(f"   {k}: files {files[k]}, assignments {assigns[k]}{extra}")
        print(f"   hand-edited (G5) files: {hand}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
