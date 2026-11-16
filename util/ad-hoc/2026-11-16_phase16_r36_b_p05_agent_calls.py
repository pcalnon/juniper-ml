#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_agent_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 05: for a transcript, print each Agent / SendMessage tool_use's line, timestamp,
subagent_type, description and the prompt's (or message's) length, and each plain-string user record's line,
timestamp, origin kind, isCompactSummary and whether it contains 'merge approval granted' -- no text.

Usage: p05_agent_calls.py <transcript.jsonl> [cutoff-iso]
"""
import json
import sys


def main():
    path = sys.argv[1]
    cutoff = sys.argv[2] if len(sys.argv) > 2 else "9999"
    with open(path, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp", "")
            if ts and ts > cutoff:
                break
            msg = rec.get("message") or {}
            content = msg.get("content")
            if rec.get("type") == "user" and isinstance(content, str):
                origin = rec.get("origin")
                kind = origin.get("kind") if isinstance(origin, dict) else origin
                print(f"{ln}\t{ts}\tUSER\torigin={kind}\tcompact={bool(rec.get('isCompactSummary'))}\tlen={len(content)}\tmerge_approval={'merge approval granted' in content}")
            if rec.get("type") == "assistant" and isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") in ("Agent", "SendMessage", "EnterWorktree", "Task"):
                        inp = part.get("input") or {}
                        body = inp.get("prompt") or inp.get("message") or ""
                        print(f"{ln}\t{ts}\t{part.get('name')}\ttype={inp.get('subagent_type')}\tdesc={inp.get('description')}\tlen={len(body) if isinstance(body, str) else 'n/a'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
