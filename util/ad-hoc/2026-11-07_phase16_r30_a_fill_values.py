# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_values.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Recover the KEY=value pairs a fill used, by matching each template against its filled source, and print them, one
per line, with every occurrence's value (they must agree). Builder keys (PRPATHS, LINKFILES, ONUM, OEXCL) are left as
placeholders in the filled source, so they match themselves.

Usage: python3 -I fill_values.py <tmpl> <filled> [<tmpl> <filled> ...]
Prints KEY<TAB>value lines, then 'ARGS:' and the argv a rerun would take (one arg per line, for a file).
"""

import re
import sys
from pathlib import Path

BUILDER = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")


def pairs_of(tmpl, filled):
    parts = re.split(r"@@([A-Z0-9_]+)@@", tmpl)
    rx = ""
    keys = []
    for i, part in enumerate(parts):
        if i % 2 == 0:
            rx += re.escape(part)
        else:
            if part in BUILDER:
                rx += re.escape(f"@@{part}@@")
            else:
                keys.append(part)
                rx += "(.*?)"
    m = re.fullmatch(rx, filled, flags=re.S)
    if not m:
        raise SystemExit("template does not match its filled source")
    return list(zip(keys, m.groups()))


def main():
    args = sys.argv[1:]
    found = {}
    for t, f in zip(args[0::2], args[1::2]):
        for k, v in pairs_of(Path(t).read_text(encoding="utf-8"), Path(f).read_text(encoding="utf-8")):
            found.setdefault(k, set()).add(v)
    for k in sorted(found):
        vals = found[k]
        flag = "" if len(vals) == 1 else "  DISAGREE"
        for v in sorted(vals):
            print(f"{k}\t{v}{flag}")
    print("ARGS:")
    for k in sorted(found):
        print(f"{k}={sorted(found[k])[0]}")


if __name__ == "__main__":
    main()
