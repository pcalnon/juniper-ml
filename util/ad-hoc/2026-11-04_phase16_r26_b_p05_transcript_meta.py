#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p05: transcript metadata only, as the common brief allows.

For each named transcript: its size and mtime; its first and last record timestamps; and, for each `user` record whose
message content is a plain string, its line, timestamp, length, isCompactSummary, and whether the string contains
"merge approval granted". Prints no prompt text."""
import datetime as dt
import json
import os
import sys
from pathlib import Path

PROJ = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
IDS = [
    "9adbbd54-a80e-40e9-a5ad-6c6099efbf49",
    "e58a9d38-6e8a-4742-b9f3-160456daa869",
    "df17bdd3-5136-4645-be79-8e92e2e56dd6",
    "6134092a-8ace-4e77-937f-2f0b23c982ca",
    "efa7ae40-de20-403d-994a-314f60fc42b2",
    "e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed",
]
NEEDLE = "merge approval granted"


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    for sid in IDS:
        p = PROJ / f"{sid}.jsonl"
        if not p.exists():
            print(f"{sid}: absent")
            continue
        st = os.stat(p)
        first = last = None
        hits = []
        n = 0
        with p.open(encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                n = i
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ts = rec.get("timestamp")
                if ts:
                    first = first or ts
                    last = ts
                if rec.get("type") != "user":
                    continue
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    hits.append((i, ts, len(content), bool(rec.get("isCompactSummary")), NEEDLE in content))
        print(f"{sid}: size {st.st_size:,} mtime {utc(st.st_mtime)} lines {n} first {first} last {last}")
        for i, ts, ln, cs, mag in hits:
            if mag or cs:
                print(f"  line {i} {ts} len {ln} compact={cs} approval={mag}")
        print(f"  plain-string user records: {len(hits)}; with approval: {sum(1 for h in hits if h[4])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
