# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_window_activity.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): for a time window, count each session transcript's tool calls in it (subagents'
transcripts included), by tool name, with the first and last call's time, printing no input and no text, so that a
reflog entry with no actor can be checked against every session's activity, not only against the commands a pattern
selects (``r34_pull_actor.py``). Reads transcripts written since the window's start, as files; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_window_activity.py <window start ISO> <window end ISO>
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
