#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fa_values_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 6(a)/(g): print the three values files of the pre-launch pass key by key, and where they differ."""
import json
import os
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

ORCH = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/orch"
NAMES = ["fork_pre/pre_fill_values_trial.json", "r34_pre_values_trial.json", "r34_pre_values_trial2.json", "r34_pre_values_final.json"]


def main():
    vals = []
    for n in NAMES:
        with open(os.path.join(ORCH, n), encoding="utf-8") as fh:
            vals.append(json.load(fh))
    keys = []
    for v in vals:
        for k in v:
            if k not in keys:
                keys.append(k)
    print("files:", NAMES)
    print("key counts:", [len(v) for v in vals])
    for k in keys:
        col = [v.get(k) for v in vals]
        same_all = all(c == col[0] for c in col)
        same_23 = col[2] == col[3]
        same_12 = col[1] == col[2]
        same_01 = col[0] == col[1]
        print("=" * 90)
        print(f"{k}: fork-trial==trial1:{same_01} trial1==trial2:{same_12} trial2==final:{same_23} all-same:{same_all}")
        seen = []
        for name, c in zip(NAMES, col):
            if c in seen:
                print(f"  [{name}] (same as an earlier one)")
            else:
                seen.append(c)
                print(f"  [{name}] {c}")


if __name__ == "__main__":
    main()
