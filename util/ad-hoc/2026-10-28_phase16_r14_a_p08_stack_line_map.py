#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_stack_line_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p08: map util/isolated_stack.bash's lines at f694a450 (the branch's base; main's at 9b1f4db7 is
byte-identical) onto #2360's head 96c54b9f by difflib, from gitobj/stack_{f694,96c5}.bash (git show outputs), and
report, for each range round 13's pass cites and each move the ledger's line pin states, the mapped range and whether
every line in it is unchanged (equal text) or rewritten."""

import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent / "gitobj"
A = (HERE / "stack_f694.bash").read_text(encoding="utf-8").splitlines()
B = (HERE / "stack_96c5.bash").read_text(encoding="utf-8").splitlines()

# Ranges round 13's pass cites (ledger item 29, h1025, the parent's O13, its docstring), and the pin's stated moves.
CITED = ["105", "117", "213-224", "379", "380", "411", "412", "521", "522", "531-542", "538", "556-557", "596-602", "599-602", "604-608", "607-608", "623"]
PIN = {"79-81": "82-84", "82-88": "89-95", "116": "130", "231-244": "245-258", "379": "395", "521": "537", "556-560": "572-576", "572-576": "588-592", "599-602": "615-618", "608": "624"}


def build_map():
    m = {}
    sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = (j1 + k + 1, True)
        else:
            for k in range(i1, i2):
                m[k + 1] = (None, False)
    return m


def rng(s):
    lo, _, hi = s.partition("-")
    return int(lo), int(hi or lo)


def show(m, s):
    lo, hi = rng(s)
    targets = [m.get(i, (None, False)) for i in range(lo, hi + 1)]
    if all(t[1] for t in targets):
        a, b = targets[0][0], targets[-1][0]
        contiguous = b - a == hi - lo
        return f"{a}-{b}" if a != b else f"{a}", ("unchanged" + ("" if contiguous else ", NOT contiguous"))
    changed = [lo + k for k, t in enumerate(targets) if not t[1]]
    return "-", f"rewritten at {changed}"


def main():
    m = build_map()
    print(f"f694a450: {len(A)} lines; 96c54b9f: {len(B)} lines")
    print("== cited by round 13 (f694a450 -> 96c54b9f)")
    for s in CITED:
        to, how = show(m, s)
        print(f"  :{s} -> :{to} ({how})")
    print("== the ledger's line pin, as stated")
    for s, want in PIN.items():
        to, how = show(m, s)
        print(f"  :{s} -> stated :{want}, mapped :{to} ({how}) {'OK' if to == want else 'DIFFERS'}")


if __name__ == "__main__":
    main()
