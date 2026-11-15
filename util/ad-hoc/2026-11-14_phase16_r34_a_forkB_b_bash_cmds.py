#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_bash_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: of one session transcript, print the line, the timestamp and the `command` input of each
`tool_use` part that runs a Bash command, up to a cutoff time, keeping only commands that hold one of the substrings
given (so that the output stays small). A command line that holds `@` followed by a word and a dot (an email
address's shape) is printed as "<line with an email-like token dropped>". Prints nothing else of a record.

usage: b_bash_cmds.py <transcript.jsonl> <cutoff ISO, e.g. 2026-11-13T00:20:12> <max chars> <substr> [<substr> ...]
"""
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, cutoff, maxc = sys.argv[1], sys.argv[2], int(sys.argv[3])
subs = sys.argv[4:]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
last_ts = ""
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    try:
        rec = json.loads(line)
    except ValueError:
        continue
    ts = rec.get("timestamp") or last_ts
    last_ts = ts
    if ts and ts[:19] > cutoff:
        break
    msg = rec.get("message") or {}
    content = msg.get("content") if isinstance(msg, dict) else None
    if not isinstance(content, list):
        continue
    for part in content:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
            cmd = (part.get("input") or {}).get("command", "")
            if subs and not any(s in cmd for s in subs):
                continue
            out = []
            for cl in cmd.split("\n"):
                out.append("<line with an email-like token dropped>" if EMAIL.search(cl) else cl)
            text = "\n".join(out)
            if len(text) > maxc:
                text = text[:maxc] + f" …[{len(text) - maxc} more chars]"
            print(f"--- line {n} {ts}\n{text}")
