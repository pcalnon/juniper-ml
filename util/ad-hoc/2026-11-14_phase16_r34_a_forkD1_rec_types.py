#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/rec_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): print only the `type` and `timestamp` keys of a transcript's records in a line range
(the common brief allows these two keys for the transcripts it lists). For an assistant record it also prints HOW
MANY content parts of each part-type it holds (text / tool_use / thinking), never a part's content, name or input.

usage: rec_types.py <transcript.jsonl> <first line> <last line>
"""
import collections
import json
import sys

path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        if lineno < a:
            continue
        if lineno > b:
            break
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            print(lineno, "unparsable")
            continue
        kinds = ""
        content = (rec.get("message") or {}).get("content") if isinstance(rec.get("message"), dict) else None
        if isinstance(content, list):
            c = collections.Counter(p.get("type") for p in content if isinstance(p, dict))
            kinds = " " + ",".join(f"{k}x{v}" for k, v in sorted(c.items()))
        print(f"{lineno}\t{rec.get('type')}\t{rec.get('timestamp')}{kinds}")
