#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_session_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): list the Bash commands of a session transcript, as the common brief allows for this
round's session and its fork: the line, the `timestamp` and the `command` input of each `tool_use` part that runs a
Bash command, up to the record of the freeze's commit (2026-11-13 00:20:12Z). Nothing else of a record is read out:
no text parts, no tool results, no prompts. Any token holding `@` is replaced by a marker, so that no email address
can be printed.

usage: f_session_bash.py <transcript.jsonl> <out.txt> [<from ISO time> [<to ISO time>]]
The upper bound defaults to, and is capped at, 2026-11-13T00:20:13Z.
"""
import json
import re
import sys

CAP = "2026-11-13T00:20:13"
path, out = sys.argv[1], sys.argv[2]
lo = sys.argv[3] if len(sys.argv) > 3 else ""
hi = min(sys.argv[4], CAP) if len(sys.argv) > 4 else CAP
n = 0
with open(path, encoding="utf-8") as fh, open(out, "w", encoding="utf-8") as oh:
    for lineno, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except ValueError:
            continue
        ts = rec.get("timestamp") or ""
        if not ts or ts[:19] < lo or ts[:19] > hi:
            continue
        msg = rec.get("message")
        if rec.get("type") != "assistant" or not isinstance(msg, dict):
            continue
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = (part.get("input") or {}).get("command") or ""
                cmd = re.sub(r"\S*@\S*", "<token-with-at>", cmd)
                oh.write(f"=== line {lineno} {ts}\n{cmd}\n")
                n += 1
print(f"{n} Bash commands written to {out}")
