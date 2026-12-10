#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: the Bash commands of this round's session and of its fork that ran the builder, the
builder check, the build, the gate script, the join and fill tools, or copied the drafts.

usage: a1_bash_cmds.py <transcript.jsonl> <cutoff ISO time> <substring> [<substring> ...]

Prints, for each ``tool_use`` part named ``Bash`` whose record's timestamp is at or before the cutoff and whose
``command`` input holds one of the substrings: the transcript line, the timestamp and the command (each command line
cut to 300 characters; a command line that holds an email-shaped token is replaced by a note). The common brief allows
exactly this of the two transcripts (line, timestamp and command input of each Bash tool_use up to the freeze's commit);
nothing else of a record is read out, and no prompt text.
"""
import json
import re
import sys

path, cutoff, needles = sys.argv[1], sys.argv[2], sys.argv[3:]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
n = shown = 0
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp", "")
        if not ts or ts > cutoff:
            continue
        msg = rec.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        for part in msg["content"]:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                n += 1
                cmd = (part.get("input") or {}).get("command", "")
                if not any(s in cmd for s in needles):
                    continue
                shown += 1
                print(f"--- line {lineno} {ts}")
                for cl in cmd.split("\n"):
                    print("    " + ("(a line holding an email-shaped token, not printed)" if EMAIL.search(cl) else cl[:300]))
print(f"# {n} Bash tool_use parts at or before {cutoff}; {shown} hold one of {needles}")
