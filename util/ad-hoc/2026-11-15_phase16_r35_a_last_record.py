# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'last_record.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: a lane transcript's line count, the models of its assistant records, and its last record's type and
timestamp, with that record's text only when it is an API error message (isApiErrorMessage true). Nothing else.
Usage: python3 -B last_record.py <transcript.jsonl>
"""

import json
import sys
from collections import Counter

models, n, last = Counter(), 0, None
with open(sys.argv[1], encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        last = rec
        if rec.get("type") == "assistant":
            models[(rec.get("message") or {}).get("model")] += 1
print(f"lines {n}; assistant models {dict(models)}")
print(f"last record: type {last.get('type')}, timestamp {last.get('timestamp')}, api error {bool(last.get('isApiErrorMessage'))}")
if last.get("isApiErrorMessage"):
    c = (last.get("message") or {}).get("content")
    text = " ".join(p.get("text", "") for p in c if isinstance(p, dict)) if isinstance(c, list) else str(c)
    print("api error text:", text[:300])
