#!/usr/bin/env bash
# Archived 2026-11-06: Phase 16 review, round 27, The orchestrator of round 27 (its round-27 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 27's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-27 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r27_rebuild_and_gate.bash'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 27 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, which copies *.py only.
# Round 27 (orchestrator): restore the pass's 8 files from bec1f529, rebuild with the measured figures, reapply,
# replay on bec1f529's files, and rerun the fast gates. Round 26's r26_rebuild_and_gate.bash moved one round on: its
# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out; the marker
# scan still reads the detect_private_key.py of the pre-commit-hooks rev that .pre-commit-config.yaml pins, found by
# pre-commit's db.db, and the word splitting is still explicit with arrays.
# Usage, from the juniper-ml worktree root:
#     bash tmp/phase16-round27/o/r27_rebuild_and_gate.bash <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
set -uo pipefail
[ $# -eq 4 ] || { echo "usage: $0 <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>"; exit 2; }
R=tmp/phase16-round27/orch
BASE=bec1f529
mapfile -t FILES < <(python3 -c "import re;t=open('$R/template_mid_consts.txt').read();print('\n'.join(re.findall(r'= \"([^\"]+)\"',t)))")
P=util/ad-hoc/2026-11-06_phase16_ledger_round27_corrections.py
git checkout "$BASE" -- "${FILES[@]}"
python3 -B tmp/phase16-round27/o/r27_build_pass.py "$1" "$2" "$3" "$4" > "$R/r27_build_stdout.txt" 2>&1 || { echo "BUILD FAILED"; exit 1; }
grep -E "all [0-9]+ substitutions" "$R/r27_build_stdout.txt" | cut -c1-60
awk 'length($0)>512 {print "OVER pass line", NR, length($0)}' "$P"
python3 "$P" > "$R/r27_apply.txt" 2>&1 || { echo "APPLY FAILED"; exit 1; }
cat "$R/r27_apply.txt"
RP=tmp/phase16-round27/replay; rm -rf "$RP"; mkdir -p "$RP"
for f in "${FILES[@]}"; do mkdir -p "$RP/$(dirname "$f")"; git show "$BASE:$f" > "$RP/$f"; done
cp "$P" "$RP/pass_r27.py"
(cd "$RP" && python3 -B pass_r27.py > ../r27_replay_run.txt 2>&1 && ! python3 -B pass_r27.py > ../r27_replay_second.txt 2>&1) && echo "replay ran; second run refused"
n=0; for f in "${FILES[@]}"; do cmp -s "$RP/$f" "$f" && n=$((n+1)); done; echo "replay: $n of ${#FILES[@]} identical"
git add "${FILES[@]}" "$P"
git diff --cached --name-only f694a450 > "$R/r27_pr_paths.txt"; echo "PR paths $(wc -l < "$R/r27_pr_paths.txt")"
python3 -B util/ad-hoc/e2e_finding_triage.py > "$R/r27_triage.txt" 2>&1; echo "triage: $(tail -7 "$R/r27_triage.txt" | tr -s ' \n' ' ')"
git diff --cached --name-only "$BASE" -- '*.md' > "$R/r27_md_changed.txt"
mapfile -t MD < "$R/r27_md_changed.txt"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py "${MD[@]}" > "$R/r27_table_cells.txt" 2>&1
echo "tables: ${#MD[@]} files, $(grep -vc ': 0 mismatched rows' "$R/r27_table_cells.txt") with mismatches"
python3 -B tmp/phase16-round27/o/r27_width_gate.py "$BASE" --cached "$R/r27_width_added.txt" > "$R/r27_width_round.txt" 2>&1
head -1 "$R/r27_width_round.txt"; grep OVER "$R/r27_width_round.txt" | grep -v "validator_reports_phase16_port_round27.md"
grep ODD "$R/r27_width_round.txt" | awk '{print $2}' | cut -d: -f1 | sort | uniq -c
python3 util/home_path_literal_check.py > "$R/r27_g5_scope_full.txt" 2>&1; echo "G5 exit $?: $(grep summary "$R/r27_g5_scope_full.txt" | cut -c1-120)"
grep '\.py$' "$R/r27_pr_paths.txt" > "$R/r27_pr_py.txt"
mapfile -t PY < "$R/r27_pr_py.txt"
python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py "${PY[@]}" > "$R/r27_prescreen_pr.txt" 2>&1; echo "prescreen exit $?: $(tail -1 "$R/r27_prescreen_pr.txt")"
python3 util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py "$R/r27_pr_paths.txt" > "$R/r27_email_secret_scan.txt" 2>&1; head -1 "$R/r27_email_secret_scan.txt"
REV=$(python3 -c "import re;t=open('.pre-commit-config.yaml').read();print(re.search(r'repo: https://github.com/pre-commit/pre-commit-hooks\s+rev: (\S+)',t).group(1))")
DPK=$(python3 -c "import os,sqlite3;c=sqlite3.connect(os.path.expanduser('~/.cache/pre-commit/db.db'));r=c.execute('select path from repos where repo=? and ref=?',('https://github.com/pre-commit/pre-commit-hooks','$REV')).fetchone();print(r[0]+'/pre_commit_hooks/detect_private_key.py' if r else '')")
[ -f "$DPK" ] || { echo "no cached detect_private_key.py for pre-commit-hooks $REV"; exit 1; }
echo "marker scan reads pre-commit-hooks $REV: $DPK"
git diff --cached --name-only "$BASE" -- prompts reports > "$R/r27_marker_paths.txt"
python3 -B tmp/phase16-round27/o/r27_marker_scan.py "$DPK" "$R/r27_marker_paths.txt" > "$R/r27_marker_scan.txt" 2>&1; head -1 "$R/r27_marker_scan.txt"
juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude pull_requests --exclude releases --exclude analysis --exclude fixes --exclude development --exclude CHANGELOG.md --cross-repo skip --exclude tmp > "$R/r27_linkcheck.txt" 2>&1; echo "linkcheck exit $?: $(grep Scanning "$R/r27_linkcheck.txt")"
