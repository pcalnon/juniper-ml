# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_never_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: classify each lane-``o`` script the tools-run count calls NEVER (run by no Bash command naming
its ``tmp/phase16-round35/o/`` path): which ``o/`` scripts name it in their own text (a caller, or a loader), and the
first time each Bash command in the given transcripts that names it, in any path, did so with an interpreter before it
(``python3``/``bash``, the probe run under another path) or otherwise (a copy, a read, a listing). For a fork's probe
copied into ``o/`` as ``r35_<fb|fp|ft|rd>_*.py``, the name searched is its original, ``<prefix>_*.py``. Prints no
command text, only the verb before the name. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_never_classify.py <tools-run output> <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path

O = Path("tmp/phase16-round35/o")
never = [ln.split()[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.startswith("NEVER")]
texts = {p.name: p.read_text(encoding="utf-8", errors="replace") for p in list(O.glob("*.py")) + list(O.glob("*.bash"))}
cmds = []  # (session tag, line, ts, command)
for t in sys.argv[2:]:
    tag = Path(t).stem[:14]
    with open(t, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line or '"Bash"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp")
            if ts is None:
                continue
            content = (rec.get("message") or {}).get("content")
            for part in content if isinstance(content, list) else []:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                    cmds.append((tag, n, ts, part.get("input", {}).get("command", "")))
for name in never:
    stem = name[:-3] if name.endswith(".py") else name[:-5]
    orig = None
    m = re.match(r"r35_((?:fb|fp|ft|rd)_.+)$", name)
    if m:
        orig = m.group(1)
    callers = sorted(k for k, v in texts.items() if k != name and (name in v or (stem + '"') in v or ("'" + stem + "'") in v))
    search = orig or name
    runs, other = [], []
    rx = re.compile(r"(?<![\w.-])" + re.escape(search) + r"(?![\w])")
    for tag, n, ts, c in cmds:
        for mm in rx.finditer(c):
            before = c[max(0, mm.start() - 120):mm.start()]
            verb = re.findall(r"(python3?(?: -[BI])*|bash|cp|cat|sed|ls|cmp|diff|grep|wc|head|tail|mv|ln|sha256sum|find)\b[^;&|]*$", before)
            v = verb[-1].split()[0] if verb else "?"
            (runs if v.startswith(("python", "bash")) else other).append((ts, tag, n, v))
            break
    first_run = min(runs)[:3] if runs else None
    print(f"{name}: callers={callers or '-'}; runs-under-name={len(runs)} first={first_run}; other-mentions={len(other)}")
