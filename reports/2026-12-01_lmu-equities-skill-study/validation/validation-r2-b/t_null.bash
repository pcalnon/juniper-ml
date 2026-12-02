#!/usr/bin/env bash
# Round-2 lane b: the README's three `null` commands (section 5), each claimed BYTE, run with the committed harness
# (git disabled) into tmp/validation-r2-b/null/, then cmp with the committed files. Run from the worktree root.
set -uo pipefail
B=tmp/validation-r2-b
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
O=$B/null
mkdir -p $O
DEV="aapl_2015-2022_lb32 aapl_2015-2022_lb64 aapl_2017-2024_lb32 aapl_2017-2024_lb64 megacap5_2015-2022_lb32 megacap5_2015-2022_lb64 megacap5_2017-2024_lb32 megacap5_2017-2024_lb64 sector5_2015-2022_lb32 sector5_2015-2022_lb64 sector5_2017-2024_lb32 sector5_2017-2024_lb64"
bash $B/pyharness.bash $H null --registry $R/datasets.json --datasets $DEV --out $O/null_reference_dev.json > $O/null_dev.console 2>&1; echo "null dev exit=$?"
bash $B/pyharness.bash $H null --registry $R/datasets.json --datasets $DEV --ticker-mean --out $O/null_reference_ticker_dev.json > $O/null_ticker_dev.console 2>&1; echo "null ticker dev exit=$?"
bash $B/pyharness.bash $H null --registry $R/datasets_confirmation.json --ticker-mean --out $O/null_reference_ticker_confirm.json > $O/null_ticker_confirm.console 2>&1; echo "null ticker confirm exit=$?"
for F in null_reference_dev null_reference_ticker_dev null_reference_ticker_confirm; do
  if cmp -s $O/$F.json $R/results/$F.json; then echo "$F.json: BYTE-identical"; else echo "$F.json: DIFFERS"; fi
done
