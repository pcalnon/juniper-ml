#!/usr/bin/env bash
# Round-2 lane c, step 2: README "Rehome" block, verbatim except tmp/ -> tmp/validation-r2-c/.
# SUITE is substituted for each archived suite (L1, C3 as tasked; also the C1 rerun, needed by section 7, and the
# C0 mint and the first C1 run, to probe the edge cases: a suite without crossval responses, one with failed cells).
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
R=reports/2026-12-01_lmu-equities-skill-study
echo "+ rehome registry datasets.json"
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root $V/lmu-archive --manifest $R/binaries_manifest.json --registry $R/datasets.json --out $V/datasets.rehomed.json
echo "exit $?"
echo "+ rehome registry datasets_confirmation.json"
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root $V/lmu-archive --manifest $R/binaries_manifest.json --registry $R/datasets_confirmation.json --out $V/datasets_confirmation.rehomed.json
echo "exit $?"
for SUITE in lmu-equities-l1-lookback-datasets-20261202T003343Z lmu-equities-c3-confirmation-2019-2026-20261202T013704Z lmu-equities-c1-confirmation-2015-2022-20261202T014235Z lmu-equities-c0-confirmation-mint-20261202T004245Z lmu-equities-c1-confirmation-2015-2022-20261202T013550Z; do
  echo "+ suite $SUITE"
  mkdir -p $V/lmu-cells/$SUITE && tar -xzf $R/service/suites/$SUITE/cells.tar.gz -C $V/lmu-cells/$SUITE
  echo "tar exit $?"
  python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py suite --cells-root $V/lmu-cells/$SUITE/cells --suite-registry $R/service/suites/$SUITE/registry.jsonl --out $V/lmu-cells/$SUITE/registry.jsonl
  echo "rehome exit $?"
done
