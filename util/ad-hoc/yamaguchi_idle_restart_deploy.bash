#!/usr/bin/env bash
# Install (or update) the timer that restarts Duplicati after a finished operation, while it is idle.
#
# Project:    juniper-ml
# Sub-Project: ad-hoc tooling
# Author:     Paul Calnon
# Created:    2026-12-31
# Status:     ad-hoc — one-off (re-runnable; re-run it to install a new version)
# Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related:    util/ad-hoc/yamaguchi_idle_restart.py; util/systemd/yamaguchi-idle-restart.{service,timer}
#
# Usage:      sudo bash util/ad-hoc/yamaguchi_idle_restart_deploy.bash
# Remove:     sudo systemctl disable --now yamaguchi-idle-restart.timer
#
# Installs from the checkout this script is in, enables the timer, and runs one check at once. That
# check restarts Duplicati only if the conditions in the script's docstring hold. duplicati.service
# and the files util/install_duplicati_service.bash blesses are not touched.
set -euo pipefail

if [[ "$(id -u)" -ne 0 ]]; then
    echo "REFUSE: run with sudo -- this installs root units" >&2
    exit 2
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
UNIT=yamaguchi-idle-restart

install -d -m 0755 -o root -g root /usr/local/lib/duplicati
install -m 0755 -o root -g root "${REPO_DIR}/util/ad-hoc/yamaguchi_idle_restart.py" /usr/local/lib/duplicati/
install -m 0644 -o root -g root "${REPO_DIR}/util/ad-hoc/yamaguchi_server_api.py" /usr/local/lib/duplicati/
install -m 0644 -o root -g root "${REPO_DIR}/util/systemd/${UNIT}.service" "${REPO_DIR}/util/systemd/${UNIT}.timer" /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now "${UNIT}.timer"

status=0
systemctl start "${UNIT}.service" || status=$?
journalctl -u "${UNIT}.service" -n 4 --no-pager -o cat
systemctl list-timers "${UNIT}.timer" --no-pager
exit "${status}"
