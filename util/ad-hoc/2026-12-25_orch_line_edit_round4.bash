#!/usr/bin/env bash
# Shadow round 4: 10 more qwen2.5-coder:7b line-edit attempts, on the deployed REPLACE line-number fix (juniper-ml#3114).
#
# Project:     juniper-ml
# Sub-Project: orchestrator (the line-edit certification question after shadow round 3)
# Author:      Paul Calnon (authored via Amp)
# Created:     2026-12-25
# Status:      ad-hoc -- run once; evidence for
#              notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.11
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
#
# Usage: bash util/ad-hoc/2026-12-25_orch_line_edit_round4.bash queue|tally [--verdicts TSV]
#
#   queue  one attempt each on arc o5r2's line-edit tasks 11 to 20 (the first ten of round 2's twelve, chosen before
#          any attempt ran), qwen2.5-coder:7b only, from round 1's base, through the deployed CLI with
#          ANTHROPIC_API_KEY unset: round 3's inputs except the deployed code
#   tally  util/ad-hoc/2026-12-24_orch_loose_match_shadow_round.py's tally for the attempts after round 3's last (219)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
P="${HOME}/.local/share/juniper/orchestrator"
BASE=a3a34f0b6972c5ef1bf18689c478b614c84f1ba6
MODEL=qwen2.5-coder:7b
AFTER=219

case "${1:-}" in
    queue)
        for seq in 11 12 13 14 15 16 17 18 19 20; do
            env -u ANTHROPIC_API_KEY "${P}/runner/bin/python" "${P}/app/current/util/orchestrator/cli.py" queue add o5r2 "${seq}" --kind attempt --model "${MODEL}" --base "${BASE}"
        done
        ;;
    tally)
        shift
        python3 "${HERE}/util/ad-hoc/2026-12-24_orch_loose_match_shadow_round.py" tally --after "${AFTER}" --list "$@"
        ;;
    *)
        echo "usage: $0 queue|tally [--verdicts TSV]" >&2
        exit 2
        ;;
esac
