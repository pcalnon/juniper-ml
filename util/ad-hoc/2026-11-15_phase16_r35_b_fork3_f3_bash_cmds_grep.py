# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork3/f3_bash_cmds_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F3 of Lane 16P-R35B: print, for one session transcript, the line, the timestamp and the command input of each
Bash tool_use part whose command contains one of the given fixed strings (and, with --all, every Bash command), cut
to 300 characters, with any token holding '@' masked. Reads only tool_use parts' name and command input and the
records' timestamps, as the common brief's Sources allow for the named sessions. Prints no other text.
Usage: python3 -B f3_bash_cmds_grep.py <transcript.jsonl> [--until <ISO time>] <needle> [<needle> ...]
"""

import json
import re
import sys

args = sys.argv[1:]
path = args.pop(0)
until = None
if args and args[0] == "--until":
    args.pop(0)
    until = args.pop(0)
needles = args
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp", "")
        if until and ts and ts > until:
            break
        msg = rec.get("message") or {}
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "tool_use" or part.get("name") != "Bash":
                continue
            cmd = (part.get("input") or {}).get("command", "")
            if needles and not any(x in cmd for x in needles):
                continue
            cmd = re.sub(r"\S*@\S*", "<AT>", cmd).replace("\n", " \\n ")
            print(f"{n} {ts} {cmd[:300]}")
