#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_agent_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: of session 4d06bd18's transcript, for the Agent tool_use parts at the lines given, print the
record's timestamp and the call's `subagent_type`, `description` and prompt LENGTH, never its text (the common
brief's limit for the two calls at lines 2220 and 2222). Also prints how many Agent calls the whole transcript holds,
by line and timestamp only, so that "two lanes" can be told from the forks' launches.

usage: b_agent_calls.py <transcript.jsonl> <line> [<line> ...]
"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
want = {int(a) for a in sys.argv[2:]}
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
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
            if n in want:
                inp = part.get("input") or {}
                print(
                    f"line {n} ts={rec.get('timestamp')} subagent_type={inp.get('subagent_type')!r} "
                    f"description={inp.get('description')!r} prompt_len={len(inp.get('prompt', ''))}"
                )
            else:
                print(f"(other Agent call) line {n} ts={rec.get('timestamp')}")
