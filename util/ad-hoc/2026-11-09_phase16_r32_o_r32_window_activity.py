# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_window_activity.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): for a time window, count each session transcript's tool calls in it (subagents'
transcripts included), by tool name, with the first and last call's time, printing no input and no text, so that a
reflog entry with no actor can be checked against every session's activity, not only against the commands a pattern
selects (``r32_pull_actor.py``). Reads transcripts written since the window's start, as files; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_window_activity.py <window start ISO> <window end ISO>
"""

import json
import sys
from datetime import datetime
from pathlib import Path

START, END = sys.argv[1], sys.argv[2]
root = Path.home() / ".claude" / "projects"
t0 = datetime.fromisoformat(START.replace("Z", "+00:00")).timestamp()
files = sorted(p for p in root.glob("**/*.jsonl") if p.stat().st_mtime >= t0)
print(f"window {START} .. {END}; transcripts written since its start: {len(files)}")
total = 0
for f in files:
    n_tool = 0
    names = {}
    first = last = None
    with f.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"tool_use"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp") or ""
            if not (START <= ts <= END):
                continue
            for part in (rec.get("message") or {}).get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    n_tool += 1
                    names[part.get("name")] = names.get(part.get("name"), 0) + 1
                    first = first or ts
                    last = ts
    total += n_tool
    print(f"{f.relative_to(root)}: tool calls in window {n_tool} {dict(sorted(names.items()))} first {first} last {last}")
print(f"total tool calls in window: {total}")
