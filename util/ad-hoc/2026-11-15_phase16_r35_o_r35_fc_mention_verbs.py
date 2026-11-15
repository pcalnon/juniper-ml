# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_mention_verbs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: for each name given, list every Bash command in the given transcripts that names it, with the
transcript's tag, line, time and the 50 characters before the name (to see whether an interpreter runs it), never the
whole command. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_mention_verbs.py <name,name,...> <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path

names = sys.argv[1].split(",")
for t in sys.argv[2:]:
    tag = Path(t).stem[:14]
    with open(t, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"Bash"' not in line or not any(x in line for x in names):
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            content = (rec.get("message") or {}).get("content")
            for part in content if isinstance(content, list) else []:
                if not (isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash"):
                    continue
                c = part.get("input", {}).get("command", "")
                for x in names:
                    for m in re.finditer(re.escape(x), c):
                        print(f"{x}: {tag} line {n} {rec.get('timestamp')} …{c[max(0, m.start() - 50):m.start()]!r}")
                        break
