#!/usr/bin/env bash
# Round-2 lane b: README sections 4 and 6 -- the seven analyze tables (claimed BYTE), select --top 12 (claimed BYTE)
# and the g06 confirmation grid emitted from a scratch root with uncompressed relative inputs (claimed BYTE).
# Outputs under tmp/validation-r2-b/tables/. Run from the worktree root.
set -uo pipefail
R=reports/2026-12-01_lmu-equities-skill-study
A=util/ad-hoc/2026-12-01_lmu_equities_analyze.py
S=util/ad-hoc/2026-12-01_lmu_equities_select.py
O=tmp/validation-r2-b/tables
mkdir -p $O
CONF="c1_2015-2022_lb32 c1_2015-2022_lb64 c2_2015-2022_lb32 c2_2015-2022_lb64 megacap5_2019-2026_lb32 megacap5_2019-2026_lb64 sector5_2019-2026_lb32 sector5_2019-2026_lb64"
python3 $A $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --markdown $O/s1_ofat_tables.md > /dev/null
python3 $A $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --markdown $O/s2_prototypes_tables.md > /dev/null
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --markdown $O/s3_volatility_tables.md > /dev/null
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --by universe --markdown $O/s3_volatility_tables_by_universe.md > /dev/null
python3 $A $R/results/g04_std_guard_abstain.jsonl.gz --grid $R/grids/g04_std_guard_abstain.json --registry $R/datasets.json --markdown $O/s4_guard_tables.md > /dev/null
python3 $A $R/results/g05_clamp.jsonl.gz --grid $R/grids/g05_clamp.json --registry $R/datasets.json --markdown $O/s4b_clamp_tables.md > /dev/null
python3 $A $R/results/g06_confirmation.jsonl.gz --grid $R/grids/g06_confirmation.json --registry $R/datasets_confirmation.json --by dataset --markdown $O/g06_confirmation_tables.md > /dev/null
for F in s1_ofat_tables s2_prototypes_tables s3_volatility_tables s3_volatility_tables_by_universe s4_guard_tables s4b_clamp_tables g06_confirmation_tables; do
  if cmp -s $O/$F.md $R/results/$F.md; then echo "$F.md: BYTE-identical"; else echo "$F.md: DIFFERS"; fi
done
python3 $S $R/results/s1_ofat.jsonl.gz $R/results/g02_prototypes.jsonl.gz $R/results/g04_std_guard_abstain.jsonl.gz $R/results/g05_clamp.jsonl.gz --registry $R/datasets.json --top 12 --out $O/selection.json > $O/select.console
if cmp -s $O/selection.json $R/results/selection.json; then echo "selection.json (--top 12): BYTE-identical"; else echo "selection.json: DIFFERS"; fi
X=$PWD/tmp/validation-r2-b/g06root
mkdir -p $X/$R/results
for F in s1_ofat g02_prototypes g04_std_guard_abstain g05_clamp; do gzip -dc $R/results/$F.jsonl.gz > $X/$R/results/$F.jsonl; done
W=$PWD
cd $X
python3 $W/$S $R/results/s1_ofat.jsonl $R/results/g02_prototypes.jsonl $R/results/g04_std_guard_abstain.jsonl $R/results/g05_clamp.jsonl --registry $W/$R/datasets.json --emit-grid g06_confirmation.json --confirm-datasets $CONF > /dev/null
cd $W
if cmp -s $X/g06_confirmation.json $R/grids/g06_confirmation.json; then echo "g06_confirmation.json (emitted): BYTE-identical"; else echo "g06_confirmation.json: DIFFERS"; fi
