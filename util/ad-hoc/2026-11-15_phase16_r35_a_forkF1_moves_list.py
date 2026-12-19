#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/moves_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List a move tool's MOVES: per entry, its file and a compact word diff of old -> new (cut to N chars).

Usage: moves_list.py <move_tool.py> [N=200]. Imports the tool by path (it only defines constants at import).
"""
import difflib
import importlib.util
import sys
from collections import Counter


def wd(a, b, n):
    wa, wb = a.split(), b.split()
    out = []
    for o, a1, a2, b1, b2 in difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes():
        if o != "equal":
            out.append(f"[-{' '.join(wa[a1:a2])[:n // 3]}-]{{+{' '.join(wb[b1:b2])[:n // 3]}+}}")
    s = " | ".join(out) or "(whitespace only)"
    return s if len(s) <= n else s[:n] + "…"


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    spec = importlib.util.spec_from_file_location("mv", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    moves = mod.MOVES
    print(f"{len(moves)} moves: " + ", ".join(f"{f} {c}" for f, c in Counter(m[0] for m in moves).items()))
    for k, (f, old, new) in enumerate(moves):
        print(f"[{k:2}] {f}: {wd(old, new, n)}")


if __name__ == "__main__":
    main()
