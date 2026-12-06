# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork "untouched": the narrow transcript reads the common brief allows, for the banners' statements.

For one transcript (.jsonl) prints: its size, mtime and ctime (UTC); its line count; the line, type and timestamp of
its last three records and of every record whose ``type`` is ``relocated``-like (any type holding "relocat"); and for
each ``user`` record whose message content is a plain string, its line, timestamp, length, whether ``isCompactSummary``
is true and whether the string contains ``merge approval granted``. Prints no prompt text and no other key.

Usage: python3 -B u_transcript_meta.py <path to .jsonl>
"""

import json
import os
import sys
import time


def utc(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def main():
    path = sys.argv[1]
    s = os.stat(path)
    print(f"{os.path.basename(path)} size={s.st_size} mtime={utc(s.st_mtime)} ctime={utc(s.st_ctime)}")
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, ln in enumerate(fh, 1):
            try:
                rec = json.loads(ln)
            except ValueError:
                rows.append((n, "(unparsed)", "", None))
                continue
            rows.append((n, str(rec.get("type")), str(rec.get("timestamp")), rec))
    print("lines:", len(rows))
    for n, typ, ts, rec in rows:
        if "relocat" in typ.lower() or (isinstance(rec, dict) and "relocat" in str(rec.get("subtype", "")).lower()):
            print(f"  relocated-like record: line {n} type={typ} subtype={rec.get('subtype')} timestamp={ts}")
    for n, typ, ts, _ in rows[-3:]:
        print(f"  tail: line {n} type={typ} timestamp={ts}")
    for n, typ, ts, rec in rows:
        if typ != "user" or not isinstance(rec, dict):
            continue
        msg = rec.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(content, str):
            print(f"  plain-string user record: line {n} timestamp={ts} length={len(content)} isCompactSummary={rec.get('isCompactSummary') is True} has_merge_approval_granted={'merge approval granted' in content}")


if __name__ == "__main__":
    main()
