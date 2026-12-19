# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_edits_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): list one transcript's Edit and Write tool calls, and its Agent
calls, within a UTC window, by time and file path only (no old or new text), so that Lane 16P-R35A's MINOR 2 and Lane
16P-R35B's MINOR 5 (round 34's edits after its second fork returned) can be counted at source. Also compares two
values files by key and prints the keys whose values differ. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_edits_window.py <transcript> <from ISO> <to ISO> <values A> <values B>
"""

import json
import sys

path, lo, hi, va, vb = sys.argv[1:6]
n = 0
with open(path, encoding="utf-8") as fh:
    for line in fh:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        ts = rec.get("timestamp") or ""
        if not (lo <= ts <= hi):
            continue
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        for part in msg.get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") in ("Edit", "Write", "Agent"):
                inp = part.get("input") or {}
                n += part.get("name") != "Agent"
                print(f"{ts} {part.get('name')} {inp.get('file_path', inp.get('description', ''))}")
print(f"Edit/Write calls in the window: {n}")
with open(va, encoding="utf-8") as fh:
    a = json.load(fh)
with open(vb, encoding="utf-8") as fh:
    b = json.load(fh)
diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
print(f"keys differing between {va.rsplit('/', 1)[-1]} and {vb.rsplit('/', 1)[-1]}: {len(diff)}: {diff}")
