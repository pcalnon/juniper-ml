# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/tool_cmds_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the `name` and the `command` input of each tool_use part at the given lines of a transcript, and nothing else
(Lane 16P-R33A, sessions fork; the common brief permits exactly this for session 4f56e8ee's transcript at lines 525,
988, 1249, 1340, 1453, 1690, 1712, 1786 and 1803, and its fork's at 153, 375, 403 and 411).

Also prints the record's line number and its `timestamp` key. Any email-shaped string is masked.

Usage: python3 -B tool_cmds_at.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def main():
    path, want = sys.argv[1], {int(x) for x in sys.argv[2:]}
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if n not in want:
                continue
            rec = json.loads(raw)
            ts = rec.get("timestamp")
            msg = rec.get("message") or {}
            content = msg.get("content") if isinstance(msg, dict) else None
            parts = content if isinstance(content, list) else []
            uses = [p for p in parts if isinstance(p, dict) and p.get("type") == "tool_use"]
            print(f"== line {n} {ts} type={rec.get('type')} tool_use parts={len(uses)}")
            for p in uses:
                inp = p.get("input") or {}
                cmd = inp.get("command")
                cmd = EMAIL.sub("<an email address>", cmd) if isinstance(cmd, str) else cmd
                print(f"   name={p.get('name')}")
                print(f"   command={cmd}")


if __name__ == "__main__":
    main()
