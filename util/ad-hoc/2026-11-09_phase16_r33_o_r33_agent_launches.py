# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_agent_launches.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 26 (orchestrator): print, for one session transcript, every Agent tool_use's input keys, subagent_type,
model, run_in_background, description, and the prompt's first and last 300 characters, so the round can launch its
lanes exactly as the previous round did. Reads one transcript as a file; writes nothing.
    python3 -B tmp/phase16-round33/o/r33_agent_launches.py <transcript.jsonl>
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


for n, line in enumerate(_p16_lines(sys.argv[1], encoding="utf-8"), 1):
    try:
        rec = json.loads(line)
    except ValueError:
        continue
    msg = rec.get("message") or {}
    content = msg.get("content") if isinstance(msg, dict) else None
    if not isinstance(content, list):
        continue
    for part in content:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Agent":
            inp = part.get("input") or {}
            p = inp.get("prompt", "")
            print(f"--- line {n} {rec.get('timestamp')} keys={sorted(inp)} type={inp.get('subagent_type')} model={inp.get('model')} bg={inp.get('run_in_background')} desc={inp.get('description')!r} len={len(p)}")
            print("HEAD:", p[:300].replace("\n", " | "))
            print("TAIL:", p[-300:].replace("\n", " | "))
