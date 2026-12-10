# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_session_activity.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 26 (orchestrator): summarise one session transcript's records from a line on: for each user record, its
line, timestamp, content kind, length and isCompactSummary flag (no prompt text); for each tool_use, its tool name
and, for Bash, the first 110 characters of its command and description; and the last record's timestamp. Reads one
transcript as a file; writes nothing.
    python3 -B tmp/phase16-round26/o/r26_session_activity.py <transcript.jsonl> <first line>
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


first = int(sys.argv[2])
last_ts = None
for n, line in enumerate(_p16_lines(sys.argv[1], encoding="utf-8"), 1):
    if n < first:
        continue
    try:
        rec = json.loads(line)
    except ValueError:
        continue
    last_ts = rec.get("timestamp") or last_ts
    msg = rec.get("message") or {}
    c = msg.get("content") if isinstance(msg, dict) else None
    if rec.get("type") == "user":
        if isinstance(c, str):
            print(f"{n} {rec.get('timestamp')} USER str len={len(c)} compact={rec.get('isCompactSummary')}")
        continue
    if isinstance(c, list):
        for part in c:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                inp = part.get("input") or {}
                extra = ""
                if part.get("name") == "Bash":
                    extra = " | " + (inp.get("description") or "")[:80] + " | " + (inp.get("command") or "")[:110].replace("\n", " ")
                elif part.get("name") in ("Write", "Edit", "Read"):
                    extra = " | " + str(inp.get("file_path"))[-90:]
                print(f"{n} {rec.get('timestamp')} TOOL {part.get('name')}{extra}")
print("last timestamp:", last_ts)
