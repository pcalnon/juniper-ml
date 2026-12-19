#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_tools_late.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E2 of Lane 16P-R34A: every mention of an r33 o/ tool's name in a Bash command of session 4d06bd18's
transcript between two times, with the 40 characters before the name (to tell a run from a read), and whether
the kept count tool's strict pattern matches it. Prints no more of a command than those windows; a window holding
`@` is not printed.

usage: e2_tools_late.py <transcript> <from ISO> <to ISO>
"""
import json
import re
import sys

STRICT = re.compile(r"(?<![\w./-])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round33/o/(r33_[A-Za-z0-9_]+\.(?:py|bash))")
LOOSE = re.compile(r"(?<![A-Za-z0-9_])(r33_[A-Za-z0-9_]+\.(?:py|bash))(?![A-Za-z0-9_])")
path, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3]
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if '"tool_use"' not in line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = (rec.get("timestamp") or "")[:19]
        if not (lo <= ts <= hi):
            continue
        for part in (rec.get("message") or {}).get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = (part.get("input") or {}).get("command", "")
                strict = {m.start(1) for m in STRICT.finditer(cmd)}
                for m in LOOSE.finditer(cmd):
                    win = cmd[max(0, m.start() - 40):m.start()].replace("\n", " ⏎ ")
                    if "@" in win:
                        win = "[holds @]"
                    print(f"line {n} {ts}Z {m.group(1)} {'RUN(strict)' if m.start(1) in strict else 'mention'} | …{win}")
