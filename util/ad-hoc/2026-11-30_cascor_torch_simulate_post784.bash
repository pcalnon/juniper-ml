#!/usr/bin/env bash
# Build juniper-cascor's tree as it will be once juniper-cascor#784 has merged and this change set is re-applied on top,
# then regenerate both locks there with the bot's own steps: the rehearsal of the final regeneration.
#
# Project:    juniper-ml
# Sub-Project: ad-hoc tooling
# Author:     Paul Calnon (authored via Claude Code)
# Created:    2026-11-30
# Status:     ad-hoc -- the juniper-cascor torch 2.15.0 bump and the port of juniper-cascor-worker#240 (the Overtoad's
#             ruling of 2026-11-30). #784 (R15) also regenerates both locks; whichever merges second regenerates them on
#             top of the first, and #784 goes first.
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related:    util/ad-hoc/2026-11-30_cascor_torch_rebuild_on_main.py (the same steps on the real worktree, once #784
#             has merged); util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py
#
# Usage: util/ad-hoc/2026-11-30_cascor_torch_simulate_post784.bash WORKTREE PR784_DIR OUT_DIR TORCH CHANGED_MD FIXED_MD UV
#   WORKTREE   this change set's juniper-cascor worktree (based on the main #784 will merge into; #784 touches none of
#              its files but CHANGELOG.md and the two locks)
#   PR784_DIR  #784's eleven files at its head, at their repo paths (util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py)
#   OUT_DIR    must not exist; OUT_DIR/repo is the simulated tree, OUT_DIR/regen the bot steps' scratch
set -euo pipefail

worktree="$(cd "$1" && pwd)"
pr784="$(cd "$2" && pwd)"
out="$3"
torch="$4"
changed_md="$(cd "$(dirname "$5")" && pwd)/$(basename "$5")"
fixed_md="$(cd "$(dirname "$6")" && pwd)/$(basename "$6")"
uv="$7"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -e "${out}" ] && { echo "refusing: ${out} exists" >&2; exit 2; }
mkdir -p "${out}"
out="$(cd "${out}" && pwd)"

# The tree as git tracks it, plus this change set's untracked test: no .git, no tmp/, no run output.
# rsync anchors a leading-slash pattern at the transfer root, so the tmp pattern is the worktree's own tmp directory.
excludes=(--exclude=.git --exclude=/logs/ --exclude=/reports/ --exclude=/src/logs/ --exclude=/src/tests/reports/ --exclude='*.egg-info/' --exclude=__pycache__/)
excludes+=(--exclude=/tmp/)  # tmp-path-literal: allow (an anchored rsync pattern: the worktree's tmp/, not the system's)
rsync -a "${excludes[@]}" "${worktree}/" "${out}/repo/"

files=(AGENTS.md CHANGELOG.md pyproject.toml requirements-cpu.lock requirements.lock src/api/observability.py src/main.py
  src/tests/unit/test_api_observability.py src/tests/unit/test_cfg_02_sentry_sdk_optional.py
  src/tests/unit/test_main_sentry_no_local_variables.py src/tests/unit/test_sentry_real_init.py)
for f in "${files[@]}"; do
  cp "${pr784}/${f}" "${out}/repo/${f}"
done
echo "overlaid #784's ${#files[@]} files"

python3 "${here}/2026-11-30_cascor_torch_cpu_lock_header.py" --lock "${out}/repo/requirements-cpu.lock" --torch "${torch}"
python3 "${here}/2026-11-30_cascor_torch_changelog_splice.py" --changelog "${out}/repo/CHANGELOG.md" --changed "${changed_md}" --fixed "${fixed_md}"
python3 "${here}/2026-11-30_cascor_torch_lock_regen_and_gate.py" --uv "${uv}" regen --repo "${out}/repo" --scratch "${out}/regen"
