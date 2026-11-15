#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tools_named_in_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: in a session transcript, find the Bash tool_use parts (up to a cut-off time) whose command names
a given tool with a word boundary, and print only each one's line, timestamp, and the command's first 100 characters
with every path under the home directory cut to its base name. Prints no prompt text and no tool result.

usage: tools_named_in_bash.py <transcript.jsonl> <cut-off ISO time, e.g. 2026-11-09T15:19:43Z> <tool name> [<tool name> ...]
"""
import json
import re
import sys

path, cutoff, names = sys.argv[1], sys.argv[2], sys.argv[3:]
pats = {n: re.compile(r"(?<![\w.-])" + re.escape(n) + r"(?![\w-])") for n in names}
hits = {n: [] for n in names}
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except ValueError:
            continue
        ts = rec.get("timestamp") or ""
        if ts and ts > cutoff:
            continue
        msg = rec.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = (part.get("input") or {}).get("command") or ""
                for n, p in pats.items():
                    if p.search(cmd):
                        head = re.sub(r"/home/\S*/", "", cmd[:140]).replace("\n", " ")[:100]
                        hits[n].append((lineno, ts, head))
for n in names:
    print(f"{n}: {len(hits[n])} Bash commands name it up to {cutoff}")
    for lineno, ts, head in hits[n]:
        print(f"   line {lineno} {ts} | {head}")
