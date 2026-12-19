#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_ask_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2: print only the timestamp and the question headers of the AskUserQuestion call at one line of a transcript
(a subset of what r34_ask_options.py prints for that call).  Writes nothing.

Usage: f2_ask_headers.py <transcript.jsonl> <line>
"""
import json
import sys


def main():
    path, want = sys.argv[1], int(sys.argv[2])
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if n != want:
                continue
            rec = json.loads(line)
            print("timestamp:", rec.get("timestamp"))
            for part in rec.get("message", {}).get("content", []):
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "AskUserQuestion":
                    for q in part["input"]["questions"]:
                        print("header:", repr(q.get("header")))
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())
