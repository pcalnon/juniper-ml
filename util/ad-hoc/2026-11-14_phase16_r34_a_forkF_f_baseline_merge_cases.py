#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_baseline_merge_cases.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): build scratch files for a three-way merge trial of the G-TMP baseline, to judge h1025's
sentence "if `main`'s baseline has changed meanwhile so that `update-branch` cannot merge it with this branch's …".

Writes, in mergecase/ beside this script (scratch only; nothing is hashed into any repository):
  base.json            main's baseline (the copy of blob 372c6ce1)
  ours.json            what `--update-baseline` would write on the merged head: main's entries plus the branch's own,
                       taken from the dry run's output on the merged tree (main f9582a74 + branch 1e5ac104)
  theirs_adjacent.json main's baseline with one new entry that sorts inside a run of the branch's entries
  theirs_far.json      main's baseline with one new entry far from every branch entry
  theirs_lower.json    main's baseline with one existing entry lowered (a file main cleaned)
All are rendered by the checker copy's own render_baseline().

usage: f_baseline_merge_cases.py <checker copy> <baseline copy> <dry-run output on the merged tree>
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

checker, baseline, dry = sys.argv[1:4]
here = Path(__file__).resolve().parent
out = here / "mergecase"
out.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("gtmp_checker", checker)
chk = importlib.util.module_from_spec(spec)
sys.modules["gtmp_checker"] = chk
spec.loader.exec_module(chk)
base = json.loads(Path(baseline).read_text(encoding="utf-8"))["files"]
ours = dict(base)
for ln in Path(dry).read_text(encoding="utf-8").splitlines():
    m = re.match(r"DRY-RUN (\S+): (\d+) -> (\d+)", ln)
    if m:
        if int(m.group(3)):
            ours[m.group(1)] = int(m.group(3))
        else:
            ours.pop(m.group(1), None)
adjacent = dict(base, **{"util/ad-hoc/2026-11-12_a_new_script_on_main.py": 1})
far = dict(base, **{"tests/test_zzz_a_new_suite_on_main.py": 1})
lower_key = "tests/test_claude_agent_guard.py"
lower = dict(base, **{lower_key: base[lower_key] - 1})
for name, counts in (("base", base), ("ours", ours), ("theirs_adjacent", adjacent), ("theirs_far", far), ("theirs_lower", lower)):
    (out / f"{name}.json").write_text(chk.render_baseline(counts), encoding="utf-8")
    print(f"{name}: {len(counts)} files, {sum(counts.values())} lines")
keys = sorted(ours)
k = keys.index("util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py")
print("neighbours of the pre-launch pass in ours:", keys[k - 1].split("/")[-1], "|", keys[k + 1].split("/")[-1])
print("base rendered form equals the baseline copy:", chk.render_baseline(base) == Path(baseline).read_text(encoding="utf-8"))
