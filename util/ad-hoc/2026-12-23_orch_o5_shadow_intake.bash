#!/usr/bin/env bash
# Take rows 10, 17, 11 and 22 into the live orchestrator database and queue phase O5's shadow attempts.
#
# Project:     juniper-ml
# Sub-Project: orchestrator (phase O5, second half)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-23
# Status:      ad-hoc -- run once; evidence for
#              notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.6
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-23_orch_o5_shadow_intake.bash intake|queue BASE
#
#   intake  arc add, arc decompose and task triage --all for the four arcs, from this checkout's decompositions
#   queue   queue one shadow attempt per (task, model) for the shadowed tasks, from BASE; the worker runs them
#
# Runs the DEPLOYED CLI (~/.local/share/juniper/orchestrator/app/current), which resolves revisions through the
# primary checkout its .deployed-from names, with ANTHROPIC_API_KEY unset as every orchestrator launch is. Arc
# slugs follow row 1's (`row1`). The source handoffs are paths in the checkout, so `arc add` stores them relative.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
orch() { env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" "$@"; }

H=prompts/thread-handoff_automated-prompts
D="${HERE}/conf/orchestrator/decompositions"
declare -A SOURCE=(
    [row10]="${H}/HANDOFF_2026-11-16_python-3-15-phase-3-soak-cascor-model-required-checks.md"
    [row17]="${H}/HANDOFF_2026-10-03_ci-tools-reevaluation-consolidated.md"
    [row11]="${H}/HANDOFF_2026-11-12_incomplete-work-arc-inventory-not-started-paused.md"
    [row22]="${H}/HANDOFF_2026-10-03_logging-arc-consolidated.md"
)
declare -A PLAN=(
    [row10]=2026-11-16_python-3-15-phase-3.yaml
    [row17]=2026-10-03_ci-tools-reevaluation.yaml
    [row11]=2026-11-12_incomplete-work-arc-inventory.yaml
    [row22]=2026-10-03_logging-arc.yaml
)
declare -A REPOS=(
    [row10]="juniper-ml juniper-cascor juniper-canopy juniper-data juniper-deploy juniper-data-client juniper-cascor-client juniper-cascor-worker juniper-recurrence juniper-harcot"
    [row17]="juniper-ml juniper-canopy juniper-recurrence"
    [row11]="juniper-ml"
    [row22]="juniper-ml juniper-cascor"
)
ORDER=(row10 row17 row11 row22)

# The tasks triage routes to a local shadow (§9.6): row 17's docs tasks, row 22's census (test-tooling) and docs
# tasks. Row 22's task 11 also scores T1, but it judges tasks 1 to 10 together and fails on any base without them.
SHADOW_row17=(1 2 3 5 7)
SHADOW_row22=(1 2 3 5 6 8 9 10 15 16 17 18 19 20 21 22)
REPEAT_row22=(1 2)   # test-tooling has 8 tasks; a second run of two brings each model to §6.3's 10 attempts
MODELS=(qwen2.5-coder:7b qwen3:8b)

case "${1:-}" in
    intake)
        cd "${HERE}"
        for slug in "${ORDER[@]}"; do
            repo_args=()
            for r in ${REPOS[$slug]}; do repo_args+=(--repo "${r}"); done
            orch arc add "${SOURCE[$slug]}" --slug "${slug}" "${repo_args[@]}"
            orch arc decompose "${slug}" --file "${D}/${PLAN[$slug]}"
            orch task triage "${slug}" --all
        done
        ;;
    queue)
        base="${2:?BASE commit required}"
        for model in "${MODELS[@]}"; do
            for seq in "${SHADOW_row17[@]}"; do orch queue add row17 "${seq}" --kind attempt --model "${model}" --base "${base}"; done
            for seq in "${SHADOW_row22[@]}" "${REPEAT_row22[@]}"; do orch queue add row22 "${seq}" --kind attempt --model "${model}" --base "${base}"; done
        done
        ;;
    *)
        echo "usage: $0 intake|queue BASE" >&2
        exit 2
        ;;
esac
