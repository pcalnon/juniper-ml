# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'ask_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: print the timestamp and each question's header of the AskUserQuestion call at one transcript line.
Nothing else. Usage: python3 -B ask_headers.py <transcript.jsonl> <line>
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, want = sys.argv[1], int(sys.argv[2])
for n, line in enumerate(_p16_lines(path, encoding="utf-8"), 1):
    if n != want:
        continue
    rec = json.loads(line)
    print("timestamp", rec.get("timestamp"))
    for part in rec["message"]["content"]:
        if part.get("type") == "tool_use" and part.get("name") == "AskUserQuestion":
            for q in part["input"]["questions"]:
                print("header:", q.get("header"))
    break
