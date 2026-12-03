#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-02
# Status: ad-hoc -- investigation (LMU equities skill study, round-2 re-verification)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part B.5, Part J.2)
#
# Regenerate the three service tables with the round-2 service_tables.py from the live suite directories and compare
# them with the committed ones (note J.2, lane B's MAJOR 2). Run from the juniper-ml checkout root on the study host.
#####################################################################################################################
# Regenerate the three service tables with the round-2 service_tables.py from the live suite dirs; compare with the committed ones.
set -u
R=reports/2026-12-01_lmu-equities-skill-study
ST=util/ad-hoc/2026-12-01_lmu_equities_service_tables.py
LIVE=$HOME/.local/state/juniper-experiments/suites
HARCOT=$HOME/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
O=tmp/st_r2
mkdir -p $O
python3 $ST --suite $LIVE/lmu-equities-l1-lookback-datasets-20261202T003343Z --harcot-study $HARCOT --out $O/l1_service_tables.json > $O/l1_service_tables.stdout
python3 $ST --suite $LIVE/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $O/c3_confirmation_service_tables.json > $O/c3.stdout
python3 $ST --suite $LIVE/lmu-equities-c1-confirmation-2015-2022-20261202T014235Z --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out $O/c1_confirmation_service_tables.json > $O/c1.stdout
for f in l1_service_tables.json c3_confirmation_service_tables.json c1_confirmation_service_tables.json; do
  if cmp -s $O/$f $R/service/$f; then echo "$f: BYTE"; else echo "$f: DIFFERS"; fi
done
if cmp -s $O/l1_service_tables.stdout $R/service/l1_service_tables.md; then echo "l1_service_tables.md (stdout): BYTE"; else echo "l1_service_tables.md (stdout): DIFFERS"; diff $O/l1_service_tables.stdout $R/service/l1_service_tables.md | head -10; fi
