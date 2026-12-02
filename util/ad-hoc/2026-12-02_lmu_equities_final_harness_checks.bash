#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-02
# Status: ad-hoc -- investigation (LMU equities skill study, round-2 re-verification)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part B.5, Part J.2)
#
# Re-verify the evidence with the FINAL (committed) harness after round 2's fixes; its output, with the steps that
# follow, is reports/2026-12-01_lmu-equities-skill-study/validation/final_harness_checks.txt. Run from the juniper-ml
# checkout root on the study host (it names the live suite and harcot study directories). The body is the script as
# it ran, with the home directory written as $HOME (gate G5); only this header was added after. Two things to know
# when reading its output:
#   - The 141-record recompute runs tmp/r141/t07_recompute_sample.py: lane C's archived
#     validation/validation-laneC/t07_recompute_sample.py and hload.py, copied there with the round-1 worktree path
#     replaced by the checkout's (validation/README.md, "Running the archived lane scripts").
#   - The g07 console log is written with stderr (2>&1), so it also catches the model's GCV warnings, which the
#     committed console log (stdout only) does not hold: compare the result lines (grep -v '^GCV').
#####################################################################################################################
# Re-verify with the FINAL harness (round-2 fixes applied): late evidence, the 141-record recompute, the g07 holdout
# sweep, and parity spot checks (C3 c011 + c001 at the service's 2 threads; harcot c003 + c009 at native threads).
set -u
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
O=tmp/final_checks
mkdir -p $O
echo "harness sha256: $(sha256sum $H | cut -c1-12)"
echo "=== late evidence"
bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash tmp/final_checks/late > $O/late.log 2>&1; echo "late-evidence exit=$?"
sed -n '/--- comparisons/,$p' $O/late.log
echo "=== 141-record recompute"
$PY -B tmp/r141/t07_recompute_sample.py > $O/r141.log 2>&1; echo "r141 exit=$?"
tail -2 $O/r141.log
echo "=== g07 holdout sweep (48 tasks)"
rm -f $O/g07.jsonl
$PY $H holdout --registry $R/datasets.json --grid $R/grids/g07_holdout_dev.json --out $O/g07.jsonl > $O/g07.console.log 2>&1; echo "holdout exit=$?"
cmp $O/g07.console.log $R/results/g07_holdout_dev.console.log && echo "g07 console log: byte-identical"
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $O/g07.jsonl $R/results/g07_holdout_dev.jsonl.gz; echo "g07 compare exit=$?"
echo "=== parity: C3 c011 + c001 at 2 threads (service's), harcot c003 + c009 native"
rm -f $O/parity_c3.jsonl $O/parity_harcot.jsonl
$PY $H --blas-threads 2 parity --harcot-study $HOME/.local/state/juniper-experiments/suites/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z --cells c011 c001 --out $O/parity_c3.jsonl 2>/dev/null | grep -v "^GCV"; echo "parity c3 exit=${PIPESTATUS[0]}"
$PY $H --blas-threads native parity --harcot-study $HOME/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z --cells c003 c009 --out $O/parity_harcot.jsonl 2>/dev/null | grep -v "^GCV"; echo "parity harcot exit=${PIPESTATUS[0]}"
