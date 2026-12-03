#!/usr/bin/env bash
# Round-2 lane c: README section 1, the three `registry` commands, as written (they only read the harcot store and the
# live run roots) except tmp/ -> tmp/validation-r2-c/sec1/. Then: the reverse order (README: changes path and
# source_run of the 12 development datasets), and the correct order into a file left over from the reverse order
# (the command merges into an existing --out).
set -u
export GIT_OPTIONAL_LOCKS=0
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c/sec1
mkdir -p $V
rm -f $V/datasets.json $V/datasets_confirmation.json $V/reverse.json $V/stale.json
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
L1=~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z
C0=~/.local/state/juniper-experiments/suites/lmu-equities-c0-confirmation-mint-20261202T004245Z
echo "--- as written"
$PY $H registry --harcot-study $HARCOT --out $V/datasets.json; echo "exit $?"
$PY $H registry --harcot-study $L1 --out $V/datasets.json; echo "exit $?"
$PY $H registry --harcot-study $C0 --out $V/datasets_confirmation.json --exclude aapl_2015-2022_lb64; echo "exit $?"
cmp $V/datasets.json $R/datasets.json && echo "datasets.json: BYTE"
cmp $V/datasets_confirmation.json $R/datasets_confirmation.json && echo "datasets_confirmation.json: BYTE"
echo "--- reverse order (L1 first)"
$PY $H registry --harcot-study $L1 --out $V/reverse.json > /dev/null; $PY $H registry --harcot-study $HARCOT --out $V/reverse.json > /dev/null
python3 - $V/reverse.json $R/datasets.json <<'EOF'
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
diff = {k: sorted(f for f in set(a[k]) | set(b[k]) if a[k].get(f) != b[k].get(f)) for k in b}
changed = {k: v for k, v in diff.items() if v}
print(f"reverse order: {len(changed)} dataset(s) differ from the committed registry; fields {sorted({f for v in changed.values() for f in v})}; names {sorted(changed)}")
EOF
echo "--- correct order into the file the reverse order left behind (no rm first)"
cp $V/reverse.json $V/stale.json
$PY $H registry --harcot-study $HARCOT --out $V/stale.json > /dev/null; $PY $H registry --harcot-study $L1 --out $V/stale.json > /dev/null
cmp -s $V/stale.json $R/datasets.json && echo "stale start: BYTE" || echo "stale start: NOT BYTE (the README's order is not enough; --out must not exist beforehand)"
echo "--- the harcot store alone, and the C0 suite without --exclude"
$PY $H registry --harcot-study $HARCOT --out $V/harcot_only.json; echo "exit $?"
$PY $H registry --harcot-study $C0 --out $V/c0_noexclude.json; echo "exit $?"
python3 -c "import json,sys; a=json.load(open(sys.argv[1])); print('harcot store registers', len(a), sorted(a))" $V/harcot_only.json
rm -f $V/harcot_only.json.tmp
echo "--- a registry over the REHOMED (NPZ-less) suite cells: README says it exits 1 when it finds nothing"
$PY $H registry --harcot-study tmp/validation-r2-c/lmu-cells/lmu-equities-l1-lookback-datasets-20261202T003343Z --out $V/from_rehomed_cells.json; echo "exit $?"
