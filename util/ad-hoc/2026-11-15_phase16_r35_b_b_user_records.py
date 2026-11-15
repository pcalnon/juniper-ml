# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_user_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B: for a session transcript, print for each `user` record whose message content is a plain string its
line, timestamp, length, whether isCompactSummary is true and whether it contains 'merge approval granted'; and for
each Agent tool_use, its line, timestamp, subagent_type, description and prompt length. Prints no prompt text.

Usage: python3 -B b_user_records.py <transcript.jsonl> [--until <ISO time>]
"""

import json
import sys

path = sys.argv[1]
until = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--until" else None
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp", "")
        if until and ts and ts > until:
            break
        msg = rec.get("message") or {}
        if rec.get("type") == "user" and isinstance(msg.get("content"), str):
            s = msg["content"]
            print(f"U {n} {ts} len={len(s)} compact={bool(rec.get('isCompactSummary'))} approval={'merge approval granted' in s}")
        if rec.get("type") == "assistant" and isinstance(msg.get("content"), list):
            for part in msg["content"]:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Agent":
                    inp = part.get("input") or {}
                    print(f"A {n} {ts} type={inp.get('subagent_type')} desc={inp.get('description')!r} prompt_len={len(str(inp.get('prompt', '')))}")
