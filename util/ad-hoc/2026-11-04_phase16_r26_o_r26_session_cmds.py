# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_session_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 26 (orchestrator): print, from one session transcript, every Bash command from a line on whose text holds
one of the archive and scan keywords, each with its line and timestamp (cut to 1,500 characters), so that the round
repeats the previous round's archive steps exactly. Reads one transcript as a file; writes nothing.
    python3 -B tmp/phase16-round26/o/r26_session_cmds.py <transcript.jsonl> <first line>
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


KEYS = ("codeql", "home_path", "tmp_path_literal", "detect_private", "marker_scan", "email", "archive", "prescreen",
        "compile_check", "excluded_by_content", "unrecognised", "g5", "gtmp", "lanes_as_r14", "listings", "blobs")
first = int(sys.argv[2])
for n, line in enumerate(_p16_lines(sys.argv[1], encoding="utf-8"), 1):
    if n < first:
        continue
    try:
        rec = json.loads(line)
    except ValueError:
        continue
    c = (rec.get("message") or {}).get("content")
    if not isinstance(c, list):
        continue
    for part in c:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
            cmd = part["input"].get("command", "")
            if any(k in cmd.lower() for k in KEYS):
                print(f"--- {n} {rec.get('timestamp')}")
                print(cmd[:1500])
