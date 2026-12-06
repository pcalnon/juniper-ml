#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'tx_prompts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: per transcript, list (a) the line numbers of records whose `type` is `relocated` and the last three
records' types, and (b) for each `user` record whose message content is a plain string: its line, `timestamp`,
length, whether `isCompactSummary` is true, and whether the string contains `merge approval granted` (case-sensitive,
and case-insensitively). No prompt text is printed.

Also prints the file's ctime and mtime (UTC).

Usage: python3 tx_prompts.py <out_file> <transcript> [...]
"""
import json
import os
import sys
from datetime import datetime, timezone


def utc(t):
    return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


out = sys.argv[1]
res = []
for f in sys.argv[2:]:
    st = os.stat(f)
    types = []
    reloc = []
    users = []
    with open(f, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                types.append("?")
                continue
            ty = rec.get("type")
            types.append(ty)
            if ty == "relocated":
                reloc.append(ln)
            if ty == "user":
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    users.append((ln, rec.get("timestamp"), len(content), bool(rec.get("isCompactSummary")),
                                  "merge approval granted" in content, "merge approval granted" in content.lower()))
    res.append(f"{os.path.basename(f)} ctime={utc(st.st_ctime)} mtime={utc(st.st_mtime)} lines={len(types)}")
    res.append(f"    relocated at lines {reloc}; last three types {types[-3:]}")
    for u in users:
        res.append(f"    user-string line {u[0]} ts={u[1]} len={u[2]} compact={u[3]} phrase={u[4]} phrase_ci={u[5]}")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(res) + "\n")
print("\n".join(res))
