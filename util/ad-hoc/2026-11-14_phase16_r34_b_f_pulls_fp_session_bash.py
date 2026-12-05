# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_pulls/fp_session_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork f_pulls (Lane 16P-R34B): of one transcript the common brief lets a lane read this way (this round's session's and
its fork's, up to the freeze's commit), print the line, the timestamp and the first N characters of the ``command``
input of each ``tool_use`` part that runs a Bash command inside a UTC window. Prints nothing else of any record.
    python3 -B fp_session_bash.py <transcript.jsonl> <start ISO> <end ISO> [N]
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 200
LIMIT = "2026-11-13T00:20:12"
n_bash = 0
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    if '"tool_use"' not in line:
        continue
    try:
        rec = json.loads(line)
    except ValueError:
        continue
    ts = rec.get("timestamp") or ""
    if not (start <= ts <= end) or ts[:19] > LIMIT:
        continue
    for part in (rec.get("message") or {}).get("content") or []:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
            n_bash += 1
            cmd = str((part.get("input") or {}).get("command", ""))
            print(f":{n} {ts} | {cmd[:width]!r}")
print(f"Bash calls in window {start} .. {end}: {n_bash}")
