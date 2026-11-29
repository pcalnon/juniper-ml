#!/usr/bin/env python3
"""
Check juniper-cascor-worker's lock pair against a torch release: the CPU lock is the GPU lock minus the CUDA stack,
its header names the torch it was derived for, and the GPU lock holds exactly that torch's CUDA requirements.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests rollout, step 5.2 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md: the torch 2.14.0 -> 2.15.0
        bump the Overtoad ruled on 2026-11-29, after lockfile-update.yml's --upgrade regen resolved torch 2.15.0's
        CUDA stack into requirements.lock while the Dockerfile still pinned 2.14.0
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-cascor-worker tests/test_dockerfile_cpu_torch_pin.py (the parity and override checks it mirrors);
         .github/workflows/lockfile-update.yml (the bot that regenerates both locks)

Why this exists
---------------
lockfile-update.yml regenerates requirements.lock with torch UNPINNED and ``--upgrade``, so the GPU lock follows
PyPI's newest torch; it derives requirements-cpu.lock from the Dockerfile's ``ARG TORCH_VERSION``. When the two
torches differ, the GPU lock carries one release's CUDA stack and the image another's. This reads the locks as text
and a torch release's PyPI JSON (``https://pypi.org/pypi/torch/<version>/json``, downloaded beforehand) and reports:

- the pin counts, and the pins only in one of two locks of a kind (``--against-gpu`` / ``--against-cpu``);
- whether the CPU lock equals the GPU lock minus the CUDA stack (the test module's parity), and pins no CUDA package;
- the ``torch==X.Y.Z+cpu`` override its header names;
- each exact (``==``) or compatible (``~=``) Linux CUDA-stack requirement of the torch release, against the GPU lock.

Reads files only, and writes nothing. Exit 0 when the parity holds, the CPU lock pins no CUDA package, the header
names ``--torch``, and every torch CUDA requirement is met; 1 otherwise.

Usage:
    python3 util/ad-hoc/2026-11-29_run_tests_cascor_worker_lock_compare.py GPU_LOCK CPU_LOCK --torch 2.15.0 \
        --torch-json TORCH_JSON [--against-gpu GPU_LOCK2] [--against-cpu CPU_LOCK2]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CUDA_STACK_PREFIXES = ("nvidia-", "triton==", "cuda-")
OVERRIDE = re.compile(r"torch==(\d+\.\d+\.\d+)\+cpu")
REQUIREMENT = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?\s*(==|~=)\s*([0-9][0-9.]*)\s*(?:;(.*))?$")


def pins(path: Path) -> dict[str, str]:
    """name -> version for every pin line (the lines tests/test_dockerfile_cpu_torch_pin.py reads as pins)."""
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith((" ", "\t", "#")) and "==" in line:
            name, version = line.split("==", 1)
            out[name.strip().lower()] = version.strip()
    return out


def as_lines(table: dict[str, str]) -> set[str]:
    return {f"{name}=={version}" for name, version in table.items()}


def compatible(version: str, wanted: str) -> bool:
    """PEP 440 ``~=`` for plain release numbers: same leading segments, and not lower."""
    have = [int(part) for part in version.split(".")]
    want = [int(part) for part in wanted.split(".")]
    return have[: len(want) - 1] == want[:-1] and have >= want


def torch_cuda_requirements(torch_json: Path) -> list[tuple[str, str, str]]:
    """(name, operator, version) of each Linux CUDA-stack requirement with == or ~= in the release's metadata."""
    with torch_json.open(encoding="utf-8") as fh:
        info = json.load(fh)["info"]
    found: list[tuple[str, str, str]] = []
    for text in info.get("requires_dist") or []:
        match = REQUIREMENT.match(text.strip())
        if not match:
            continue
        name, operator, version, marker = match.groups()
        if (name.lower() + "==").startswith(CUDA_STACK_PREFIXES) and "Linux" in (marker or ""):
            found.append((name.lower(), operator, version))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("gpu", type=Path, help="requirements.lock")
    parser.add_argument("cpu", type=Path, help="requirements-cpu.lock")
    parser.add_argument("--torch", required=True, help="the torch release the pair must be for, e.g. 2.15.0")
    parser.add_argument("--torch-json", required=True, type=Path, help="that release's PyPI JSON, downloaded beforehand")
    parser.add_argument("--against-gpu", type=Path, help="another requirements.lock to diff against")
    parser.add_argument("--against-cpu", type=Path, help="another requirements-cpu.lock to diff against")
    args = parser.parse_args()
    gpu, cpu = pins(args.gpu), pins(args.cpu)
    problems = 0
    print(f"GPU lock {args.gpu}: {len(gpu)} pins; CPU lock {args.cpu}: {len(cpu)} pins")
    for label, other, mine in (("GPU", args.against_gpu, gpu), ("CPU", args.against_cpu, cpu)):
        if other is not None:
            theirs = pins(other)
            print(f"  {label} vs {other}: only here {sorted(as_lines(mine) - as_lines(theirs))}; only there {sorted(as_lines(theirs) - as_lines(mine))}")
    non_cuda_gpu = {line for line in as_lines(gpu) if not line.startswith(CUDA_STACK_PREFIXES)}
    parity = as_lines(cpu) == non_cuda_gpu
    problems += not parity
    print(f"  CPU == GPU minus the CUDA stack: {parity}" + ("" if parity else f" (only CPU {sorted(as_lines(cpu) - non_cuda_gpu)}; only GPU {sorted(non_cuda_gpu - as_lines(cpu))})"))
    cuda_in_cpu = sorted(line for line in as_lines(cpu) if line.startswith(CUDA_STACK_PREFIXES))
    problems += bool(cuda_in_cpu)
    print(f"  CPU lock pins a CUDA-stack package: {cuda_in_cpu or 'no'}")
    header = OVERRIDE.search(args.cpu.read_text(encoding="utf-8"))
    named = header.group(1) if header else None
    problems += named != args.torch
    print(f"  CPU lock header override: torch=={named}+cpu ({'matches' if named == args.torch else 'does NOT match'} --torch {args.torch})")
    requirements = torch_cuda_requirements(args.torch_json)
    print(f"  torch {args.torch}'s Linux CUDA-stack requirements ({len(requirements)}), against the GPU lock:")
    for name, operator, version in requirements:
        have = gpu.get(name)
        ok = have is not None and (have == version if operator == "==" else compatible(have, version))
        problems += not ok
        print(f"    {'ok  ' if ok else 'MISS'} {name}{operator}{version}  (lock: {have})")
    print("PASS" if not problems else f"FAIL: {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
