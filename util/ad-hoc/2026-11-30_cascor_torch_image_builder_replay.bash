#!/usr/bin/env bash
# Replay juniper-cascor's Dockerfile builder stage (torch by pin from the CPU index, then requirements-cpu.lock, then the
# project with --no-deps, then pip check) in a clean venv, without Docker and without starting the image.
#
# Project:    juniper-ml
# Sub-Project: ad-hoc tooling
# Author:     Paul Calnon (authored via Claude Code)
# Created:    2026-11-30
# Status:     ad-hoc -- investigation: the juniper-cascor torch 2.15.0 bump (the Overtoad's ruling of 2026-11-30,
#             "cascor: 2.15.0 + port #240"); a local, linux/amd64-only stand-in for publish-image.yml's build, which
#             runs on both arches in CI
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related:    util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py
#
# Usage: util/ad-hoc/2026-11-30_cascor_torch_image_builder_replay.bash CASCOR_CHECKOUT OUT_DIR [PYTHON]
#   Reads ARG TORCH_VERSION and ARG TORCH_CPU_INDEX from CASCOR_CHECKOUT/Dockerfile, copies what the Dockerfile COPYs
#   (requirements-cpu.lock, pyproject.toml, README.md, LICENSE, src/) into OUT_DIR/build, and runs the builder stage's
#   pip commands in OUT_DIR/venv (PYTHON -m venv, no system site-packages). Writes nothing outside OUT_DIR.
set -euo pipefail

checkout="$(cd "$1" && pwd)"
out="$2"
python="${3:-python3}"
[ -e "${out}" ] && { echo "refusing: ${out} exists" >&2; exit 2; }
mkdir -p "${out}/build"
out="$(cd "${out}" && pwd)"

torch_version="$(sed -n 's/^ARG TORCH_VERSION=//p' "${checkout}/Dockerfile")"
cpu_index="$(sed -n 's/^ARG TORCH_CPU_INDEX=//p' "${checkout}/Dockerfile")"
[ -n "${torch_version}" ] && [ -n "${cpu_index}" ] || { echo "Dockerfile lacks ARG TORCH_VERSION or ARG TORCH_CPU_INDEX" >&2; exit 2; }
echo "ARG TORCH_VERSION=${torch_version}  ARG TORCH_CPU_INDEX=${cpu_index}"

cp "${checkout}/requirements-cpu.lock" "${checkout}/pyproject.toml" "${checkout}/README.md" "${checkout}/LICENSE" "${out}/build/"
cp -r "${checkout}/src" "${out}/build/src"
"${python}" -m venv "${out}/venv"
pip=("${out}/venv/bin/python" -s -m pip --no-input)
cd "${out}/build"
unset LD_LIBRARY_PATH

# The Dockerfile's builder stage, line for line.
"${pip[@]}" install --no-cache-dir --upgrade pip wheel setuptools
"${pip[@]}" install --no-cache-dir "torch==${torch_version}+cpu" --index-url "${cpu_index}"
"${pip[@]}" install --no-cache-dir --extra-index-url "${cpu_index}" "torch==${torch_version}+cpu" -r requirements-cpu.lock
"${pip[@]}" install --no-cache-dir --no-deps .
"${pip[@]}" check

# What the image's smoke test asserts, minus starting the service: the torch build, and no CUDA-stack distribution.
"${out}/venv/bin/python" -s - "${torch_version}+cpu" <<'PY'
import importlib.metadata as md
import sys

import torch

want = sys.argv[1]
names = sorted({(d.metadata["Name"] or "").lower() for d in md.distributions()})
cuda = [n for n in names if n.startswith(("nvidia-", "cuda-")) or n == "triton"]
print(f"torch {torch.__version__} (expected {want}); cuda available: {torch.cuda.is_available()}; distributions: {len(names)}; CUDA-stack: {cuda or 'none'}")
sys.exit(0 if torch.__version__ == want and not cuda else 1)
PY
echo "builder-stage replay: OK"
