#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_cmd_context.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E2 of Lane 16P-R34A: for given (transcript, line, tool name) triples, print a narrow window of the Bash
command around each mention of the tool's name (the common brief allows the command input of Bash tool_use parts of
session 4d06bd18's transcript and its first fork's up to 2026-11-09 15:19:43Z). Nothing else of the record is
printed, and a window holding `@` is not printed.

usage: e2_cmd_context.py <before chars> <after chars> <transcript>:<line>:<name> [...]
"""
import json
import re
import sys

before, after = int(sys.argv[1]), int(sys.argv[2])
for spec in sys.argv[3:]:
    path, line_s, name = spec.rsplit(":", 2)
    want = int(line_s)
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n != want:
                continue
            rec = json.loads(line)
            ts = rec.get("timestamp")
            if (ts or "")[:19] > "2026-11-09T15:19:43":
                print(f"{name} line {n}: after the cut-off, not printed")
                break
            for part in (rec.get("message") or {}).get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                    cmd = (part.get("input") or {}).get("command", "")
                    hits = [m.start() for m in re.finditer(re.escape(name), cmd)]
                    print(f"{name} line {n} {ts}: command of {len(cmd)} chars, {cmd.count(chr(10)) + 1} lines; {len(hits)} mention(s)")
                    for h in hits[:4]:
                        win = cmd[max(0, h - before):h + len(name) + after].replace("\n", " ⏎ ")
                        print("    …" + (win if "@" not in win else "[window holds @, not printed]") + "…")
            break
