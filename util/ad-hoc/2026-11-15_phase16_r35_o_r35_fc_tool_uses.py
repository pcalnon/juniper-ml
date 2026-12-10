# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_tool_uses.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: list a transcript's tool_use records, by tool name (comma-separated) and, optionally, a regex
that the record's input text must match, with each one's line number and timestamp and at most 160 characters of the
input around the first match (no whole record is printed). Records without a timestamp (api-request-blob echoes) are
listed with ``ts=None``. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_tool_uses.py <transcript.jsonl> <Name[,Name]> [<regex>] [--after <ISO>]
"""

import json
import re
import sys

path, names = sys.argv[1], set(sys.argv[2].split(","))
rx = re.compile(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
after = sys.argv[sys.argv.index("--after") + 1] if "--after" in sys.argv else ""
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if '"tool_use"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        ts = rec.get("timestamp")
        if after and (ts is None or ts < after):
            continue
        content = (rec.get("message") or {}).get("content") if isinstance(rec.get("message"), dict) else None
        if not isinstance(content, list):
            continue
        for part in content:
            if not (isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") in names):
                continue
            text = json.dumps(part.get("input", {}), ensure_ascii=False)
            if rx is None:
                print(f"{n} ts={ts} {part['name']} {text[:160]}")
                continue
            m = rx.search(text)
            if m:
                s = max(0, m.start() - 60)
                print(f"{n} ts={ts} {part['name']} …{text[s:s + 160]}…")
