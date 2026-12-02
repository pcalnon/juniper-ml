#!/usr/bin/env bash
# Round-2 lane b: README section 8 -- the four GCV-abstention probes (claimed BYTE), into tmp/validation-r2-b/probes/.
# Run from the worktree root.
set -uo pipefail
R=reports/2026-12-01_lmu-equities-skill-study
P=util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py
O=tmp/validation-r2-b/probes
mkdir -p $O
for T in 5 10 21; do
  bash tmp/validation-r2-b/pyharness.bash $P --registry $R/datasets.json --dataset aapl_2017-2024_lb64 --d 16 --theta $T --feature-ratios week52_low --out $O/gcv_abstention_aapl2017lb64_d16_theta$T.json > $O/theta$T.console 2>&1
  echo "probe theta $T exit=$?"
done
bash tmp/validation-r2-b/pyharness.bash $P --registry $R/datasets.json --dataset aapl_2017-2024_lb64 --d 2 --out $O/gcv_abstention_aapl2017lb64_d2_thetaauto.json > $O/d2.console 2>&1
echo "probe d 2 exit=$?"
for F in gcv_abstention_aapl2017lb64_d16_theta5 gcv_abstention_aapl2017lb64_d16_theta10 gcv_abstention_aapl2017lb64_d16_theta21 gcv_abstention_aapl2017lb64_d2_thetaauto; do
  if cmp -s $O/$F.json $R/probes/$F.json; then echo "$F.json: BYTE-identical"; else echo "$F.json: DIFFERS"; fi
done
