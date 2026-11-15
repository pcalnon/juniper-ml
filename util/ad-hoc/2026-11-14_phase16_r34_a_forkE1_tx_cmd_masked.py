#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/tx_cmd_masked.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E1 of Lane 16P-R34A: print the Bash `command` input of the tool_use parts at ONE allowed transcript line,
with every whitespace-delimited token that holds "@" replaced by [token-with-@] (so no address can be printed).

usage: tx_cmd_masked.py <transcript> <line>
"""
import json
import re
import sys

path, want = sys.argv[1], int(sys.argv[2])
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if n != want:
            continue
        r = json.loads(line)
        print(f"== line {n}: type {r.get('type')} timestamp {r.get('timestamp', 'NO-TIMESTAMP')}")
        msg = r.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        for p in content if isinstance(content, list) else []:
            if isinstance(p, dict) and p.get("type") == "tool_use":
                cmd = (p.get("input") or {}).get("command")
                print(f"   tool_use name={p.get('name')}")
                if isinstance(cmd, str):
                    for ln in cmd.split("\n"):
                        print("   | " + re.sub(r"\S*@\S*", "[token-with-@]", ln)[:900])
        break
