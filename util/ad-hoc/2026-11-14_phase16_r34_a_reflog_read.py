#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflog_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A: read a repository's reflog file (no git is run) and print, for entries in a UTC time range, only
the old and new sha (8 characters), the time (UTC) and the message's first words.

usage: reflog_read.py <reflog file> <from UTC, e.g. 2026-11-09T15:00:00> <to UTC> [<words, default 5>]
A reflog line is "<old> <new> <name> <email> <epoch> <tz>\t<message>"; the name and the address are never printed.
"""
import datetime as dt
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3]
words = int(sys.argv[4]) if len(sys.argv) > 4 else 5
lo_t = dt.datetime.fromisoformat(lo).replace(tzinfo=dt.timezone.utc).timestamp()
hi_t = dt.datetime.fromisoformat(hi).replace(tzinfo=dt.timezone.utc).timestamp()
n = 0
for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
    head, _, msg = raw.rstrip("\n").partition("\t")
    m = re.match(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .* (\d{9,11}) [+-]\d{4}$", head)
    if not m:
        continue
    t = int(m.group(3))
    if not (lo_t <= t <= hi_t):
        continue
    n += 1
    stamp = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    first = " ".join(msg.split()[:words])
    print(f"{m.group(1)[:8]} {m.group(2)[:8]} {stamp} {first}")
print(f"# {n} entries in range")
