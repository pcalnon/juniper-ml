# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_window_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for a time window and a session id prefix, print every tool call the session's
transcripts (its subagents' included) made in the window: file, line, time, tool name and the first 200 characters of
its command, description or file path, never a whole record; and say whether any names a primary's directory or a git
verb that moves a HEAD. So that a session ``r33_window_activity.py`` finds active while a reflog records a move with no
actor is read at its commands, not only counted. Reads transcripts as files; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_window_cmds.py <start ISO> <end ISO> <session id prefix>
"""

import json
import re
import sys
from pathlib import Path

START, END, SID = sys.argv[1], sys.argv[2], sys.argv[3]
root = Path.home() / ".claude" / "projects"
MOVE = re.compile(r"\b(pull|checkout|switch|commit|merge|rebase|reset|fetch)\b")
PRIMARY = re.compile(r"Juniper/juniper-(canopy|cascor|data|recurrence|ml)\b(?!/\.claude/worktrees)")
files = sorted(p for p in root.glob(f"**/{SID}*.jsonl")) + sorted(p for p in root.glob(f"**/{SID}*/subagents/*.jsonl"))
print(f"window {START} .. {END}; session {SID}: {len(files)} transcripts")
flagged = 0
for f in files:
    with f.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                continue
            ts = j.get("timestamp") or ""
            if not START <= ts <= END:
                continue
            for part in (j.get("message") or {}).get("content") or []:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                inp = part.get("input") or {}
                text = str(inp.get("command") or inp.get("file_path") or inp.get("description") or inp.get("prompt") or "")
                hit = bool(MOVE.search(text) and "git" in text) or bool(PRIMARY.search(text))
                flagged += hit
                print(f"{'FLAG ' if hit else ''}{f.name}:{n} {ts} {part.get('name')} | {text[:200]!r}")
print(f"flagged: {flagged}")
