# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_cmd_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): list the times of one transcript's Bash tool calls whose command
holds a given substring, with the command's first 160 characters, so that a record's run times (Lane 16P-R35A's MINOR 2:
round 34's six fills through ``r34_fill_json.py``) are read at source. Read-only. Usage, from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_cmd_times.py <transcript.jsonl> <substring>
"""

import json
import sys

path, needle = sys.argv[1], sys.argv[2]
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        for part in msg.get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                cmd = (part.get("input") or {}).get("command", "")
                if needle in cmd and rec.get("timestamp"):
                    print(f"{n} {rec.get('timestamp')} {cmd[:160]!r}")
