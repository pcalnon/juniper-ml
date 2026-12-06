# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/tool_ids.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""For given lines of a transcript, print each Bash tool_use part holding a literal: the record's type, the tool_use id
and the sha256 (12 hex) of the command, so that an echo can be matched to its original without printing text.
Usage: python3 -B tool_ids.py <transcript> <literal> <line> [<line> ...]"""
import hashlib
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, lit = sys.argv[1], sys.argv[2]
want = {int(x) for x in sys.argv[3:]}
for n, raw in enumerate(_p16_lines(path, encoding="utf-8"), 1):
    if n not in want:
        continue
    rec = json.loads(raw)
    msg = rec.get("message")
    contents = msg.get("content") if isinstance(msg, dict) else None
    if not isinstance(contents, list):
        # an api-request-blob may hold a list of messages
        contents = []
        for m in (rec.get("messages") or rec.get("request", {}).get("messages", []) if isinstance(rec.get("request"), dict) else rec.get("messages") or []):
            if isinstance(m, dict) and isinstance(m.get("content"), list):
                contents += m["content"]
    found = 0

    def walk(o):
        global found
        if isinstance(o, dict):
            if o.get("type") == "tool_use" and o.get("name") == "Bash" and lit in str((o.get("input") or {}).get("command", "")):
                c = str(o["input"]["command"])
                print(n, rec.get("type"), o.get("id"), hashlib.sha256(c.encode()).hexdigest()[:12])
                found += 1
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(rec)
    if not found:
        print(n, rec.get("type"), "no matching tool_use found")
