#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_transcripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: for each named transcript, print its first and last record timestamps and, for each `user`
record whose message content is a plain string, its line, its timestamp, its length, whether isCompactSummary is
true and whether the string contains 'merge approval granted'. Prints no prompt text.

Usage: p04_transcripts.py <jsonl> [<jsonl> ...]
"""
import json
import sys
from pathlib import Path


def main():
    for p in sys.argv[1:]:
        path = Path(p)
        first = last = None
        rows = []
        types = {}
        with path.open(encoding="utf-8", errors="replace") as fh:
            for i, ln in enumerate(fh, 1):
                try:
                    rec = json.loads(ln)
                except json.JSONDecodeError:
                    continue
                t = rec.get("type")
                types[t] = types.get(t, 0) + 1
                ts = rec.get("timestamp")
                if ts:
                    first = first or ts
                    last = ts
                if t != "user":
                    continue
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if not isinstance(content, str):
                    continue
                rows.append((i, ts, len(content), bool(rec.get("isCompactSummary")), "merge approval granted" in content.lower()))
        print(f"== {path.name}  first={first}  last={last}  types={dict(sorted(types.items(), key=lambda kv: str(kv[0])))}")
        for i, ts, n, cs, ma in rows:
            print(f"  line {i:6d}  {ts}  len={n:6d}  compact={cs!s:5s}  merge_approval={ma}")


if __name__ == "__main__":
    main()
