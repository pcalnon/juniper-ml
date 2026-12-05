#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_prescreen_kinds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork E2 of Lane 16P-R34A: recount a CodeQL prescreen output by kind, file and lane.

usage: e2_prescreen_kinds.py <prescreen output> [...]
Lines look like "util/ad-hoc/<name>.py:<line>: <kind>: <text>"; the last line is the total.
"""
import collections
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


for path in sys.argv[1:]:
    alerts = []
    total = None
    for ln in _p16_lines(path, encoding="utf-8"):
        m = re.match(r"^util/ad-hoc/(\S+?)\.py:(\d+): ([a-z-]+): ", ln)
        if m:
            alerts.append((m.group(1), m.group(3)))
        elif ln.strip():
            total = ln.strip()
    print(f"== {path}: {len(alerts)} alert lines; last line: {total!r}")
    files = sorted(set(a[0] for a in alerts))
    print(f"   files with an alert: {len(files)}")
    by_kind = collections.defaultdict(list)
    for name, kind in alerts:
        by_kind[kind].append(name)
    for kind, names in sorted(by_kind.items()):
        fs = sorted(set(names))
        short = [re.sub(r"^\d{4}-\d{2}-\d{2}_phase16_r\d+_", "", f) for f in fs]
        lanes = collections.Counter(s[0] for s in short)
        print(f"   {kind}: {len(names)} alerts in {len(fs)} files; by lane {dict(lanes)}")
        if len(fs) <= 8:
            print(f"      {short}")
        else:
            print(f"      lane a: {[s for s in short if s.startswith('a_')]}")
    multi = collections.Counter(a[0] for a in alerts)
    kinds_per_file = collections.defaultdict(set)
    for name, kind in alerts:
        kinds_per_file[name].add(kind)
    print(f"   files with more than one kind: {sorted(re.sub(r'^.*_r33_', '', f) for f, k in kinds_per_file.items() if len(k) > 1)}")
    print(f"   files with more than one alert: {len([f for f, c in multi.items() if c > 1])}")
