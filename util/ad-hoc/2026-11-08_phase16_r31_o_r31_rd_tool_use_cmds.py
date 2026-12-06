# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_tool_use_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): print, for the given transcript and line numbers, each Bash tool_use's
time and the first 300 characters of its command, never a whole record. Reads the transcript as a file.
    python3 -B tmp/phase16-round31/orch/fork_rd/tool_use_cmds.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import sys

path, want = sys.argv[1], {int(a) for a in sys.argv[2:]}
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if n not in want:
            continue
        rec = json.loads(line)
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            print(f"{n} {rec.get('timestamp')} type={rec.get('type')} (no list content)")
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                cmd = (part.get("input") or {}).get("command") or (part.get("input") or {}).get("description") or ""
                print(f"{n} {rec.get('timestamp')} {part.get('name')}: {cmd[:300]!r}")
            elif isinstance(part, dict) and part.get("type") == "tool_result":
                print(f"{n} {rec.get('timestamp')} tool_result")
