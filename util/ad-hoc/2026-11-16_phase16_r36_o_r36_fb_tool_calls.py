# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_tool_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: for one session transcript, list each ``tool_use`` part whose tool name is one of the given
names, as ``line timestamp name`` with, for ``Agent``, its ``subagent_type``, ``description`` and the prompt's
length (never its text), for ``EnterWorktree`` its ``path``, and for ``Bash`` its ``description`` only, so that the
brief can name this session's launch, worktree and fork records without printing a prompt or a command. Reads the
transcript as a file; writes nothing. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_tool_calls.py <transcript.jsonl> <Name>[,<Name>...]
"""

import json
import sys

path, names = sys.argv[1], set(sys.argv[2].split(","))
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "tool_use" or part.get("name") not in names:
                continue
            inp = part.get("input") or {}
            name = part.get("name")
            if name == "Agent":
                extra = f"type={inp.get('subagent_type')} desc={inp.get('description')!r} prompt_len={len(inp.get('prompt') or '')} model={inp.get('model')}"
            elif name == "EnterWorktree":
                extra = f"path={inp.get('path')}"
            elif name == "Bash":
                extra = f"desc={inp.get('description')!r}"
            else:
                extra = ""
            print(f"{n} {rec.get('timestamp')} {name} {extra}")
