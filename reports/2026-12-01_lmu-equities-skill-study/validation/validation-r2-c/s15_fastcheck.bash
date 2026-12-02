#!/usr/bin/env bash
# Round-2 lane c: README section 2, the fast-check loop, as written with REG = the rehomed registry and
# tmp/ -> tmp/validation-r2-c/. Then compares with the committed fast_check.jsonl (all but the timings).
set -u
export GIT_OPTIONAL_LOCKS=0
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
REG=$V/datasets.rehomed.json
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ)"
for G in g00_fast_check g00b_fast_check_guard g00c_fast_check_const_guard g00d_fast_check_clamp g00e_fast_check_coverage; do
  $PY $H fast-check --registry $REG --grid $R/grids/$G.json --out $V/fast_check.jsonl
  echo "fast-check $G exit $?  $(date -u +%H:%M:%SZ)"
done
python3 - "$V/fast_check.jsonl" "$R/fast_check.jsonl" <<'EOF'
import json, sys
a = [json.loads(l) for l in open(sys.argv[1])]
b = [json.loads(l) for l in open(sys.argv[2])]
strip = lambda r: {k: v for k, v in r.items() if k not in ("slow_s", "fast_s")}
print(f"fresh {len(a)} records, identical {sum(r['identical'] for r in a)}; committed {len(b)} records, identical {sum(r['identical'] for r in b)}")
print("records equal in order, except slow_s/fast_s:", [strip(r) for r in a] == [strip(r) for r in b])
print("max_abs_pred_diff fresh max:", max(r['max_abs_pred_diff'] for r in a))
EOF
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
