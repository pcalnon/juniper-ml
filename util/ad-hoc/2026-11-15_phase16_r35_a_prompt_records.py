# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: for each `user` record of a transcript whose message content is a plain string, print its line,
its timestamp, the string's length, whether isCompactSummary is true, and whether the string contains
'merge approval granted'. Prints no prompt text. Usage: python3 -B prompt_records.py <transcript.jsonl>
"""

import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if rec.get("type") != "user":
            continue
        msg = rec.get("message") or {}
        c = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(c, str):
            print(f"{n} {rec.get('timestamp')} len={len(c)} compact={bool(rec.get('isCompactSummary'))} mag={'merge approval granted' in c}")
