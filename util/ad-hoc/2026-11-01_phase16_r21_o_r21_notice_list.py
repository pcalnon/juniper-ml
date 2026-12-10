# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_notice_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List the records of a transcript between two UTC times, with each record's type and the first 200 characters of
any text part that is not tool output, to find an inbound cross-session message (Lane 16P-R21B's NIT 2). Usage:
    python3 tmp/phase16-round21/o/r21_notice_list.py <transcript.jsonl> <from ISO> <to ISO>
"""

import json
import sys


def main():
    path, lo, hi = sys.argv[1:4]
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp", "")
            if not lo <= ts <= hi:
                continue
            kind = rec.get("type")
            msg = rec.get("message", {}) if isinstance(rec.get("message"), dict) else {}
            content = msg.get("content", [])
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            parts = [c for c in content if isinstance(c, dict) and c.get("type") == "text"]
            extra = {k: rec[k] for k in ("subtype", "attachment") if k in rec}
            if kind == "user" and parts:
                print(f"{n} {ts} {kind} TEXT: {parts[0]['text'][:200]!r}")
            elif kind not in ("assistant", "user"):
                print(f"{n} {ts} {kind} {str(extra)[:200]}")


if __name__ == "__main__":
    main()
