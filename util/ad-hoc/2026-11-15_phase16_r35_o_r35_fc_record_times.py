# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_record_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: print the type, timestamp and content kinds (``tool_use`` / ``tool_result`` / ``text``) of
the records of one transcript between two line numbers, no content. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_record_times.py <transcript.jsonl> <first line> <last line>
"""

import json
import sys

path, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if n < lo:
            continue
        if n > hi:
            break
        try:
            rec = json.loads(line)
        except ValueError:
            print(n, "unparsable")
            continue
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        content = msg.get("content")
        kinds = [p.get("type") for p in content if isinstance(p, dict)] if isinstance(content, list) else [type(content).__name__]
        print(n, rec.get("type"), rec.get("timestamp"), kinds)
