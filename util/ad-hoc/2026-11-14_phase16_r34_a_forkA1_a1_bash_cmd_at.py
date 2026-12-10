#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_bash_cmd_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: the whole ``command`` input of the Bash ``tool_use`` parts at given transcript lines.

usage: a1_bash_cmd_at.py <transcript.jsonl> <line> [<line> ...]

Prints, for each named line (which must be at or before 2026-11-13T00:20:13Z, the freeze's commit), its timestamp and
each Bash command in full, a command line holding an email-shaped token replaced by a note. Nothing else of the record
is read out (the common brief allows the line, the timestamp and the command input of Bash calls up to the freeze).
"""
import json
import re
import sys

path, wanted = sys.argv[1], {int(x) for x in sys.argv[2:]}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        if lineno not in wanted:
            continue
        rec = json.loads(raw)
        ts = rec.get("timestamp", "")
        if ts > "2026-11-13T00:20:13":
            print(f"--- line {lineno}: after the freeze's commit, not printed")
            continue
        msg = rec.get("message") or {}
        for part in msg.get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                print(f"--- line {lineno} {ts}")
                for cl in (part.get("input") or {}).get("command", "").split("\n"):
                    print("    " + ("(a line holding an email-shaped token, not printed)" if EMAIL.search(cl) else cl))
