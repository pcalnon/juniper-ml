# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_window_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): for a time window, read every session transcript's tool calls
in it (subagents' included) and print, for each call whose command, description, file path or prompt names a git verb
that moves a HEAD or fetches (``pull``, ``checkout``, ``switch``, ``commit``, ``merge``, ``rebase``, ``reset``,
``fetch``) or one of the twelve repositories directly under ``Juniper/`` (not one of its ``.claude/worktrees/``), its
file, line, time, tool name and the first 200 characters of that text, never a whole record; for every other call it
prints nothing but a count per transcript. So that a window in which ``r34_window_activity.py`` finds sessions active
while a reflog records a pull with no actor is read at its commands, not only counted. Round 33's fork's
``rd_window_cmds.py`` (archived as ``util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_window_cmds.py``) with every session
read, the repository pattern widened to the twelve, and the unflagged calls' text no longer printed. Reads transcripts
as files; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_window_cmds.py <start ISO> <end ISO>
"""

import json
import re
import sys
from pathlib import Path

START, END = sys.argv[1], sys.argv[2]
root = Path.home() / ".claude" / "projects"
MOVE = re.compile(r"\b(pull|checkout|switch|commit|merge|rebase|reset|fetch)\b")
REPOS = "canopy|cascor|cascor-client|cascor-worker|data|data-client|deploy|harcot|k8s|ml|recurrence|slacker"
PRIMARY = re.compile(r"Juniper/juniper-(" + REPOS + r")\b(?!-)(?!/\.claude/worktrees)")
files = sorted(root.glob("**/*.jsonl"))
print(f"window {START} .. {END}; transcripts read: {len(files)}")
flagged = total = 0
for f in files:
    n_file = 0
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
                text = " ".join(str(inp.get(k) or "") for k in ("command", "description", "file_path", "prompt"))
                hit = bool(MOVE.search(text) and "git" in text) or bool(PRIMARY.search(text))
                n_file += 1
                total += 1
                if hit:
                    flagged += 1
                    print(f"FLAG {f.parent.name[-28:]}/{f.name}:{n} {ts} {part.get('name')} | {text[:200]!r}")
    if n_file:
        print(f"  {f.parent.name[-28:]}/{f.name}: {n_file} tool call(s) in the window")
print(f"tool calls in the window: {total}; flagged: {flagged}")
