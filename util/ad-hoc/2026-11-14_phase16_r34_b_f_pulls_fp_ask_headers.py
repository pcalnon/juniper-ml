# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_pulls/fp_ask_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork f_pulls (Lane 16P-R34B): print the timestamp and the question headers of the AskUserQuestion call at one line of
one transcript (nothing else of the record), so that the round's r34_ask_options.py copy can be given a header.
    python3 -B fp_ask_headers.py <transcript.jsonl> <line>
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
    print("line", n, "type", rec.get("type"), "timestamp", rec.get("timestamp"))
    for part in rec["message"]["content"]:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "AskUserQuestion":
            for q in part["input"]["questions"]:
                print("HEADER:", repr(q.get("header")), "options:", len(q.get("options", [])), "multiSelect:", q.get("multiSelect"))
