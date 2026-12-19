# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 34's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Rewritten whole for round 34's RELAUNCH by session 0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8, which
archives round 34: the form it replaced still carried round 33's ``--round 33``, labels and excludes (its copied form is
``tmp/phase16-round34/orch/pre_hand/r34_archive_lanes.py.txt``, and the form as found,
``orch/pre_hand/r34_archive_lanes.py.launch1.txt``). The lanes are the relaunch's, Lane 16P-R34A and Lane 16P-R34B of
session 07e7105d; the first launch's stopped lanes' scratch is in ``launch1_ratelimited/``, which no lane name here
reaches. The date is the first argument. Each lane's excludes are its report's Housekeeping list ("Leave out of any
archive"): directories (globbed) and single copies (the archiver takes *.py only, so only .py copies are named, and a
lane's .bash scripts are not archived, as round 8's lane ``b`` bash control was not). Lane A's: its three ``ref_*``
extractions, its two replays, its tool copies and triage copy, and each of its twelve forks' extractions, copies,
controls and reconstructions, with the tool copies ``forkF`` and ``forkE1`` name. Lane B's: its extractions, scratch
repositories and outputs, its forks' among them, and the quick fork copy of ``o/r34_ask_options.py`` in ``f_pulls/``.
Any other copy is left to the archiver's own copy recognition by blob. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR34A=Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners)",
    "b=lane16PR34B=Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records)",
]
A_DIRS = ["ref_1e5a", "ref_4963", "ref_36ef", "p1_replay", "p2_replay", "tools", "triage", "__pycache__",
          "forkA1/build_final", "forkA1/build_trial1", "forkA1/build_trial2", "forkA1/build_drafts", "forkA1/chk_root",
          "forkA1/old_root", "forkA1/t15_root", "forkA1/feat_t", "forkA1/mut_fx", "forkA1/chk_mut_label",
          "forkA1/chk_mut_ref", "forkA1/chk_mut_rule", "forkA1/chk_mut_maxend", "forkA1/chk_mut_hashcol",
          "forkA1/ph_ctl_1", "forkA1/ph_ctl_2", "forkA2/in", "forkA2/tools", "forkA2/rebuild", "forkB/copies",
          "forkF/merge_187e_4963", "forkF/merge_f958_1e5a", "forkF/r15census_187e", "forkF/r15census_96c5",
          "forkF/tool_copies", "forkF/triage", "forkF/mergecase", "forkD1/replay", "forkD1/buildroot_archived",
          "forkD1/buildroot_stripped", "forkD1/moveroot_final", "forkD1/moveroot_run1", "forkD1/testroot",
          "forkD1/testroot_m_label", "forkD1/testroot_m_ratio", "forkD1/testroot_m_refstop", "forkD2/fillroot_final",
          "forkD2/tools", "forkW/tools", "forkW/in", "forkN/tools", "forkE1/dryrun_sim", "forkE2/triage", "forkE2/g5tool",
          "forkG/stage_tools", "forkG/tools", "forkG/sc", "forkG/mv_root", "forkG/pyc_default", "forkG/pyc_miniforge",
          "forkA1/__pycache__", "forkA2/__pycache__", "forkB/__pycache__", "forkC/__pycache__", "forkD1/__pycache__",
          "forkD2/__pycache__", "forkE1/__pycache__", "forkE2/__pycache__", "forkF/__pycache__", "forkG/__pycache__",
          "forkN/__pycache__", "forkW/__pycache__"]
A_COPIES = ["forkF/g5_checker_copy_1e5a.py", "forkF/g5_checker_copy_4963.py", "forkF/gtmp_checker_copy.py",
            "forkF/gtmp_checker_main_now.py", "forkF/gtmp_count_tool_copy.py", "forkF/pack_sim_copy.py",
            "forkE1/ask_options_copy.py", "forkE1/pack_sim_copy.py"]
B_DIRS = ["art_1e5a", "art_4963", "art_36ef", "main_f958", "scripts_1e5a", "gt", "merged_tree", "out", "stub_gh",
          "__pycache__", "f_scripts/src_f694", "f_scripts/src_main", "f_record/tools_copy", "f_record/replay_root",
          "f_untouched/art", "f_untouched/scripts_main", "f_untouched/scripts_f694", "f_untouched/out", "f_r33/src",
          "f_r33/out", "f_r33/handoffs_1e5a", "f_r33/h_old", "f_r33/hroot", "f_r33/replay33", "f_r33/ref4963",
          "f_r33/__pycache__", "f_pulls/__pycache__", "f_record/__pycache__", "f_scripts/__pycache__",
          "f_untouched/__pycache__"]
B_COPIES = ["f_pulls/fp_ask_options_copy.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round34", "--round", "34", "--date", DATE]
for lane in LANES:
    cmd += ["--lane", lane]
for lane, dirs, copies in (("a", A_DIRS, A_COPIES), ("b", B_DIRS, B_COPIES)):
    for d in dirs:
        cmd += ["--exclude", f"{lane}={d}/*"]
    for f in copies:
        cmd += ["--exclude", f"{lane}={f}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
