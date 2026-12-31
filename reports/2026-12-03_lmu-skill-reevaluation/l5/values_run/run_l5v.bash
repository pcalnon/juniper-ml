#!/usr/bin/env bash
# Wrapper for line L5's values run (lane L5V, session 14). Created: 2026-12-22; values_run2 copy 2026-12-26 (code rev6b, pinned to draft rev8).
# Started fully detached:  setsid nohup bash run_l5v.bash >wrapper.log 2>&1 < /dev/null &
# Runs the driver once (never reruns it), records pids under the run directory (orphan-reaper protection key P1),
# and writes STATUS.txt (start, end, exit code: no value).
set -u

LANE_DIR="/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor/tmp/reeval/l5/values_run2"
WORKTREE="/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor"
RUN_DIR="${HOME}/.local/state/juniper-experiments/lmu-reeval-l5v2-20261226T153949Z"
OUT_DIR="${LANE_DIR}/out"
DRIVER="${WORKTREE}/tmp/reeval/l5/values_code_rev6b/code/l5v_driver.py"
PY="/opt/miniforge3/envs/JuniperCascor1/bin/python"

mkdir -p "${RUN_DIR}"
echo "$$" > "${RUN_DIR}/wrapper.pid"
echo "${OUT_DIR}" > "${RUN_DIR}/OUTPUT_DIR"

mapfile -t ARGS < <(grep -v '^$' "${LANE_DIR}/ARGS.txt")

export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1

cd "${WORKTREE}" || exit 1
{
    echo "RUN_DIR ${RUN_DIR}"
    echo "OUTPUT_DIR ${OUT_DIR}"
    echo "WRAPPER_PID $$"
    echo "START_UTC $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "${LANE_DIR}/STATUS.txt"

"${PY}" -B "${DRIVER}" "${ARGS[@]}" > "${LANE_DIR}/driver.log" 2>&1 &
DRIVER_PID=$!
echo "${DRIVER_PID}" > "${RUN_DIR}/driver.pid"
echo "DRIVER_PID ${DRIVER_PID}" >> "${LANE_DIR}/STATUS.txt"

wait "${DRIVER_PID}"
RC=$?
{
    echo "END_UTC $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "DRIVER_EXIT ${RC}"
} >> "${LANE_DIR}/STATUS.txt"
exit 0
