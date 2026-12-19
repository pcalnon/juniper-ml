# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B: print, for a session transcript, the line, the timestamp and the `command` input of each tool_use part
that runs a Bash command (as the common brief's Sources allow), optionally only those whose command contains a given
substring, and optionally only up to a UTC time. Prints nothing else of the transcript. Lines holding '@' are masked.

Usage: python3 -B b_bash_cmds.py <transcript.jsonl> [--grep <substring>] [--until <ISO time>] [--width N]
"""

import json
import sys

args = sys.argv[1:]
path = args[0]
needle = None
until = None
width = 300
i = 1
while i < len(args):
    if args[i] == "--grep":
        needle = args[i + 1]
        i += 2
    elif args[i] == "--until":
        until = args[i + 1]
        i += 2
    elif args[i] == "--width":
        width = int(args[i + 1])
        i += 2
    else:
        i += 1
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("type") != "assistant":
            continue
        ts = rec.get("timestamp", "")
        if until and ts > until:
            break
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = str((part.get("input") or {}).get("command", ""))
                if needle and needle not in cmd:
                    continue
                one = " ".join(cmd.split())
                if "@" in one:
                    one = "(command holds @; masked)"
                print(f"{n} {ts} {one[:width]}")
