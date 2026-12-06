#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/tx_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: from a session transcript, print ONLY what the common brief allows for session
`4d06bd18` and its first fork: (1) with --types, a count of records by `type` and the first and last `timestamp`;
(2) for each `tool_use` part that runs a Bash command, its line, its record's `timestamp` and its `command` input,
up to a cut-off time (default 2026-11-09T15:19:43Z, round 33's freeze's commit). Nothing else of a record is
printed: no prompt text, no tool result, no other tool's input.

usage: tx_bash_cmds.py <transcript.jsonl> [--types] [--until 2026-11-09T15:19:43] [--grep <substring>]... [--max N]
With --grep, only commands containing one of the substrings are printed (each cut to --max characters, default 600).
"""
import collections
import json
import sys

args = sys.argv[1:]
path = args.pop(0)
types = "--types" in args
until = "2026-11-09T15:19:43"
greps = []
mx = 600
i = 0
while i < len(args):
    if args[i] == "--until":
        until = args[i + 1]
        i += 2
    elif args[i] == "--grep":
        greps.append(args[i + 1])
        i += 2
    elif args[i] == "--max":
        mx = int(args[i + 1])
        i += 2
    else:
        i += 1

counts = collections.Counter()
first = last = None
n_bash = 0
with open(path, encoding="utf-8") as fh:
    for ln, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            counts["<unparsed>"] += 1
            continue
        t = rec.get("type")
        ts = rec.get("timestamp")
        counts[t] += 1
        if ts:
            first = first or ts
            last = ts
        if t != "assistant" or not ts or ts[:19] > until:
            continue
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = (part.get("input") or {}).get("command", "")
                n_bash += 1
                if greps and not any(g in cmd for g in greps):
                    continue
                if not types:
                    print(f"{ln}\t{ts}\t{cmd[:mx]!r}")
if types:
    print("records by type:", dict(counts))
    print("first timestamp:", first, " last timestamp:", last)
print(f"# Bash tool_use parts up to {until}: {n_bash}")
