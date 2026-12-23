#!/usr/bin/env bash
# Take phase O5's second shadow round into the live orchestrator database as arc o5r2, and queue its attempts.
#
# Project:     juniper-ml
# Sub-Project: orchestrator (phase O5, shadow round 2)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-23
# Status:      ad-hoc -- run once; evidence for
#              notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-23_orch_o5_round2_intake.bash intake|queue|queue-rest
#
#   intake      arc add, arc decompose and task triage --all for conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml
#   queue       queue each model's attempts from round 1's base, so every shape gets at least 10 per model (§6.3)
#   queue-rest  what `queue` had not queued when it stopped (below)
#
# The first `queue` run (2026-12-23 14:13 UTC) queued jobs 57 to 66, qwen2.5-coder:7b's ten dict-entry attempts, then
# stopped: `queue add` refused task 4 under the secrets hard exclusion, because its description names an x-api-key
# redaction pattern. Round 1 never shadowed it either. CALL_INSERT below no longer names it; queue-rest queues the rest.
#
# Runs the DEPLOYED CLI with ANTHROPIC_API_KEY unset, as util/ad-hoc/2026-12-23_orch_o5_shadow_intake.bash does.
# The base a3a34f0b6 is on no branch of origin's main: the primary's local branch orch/o5-round1-base holds it, because
# a sandbox clones the primary's local branches and nothing else.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
orch() { env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" "$@"; }

BASE=a3a34f0b6972c5ef1bf18689c478b614c84f1ba6
SOURCE=prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-23_orchestrator-o5-shadow-data-in-go-no-go-next.md
PLAN="${HERE}/conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml"
MODELS=(qwen2.5-coder:7b qwen3:8b)

# Task numbers in the decomposition, by shape; a repeat brings a shape with fewer than 10 tasks to 10 attempts.
DICT_ENTRY=(1 2 3 1 2 3 1 2 3 1)
CALL_INSERT=(5 6 7 8 9 10 5 6 8 9)
LINE_EDIT=(11 12 13 14 15 16 17 18 19 20 21 22)
WRAPPED_EDIT=(23 24 25 26 27 23 24 25 26 27)

case "${1:-}" in
    intake)
        cd "${HERE}"
        orch arc add "${SOURCE}" --slug o5r2 --repo juniper-ml --repo juniper-cascor
        orch arc decompose o5r2 --file "${PLAN}"
        orch task triage o5r2 --all
        ;;
    queue)
        git -C "$(git -C "${HERE}" rev-parse --path-format=absolute --git-common-dir)/.." rev-parse --verify -q "orch/o5-round1-base^{commit}" >/dev/null \
            || { echo "the primary has no branch orch/o5-round1-base: sandboxes cannot check out ${BASE}" >&2; exit 2; }
        for model in "${MODELS[@]}"; do
            for seq in "${DICT_ENTRY[@]}" "${CALL_INSERT[@]}" "${LINE_EDIT[@]}" "${WRAPPED_EDIT[@]}"; do
                orch queue add o5r2 "${seq}" --kind attempt --model "${model}" --base "${BASE}"
            done
        done
        ;;
    queue-rest)
        for seq in "${CALL_INSERT[@]}" "${LINE_EDIT[@]}" "${WRAPPED_EDIT[@]}"; do
            orch queue add o5r2 "${seq}" --kind attempt --model "${MODELS[0]}" --base "${BASE}"
        done
        for seq in "${DICT_ENTRY[@]}" "${CALL_INSERT[@]}" "${LINE_EDIT[@]}" "${WRAPPED_EDIT[@]}"; do
            orch queue add o5r2 "${seq}" --kind attempt --model "${MODELS[1]}" --base "${BASE}"
        done
        ;;
    *)
        echo "usage: $0 intake|queue|queue-rest" >&2
        exit 2
        ;;
esac
