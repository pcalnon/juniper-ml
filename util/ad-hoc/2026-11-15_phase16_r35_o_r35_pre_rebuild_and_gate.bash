#!/usr/bin/env bash
# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_pre_rebuild_and_gate.bash'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, which copies *.py only.
# Round 35's pre-launch pass (the brief-building fork of session 71f42d9f): restore the pass's 3 files from 57ab577a,
# rebuild with the measured figures, reapply, replay on 57ab577a's files, and rerun the fast gates. Round 34's
# pre-launch gate script (util/ad-hoc/2026-11-15_phase16_r34_o_r34_pre_rebuild_and_gate.bash) moved one round on by
# hand: its base, its pass and its file count, with one line added after the PR's paths that counts gate G-TMP's
# lines on them by main's checker and baseline (copies), as round 34's pass's gate script did; the copy tool had
# moved its outputs' names and its replay directory. Its copied form is
# tmp/phase16-round35/orch/pre_hand/r35_pre_rebuild_and_gate.bash.copied.txt. The marker scan still reads the
# detect_private_key.py of the pre-commit-hooks rev that .pre-commit-config.yaml pins, found by pre-commit's db.db,
# and the word splitting is still explicit with arrays. The copied r35_rebuild_and_gate.bash is left for the session
# that moves it for round 35's own pass.
# Usage, from the juniper-ml worktree root:
#     bash tmp/phase16-round35/o/r35_pre_rebuild_and_gate.bash <values.json> <PR paths> <link-checked files>
set -uo pipefail
[ $# -eq 3 ] || { echo "usage: $0 <values.json> <PR paths> <link-checked files>"; exit 2; }
R=tmp/phase16-round35/orch
BASE=57ab577a
mapfile -t FILES < <(python3 -c "import re;t=open('$R/r35_pre_template_mid_consts.txt').read();print('\n'.join(re.findall(r'= \"([^\"]+)\"',t)))")
P=util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py
git checkout "$BASE" -- "${FILES[@]}"
python3 -B tmp/phase16-round35/o/r35_pre_build_pass.py "$1" "$2" "$3" > "$R/r35_pre_build_stdout.txt" 2>&1 || { echo "BUILD FAILED"; tail -5 "$R/r35_pre_build_stdout.txt"; exit 1; }
grep -E "all [0-9]+ substitutions" "$R/r35_pre_build_stdout.txt" | cut -c1-60
awk 'length($0)>512 {print "OVER pass line", NR, length($0)}' "$P"
python3 "$P" > "$R/r35_pre_apply.txt" 2>&1 || { echo "APPLY FAILED"; exit 1; }
cat "$R/r35_pre_apply.txt"
RP=tmp/phase16-round35/replay_pre; rm -rf "$RP"; mkdir -p "$RP"
for f in "${FILES[@]}"; do mkdir -p "$RP/$(dirname "$f")"; git show "$BASE:$f" > "$RP/$f"; done
cp "$P" "$RP/pass_r35_pre.py"
(cd "$RP" && python3 -B pass_r35_pre.py > ../r35_pre_replay_run.txt 2>&1 && ! python3 -B pass_r35_pre.py > ../r35_pre_replay_second.txt 2>&1) && echo "replay ran; second run refused"
n=0; for f in "${FILES[@]}"; do cmp -s "$RP/$f" "$f" && n=$((n+1)); done; echo "replay: $n of ${#FILES[@]} identical"
git add "${FILES[@]}" "$P"
git diff --cached --name-only f694a450 > "$R/r35_pre_pr_paths.txt"; echo "PR paths $(wc -l < "$R/r35_pre_pr_paths.txt")"
G=$R/pass_facts/gtmp_main
python3 -B tmp/phase16-round35/o/r35_gtmp_branch_count.py "$G/tmp_path_literal_check.py" "$G/tmp_path_literal_baseline.json" "$R/r35_pre_pr_paths.txt" > "$R/r35_pre_gtmp_branch_count.txt" 2>&1; echo "G-TMP: $(sed -n 3,6p "$R/r35_pre_gtmp_branch_count.txt" | tr -s ' \n' ' ')"
python3 -B util/ad-hoc/e2e_finding_triage.py > "$R/r35_pre_triage.txt" 2>&1; echo "triage: $(tail -7 "$R/r35_pre_triage.txt" | tr -s ' \n' ' ')"
git diff --cached --name-only "$BASE" -- '*.md' > "$R/r35_pre_md_changed.txt"
mapfile -t MD < "$R/r35_pre_md_changed.txt"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py "${MD[@]}" > "$R/r35_pre_table_cells.txt" 2>&1
echo "tables: ${#MD[@]} files, $(grep -vc ': 0 mismatched rows' "$R/r35_pre_table_cells.txt") with mismatches"
python3 -B tmp/phase16-round35/o/r35_width_gate.py "$BASE" --cached "$R/r35_pre_width_added.txt" > "$R/r35_pre_width_round.txt" 2>&1
head -1 "$R/r35_pre_width_round.txt"; grep OVER "$R/r35_pre_width_round.txt"
grep ODD "$R/r35_pre_width_round.txt" | awk '{print $2}' | cut -d: -f1 | sort | uniq -c
python3 util/home_path_literal_check.py > "$R/r35_pre_g5_scope_full.txt" 2>&1; echo "G5 exit $?: $(grep summary "$R/r35_pre_g5_scope_full.txt" | cut -c1-120)"
grep '\.py$' "$R/r35_pre_pr_paths.txt" > "$R/r35_pre_pr_py.txt"
mapfile -t PY < "$R/r35_pre_pr_py.txt"
python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py "${PY[@]}" > "$R/r35_pre_prescreen_pr.txt" 2>&1; echo "prescreen exit $?: $(tail -1 "$R/r35_pre_prescreen_pr.txt")"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py "$R/r35_pre_pr_paths.txt" > "$R/r35_pre_email_secret_scan.txt" 2>&1; head -1 "$R/r35_pre_email_secret_scan.txt"
REV=$(python3 -c "import re;t=open('.pre-commit-config.yaml').read();print(re.search(r'repo: https://github.com/pre-commit/pre-commit-hooks\s+rev: (\S+)',t).group(1))")
DPK=$(python3 -c "import os,sqlite3;c=sqlite3.connect(os.path.expanduser('~/.cache/pre-commit/db.db'));r=c.execute('select path from repos where repo=? and ref=?',('https://github.com/pre-commit/pre-commit-hooks','$REV')).fetchone();print(r[0]+'/pre_commit_hooks/detect_private_key.py' if r else '')")
[ -f "$DPK" ] || { echo "no cached detect_private_key.py for pre-commit-hooks $REV"; exit 1; }
echo "marker scan reads pre-commit-hooks $REV: $DPK"
git diff --cached --name-only "$BASE" -- prompts reports > "$R/r35_pre_marker_paths.txt"
python3 -B tmp/phase16-round35/o/r35_marker_scan.py "$DPK" "$R/r35_pre_marker_paths.txt" > "$R/r35_pre_marker_scan.txt" 2>&1; head -1 "$R/r35_pre_marker_scan.txt"
juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude pull_requests --exclude releases --exclude analysis --exclude fixes --exclude development --exclude CHANGELOG.md --cross-repo skip --exclude tmp > "$R/r35_pre_linkcheck.txt" 2>&1; echo "linkcheck exit $?: $(grep Scanning "$R/r35_pre_linkcheck.txt")"
