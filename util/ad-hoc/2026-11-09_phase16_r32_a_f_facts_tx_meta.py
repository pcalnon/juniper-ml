# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print ONLY what the round-32 common brief allows of a session transcript (Lane 16P-R32A, f_facts):
its size, mtime and ctime (UTC), its line count; each record's line, ``type`` and ``timestamp`` for the record types
asked (or the lines asked); and, for each ``user`` record whose message content is a plain string, its line,
timestamp, length, whether ``isCompactSummary`` is true and whether the string contains ``merge approval granted``.
No prompt text, no other key, is printed.

Usage: python3 -B tx_meta.py <transcript.jsonl> [--types t1,t2] [--lines n1,n2] [--plain] [--tail N]
"""

import argparse
import datetime as dt
import json
import os
from pathlib import Path


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--types", default="")
    ap.add_argument("--lines", default="")
    ap.add_argument("--plain", action="store_true")
    ap.add_argument("--tail", type=int, default=0)
    a = ap.parse_args()
    p = Path(a.path)
    st = os.stat(p)
    raw = p.read_bytes().split(b"\n")
    if raw and raw[-1] == b"":
        raw = raw[:-1]
    print(f"{p.name}: size {st.st_size} mtime {utc(st.st_mtime)} ctime {utc(st.st_ctime)} lines {len(raw)}")
    types = {t for t in a.types.split(",") if t}
    lines = {int(x) for x in a.lines.split(",") if x}
    n = len(raw)
    for i, b in enumerate(raw, 1):
        try:
            r = json.loads(b)
        except ValueError:
            print(f"  :{i} (not JSON)")
            continue
        t = r.get("type")
        ts = r.get("timestamp")
        if (t in types) or (i in lines) or (a.tail and i > n - a.tail):
            print(f"  :{i} type={t} timestamp={ts}")
        if a.plain and t == "user":
            c = (r.get("message") or {}).get("content")
            if isinstance(c, str):
                print(f"  PLAIN :{i} timestamp={ts} len={len(c)} isCompactSummary={bool(r.get('isCompactSummary'))} approval={'merge approval granted' in c} approval_ci={'merge approval granted' in c.lower()}")


if __name__ == "__main__":
    main()
