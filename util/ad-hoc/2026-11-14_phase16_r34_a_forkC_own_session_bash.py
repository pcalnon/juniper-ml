#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/own_session_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: of this round's session's transcript (07e7105d) or its fork's (agent-a0542deeb703fd9ea),
print the line, the timestamp and the `command` input of each `tool_use` part that runs a Bash command, up to the
record of the freeze's commit (2026-11-13T00:20:12Z), as the common brief allows, and nothing else.

usage: own_session_bash.py main|fork <start ISO> <end ISO> [--grep REGEX] [--width N]
A command that holds `@` is printed as "(holds an at sign: not printed)". No prompt text, no tool output.
"""
import json
import re
import sys
from pathlib import Path

BASE = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke"
FILES = {
    "main": BASE / "07e7105d-dd51-48d8-b29f-17aee98863a8.jsonl",
    "fork": BASE / "07e7105d-dd51-48d8-b29f-17aee98863a8" / "subagents" / "agent-a0542deeb703fd9ea.jsonl",
}
CAP = "2026-11-13T00:20:13"


def main():
    args = sys.argv[1:]
    pat, width = None, 240
    if "--grep" in args:
        k = args.index("--grep")
        pat = re.compile(args[k + 1])
        del args[k : k + 2]
    if "--width" in args:
        k = args.index("--width")
        width = int(args[k + 1])
        del args[k : k + 2]
    which, start, end = args[0], args[1], min(args[2], CAP)
    n_calls = shown = 0
    with FILES[which].open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp") or ""
            if not (start <= ts[:19] <= end):
                continue
            for part in (rec.get("message") or {}).get("content") or []:
                if not isinstance(part, dict) or part.get("type") != "tool_use" or part.get("name") != "Bash":
                    continue
                cmd = str((part.get("input") or {}).get("command") or "")
                n_calls += 1
                if pat and not pat.search(cmd):
                    continue
                shown += 1
                flat = " ".join(cmd.split())
                if "@" in flat:
                    flat = "(holds an at sign: not printed)"
                print(f"{n} {ts} | {flat[:width]}")
    print(f"{which}: {n_calls} Bash calls from {start} to {end}; shown {shown}")


if __name__ == "__main__":
    main()
