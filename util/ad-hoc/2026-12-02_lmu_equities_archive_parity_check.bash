#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-02
# Status: ad-hoc -- investigation (LMU equities skill study, round-2 re-verification of lane C's MAJOR 5)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part B.1, Part J.2)
#
# Parity from the evidence alone, with the committed harness: the suite dirs that round 2's lane c built from the
# archived cells (each run's NPZ restored from the binary archive by the dataset id its manifest names;
# validation/validation-r2-c/s25_archive_parity.py), read at the 2 BLAS threads the L1 and C3 services used. Run from
# the juniper-ml checkout root after lane c's s25_archive_parity.py has built ARCH (default
# tmp/validation-r2-c/archparity). Exits 1 if either parity run fails.
#####################################################################################################################
set -u
PY=${PY:-/opt/miniforge3/envs/JuniperCascor1/bin/python}
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
ARCH=${1:-tmp/validation-r2-c/archparity}
O=${2:-tmp/final_checks}
mkdir -p "$O"
rm -f "$O/archparity_l1.jsonl" "$O/archparity_c3.jsonl"
echo "harness sha256: $(sha256sum $H | cut -c1-12)"
status=0
$PY -B $H --blas-threads 2 parity --harcot-study "$ARCH/lmu-equities-l1-lookback-datasets-20261202T003343Z" --out "$O/archparity_l1.jsonl" 2>/dev/null | grep -v '^GCV'
rc=${PIPESTATUS[0]}; echo "L1 from the archive (2 threads) exit $rc"; [ "$rc" -eq 0 ] || status=1
$PY -B $H --blas-threads 2 parity --harcot-study "$ARCH/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z" --out "$O/archparity_c3.jsonl" 2>/dev/null | grep -v '^GCV'
rc=${PIPESTATUS[0]}; echo "C3 from the archive (2 threads) exit $rc"; [ "$rc" -eq 0 ] || status=1
exit $status
