#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): print, from a session transcript the common brief allows this for (session 4d06bd18's
and its first fork's, up to round 33's freeze's commit, 2026-11-09 15:19:43Z), the line, the timestamp and the
`command` input of each `tool_use` part that runs a Bash command and whose command matches a pattern. Nothing else
of a record is read out: no prompt text, no tool result, no other tool's input. A command is cut to <cut>
characters and a command holding `@` is shown as its length only.

usage: bash_cmds.py <transcript.jsonl> <until ISO time, e.g. 2026-11-09T15:19:43> <regex> [<cut, default 260>]
"""
import json
import re
import sys

path, until, pat = sys.argv[1], sys.argv[2], re.compile(sys.argv[3])
cut = int(sys.argv[4]) if len(sys.argv) > 4 else 260
n = shown = 0
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp") or ""
        if ts and ts[:19] > until:
            break
        if rec.get("type") != "assistant":
            continue
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                n += 1
                cmd = (part.get("input") or {}).get("command") or ""
                if not pat.search(cmd):
                    continue
                shown += 1
                flat = " ".join(cmd.split())
                if "@" in flat:
                    print(f"{lineno}\t{ts}\t[command of {len(flat)} characters holding an at-sign: not shown]")
                else:
                    print(f"{lineno}\t{ts}\t{flat[:cut]}{' …' if len(flat) > cut else ''}")
print(f"# {n} Bash commands up to {until}; {shown} match")
