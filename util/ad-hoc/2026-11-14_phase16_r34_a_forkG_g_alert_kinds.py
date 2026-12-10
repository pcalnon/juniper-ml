#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_alert_kinds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: the prescreen's alerts on round 33's kept pre-fix copies, by rule, lane and file, for
comparison with the archive section's breakdown (probe_archive_runs.md :1633-1639 and :1720-1722 at 4963cb52).
The fixer's prescreen() is imported from the scratch stage copy; nothing is written.

usage: g_alert_kinds.py <tmp/phase16-round33 dir> <stage_tools dir>
"""
import collections
import importlib.util
import sys
from pathlib import Path

R33, TOOLS = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("fx", TOOLS / "2026-10-24_phase16_probes_codeql_fixes.py")
fx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx)
PFX = "2026-11-09_phase16_r33_"
for d in ("pre_codeql", "pre_codeql_o"):
    files = sorted((R33 / "orch" / d).glob("*.py"))
    alerts = fx.prescreen(files)
    by_rule = collections.defaultdict(lambda: collections.defaultdict(int))
    for f, _ln, rule, _msg in alerts:
        by_rule[rule][Path(f).name[len(PFX):-3]] += 1
    print(f"== {d}: {len(alerts)} alerts in {len({Path(a[0]).name for a in alerts})} of {len(files)} files")
    for rule, m in sorted(by_rule.items()):
        a = sorted(n for n in m if n.startswith("a_"))
        b = sorted(n for n in m if n.startswith("b_"))
        o = sorted(n for n in m if n.startswith("o_"))
        print(f"  {rule}: {sum(m.values())} alerts in {len(m)} files (lane a {len(a)}, lane b {len(b)}, lane o {len(o)})")
        print(f"     a: {a}")
        if rule != "open-not-closed":
            print(f"     b: {b}")
        if o:
            print(f"     o: {o}")
