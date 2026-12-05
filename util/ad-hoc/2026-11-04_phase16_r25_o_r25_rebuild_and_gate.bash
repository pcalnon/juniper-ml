#!/usr/bin/env bash
# Archived 2026-11-04: Phase 16 review, round 25, The orchestrator of round 25 (its round-25 common brief, its report and lane archives with their excludes, its re-derivation of round 25's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-25 pass) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r25_rebuild_and_gate.bash'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 26 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, which copies *.py only.
# shellcheck disable=SC2046 # added at archiving: pre-commit's shellcheck hook reads util/, and the script as run splits these words.
# Round 25 (orchestrator): restore the pass's 8 files from c356c26c, rebuild with the measured figures, reapply,
# replay on c356c26c's files, and rerun the fast gates. Run from the juniper-ml worktree root.
set -uo pipefail
R=tmp/phase16-round25/orch
FILES=$(python3 -c "import re;t=open('$R/template_mid_consts.txt').read();print(' '.join(re.findall(r'= \"([^\"]+)\"',t)))")
P=util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py
git checkout c356c26c -- $FILES
python3 -B tmp/phase16-round25/o/r25_build_pass.py 1,329 1,737 21 0 > $R/r25_build_stdout.txt 2>&1 || { echo "BUILD FAILED"; exit 1; }
grep -E "all [0-9]+ substitutions" $R/r25_build_stdout.txt | cut -c1-60
awk 'length($0)>512 {print "OVER pass line", NR, length($0)}' $P
python3 $P > $R/r25_apply.txt 2>&1 || { echo "APPLY FAILED"; exit 1; }
cat $R/r25_apply.txt
RP=tmp/phase16-round25/replay; rm -rf $RP; mkdir -p $RP
for f in $FILES; do mkdir -p $RP/$(dirname $f); git show c356c26c:$f > $RP/$f; done
cp $P $RP/pass_r25.py
(cd $RP && python3 -B pass_r25.py > ../r25_replay_run.txt 2>&1 && ! python3 -B pass_r25.py > ../r25_replay_second.txt 2>&1) && echo "replay ran; second run refused"
n=0; for f in $FILES; do cmp -s $RP/$f $f && n=$((n+1)); done; echo "replay: $n of 8 identical"
git add $FILES $P
git diff --cached --name-only f694a450 > $R/r25_pr_paths.txt; echo "PR paths $(wc -l < $R/r25_pr_paths.txt)"
python3 -B util/ad-hoc/e2e_finding_triage.py > $R/r25_triage.txt 2>&1; echo "triage: $(tail -7 $R/r25_triage.txt | tr -s ' \n' ' ')"
git diff --cached --name-only c356c26c -- '*.md' > $R/r25_md_changed.txt
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py $(cat $R/r25_md_changed.txt) > $R/r25_table_cells.txt 2>&1
echo "tables: $(wc -l < $R/r25_md_changed.txt) files, $(grep -vc ': 0 mismatched rows' $R/r25_table_cells.txt) with mismatches"
python3 -B tmp/phase16-round25/o/r25_width_gate.py c356c26c --cached $R/r25_width_added.txt > $R/r25_width_round.txt 2>&1
head -1 $R/r25_width_round.txt; grep OVER $R/r25_width_round.txt | grep -v "validator_reports_phase16_port_round25.md"
grep ODD $R/r25_width_round.txt | awk '{print $2}' | cut -d: -f1 | sort | uniq -c
python3 util/home_path_literal_check.py > $R/r25_g5_scope_full.txt 2>&1; echo "G5 exit $?: $(grep summary $R/r25_g5_scope_full.txt | cut -c1-120)"
grep '\.py$' $R/r25_pr_paths.txt > $R/r25_pr_py.txt
python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py $(cat $R/r25_pr_py.txt) > $R/r25_prescreen_pr.txt 2>&1; echo "prescreen exit $?: $(tail -1 $R/r25_prescreen_pr.txt)"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py $R/r25_pr_paths.txt > $R/r25_email_secret_scan.txt 2>&1; head -1 $R/r25_email_secret_scan.txt
DPK=$(ls ~/.cache/pre-commit/*/pre_commit_hooks/detect_private_key.py | head -1)
git diff --cached --name-only c356c26c -- prompts reports > $R/r25_marker_paths.txt
python3 -B tmp/phase16-round25/o/r25_marker_scan.py "$DPK" $R/r25_marker_paths.txt > $R/r25_marker_scan.txt 2>&1; head -1 $R/r25_marker_scan.txt
juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude pull_requests --exclude releases --exclude analysis --exclude fixes --exclude development --exclude CHANGELOG.md --cross-repo skip --exclude tmp > $R/r25_linkcheck.txt 2>&1; echo "linkcheck exit $?: $(grep Scanning $R/r25_linkcheck.txt)"
