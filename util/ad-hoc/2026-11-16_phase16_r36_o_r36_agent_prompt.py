# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_agent_prompt.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator, session 74ae8526): print the full prompt of the Agent tool_use at one line of a session
transcript, so that the pass's forks can be briefed in the form round 34's were. Reads one transcript as a file; writes
nothing.
    python3 -B tmp/phase16-round36/o/r36_agent_prompt.py <transcript.jsonl> <line>
"""

import json
import sys

want = int(sys.argv[2])
with open(sys.argv[1], encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        if n != want:
            continue
        rec = json.loads(line)
        for part in (rec.get("message") or {}).get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Agent":
                print(part["input"].get("prompt", ""))
        break
