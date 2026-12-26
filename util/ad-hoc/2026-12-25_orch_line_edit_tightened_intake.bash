#!/usr/bin/env bash
# Take the twelve tightened line-edit tasks into the live orchestrator database as arc le12, and queue one
# qwen2.5-coder:7b attempt on each.
#
# Project:     juniper-ml
# Sub-Project: orchestrator (phase O5, tightened line-edit round)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-25
# Status:      ad-hoc -- run once; evidence for
#              notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.12
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-25_orch_line_edit_tightened_intake.bash intake|queue
#
#   intake  arc add, arc decompose and task triage --all for conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml
#   queue   one qwen2.5-coder:7b attempt on each of its tasks 1 to 12 (o5r2's tasks 11 to 22), from round 1's base
#
# The Overtoad authorized this round on 2026-12-25: twelve attempts, qwen2.5-coder:7b. The pattern follows
# util/ad-hoc/2026-12-23_orch_o5_round2_intake.bash; it runs the DEPLOYED CLI with ANTHROPIC_API_KEY unset.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
orch() { env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" "$@"; }

BASE=a3a34f0b6972c5ef1bf18689c478b614c84f1ba6
SOURCE=prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_orchestrator-o6-dict-entry-live-o7-next.md
PLAN="${HERE}/conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml"
MODEL=qwen2.5-coder:7b

case "${1:-}" in
    intake)
        cd "${HERE}"
        orch arc add "${SOURCE}" --slug le12 --repo juniper-ml
        orch arc decompose le12 --file "${PLAN}"
        orch task triage le12 --all
        ;;
    queue)
        git -C "$(git -C "${HERE}" rev-parse --path-format=absolute --git-common-dir)/.." rev-parse --verify -q "orch/o5-round1-base^{commit}" >/dev/null \
            || { echo "the primary has no branch orch/o5-round1-base: sandboxes cannot check out ${BASE}" >&2; exit 2; }
        # Task 3 is left out: `queue add` refused it (2026-12-25, after jobs 201 and 202) under the "release or
        # publish" hard exclusion, which the line its description now quotes trips. o5r2's task 13, without the
        # quote, triaged T0 with a local shadow.
        for seq in 1 2 4 5 6 7 8 9 10 11 12; do
            orch queue add le12 "${seq}" --kind attempt --model "${MODEL}" --base "${BASE}"
        done
        ;;
    *)
        echo "usage: $0 intake|queue" >&2
        exit 2
        ;;
esac
