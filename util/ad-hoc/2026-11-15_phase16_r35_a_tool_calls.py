# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tool_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: print, for a session transcript (JSONL), the line, timestamp and the `command` input of each
tool_use part that runs a Bash command, and the `file_path` input of each Edit or Write call (and, for an Agent
call, its timestamp, subagent_type, description and the prompt's length only), up to a cutoff timestamp.
Prints no prompt text and no assistant text. Any email-shaped string in a command is masked.

Usage: python3 -B tool_calls.py <transcript.jsonl> <cutoff ISO, e.g. 2026-11-15T04:49:44Z> [max command chars]
"""

import json
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
path, cutoff = sys.argv[1], sys.argv[2].replace("Z", "")
maxc = int(sys.argv[3]) if len(sys.argv) > 3 else 400
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = str(rec.get("timestamp", ""))
        if ts and ts.replace("Z", "") > cutoff:
            break
        msg = rec.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        for part in msg["content"]:
            if not isinstance(part, dict) or part.get("type") != "tool_use":
                continue
            name, inp = part.get("name"), part.get("input") or {}
            if name == "Bash":
                cmd = EMAIL.sub("<email>", str(inp.get("command", "")))
                print(f"{n} {ts} Bash: {cmd[:maxc]!r}")
            elif name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                print(f"{n} {ts} {name}: {inp.get('file_path')}")
            elif name in ("Agent", "Task"):
                print(f"{n} {ts} {name}: type={inp.get('subagent_type')} desc={inp.get('description')!r} prompt_len={len(str(inp.get('prompt', '')))}")
