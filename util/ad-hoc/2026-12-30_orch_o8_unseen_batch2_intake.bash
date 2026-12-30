#!/usr/bin/env bash
# Take in and queue the second batch of line-edit tasks the line check has not seen (arc unseen2).
#
# Project:     juniper-ml
# Sub-Project: orchestrator (phase O8e, unseen units)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-30
# Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.23
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_intake.bash intake|live|shadow|retriage|shadow-coder [--db PATH]
#
#   intake  arc add, arc decompose and task triage --all for conf/orchestrator/decompositions/2026-12-30_unseen-units-batch2.yaml
#   live    one attempt on each queued task by the model its triage routed it live to (qwen2.5-coder:7b)
#   shadow  one qwen3:8b attempt on each of the same tasks
#   retriage      task triage --all again, after the certification was lost
#   shadow-coder  one qwen2.5-coder:7b attempt, in shadow, on each task its live job was refused for
#
# What happened (plan §9.23): the first live attempt, 938 on task 1, was malformed in both rounds. With attempts 889
# and 932 that is three failures in the model's last ten live line edits, so the certification was lost and the worker
# refused the other 35 live jobs (761's successors, 762 to 796). `retriage` then routed the tasks to the cloud with
# the local tier in shadow, and `shadow-coder` ran the de-certified model on them in shadow, where nothing lands.
#
# The Overtoad, 2026-12-30: "let's run a larger batch first, and then start to gradually ramp up the edit shape
# difficulty". The batch runs as the first did (util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_intake.bash): live on
# qwen2.5-coder:7b, then in shadow on qwen3:8b, every attempt from the same base. SEQS leaves out the tasks triage
# puts under a hard exclusion, which no local model works on, even in shadow. It runs the DEPLOYED CLI with
# ANTHROPIC_API_KEY unset.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
STEP="${1:-}"
DB=()
if [[ "${2:-}" == "--db" ]]; then DB=(--db "${3:?--db needs a path}"); fi
orch() { env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" "${DB[@]}" "$@"; }

BASE=578f884d
SOURCE=prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_orchestrator-first-live-line-edits-5-of-7-o8-next.md
PLAN="${HERE}/conf/orchestrator/decompositions/2026-12-30_unseen-units-batch2.yaml"
SEQS=(1 2 3 4 5 6 7 8 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 38 39) # 9, 14 and 37 are hard-excluded

case "${STEP}" in
    intake)
        # `arc add` resolves the handoff in the arc's target checkout, the juniper-ml primary.
        cd "$(git -C "${HERE}" rev-parse --path-format=absolute --git-common-dir)/.."
        orch arc add "${SOURCE}" --slug unseen2 --repo juniper-ml
        orch arc decompose unseen2 --file "${PLAN}"
        orch task triage unseen2 --all
        ;;
    live)
        for seq in "${SEQS[@]}"; do
            orch queue add unseen2 "${seq}" --kind attempt --base "${BASE}"
        done
        ;;
    shadow)
        for seq in "${SEQS[@]}"; do
            orch queue add unseen2 "${seq}" --kind attempt --model qwen3:8b --base "${BASE}"
        done
        ;;
    retriage)
        orch task triage unseen2 --all
        ;;
    shadow-coder)
        for seq in "${SEQS[@]:1}"; do
            orch queue add unseen2 "${seq}" --kind attempt --model qwen2.5-coder:7b --base "${BASE}"
        done
        ;;
    *)
        echo "usage: $0 intake|live|shadow|retriage|shadow-coder [--db PATH]" >&2
        exit 2
        ;;
esac
