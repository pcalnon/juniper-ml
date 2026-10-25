#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p09_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild each round-4 archived probe from its lane source under the archiver's header, and diff it with the freeze.

The archiver (util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py at 11966d19) writes: the source's shebang line if
any, then three header lines, then the rest of the source unchanged. The label is read from each lane's archived files
and must be the same across the lane.

Usage: p09_rebuild.py ADHOC_DIR DATE ROUND NAME=LANE_DIR [NAME=LANE_DIR ...] -- REL [REL ...]
       (each REL is "name:relative/path.py", as p07's ARCHIVE lines give them)
"""
import difflib
import re
import sys
from pathlib import Path

ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"
HDR1 = re.compile(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w+)'\)\.$")


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


def main():
    argv = sys.argv[1:]
    sep = argv.index("--")
    adhoc, date, rnd = Path(argv[0]), argv[1], argv[2]
    lanes = dict(s.split("=", 1) for s in argv[3:sep])
    rels = argv[sep + 1:]
    if len(rels) == 1 and rels[0].startswith("@"):
        rels = [x for x in Path(rels[0][1:]).read_text(encoding="utf-8").split() if x]
    labels = {}
    results = []
    for item in rels:
        name, rel = item.split(":", 1)
        target = adhoc / f"{date}_phase16_r{rnd}_{name}_{rel.replace('/', '_')}"
        if not target.exists():
            results.append((item, "MISSING-TARGET", target.name, []))
            continue
        arch = target.read_text(encoding="utf-8")
        # read the label from the archived header (line 1, or line 2 after a shebang)
        alines = arch.splitlines()
        hl = alines[1] if alines and alines[0].startswith("#!") else alines[0]
        m = HDR1.match(hl)
        label = m.group(3) if m else None
        labels.setdefault(name, set()).add(label)
        src = (Path(lanes[name]) / rel).read_text(encoding="utf-8")
        body, shebang = src, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        want = shebang + header(date, rnd, name, label, rel) + body
        if want == arch:
            results.append((item, "IDENTICAL", target.name, []))
        else:
            d = list(difflib.unified_diff(want.splitlines(), arch.splitlines(), "rebuilt", "freeze", lineterm="", n=0))
            results.append((item, "DIFFERS", target.name, d))
    for name, ls in labels.items():
        print(f"lane {name} labels: {ls}")
    n_ok = sum(r[1] == "IDENTICAL" for r in results)
    print(f"identical {n_ok} of {len(results)}")
    for item, st, tname, d in results:
        if st != "IDENTICAL":
            print(f"\n== {st} {tname}")
            for line in d[:400]:
                print("   " + line[:260])


if __name__ == "__main__":
    main()
