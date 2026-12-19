# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_pull_actor.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): find which session, if any, ran the primaries' HEAD moves of a time window that the
reflogs record with no actor. Walks every session transcript under ~/.claude/projects (subagents' included) written
since the window's start, and prints, for each tool_use record in the window whose input mentions a git verb that
moves a HEAD (``pull``, ``checkout``, ``switch``, ``commit``, ``merge``, ``rebase``, ``reset``) or a primary's
directory, its file, line, time, tool name and the first 200 characters of its command or description, never a whole
record. Reads transcripts as files; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_pull_actor.py <window start ISO> <window end ISO>
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

START, END = sys.argv[1], sys.argv[2]
VERB = re.compile(r"\bgit\b[^\n]*\b(pull|checkout|switch|commit|merge|rebase|reset)\b|juniper-(canopy|data|deploy)\b[^\n]*\bpull\b")
root = Path.home() / ".claude" / "projects"
start_epoch = datetime.fromisoformat(START.replace("Z", "+00:00")).timestamp()
files = sorted(p for p in root.glob("**/*.jsonl") if p.stat().st_mtime >= start_epoch)
print(f"window {START} .. {END}; transcripts written since its start: {len(files)}")
hits = 0
for f in files:
    with f.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp") or ""
            if not (START <= ts <= END):
                continue
            content = (rec.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                inp = part.get("input") or {}
                text = " ".join(str(inp.get(k, "")) for k in ("command", "description"))
                if VERB.search(text):
                    hits += 1
                    rel = f.relative_to(root)
                    print(f"{rel} :{n} {ts} {part.get('name')} | {text[:200]!r}")
print(f"hits: {hits}")
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
print(f"read at {now}")
