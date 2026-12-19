# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 3: transcript metadata the common brief allows, and nothing else.

Usage: python3 -B tx_meta.py <transcript.jsonl> [line ...]

Prints the file's size, line count and stat times (UTC); each record type's count, first and last line and the last
line's timestamp; for each line given, its record's ``type`` and ``timestamp``; and for each ``user`` record whose
message content is a plain string: its line, timestamp, length, whether ``isCompactSummary`` is true, and whether the
string contains ``merge approval granted`` (case-sensitive and, separately, any case). No prompt text is printed.
"""

import json
import os
import sys
from datetime import datetime, timezone


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main():
    path = sys.argv[1]
    want = {int(x) for x in sys.argv[2:]}
    st = os.stat(path)
    print(f"{os.path.basename(path)}: {st.st_size} bytes; mtime {utc(st.st_mtime)}; ctime {utc(st.st_ctime)}")
    types, plain, at = {}, [], {}
    n = 0
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except ValueError:
                types.setdefault("(unparsable)", [0, n, n, ""])
                continue
            t = rec.get("type", "(none)")
            ts = rec.get("timestamp", "")
            e = types.setdefault(t, [0, n, n, ts])
            e[0] += 1
            e[2] = n
            e[3] = ts or e[3]
            if n in want:
                at[n] = (t, ts)
            if t == "user":
                msg = rec.get("message") or {}
                c = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(c, str):
                    plain.append((n, ts, len(c), bool(rec.get("isCompactSummary")), "merge approval granted" in c, "merge approval granted" in c.lower()))
    print(f"lines {n}")
    for t, (cnt, first, last, ts) in sorted(types.items(), key=lambda kv: kv[1][1]):
        print(f"  type {t!r}: {cnt} records, lines {first}..{last}, last timestamp {ts}")
    for k in sorted(at):
        print(f"  line {k}: type {at[k][0]!r} timestamp {at[k][1]}")
    for p in plain:
        print(f"  plain user line {p[0]} at {p[1]}: length {p[2]}, compact {p[3]}, 'merge approval granted' {p[4]} (any case {p[5]})")


if __name__ == "__main__":
    main()
