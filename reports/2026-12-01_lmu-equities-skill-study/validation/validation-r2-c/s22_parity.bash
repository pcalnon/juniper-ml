#!/usr/bin/env bash
# Round-2 lane c: README section 2, the parity commands that were tasked (the 4-cell native parity and the holdout
# parity), as written except tmp/ -> tmp/validation-r2-c/; the 36-cell runs (blas 1, native-all, L1 blas 2) are
# skipped. Then: spot-checks of the Bit-exactness section through SUBSET registries (a registry.jsonl in this
# directory naming some of a suite's live run dirs, which the harness reads read-only), and two exit-1 checks.
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
P=$V/parity; mkdir -p $P
rm -f $P/*.jsonl
echo "=== as written $(date -u +%H:%M:%SZ)"
$PY $H --blas-threads native parity --harcot-study $HARCOT --cells c003 c004 c009 c010 --out $P/parity_blas_native.jsonl; echo "parity native exit $?"
$PY $H --blas-threads native holdout-parity --harcot-study $HARCOT --cells c003 c004 c005 c015 --out $P/holdout_parity_native.jsonl; echo "holdout-parity native exit $?"
cmp -s $P/holdout_parity_native.jsonl $R/holdout_parity_native.jsonl && echo "holdout_parity_native.jsonl: BYTE" || echo "holdout_parity_native.jsonl: not BYTE"
python3 - $P/holdout_parity_native.jsonl $R/holdout_parity_native.jsonl $P/parity_blas_native.jsonl $R/parity_blas_native.jsonl <<'EOF'
import json, sys
a = [json.loads(l) for l in open(sys.argv[1])]; b = [json.loads(l) for l in open(sys.argv[2])]
print("holdout-parity: records equal as dicts:", a == b, "| keys fresh", sorted(a[0]), "| keys committed", sorted(b[0]))
print("holdout-parity: equal after dropping 'fingerprint':", [{k: v for k, v in r.items() if k != "fingerprint"} for r in a] == b)
c = [json.loads(l) for l in open(sys.argv[3])]; d = [json.loads(l) for l in open(sys.argv[4])]
drop = lambda r: {k: v for k, v in r.items() if k != "fingerprint"}
print("parity native: exact", sum(r["exact"] for r in c), "of", len(c), "| equal to committed apart from fingerprint:", [drop(r) for r in c] == [drop(r) for r in d])
EOF
echo "=== spot-checks through subset registries $(date -u +%H:%M:%SZ)"
python3 - $R $P <<'EOF'
import json, os, sys
R, P = sys.argv[1], sys.argv[2]
picks = {
    "l1_blas2": ("lmu-equities-l1-lookback-datasets-20261202T003343Z", ["c000", "c009", "c022", "c035"]),
    "c3_blas2": ("lmu-equities-c3-confirmation-2019-2026-20261202T013704Z", ["c001", "c002", "c005", "c011"]),
    "c1rerun_native": ("lmu-equities-c1-confirmation-2015-2022-20261202T014235Z", ["c000", "c011"]),
}
for name, (suite, cells) in picks.items():
    os.makedirs(os.path.join(P, name), exist_ok=True)
    rows = [json.loads(l) for l in open(os.path.join(R, "service", "suites", suite, "registry.jsonl"))]
    keep = [r for r in rows if r["cell_id"][:4] in cells]
    with open(os.path.join(P, name, "registry.jsonl"), "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in keep)
    print(name, "->", [r["cell_id"] for r in keep])
EOF
$PY $H --blas-threads 2 parity --harcot-study $P/l1_blas2 --out $P/spot_l1_blas2.jsonl; echo "L1 spot (2 threads) exit $?"
$PY $H --blas-threads 2 parity --harcot-study $P/c3_blas2 --out $P/spot_c3_blas2.jsonl; echo "C3 spot (2 threads) exit $?"
$PY $H --blas-threads 1 parity --harcot-study $P/c3_blas2 --out $P/spot_c3_blas1.jsonl; echo "C3 spot (1 thread) exit $?"
$PY $H --blas-threads native parity --harcot-study $P/c1rerun_native --out $P/spot_c1rerun_native.jsonl; echo "C1 rerun spot (native) exit $?"
echo "=== exit-1 checks $(date -u +%H:%M:%SZ)"
$PY $H --blas-threads 2 parity --harcot-study ~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z --cells c000 --out $P/l1_cells_filter.jsonl; echo "L1 live run root with --cells c000: exit $?"
$PY $H --blas-threads 2 parity --harcot-study $V/lmu-cells/lmu-equities-l1-lookback-datasets-20261202T003343Z --out $P/l1_rehomed.jsonl; echo "L1 rehomed (NPZ-less) suite: exit $?"
echo "end $(date -u +%H:%M:%SZ)"
