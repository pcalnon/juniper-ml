#!/usr/bin/env bash
# Install or update the orchestrator's systemd user services: the serial worker and the 5-minute watchdog.
#
# Project:     juniper-ml
# Sub-Project: orchestrator
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-20
# Status:      permanent utility (phase O4)
# Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§7.5, §9.4);
#              util/systemd/juniper-orch-worker.service, juniper-orch-watchdog.{service,timer};
#              util/orchestrator/worker.py, watchdog.py; tests/test_orchestrator.py
#
# Usage:       bash util/orchestrator/deploy_services.bash [--rev REV] [--dry-run]
#
# The services run a copy of the orchestrator unpacked from one commit (default origin/main), not a checkout: the
# primary checkout is often on another session's branch, and a worker running whatever code that branch holds
# could crash-loop or run an unreviewed queue. The copy goes to ~/.local/share/juniper/orchestrator/app/<sha12>/
# (util/orchestrator/, util/local_llm/, conf/orchestrator/), and app/current points at it.
#
# Both units run the runner environment's Python (~/.local/share/juniper/orchestrator/runner, phase O2's venv with
# PyYAML), which gains prometheus_client here for the watchdog's textfile. An env.conf drop-in per unit carries
# the deployer's PATH (a verify job runs a task's check with the tools the session had), TMPDIR and
# GIT_CEILING_DIRECTORIES at the primary checkout's tmp/ (Juniper AGENTS.md § Temporary files) and, for the
# watchdog, the worktrees directory it inspects. ANTHROPIC_API_KEY is never written to it.
#
# Idempotent: re-run after any merge that changes the orchestrator. The worker is restarted, which puts its
# current job back in the queue; the timer is enabled and the watchdog run once. Linger must be on for the
# services to outlive a logout; the script says so when it is off, and changes nothing about it.
set -euo pipefail

REV="origin/main"
DRY_RUN=0
while (($# > 0)); do
    case "$1" in
        --rev)
            (($# >= 2)) || { echo "usage: bash $0 [--rev REV] [--dry-run]" >&2; exit 2; }
            REV="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=1
            shift
            ;;
        *)
            echo "usage: bash $0 [--rev REV] [--dry-run]" >&2
            exit 2
            ;;
    esac
done

REPO="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
PRIMARY="$(dirname "$(git -C "${REPO}" rev-parse --path-format=absolute --git-common-dir)")"
SHA="$(git -C "${REPO}" rev-parse --verify "${REV}^{commit}")"
STATE_HOME="${JUNIPER_ORCH_HOME:-${HOME}/.local/share/juniper/orchestrator}"
APP="${STATE_HOME}/app"
DEST="${APP}/${SHA:0:12}"
RUNNER="${STATE_HOME}/runner"
UNIT_DIR="${XDG_CONFIG_HOME:-${HOME}/.config}/systemd/user"
WORKTREES="$(dirname "${PRIMARY}")/worktrees"
UNITS=(juniper-orch-worker.service juniper-orch-watchdog.service juniper-orch-watchdog.timer)

run() {
    printf '+ %s\n' "$*"
    if ((DRY_RUN == 0)); then
        "$@"
    fi
}

for unit in "${UNITS[@]}"; do
    git -C "${REPO}" cat-file -e "${SHA}:util/systemd/${unit}" 2>/dev/null || { echo "error: ${REV} (${SHA:0:12}) has no util/systemd/${unit}" >&2; exit 2; }
done
[[ -x "${RUNNER}/bin/python" ]] || { echo "error: no runner environment at ${RUNNER} (phase O2 creates it)" >&2; exit 2; }

echo "deploying ${SHA:0:12} (${REV}) from ${REPO} to ${DEST}"
if [[ ! -d "${DEST}" ]]; then
    run mkdir -p "${DEST}"
    if ((DRY_RUN == 0)); then
        git -C "${REPO}" archive "${SHA}" util/orchestrator util/local_llm conf/orchestrator "${UNITS[@]/#/util/systemd/}" | tar -x -C "${DEST}"
    else
        printf '+ git archive %s util/orchestrator util/local_llm conf/orchestrator <units> | tar -x -C %s\n' "${SHA:0:12}" "${DEST}"
    fi
fi
# The copy is not a repository: name the primary checkout so its CLI resolves --base, worktrees and the launcher there.
if ((DRY_RUN == 0)); then
    printf '%s\n' "${PRIMARY}" >"${DEST}/.deployed-from"
fi
printf '+ write %s\n' "${DEST}/.deployed-from"
run ln -sfn "${DEST}" "${APP}/current"

if ! "${RUNNER}/bin/python" -c "import prometheus_client" 2>/dev/null; then
    run "${RUNNER}/bin/python" -m pip install --quiet "prometheus-client>=0.20"
fi

run mkdir -p "${UNIT_DIR}"
for unit in "${UNITS[@]}"; do
    run install -m 0644 "${DEST}/util/systemd/${unit}" "${UNIT_DIR}/${unit}"
done

for unit in juniper-orch-worker.service juniper-orch-watchdog.service; do
    dropin="${UNIT_DIR}/${unit}.d/env.conf"
    run mkdir -p "$(dirname "${dropin}")"
    body="[Service]
Environment=\"PATH=${PATH}\"
Environment=\"TMPDIR=${PRIMARY}/tmp\"
Environment=\"GIT_CEILING_DIRECTORIES=${PRIMARY}/tmp\"
Environment=\"JUNIPER_ORCH_WORKTREES=${WORKTREES}\"
UnsetEnvironment=ANTHROPIC_API_KEY"
    if ((DRY_RUN == 0)); then
        printf '%s\n' "${body}" >"${dropin}"
    fi
    printf '+ write %s\n' "${dropin}"
done

run systemctl --user daemon-reload
run systemctl --user enable juniper-orch-worker.service juniper-orch-watchdog.timer
run systemctl --user restart juniper-orch-worker.service
run systemctl --user start juniper-orch-watchdog.timer
run systemctl --user start juniper-orch-watchdog.service || true  # an alert exits 1; the pass is recorded either way

if [[ "$(loginctl show-user "$(id -un)" -p Linger --value 2>/dev/null || echo unknown)" != "yes" ]]; then
    echo "note: linger is off for $(id -un): the services stop when the last session ends (loginctl enable-linger)" >&2
fi
if ((DRY_RUN == 0)); then
    systemctl --user --no-pager status juniper-orch-worker.service juniper-orch-watchdog.timer | head -n 20 || true
fi
