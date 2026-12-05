#!/usr/bin/env bash
# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rebuild_and_gate.bash'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, which copies *.py only.
# Round 34 (orchestrator): restore the pass's 8 files from 1e5ac104, rebuild with the measured figures, reapply,
# replay on 1e5ac104's files, and rerun the fast gates. Round 33's r33_rebuild_and_gate.bash moved one round on: its
# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out, with one line
# added that counts gate G-TMP's lines on the branch's paths by main's checker and baseline (copies); the marker
# scan still reads the detect_private_key.py of the pre-commit-hooks rev that .pre-commit-config.yaml pins, found by
# pre-commit's db.db, and the word splitting is still explicit with arrays.
# Usage, from the juniper-ml worktree root:
#     bash tmp/phase16-round34/o/r34_rebuild_and_gate.bash <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
set -uo pipefail
[ $# -eq 4 ] || { echo "usage: $0 <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>"; exit 2; }
R=tmp/phase16-round34/orch
BASE=1e5ac104
mapfile -t FILES < <(python3 -c "import re;t=open('$R/template_mid_consts.txt').read();print('\n'.join(re.findall(r'= \"([^\"]+)\"',t)))")
P=util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py
git checkout "$BASE" -- "${FILES[@]}"
python3 -B tmp/phase16-round34/o/r34_build_pass.py "$1" "$2" "$3" "$4" > "$R/r34_build_stdout.txt" 2>&1 || { echo "BUILD FAILED"; exit 1; }
grep -E "all [0-9]+ substitutions" "$R/r34_build_stdout.txt" | cut -c1-60
awk 'length($0)>512 {print "OVER pass line", NR, length($0)}' "$P"
python3 "$P" > "$R/r34_apply.txt" 2>&1 || { echo "APPLY FAILED"; exit 1; }
cat "$R/r34_apply.txt"
RP=tmp/phase16-round34/replay; rm -rf "$RP"; mkdir -p "$RP"
for f in "${FILES[@]}"; do mkdir -p "$RP/$(dirname "$f")"; git show "$BASE:$f" > "$RP/$f"; done
cp "$P" "$RP/pass_r34.py"
(cd "$RP" && python3 -B pass_r34.py > ../r34_replay_run.txt 2>&1 && ! python3 -B pass_r34.py > ../r34_replay_second.txt 2>&1) && echo "replay ran; second run refused"
n=0; for f in "${FILES[@]}"; do cmp -s "$RP/$f" "$f" && n=$((n+1)); done; echo "replay: $n of ${#FILES[@]} identical"
git add "${FILES[@]}" "$P"
git diff --cached --name-only f694a450 > "$R/r34_pr_paths.txt"; echo "PR paths $(wc -l < "$R/r34_pr_paths.txt")"
G=$R/pass_facts/gtmp_main
python3 -B tmp/phase16-round34/o/r34_gtmp_branch_count.py "$G/tmp_path_literal_check.py" "$G/tmp_path_literal_baseline.json" "$R/r34_pr_paths.txt" > "$R/r34_gtmp_branch_count.txt" 2>&1; echo "G-TMP: $(sed -n 3,6p "$R/r34_gtmp_branch_count.txt" | tr -s ' \n' ' ')"
python3 -B util/ad-hoc/e2e_finding_triage.py > "$R/r34_triage.txt" 2>&1; echo "triage: $(tail -7 "$R/r34_triage.txt" | tr -s ' \n' ' ')"
git diff --cached --name-only "$BASE" -- '*.md' > "$R/r34_md_changed.txt"
mapfile -t MD < "$R/r34_md_changed.txt"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py "${MD[@]}" > "$R/r34_table_cells.txt" 2>&1
echo "tables: ${#MD[@]} files, $(grep -vc ': 0 mismatched rows' "$R/r34_table_cells.txt") with mismatches"
python3 -B tmp/phase16-round34/o/r34_width_gate.py "$BASE" --cached "$R/r34_width_added.txt" > "$R/r34_width_round.txt" 2>&1
head -1 "$R/r34_width_round.txt"; grep OVER "$R/r34_width_round.txt" | grep -v "validator_reports_phase16_port_round34.md"
grep ODD "$R/r34_width_round.txt" | awk '{print $2}' | cut -d: -f1 | sort | uniq -c
python3 util/home_path_literal_check.py > "$R/r34_g5_scope_full.txt" 2>&1; echo "G5 exit $?: $(grep summary "$R/r34_g5_scope_full.txt" | cut -c1-120)"
grep '\.py$' "$R/r34_pr_paths.txt" > "$R/r34_pr_py.txt"
mapfile -t PY < "$R/r34_pr_py.txt"
python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py "${PY[@]}" > "$R/r34_prescreen_pr.txt" 2>&1; echo "prescreen exit $?: $(tail -1 "$R/r34_prescreen_pr.txt")"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py "$R/r34_pr_paths.txt" > "$R/r34_email_secret_scan.txt" 2>&1; head -1 "$R/r34_email_secret_scan.txt"
REV=$(python3 -c "import re;t=open('.pre-commit-config.yaml').read();print(re.search(r'repo: https://github.com/pre-commit/pre-commit-hooks\s+rev: (\S+)',t).group(1))")
DPK=$(python3 -c "import os,sqlite3;c=sqlite3.connect(os.path.expanduser('~/.cache/pre-commit/db.db'));r=c.execute('select path from repos where repo=? and ref=?',('https://github.com/pre-commit/pre-commit-hooks','$REV')).fetchone();print(r[0]+'/pre_commit_hooks/detect_private_key.py' if r else '')")
[ -f "$DPK" ] || { echo "no cached detect_private_key.py for pre-commit-hooks $REV"; exit 1; }
echo "marker scan reads pre-commit-hooks $REV: $DPK"
git diff --cached --name-only "$BASE" -- prompts reports > "$R/r34_marker_paths.txt"
python3 -B tmp/phase16-round34/o/r34_marker_scan.py "$DPK" "$R/r34_marker_paths.txt" > "$R/r34_marker_scan.txt" 2>&1; head -1 "$R/r34_marker_scan.txt"
juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude pull_requests --exclude releases --exclude analysis --exclude fixes --exclude development --exclude CHANGELOG.md --cross-repo skip --exclude tmp > "$R/r34_linkcheck.txt" 2>&1; echo "linkcheck exit $?: $(grep Scanning "$R/r34_linkcheck.txt")"
