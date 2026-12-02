#!/usr/bin/env bash
# Round-2 lane c: section 7's tables from the LIVE suite dirs (the study host's other option), compared BYTE and CONTENT.
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
R=reports/2026-12-01_lmu-equities-skill-study
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
ST=$V/service_live; mkdir -p $ST
for F in l1_service_tables c3_confirmation_service_tables c1_confirmation_service_tables; do
  python3 -c "import json,sys; print(sys.argv[1], 'committed suite =', json.load(open(sys.argv[2]))['suite'])" $F $R/service/$F.json
done
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite ~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z --harcot-study $HARCOT --out $ST/l1_service_tables.json > $ST/l1_service_tables.md; echo "l1 exit $?"
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite ~/.local/state/juniper-experiments/suites/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $ST/c3_confirmation_service_tables.json > /dev/null; echo "c3 exit $?"
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite ~/.local/state/juniper-experiments/suites/lmu-equities-c1-confirmation-2015-2022-20261202T014235Z --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $ST/c1_confirmation_service_tables.json > /dev/null; echo "c1 exit $?"
for F in l1_service_tables c3_confirmation_service_tables c1_confirmation_service_tables; do
  cmp $ST/$F.json $R/service/$F.json && echo "$F.json from the live suite dir: BYTE"
  python3 -I $V/s12_content_cmp.py $ST/$F.json $R/service/$F.json
done
cmp $ST/l1_service_tables.md $R/service/l1_service_tables.md && echo "l1 stdout: BYTE"
