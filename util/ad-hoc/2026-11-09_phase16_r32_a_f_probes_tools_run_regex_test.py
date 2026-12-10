# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/tools_run_regex_test.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test r31_tools_run.py's regex (copied verbatim from the archived tool) on synthetic command strings, to see which
forms it counts as running the gate script (Lane 16P-R32A fork). Reads no transcript.

Usage: python3 -B tools_run_regex_test.py
"""

import re

rnd = "31"
pat = re.compile(r"(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round%s/o/(r%s_[A-Za-z0-9_]+\.(?:py|bash))" % (rnd, rnd))

CASES = {
    "hand archive, as its usage gives": "python3 -B tmp/phase16-round31/o/r31_archive_bash.py tmp/phase16-round31/o/r31_rebuild_and_gate.bash util/ad-hoc/2026-11-08_phase16_r31_o_r31_rebuild_and_gate.bash 2026-11-08 31 \"$(cat tmp/phase16-round31/orch/r31_o_label.txt)\" > tmp/phase16-round31/orch/r31_archive_bash_stdout.txt",
    "byte comparison of the move replay's copy": "cmp tmp/phase16-round31/orch/move_replay/tmp/phase16-round31/o/r31_rebuild_and_gate.bash tmp/phase16-round31/o/r31_rebuild_and_gate.bash",
    "diff of the pre-move copy": "diff tmp/phase16-round31/orch/pre_move/r31_rebuild_and_gate.bash tmp/phase16-round31/o/r31_rebuild_and_gate.bash",
    "a gate run": "bash tmp/phase16-round31/o/r31_rebuild_and_gate.bash 1,850 1,770 62 0 > tmp/phase16-round31/orch/r31_gate_final.txt 2>&1",
    "bash -n syntax check": "bash -n tmp/phase16-round31/o/r31_rebuild_and_gate.bash",
    "shellcheck": "shellcheck --severity=warning tmp/phase16-round31/o/r31_rebuild_and_gate.bash",
    "a .py after another .py": "cmp tmp/phase16-round31/orch/move_replay/tmp/phase16-round31/o/r31_fill_facts.py tmp/phase16-round31/o/r31_fill_facts.py",
}

for name, cmd in CASES.items():
    print(f"{name}: {[m.group(1) for m in pat.finditer(cmd)]}")
