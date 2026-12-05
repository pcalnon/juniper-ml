#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/rebuild_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild all 41 fixed probes' pre-fix text from the freeze, then check each rebuild three ways.

  1. the freeze's fixer, re-applied to the rebuild (with the prescreen's alerts), gives back the freeze's file;
  2. the prescreen's alerts on the rebuild match the header line (open count, dropped imports, renamed names);
  3. round 2 only: the rebuild, minus the archiver's header lines, equals the lane's original in its scratch.

Usage: rebuild_all.py <freeze_adhoc> <fixer_workdir> <out_dir> <scratch_root>
"""
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

adhoc, work, out, scratch = (Path(x) for x in sys.argv[1:5])
out.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import invert_fix  # noqa: E402

spec = importlib.util.spec_from_file_location("cqfix", work / "2026-10-24_phase16_probes_codeql_fixes.py")
cq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cq)
LANES = {"a": scratch / "lane16PR2A", "b": scratch / "lane16PR2B"}
ARCH = ("# Archived 2026-10-24: Phase 16 review", "# Its own probe, copied from", "# Paths and ports inside are the lane's own.")
res = Counter()
for f in sorted(adhoc.glob("2026-10-24_phase16_r[12]_*.py")):
    t = f.read_text(encoding="utf-8")
    if "# CodeQL fixes by" not in t:
        continue
    rebuilt, notes = invert_fix.invert(t)
    cand = work / f.name
    cand.write_text(rebuilt, encoding="utf-8")
    alerts = cq.prescreen([cand])
    refixed = cq.fix_file(cand, alerts)
    cand.unlink()
    (out / f.name).write_text(rebuilt, encoding="utf-8")
    ok1 = refixed == t
    m = re.search(invert_fix.HDR.pattern, t, re.M)
    rules = Counter(a[2] for a in alerts)
    want = Counter({"open-not-closed": int(m.group(1))})
    if m.group(2):
        want["unused-import"] = len(m.group(2).split(","))
    if m.group(3):
        n = len(m.group(3).split(","))
        got_ren = rules["unused-global"] + rules["unused-local"]
        ok_ren = got_ren == n
    else:
        ok_ren = rules["unused-global"] + rules["unused-local"] == 0
    ok2 = rules["open-not-closed"] == want["open-not-closed"] and rules["unused-import"] == want["unused-import"] and ok_ren and set(rules) <= {"open-not-closed", "unused-import", "unused-global", "unused-local"}
    line = f"{f.name[len('2026-10-24_phase16_'):]:<42} refix==freeze {ok1}  alerts==header {ok2} {dict(rules)}"
    if "_r2_" in f.name:
        lane = re.search(r"\(lane '(\w)'\)", t).group(1)
        rel = re.search(r"tmpfs scratch path '([^']+)'", t).group(1)
        orig = (LANES[lane] / rel).read_text(encoding="utf-8")
        body = "\n".join(ln for ln in rebuilt.split("\n") if not ln.startswith(ARCH))
        ok3 = body == orig
        line += f"  rebuild==lane original {ok3}"
        res["r2 rebuild==original"] += ok3
    res["refix==freeze"] += ok1
    res["alerts==header"] += ok2
    res["files"] += 1
    print(line, "|", "; ".join(n for n in notes if "import" in n or "renamed" in n))
print(dict(res))
