#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_archiver_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p07: the probe archiver's header at 33d3605e against its header at 76d5f2c7.

Both copies are staged under the archiver's own file name in two directories (the header names the script by
Path(__file__).name). For every archived Phase 16 round probe, its date, round, lane, label and scratch path are read
from its own archive header; header() of each copy is called with them, and both results are compared with each
other and with the archived file's three header lines. Also prints header(.., round 8, ..) from each copy, and
probes rounds 9 and 10 for the "> 7" branch.

Usage: p07_archiver_headers.py ARCH33_DIR ARCH76_DIR PROBE_DIR
"""
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

NAME = "2026-10-24_archive_phase16_lane_probes.py"
L1 = re.compile(r"^# Archived (?P<date>.+?): Phase 16 review, round (?P<round>\d+), (?P<label>.+) \(lane '(?P<lane>[a-z])'\)\.$")
L2 = re.compile(r"^# Its own probe, copied from the lane's (?:tmpfs )?scratch path '(?P<rel>[^']*)'; content unchanged below this header\.$")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main(d33, d76, probes):
    a33 = load("arch33", Path(d33) / NAME)
    a76 = load("arch76", Path(d76) / NAME)
    stats = Counter()
    for p in sorted(Path(probes).iterdir()):
        m = re.match(r"^2026-10-2\d_phase16_r(\d+)_([a-z])_", p.name)
        if not m:
            continue
        rnd = int(m.group(1))
        lines = p.read_text(encoding="utf-8").split("\n")
        i = 0
        if lines[0].startswith("#!"):
            i = 1
        if lines[i].startswith("# Rewritten 2026-10-24 for gate G5"):
            i += 1
        m1, m2 = L1.match(lines[i]), L2.match(lines[i + 1])
        if not (m1 and m2):
            stats[f"r{rnd} header unparsed"] += 1
            print("UNPARSED", p.name)
            continue
        args = (m1["date"], int(m1["round"]), m1["lane"], m1["label"], m2["rel"])
        h33 = a33.header(*args)
        h76 = a76.header(*args)
        archived = "\n".join(lines[i:i + 3]) + "\n"
        group = "r1-7" if rnd <= 7 else f"r{rnd}"
        stats[f"{group} total"] += 1
        stats[f"{group} 33==76"] += h33 == h76
        stats[f"{group} 76==archived"] += h76 == archived
        stats[f"{group} 33==archived"] += h33 == archived
        if rnd <= 7 and "tmpfs scratch path" not in lines[i + 1]:
            stats["r1-7 without 'tmpfs'"] += 1
        if rnd == 8 and "tmpfs" in lines[i + 1]:
            stats["r8 with 'tmpfs'"] += 1
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    for rnd in (7, 8, 9, 10):
        print(f"round {rnd}: 33 -> {a33.header('D', rnd, 'x', 'L', 'p.py').splitlines()[1][:70]}")
        print(f"round {rnd}: 76 -> {a76.header('D', rnd, 'x', 'L', 'p.py').splitlines()[1][:70]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
