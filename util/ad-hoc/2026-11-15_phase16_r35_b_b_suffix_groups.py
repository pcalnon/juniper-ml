# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_suffix_groups.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B item 2: for each round directory tmp/phase16-round25..35, group the facts and sweep outputs in orch/
and orch/pass_facts/ by their read suffix, and print each suffix's file count and mtime span (UTC), so that a read
whose suffix a later read of the same round reused shows as a span later than the time a record gives for it.

Usage: python3 -B b_suffix_groups.py <worktree_root>
"""

import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

W = Path(sys.argv[1])
# facts tool / sweep outputs: <stem>_<suffix>.txt or rNN_facts_<suffix>_stdout.txt
PAT = re.compile(r"^(?P<stem>.+?)_(?P<suf>pre\d*|prefinal|final\d*|pass\d*|launch\d*|relaunch(?:0|_check)?|archive[0-9a-f]*|check|after|before|trial\d*)(?P<tail>_stdout)?\.txt$")


def fmt(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%m-%dT%H:%M:%SZ")


for n in range(25, 36):
    rd = W / f"tmp/phase16-round{n}"
    if not rd.exists():
        continue
    groups = defaultdict(list)
    for d in (rd / "orch", rd / "orch" / "pass_facts"):
        if not d.exists():
            continue
        for p in d.iterdir():
            if not p.is_file():
                continue
            m = PAT.match(p.name)
            if not m:
                continue
            stem = m.group("stem")
            # only facts-tool and sweep families
            if not re.search(r"(facts|ask_sweep|reflogs_|main_overlap|count_2360|open_pr|listeners|2360_shared|trio_span|pull_actor|pr_set_diff|prompt_records|pre_blobs|window_activity)", stem):
                continue
            groups[m.group("suf")].append((p.stat().st_mtime, str(p.relative_to(rd))))
    print(f"== round {n}")
    for suf in sorted(groups, key=lambda s: min(t for t, _ in groups[s])):
        g = sorted(groups[suf])
        print(f"  {suf:<14} n={len(g):<3} {fmt(g[0][0])} .. {fmt(g[-1][0])}")
