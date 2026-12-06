#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_agent_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 (Lane 16P-R36B): for one transcript, print each Agent and SendMessage tool_use up to a cutoff timestamp as
``line timestamp name subagent_type model description prompt-length``: never the prompt's or message's text.

Usage: f2_agent_calls.py <transcript.jsonl> <cutoff-iso>
"""
import json
import sys


def main():
    path, cutoff = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp", "")
            if ts and ts > cutoff:
                break
            if rec.get("type") != "assistant":
                continue
            for part in (rec.get("message") or {}).get("content") or []:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                if part.get("name") not in ("Agent", "SendMessage", "Task"):
                    continue
                inp = part.get("input") or {}
                text = inp.get("prompt") or inp.get("message") or ""
                desc = (inp.get("description") or "").replace("@", "<at>")
                print(f"{n}\t{ts}\t{part.get('name')}\t{inp.get('subagent_type')}\t{inp.get('model')}\t{desc}\t{len(text)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
