#!/usr/bin/env bash
# Round-2 lane c: README sections 4 (selection, g06 emit), 6 (tables) and 7 (service tables, from the REHOMED archived
# suites), as written except tmp/ -> tmp/validation-r2-c/ and SUITE_DIR -> tmp/validation-r2-c/lmu-cells/<suite_id>.
# Each output is compared the way the README says (BYTE: cmp; CONTENT: s12_content_cmp.py).
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
R=reports/2026-12-01_lmu-equities-skill-study
S=util/ad-hoc/2026-12-01_lmu_equities_select.py
A=util/ad-hoc/2026-12-01_lmu_equities_analyze.py
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
CONF="c1_2015-2022_lb32 c1_2015-2022_lb64 c2_2015-2022_lb32 c2_2015-2022_lb64 megacap5_2019-2026_lb32 megacap5_2019-2026_lb64 sector5_2019-2026_lb32 sector5_2019-2026_lb64"
OUT=$V/sec4
mkdir -p $OUT
echo "=== section 4: selection"
python3 $S $R/results/s1_ofat.jsonl.gz $R/results/g02_prototypes.jsonl.gz $R/results/g04_std_guard_abstain.jsonl.gz $R/results/g05_clamp.jsonl.gz --registry $R/datasets.json --top 12 --out $V/selection.json > $OUT/selection_top12.stdout
echo "select --top 12 exit $?"
cmp $V/selection.json $R/results/selection.json && echo "selection.json --top 12: BYTE"
python3 $S $R/results/s1_ofat.jsonl.gz $R/results/g02_prototypes.jsonl.gz $R/results/g04_std_guard_abstain.jsonl.gz $R/results/g05_clamp.jsonl.gz --registry $R/datasets.json --out $OUT/selection_default_top.json > $OUT/selection_default.stdout
echo "select default --top exit $?"
cmp -s $OUT/selection_default_top.json $R/results/selection.json && echo "default --top: BYTE (README says it differs)" || echo "default --top: differs (as the README says)"
echo "=== section 4: g06 emit (X substituted)"
X=$PWD/$V/g06root; mkdir -p $X/$R/results
for F in s1_ofat g02_prototypes g04_std_guard_abstain g05_clamp; do gzip -dc $R/results/$F.jsonl.gz > $X/$R/results/$F.jsonl; done
(cd $X && python3 $OLDPWD/$S reports/2026-12-01_lmu-equities-skill-study/results/s1_ofat.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g02_prototypes.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g04_std_guard_abstain.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g05_clamp.jsonl --registry $OLDPWD/$R/datasets.json --emit-grid g06_confirmation.json --confirm-datasets $CONF) > $OUT/g06_emit.stdout
echo "g06 emit exit $?"
cmp $X/g06_confirmation.json $R/grids/g06_confirmation.json && echo "g06_confirmation.json: BYTE"
sha256sum $X/g06_confirmation.json
echo "--- g06 emit variant: the .gz inputs (README: not BYTE)"
python3 $S $R/results/s1_ofat.jsonl.gz $R/results/g02_prototypes.jsonl.gz $R/results/g04_std_guard_abstain.jsonl.gz $R/results/g05_clamp.jsonl.gz --registry $R/datasets.json --emit-grid $OUT/g06_from_gz.json --confirm-datasets $CONF > /dev/null
cmp -s $OUT/g06_from_gz.json $R/grids/g06_confirmation.json && echo "from .gz: BYTE" || echo "from .gz: differs (as the README says)"
python3 -c "import json,sys; a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2])); a.pop('description'); b.pop('description'); print('from .gz, equal apart from description:', a==b)" $OUT/g06_from_gz.json $R/grids/g06_confirmation.json
echo "=== section 6: tables"
T=$V/tables; mkdir -p $T
python3 $A $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --markdown $T/s1_ofat_tables.md > /dev/null; echo "s1 exit $?"
python3 $A $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --markdown $T/s2_prototypes_tables.md > /dev/null; echo "s2 exit $?"
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --markdown $T/s3_volatility_tables.md > /dev/null; echo "s3 exit $?"
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --by universe --markdown $T/s3_volatility_tables_by_universe.md > /dev/null; echo "s3u exit $?"
python3 $A $R/results/g04_std_guard_abstain.jsonl.gz --grid $R/grids/g04_std_guard_abstain.json --registry $R/datasets.json --markdown $T/s4_guard_tables.md > /dev/null; echo "s4 exit $?"
python3 $A $R/results/g05_clamp.jsonl.gz --grid $R/grids/g05_clamp.json --registry $R/datasets.json --markdown $T/s4b_clamp_tables.md > /dev/null; echo "s4b exit $?"
python3 $A $R/results/g06_confirmation.jsonl.gz --grid $R/grids/g06_confirmation.json --registry $R/datasets_confirmation.json --by dataset --markdown $T/g06_confirmation_tables.md > /dev/null; echo "g06t exit $?"
for F in s1_ofat_tables s2_prototypes_tables s3_volatility_tables s3_volatility_tables_by_universe s4_guard_tables s4b_clamp_tables g06_confirmation_tables; do
  cmp $T/$F.md $R/results/$F.md && echo "$F.md: BYTE"
done
echo "=== section 7: service tables from the rehomed archived suites"
L1=$V/lmu-cells/lmu-equities-l1-lookback-datasets-20261202T003343Z
C3=$V/lmu-cells/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z
C1=$V/lmu-cells/lmu-equities-c1-confirmation-2015-2022-20261202T014235Z
ST=$V/service; mkdir -p $ST
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite $L1 --harcot-study $HARCOT --out $ST/l1_service_tables.json > $ST/l1_service_tables.md; echo "l1 exit $?"
cmp $ST/l1_service_tables.md $R/service/l1_service_tables.md && echo "l1_service_tables.md (stdout): BYTE"
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite $C3 --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $ST/c3_confirmation_service_tables.json > $ST/c3.stdout; echo "c3 exit $?"
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite $C1 --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $ST/c1_confirmation_service_tables.json > $ST/c1.stdout; echo "c1 exit $?"
for F in l1_service_tables c3_confirmation_service_tables c1_confirmation_service_tables; do
  cmp -s $ST/$F.json $R/service/$F.json && echo "$F.json: BYTE" || echo "$F.json: not BYTE (expected: paths differ)"
  python3 -I $V/s12_content_cmp.py $ST/$F.json $R/service/$F.json; echo "$F content exit $?"
done
echo "--- L1 service table WITHOUT the harcot store (what another host gets)"
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite $L1 --out $ST/l1_service_tables_noharcot.json > $ST/l1_service_tables_noharcot.md; echo "l1 (no harcot) exit $?"
python3 -I $V/s12_content_cmp.py $ST/l1_service_tables_noharcot.json $R/service/l1_service_tables.json; echo "l1 (no harcot) content exit $?"
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
