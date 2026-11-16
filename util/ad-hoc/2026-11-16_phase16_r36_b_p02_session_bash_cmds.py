#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_session_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 02: print, for a transcript, the line, timestamp and command input of each Bash tool_use, and
the file_path input of each Edit/Write tool_use, up to a cutoff timestamp (ISO, UTC, 'Z').

Usage: p02_session_bash_cmds.py <transcript.jsonl> <cutoff-iso> [<from-iso>] [--grep SUBSTR]

Prints nothing else of the transcript: no prompt text and no assistant text.  Lines holding '@' in a command are
printed with the '@' line masked.
"""
import json
import sys


def main():
    path = sys.argv[1]
    cutoff = sys.argv[2]
    start = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else ""
    grep = None
    if "--grep" in sys.argv:
        grep = sys.argv[sys.argv.index("--grep") + 1]
    with open(path, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp", "")
            if ts and ts > cutoff:
                break
            if start and ts and ts < start:
                continue
            if rec.get("type") != "assistant":
                continue
            msg = rec.get("message") or {}
            content = msg.get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                name = part.get("name")
                inp = part.get("input") or {}
                if name == "Bash":
                    cmd = inp.get("command", "")
                    if grep and grep not in cmd:
                        continue
                    lines = ["<line holding @ masked>" if "@" in x else x for x in cmd.split("\n")]
                    print(f"{ln}\t{ts}\tBash\t" + "\n\t\t\t".join(lines))
                elif name in ("Edit", "Write"):
                    fp = inp.get("file_path", "")
                    if grep and grep not in fp:
                        continue
                    print(f"{ln}\t{ts}\t{name}\t{fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
