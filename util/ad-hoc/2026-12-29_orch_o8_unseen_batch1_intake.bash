#!/usr/bin/env bash
# Take the fourteen unseen-unit line-edit tasks into the live orchestrator database as arc unseen1, and queue one
# live qwen2.5-coder:7b attempt and one shadow qwen3:8b attempt on each task a local model may work on.
#
# Project:     juniper-ml
# Sub-Project: orchestrator (phase O8e, unseen units)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-29
# Status:      ad-hoc -- run once; evidence for
#              notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.21
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_intake.bash intake|live|shadow|rerun14 [--db PATH]
#
#   intake  arc add, arc decompose and task triage --all for conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml
#   live    one attempt on each queued task by the model its triage routed it live to (qwen2.5-coder:7b)
#   shadow  one qwen3:8b attempt on each of the same tasks
#   rerun14 task 14 again, live and in shadow, after its check was tightened (2026-12-30; plan §9.22)
#
# The Overtoad, 2026-12-29 20:11Z: "Queue all 14, live on qwen2.5-coder:7b and shadow on qwen3:8b, and land the
# passes". Tasks 2, 3 and 8 are left out of both queues: triage puts each under a hard exclusion ("release or
# publish", "deployment or production data", "secrets") for a word in the line its description quotes, and no local
# model works on such a task, even in shadow. The pattern follows
# util/ad-hoc/2026-12-25_orch_line_edit_tightened_intake.bash; it runs the DEPLOYED CLI with ANTHROPIC_API_KEY unset.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
STEP="${1:-}"
DB=()
if [[ "${2:-}" == "--db" ]]; then DB=(--db "${3:?--db needs a path}"); fi
orch() { env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" "${DB[@]}" "$@"; }

BASE=ec2431fb
SOURCE=prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_orchestrator-first-live-line-edits-5-of-7-o8-next.md
PLAN="${HERE}/conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml"
SEQS=(1 4 5 6 7 9 10 11 12 13 14)

case "${STEP}" in
    intake)
        # `arc add` resolves the handoff in the arc's target checkout, the juniper-ml primary.
        cd "$(git -C "${HERE}" rev-parse --path-format=absolute --git-common-dir)/.."
        orch arc add "${SOURCE}" --slug unseen1 --repo juniper-ml
        orch arc decompose unseen1 --file "${PLAN}"
        orch task triage unseen1 --all
        ;;
    live)
        for seq in "${SEQS[@]}"; do
            orch queue add unseen1 "${seq}" --kind attempt --base "${BASE}"
        done
        ;;
    shadow)
        for seq in "${SEQS[@]}"; do
            orch queue add unseen1 "${seq}" --kind attempt --model qwen3:8b --base "${BASE}"
        done
        ;;
    rerun14)
        # 2026-12-30, the Overtoad: "Tighten task 14's check and rerun it on both models before anything else".
        # Run util/ad-hoc/2026-12-30_orch_o8_unseen_task14_recheck.py first; same base as the first attempts.
        orch queue add unseen1 14 --kind attempt --base "${BASE}"
        orch queue add unseen1 14 --kind attempt --model qwen3:8b --base "${BASE}"
        ;;
    *)
        echo "usage: $0 intake|live|shadow|rerun14 [--db PATH]" >&2
        exit 2
        ;;
esac
