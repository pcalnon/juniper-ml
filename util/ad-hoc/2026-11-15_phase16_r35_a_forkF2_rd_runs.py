# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/rd_runs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""In the first fork of session 65eabfc3 (assistant records only), list each invocation by name of orch/fork_rd/rd_*.py
(python3 before the path): the name, line and time, no command text.  Then the first and last invocation times and
the distinct names."""
import json
import re
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


T = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/65eabfc3-50d8-4a10-a3b1-0b23e835308c/subagents/agent-a8e33b5d8219c0eae.jsonl"
PAT = re.compile(r"python3(?:\s+-\S+)*\s+(?:\S*/)?tmp/phase16-round34/orch/fork_rd/(rd_[a-z0-9_]+\.py)")
hits = []
for n, raw in enumerate(_p16_lines(T, encoding="utf-8"), 1):
    rec = json.loads(raw)
    if rec.get("type") != "assistant":
        continue
    for part in (rec.get("message") or {}).get("content") or []:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
            for m in PAT.finditer(str((part.get("input") or {}).get("command", ""))):
                hits.append((rec.get("timestamp"), n, m.group(1)))
hits.sort()
for h in hits:
    print(h)
print("distinct", sorted({h[2] for h in hits}), len({h[2] for h in hits}))
