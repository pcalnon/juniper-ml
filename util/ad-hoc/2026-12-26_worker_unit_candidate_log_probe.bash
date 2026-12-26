#!/usr/bin/env bash
# Project: juniper-ml / ad-hoc tooling. Author: Paul Calnon. Created: 2026-12-26.
# Status: ad-hoc -- evidence for logging plan PR 0.5 (juniper-ml notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md).
# Retire when: RETAINED (ad-hoc scripts are provenance of record).
# Runs juniper-cascor-model's Logger (JuniperCascor1's installed copy) in a transient user unit with the worker
# unit's sandbox (ProtectSystem=strict, ProtectHome=read-only, ReadWritePaths=<worker checkout>/logs), once without
# JUNIPER_CASCOR_LOG_DIR and once with it set to that logs/ directory, and reports where the record went.
set -u
LOGS="$HOME/Development/python/Juniper/juniper-cascor-worker/logs"
mkdir -p "$LOGS"
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
CODE='import candidate_unit; from log_config.logger.logger import Logger as L; print("imported", candidate_unit.__file__); print("file", L._logging_file); L.warning("pr05-probe-record")'
for arm in without with; do
  props=(-p ProtectSystem=strict -p ProtectHome=read-only -p "ReadWritePaths=$LOGS" -p PrivateTmp=true)
  [ "$arm" = with ] && props+=(-p "Environment=JUNIPER_CASCOR_LOG_DIR=$LOGS")
  unit="pr05-probe-$arm-$$"
  before=$(grep -c pr05-probe-record "$LOGS/juniper_cascor.log" 2>/dev/null || echo 0)
  systemd-run --user --wait --quiet --unit="$unit" "${props[@]}" -p StandardOutput=journal -p StandardError=journal "$PY" -s -c "$CODE"
  after=$(grep -c pr05-probe-record "$LOGS/juniper_cascor.log" 2>/dev/null || echo 0)
  echo "== $arm JUNIPER_CASCOR_LOG_DIR: records added to $LOGS/juniper_cascor.log: $((after - before))"
  journalctl --user -u "$unit" --no-pager -o cat 2>/dev/null | grep -v -E '^(Started|Finished|Deactivated)' | sed 's/^/   /'
done
