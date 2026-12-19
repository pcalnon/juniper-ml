# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/phrase_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Count assistant-record Bash commands (up to a cutoff) that contain a literal, printing line, time and the record
type only.  Usage: python3 -B phrase_cmds.py <transcript> <cutoff ISO> <literal>"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, cutoff, lit = sys.argv[1], sys.argv[2].replace("Z", ""), sys.argv[3]
for n, raw in enumerate(_p16_lines(path, encoding="utf-8"), 1):
    rec = json.loads(raw)
    ts = str(rec.get("timestamp") or "")
    if ts and ts.replace("Z", "") > cutoff:
        break
    msg = rec.get("message")
    if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
        continue
    for part in msg["content"]:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
            if lit in str((part.get("input") or {}).get("command", "")):
                print(n, rec.get("type"), ts)
