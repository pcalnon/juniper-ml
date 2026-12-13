#!/usr/bin/env python3
"""Session 24: Print the last N assistant texts and tool calls of a Claude Code transcript (read-only; used to recover a killed session's state).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 24)
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- written and run by session 24 from tmp/flood4/session24/i2/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session24/STATE_S24.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md

Usage: python3 2026-12-13_flood4_s24_transcript_tail.py TRANSCRIPT.jsonl [N]
"""
import json
import sys

path = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
rows = []
with open(path, encoding="utf-8") as fh:
    for line in fh:
        try:
            d = json.loads(line)
        except Exception:
            continue
        msg = d.get("message")
        ts = d.get("timestamp")
        if not isinstance(msg, dict):
            continue
        content = msg.get("content")
        if isinstance(content, str):
            if d.get("type") == "user":
                rows.append((ts, "USER", content[:300]))
            continue
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict):
                continue
            t = part.get("type")
            if t == "text" and d.get("type") == "assistant":
                rows.append((ts, "TEXT", part.get("text", "")[:600]))
            elif t == "tool_use":
                inp = part.get("input", {})
                desc = inp.get("description") or inp.get("command", "")[:200] or json.dumps(inp)[:200]
                rows.append((ts, "TOOL " + part.get("name", ""), str(desc)[:400]))
for ts, kind, text in rows[-n:]:
    print(ts, kind, "|", text.replace("\n", " ")[:600])
