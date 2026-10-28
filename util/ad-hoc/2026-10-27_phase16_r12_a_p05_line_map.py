#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_line_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p05: map each line of the three pinned files from f694a450 to juniper-ml#2360's head 96c54b9f.

Inputs: src/<name>.txt (``git show 4dcd0cd7:<path>``; the branch leaves the three files at f694a450's text) and
dl2360/<name>.96c54b9f.txt (``gh api`` raw GETs). Uses difflib's opcodes: an 'equal' line maps to its new number; a
line in a 'replace' or 'delete' block is REWRITTEN. Prints the hunks, then the mapping of the lines given on the
command line as ``name:spec`` (spec: ``N`` or ``N-M``, comma-separated).

Usage: python3 p05_line_map.py [stack:86-88,116 reaper:88 ...]
"""

import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "stack": ("src/isolated_stack.bash.txt", "dl2360/isolated_stack.bash.96c54b9f.txt"),
    "reaper": ("src/reap_pytest_orphans.bash.txt", "dl2360/reap_pytest_orphans.bash.96c54b9f.txt"),
    "launcher": ("src/canopy_verify_instance.bash.txt", "dl2360/canopy_verify_instance.bash.96c54b9f.txt"),
}


def line_map(old, new):
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    mp = {}
    hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                mp[i1 + k + 1] = j1 + k + 1
        else:
            hunks.append((tag, i1 + 1, i2, j1 + 1, j2))
            for k in range(i1, i2):
                mp[k + 1] = None
    return mp, hunks


def main():
    maps = {}
    for name, (a, b) in FILES.items():
        old = (HERE / a).read_text(encoding="utf-8").splitlines()
        new = (HERE / b).read_text(encoding="utf-8").splitlines()
        mp, hunks = line_map(old, new)
        maps[name] = mp
        print(f"== {name}: {len(old)} -> {len(new)} lines; hunks (tag, old a-b, new c-d):")
        for h in hunks:
            print(f"   {h[0]:8s} old {h[1]}-{h[2]}  new {h[3]}-{h[4]}")
    for arg in sys.argv[1:]:
        name, _, spec = arg.partition(":")
        out = []
        for part in spec.split(","):
            lo, _, hi = part.partition("-")
            lo, hi = int(lo), int(hi or lo)
            tgt = [maps[name].get(n) for n in range(lo, hi + 1)]
            if all(t is not None for t in tgt):
                rng = f"{tgt[0]}" if lo == hi else f"{tgt[0]}-{tgt[-1]}"
                contiguous = all(tgt[k + 1] == tgt[k] + 1 for k in range(len(tgt) - 1))
                out.append(f":{part} -> :{rng} (+{tgt[0] - lo}){'' if contiguous else ' NON-CONTIGUOUS'}")
            else:
                rew = [lo + k for k, t in enumerate(tgt) if t is None]
                kept = [(lo + k, t) for k, t in enumerate(tgt) if t is not None]
                out.append(f":{part} -> REWRITTEN lines {rew}; kept {kept}")
        print(f"{name}: " + "; ".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
