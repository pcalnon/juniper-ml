# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/rec_types_range.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print, for lines a..b of a transcript, each record's line, `type`, `timestamp`, and (for a `user` record) whether its
content is a plain string or a list; and for each tool_use part only its `name` (no input). Nothing else is printed
(Lane 16P-R33A, sessions fork; the common brief permits records' `type` and `timestamp` keys).

Usage: python3 -B rec_types_range.py <transcript.jsonl> <a> <b> [--names]
  --names also prints the tool_use parts' tool names (no inputs) for assistant records.
"""

import json
import sys


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    names = "--names" in sys.argv[4:]
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if n < a:
                continue
            if n > b:
                break
            rec = json.loads(raw)
            extra = ""
            msg = rec.get("message")
            if rec.get("type") == "user" and isinstance(msg, dict):
                extra = " content=" + ("str" if isinstance(msg.get("content"), str) else "list")
            if names and isinstance(msg, dict) and isinstance(msg.get("content"), list):
                tu = [p.get("name") for p in msg["content"] if isinstance(p, dict) and p.get("type") == "tool_use"]
                tr = sum(1 for p in msg["content"] if isinstance(p, dict) and p.get("type") == "tool_result")
                if tu:
                    extra += " tool_use=" + ",".join(map(str, tu))
                if tr:
                    extra += f" tool_result={tr}"
            print(f"{n} {rec.get('type')} {rec.get('timestamp')}{extra}")


if __name__ == "__main__":
    main()
