#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_exclude_patterns.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork E2 of Lane 16P-R34A: match round 33's EXCLUDED entries against the exclude patterns that the archive
record's Round 33 section lists (probe_archive_runs.md :1597-1610 at 4963cb52), to see whether the listed patterns
account for every excluded file and whether any listed pattern matches none.

usage: e2_exclude_patterns.py <tmp/phase16-round33/r33_archive_run.txt>
"""
import collections
import fnmatch
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


A_DIRS = ["replay", "replay_check", "orig_1067", "frozen", "frozen_h", "buildroot", "moveroot", "testroot", "testroot_mut", "testroot_ref36f4", "testroot_mut_ref36f4", "fillroot", "arch", "triage", "f_windows/t1067", "f_windows/t36ef", "f_windows/tools", "f_facts/t36", "f_facts/t1067", "f_sessions/rd_arch", "f_probes/ext", "f_probes/arch36", "f_probes/t36", "f_probes/sc", "f_shape/at36ef", "f_shape/at1067", "f_shape/adhoc"]
A_FORKS = ["f_facts", "f_probes", "f_sessions", "f_shape", "f_windows"]
A_FILES = ["pass_r32.py", "f_sessions/arch_r31_tools_run.py", "f_sessions/arch_r32_rd_tools_run_fixed.py", "f_sessions/arch_r32_tools_run.py", "f_shape/arch_hand_breaks.py", "f_shape/arch_r31_g5_classify.py", "f_shape/arch_r31_win_check.py", "f_shape/arch_table_cells.py", "f_shape/pass_r31_36ef.py", "f_shape/pass_r32_copy.py", "f_shape/push_groups_36ef.py", "f_shape/safe_merge_36ef.py", "f_shape/test_tmp_0b25.py", "f_shape/tmp_check_0b25.py"]
B_DIRS = ["x36", "x10", "m4bae", "f_banners/h36", "f_banners/h10", "f_cites/x36", "f_cites/x10", "f_cites/h36", "f_cites/h10", "f_cites/tools"]
B_FORKS = ["f_banners", "f_cites", "f_qg5"]
B_FILES = ["f_qg5/g5tool.py"]


def patterns(dirs, forks, files):
    pats = [d + "/*" for d in dirs]
    pats.append("__pycache__/*")
    pats += [f + "/__pycache__/*" for f in forks]
    return pats, files


pa = patterns(A_DIRS, A_FORKS, A_FILES)
pb = patterns(B_DIRS, B_FORKS, B_FILES)
used = collections.Counter()
unmatched = []
n = collections.Counter()
for ln in _p16_lines(sys.argv[1], encoding="utf-8"):
    m = re.match(r"^EXCLUDED\s+([ab]): (\S+)", ln)
    if not m:
        continue
    lane, rel = m.groups()
    n[lane] += 1
    pats, files = pa if lane == "a" else pb
    hit = None
    if rel in files:
        hit = "file:" + rel
    else:
        for p in pats:
            if fnmatch.fnmatch(rel, p):
                hit = p
                break
    if hit:
        used[(lane, hit)] += 1
    else:
        unmatched.append((lane, rel))
print("excluded:", dict(n))
print("unmatched by any listed pattern:", len(unmatched), unmatched[:12])
for lane, (pats, files) in (("a", pa), ("b", pb)):
    unused = [p for p in pats if (lane, p) not in used] + ["file:" + f for f in files if (lane, "file:" + f) not in used]
    print(f"lane {lane}: {len(pats)} directory patterns + {len(files)} files listed; matching nothing: {unused}")
print("by pattern:", {f"{k[0]}:{k[1]}": v for k, v in sorted(used.items())})
