#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fg_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 6(g): print the line, timestamp and command of each Bash tool_use of a transcript within a time window,
up to the freeze commit's record (2026-11-13T00:20:12Z at the latest), as the common brief allows. Prints nothing
else of a record; masks anything shaped like an email address.

usage: fg_bash_cmds.py <transcript.jsonl> <from ISO> <to ISO> [<max chars per command>]
"""
import json
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CAP = "2026-11-13T00:20:30"


def main():
    path, t0, t1 = sys.argv[1], sys.argv[2], sys.argv[3]
    width = int(sys.argv[4]) if len(sys.argv) > 4 else 700
    t1 = min(t1, CAP)
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line or '"Bash"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp") or ""
            if not (t0 <= ts <= t1):
                continue
            for part in (rec.get("message") or {}).get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                    cmd = str((part.get("input") or {}).get("command", ""))
                    cmd = EMAIL.sub("<an email address>", cmd).replace("\n", " \\n ")
                    print(f"{n} {ts} {cmd[:width]}")


if __name__ == "__main__":
    main()
