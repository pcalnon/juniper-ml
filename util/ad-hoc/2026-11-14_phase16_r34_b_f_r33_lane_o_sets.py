#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/lane_o_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: compare round 32's and round 33's archived lane-o tool names (out/lstree_4963.txt),
and check the archive record's Round 33 run-class lists against the 74 archived names.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def names(rnd):
    out = {}
    for ln in (HERE / "out" / "lstree_4963.txt").read_text().splitlines():
        path = ln.split("\t", 1)[1]
        m = re.match(rf"util/ad-hoc/\d{{4}}-\d{{2}}-\d{{2}}_phase16_r{rnd}_o_r{rnd}_(.+)\.(py|bash)$", path)
        if m:
            out[m.group(1) + "." + m.group(2)] = path
    return out


def main():
    r32, r33 = names(32), names(33)
    print(f"round 32 lane o: {len(r32)} ({sum(1 for n in r32 if n.endswith('.py'))} .py); round 33 lane o: {len(r33)} ({sum(1 for n in r33 if n.endswith('.py'))} .py)")
    rd32 = sorted(n for n in r32 if n.startswith("rd_"))
    rd33 = sorted(n for n in r33 if n.startswith("rd_"))
    print(f"rd_*: round 32 {len(rd32)}, round 33 {len(rd33)}")
    only33 = sorted(set(r33) - set(r32))
    only32 = sorted(set(r32) - set(r33))
    print("in round 33 only:", only33)
    print("in round 32 only:", only32)
    never = """agent_launches approval_records archive_py_by_hand ask_options block_words brief_widths ctx grep_paths o13_told
    pass_checks phrase_records record_times replace_lines session_activity session_cmds show_lines since_launch2_edits
    transcript_grep window_heads writer_version""".split()
    through = """main_overlap count_2360_vs_main open_pr_paths 2360_shared para_sweep build_pass wrap_q width_gate spec_build
    rewrap_item fill_facts""".split()
    py33 = sorted(n[:-3] for n in r33 if n.endswith(".py"))
    missing = [n for n in never + through if n not in py33]
    print(f"never-ran list {len(never)}, through-another list {len(through)}; names not among the 74: {missing}")
    rest = [n for n in py33 if n not in never and n not in through and not n.startswith("rd_")]
    print(f"the rest (invoked by name, or banners): {len(rest)}: {rest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
