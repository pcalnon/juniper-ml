#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p07: the unittest suites ci.yml runs at ff6cc37d (#2360's merge base), 96c54b9f (#2360's head),
c77b7be5 (main at #2381) and 9b1f4db7 (main now), from gitobj/ci_*.yml (git show outputs), and the same in
docs/REFERENCE.md's "Running every suite" list (gitobj/ref_*.md): per commit the count, what each side adds to the
base, and the union's size, which is what a merged AGENTS.md count must state."""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent / "gitobj"
UNIT = re.compile(r"python3? -m unittest(?:\s+-\w+)*\s+(\S+)")


def suites(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        for m in UNIT.finditer(line):
            out.append(m.group(1).strip("`'\""))
    return out


def main():
    for kind, pat in (("ci.yml", "ci_{}.yml"), ("REFERENCE.md", "ref_{}.md")):
        s = {k: suites(HERE / pat.format(k)) for k in ("ff6c", "96c5", "c77b", "9b1f")}
        print(f"== {kind}")
        for k, v in s.items():
            dup = len(v) - len(set(v))
            print(f"  {k}: {len(v)} invocations, {len(set(v))} distinct (duplicates {dup})")
        base = set(s["ff6c"])
        a, b = set(s["96c5"]) - base, set(s["c77b"]) - base
        print(f"  #2360 adds: {sorted(a)}; removes: {sorted(base - set(s['96c5']))}")
        print(f"  c77b7be5 adds: {sorted(b)}; removes: {sorted(base - set(s['c77b']))}")
        print(f"  9b1f4db7 vs c77b7be5: adds {sorted(set(s['9b1f']) - set(s['c77b']))}, removes {sorted(set(s['c77b']) - set(s['9b1f']))}")
        print(f"  union of 96c5 and c77b: {len(set(s['96c5']) | set(s['c77b']))}; union of 96c5 and 9b1f: {len(set(s['96c5']) | set(s['9b1f']))}")


if __name__ == "__main__":
    main()
