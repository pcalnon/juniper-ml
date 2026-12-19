#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_agent_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 of Lane 16P-R36B: print, for a transcript, each Agent and SendMessage tool_use's line, timestamp,
subagent_type, description and the prompt's or message's length (never its text), up to a cutoff timestamp; and each
plain-string user record's line, timestamp, origin kind and isCompactSummary flag (never its text).

Usage: f1_agent_calls.py <transcript.jsonl> <cutoff-iso>
"""
import json
import sys


def main():
    path, cutoff = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp", "")
            if ts and ts > cutoff:
                break
            typ = rec.get("type")
            msg = rec.get("message") or {}
            content = msg.get("content")
            if typ == "user" and isinstance(content, str):
                origin = rec.get("origin")
                okind = origin.get("kind") if isinstance(origin, dict) else origin
                print(f"{ln}\t{ts}\tuser-string\torigin={okind}\tcompact={bool(rec.get('isCompactSummary'))}\tlen={len(content)}")
                continue
            if typ != "assistant" or not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                name = part.get("name")
                inp = part.get("input") or {}
                if name == "Agent":
                    print(f"{ln}\t{ts}\tAgent\ttype={inp.get('subagent_type')}\tdesc={inp.get('description')!r}\tprompt_len={len(inp.get('prompt', ''))}")
                elif name == "SendMessage":
                    m = inp.get("message", inp.get("content", ""))
                    print(f"{ln}\t{ts}\tSendMessage\tto={inp.get('to', inp.get('recipient'))}\tlen={len(str(m))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
