#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p06_reflog_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p06: read reflog files and print, per entry, old[:8] new[:8], the time in
UTC and local offset, and the message -- never the identity (name/e-mail) field.

Usage: p06_reflog_read.py <reflog file>... [--grep sha8,sha8,...]
With --grep, prints only entries whose old or new sha starts with one of the given prefixes, plus
the last entry of each file.
"""
import sys
from datetime import datetime, timezone, timedelta

args = sys.argv[1:]
grep = None
if "--grep" in args:
    i = args.index("--grep")
    grep = args[i + 1].split(",")
    args = args[:i] + args[i + 2:]

for path in args:
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read().splitlines()
    except FileNotFoundError:
        print(f"== {path}: MISSING")
        continue
    print(f"== {path}: {len(raw)} entries")
    for n, ln in enumerate(raw):
        head, _, msg = ln.partition("\t")
        parts = head.split(" ")
        old, new = parts[0], parts[1]
        ts, tz = parts[-2], parts[-1]
        sign = 1 if tz[0] == "+" else -1
        off = timedelta(hours=int(tz[1:3]), minutes=int(tz[3:5])) * sign
        when = datetime.fromtimestamp(int(ts), tz=timezone(off))
        hit = grep is None or any(old.startswith(g) or new.startswith(g) for g in grep)
        if hit or n == len(raw) - 1:
            print(f"  [{n}] {old[:8]} -> {new[:8]}  {when.isoformat()}  {msg[:90]}")
