# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_ask_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 25 (orchestrator): list every AskUserQuestion asked since a date in any session transcript under
~/.claude/projects, with its answer, filtered by keywords. Reads transcripts as files; writes nothing.
    python3 -B tmp/phase16-round32/o/r32_ask_sweep.py 2026-10-25 [keyword ...]
"""

import json
import sys
from pathlib import Path

since = sys.argv[1]
keys = [k.lower() for k in sys.argv[2:]] or ["o13", "trio", "legs", "leg's", "menu", "undated", "drivers", "2360", "phase 16", "primar"]
root = Path.home() / ".claude" / "projects"
asks = {}
answers = {}
for f in sorted(root.glob("**/*.jsonl")):
    try:
        with f.open(encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if "AskUserQuestion" not in line and "have been answered" not in line and "user answered" not in line.lower() and "User has answered" not in line:
                    continue
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                ts = j.get("timestamp") or ""
                if ts[:10] < since:
                    continue
                c = (j.get("message") or {}).get("content")
                if not isinstance(c, list):
                    continue
                for part in c:
                    if part.get("type") == "tool_use" and part.get("name") == "AskUserQuestion":
                        asks[part.get("id")] = (f, n, ts, part.get("input", {}))
                    elif part.get("type") == "tool_result":
                        cc = part.get("content")
                        txt = cc if isinstance(cc, str) else json.dumps(cc)
                        answers[part.get("tool_use_id")] = (n, ts, txt)
    except OSError:
        continue
for tid, (f, n, ts, inp) in sorted(asks.items(), key=lambda kv: kv[1][2]):
    qs = inp.get("questions", [])
    blob = json.dumps(qs).lower()
    if not any(k in blob for k in keys):
        continue
    sess = f.stem
    a = answers.get(tid)
    print(f"=== {ts} session {sess[:8]} ({f.parent.name[-40:]}) line {n}")
    for q in qs:
        print("  Q[" + q.get("header", "") + "]: " + q.get("question", "")[:400].replace("\n", " "))
    if a:
        print(f"  A (line {a[0]}, {a[1]}): " + a[2][:900].replace("\\n", " ").replace("\n", " "))
    else:
        print("  A: none found")
