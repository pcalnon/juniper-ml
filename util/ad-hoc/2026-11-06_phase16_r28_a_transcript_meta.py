# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: the allowed metadata of eight session transcripts: name, size and mtime (UTC); each record's type and
timestamp (first, last, counts by type); and, for each user record whose message content is a plain string, its line,
timestamp, length, whether isCompactSummary is true and whether it contains the merge-approval phrase. No prompt text
is printed. Optionally, the type and timestamp of given line numbers.
Usage: python3 transcript_meta.py <session id> [line ...]
"""

import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
PHRASE = "merge approval " + "granted"


def main():
    sid = sys.argv[1]
    want = {int(x) for x in sys.argv[2:]}
    f = D / f"{sid}.jsonl"
    st = f.stat()
    print(f"{f.name}: {st.st_size} bytes, mtime {dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z")
    types = Counter()
    first = last = None
    plain = []
    lines = {}
    with open(f, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                types["(unparsed)"] += 1
                continue
            t, ts = rec.get("type"), rec.get("timestamp")
            types[t] += 1
            if ts:
                first = first or ts
                last = ts
            if n in want:
                lines[n] = (t, ts)
            if t == "user":
                msg = rec.get("message") or {}
                c = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(c, str):
                    plain.append((n, ts, len(c), bool(rec.get("isCompactSummary")), PHRASE in c))
    print(f"  records {sum(types.values())}: {dict(types)}; first {first}, last {last}")
    for p in plain:
        print(f"  plain user line {p[0]} at {p[1]}: {p[2]} chars, compaction summary {p[3]}, approval phrase {p[4]}")
    for n in sorted(lines):
        print(f"  line {n}: type {lines[n][0]}, timestamp {lines[n][1]}")


if __name__ == "__main__":
    main()
