#!/usr/bin/env python3
"""
Check that juniper-cascor-worker's tests/test_cuda_lock_follows_dockerfile_torch.py kills each plausible way of
breaking the torch pin in its lockfile bot and its Lockfile Freshness gate.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md: item 1 of
        prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md
        (the lockfile bot resolves the CUDA lock against the Dockerfile's ARG TORCH_VERSION)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_cascor_worker_lock_compare.py (the lock-pair comparison against a torch
         release's published metadata)

What it does
------------
Copies the worktree ``--repo`` (everything but ``.git`` and ``tmp/``) once per case into ``--scratch``, applies the
case's text edits, and runs the test module there with ``--python``. The control (no edit) must pass; every mutant
must fail. Three mutants restore ``main``'s copy of a file, read with ``git show origin/main:<path>`` in ``--repo``;
the rest are single text replacements, each of which must match exactly once or the case reports NOT APPLIED. Writes
only under ``--scratch``. Exit 0 when the control passes and every mutant is killed; 1 otherwise.

Usage:
    python3 util/ad-hoc/2026-11-29_cascor_worker_lock_bot_mutation_check.py --repo WORKTREE --scratch DIR \
        [--python /opt/miniforge3/envs/JuniperCascor1/bin/python]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - git and pytest, argv lists, no shell
import sys
from pathlib import Path

TEST = "tests/test_cuda_lock_follows_dockerfile_torch.py"
BOT = ".github/workflows/lockfile-update.yml"
CI = ".github/workflows/ci.yml"
LOCK = "requirements.lock"

BOT_ECHO = 'echo "torch==${TORCH_VERSION}" > tmp/torch-constraint'
BOT_GUARD = (
    '          if [ -z "${TORCH_VERSION}" ]; then\n'
    '            echo "::error::Dockerfile declares no ARG TORCH_VERSION — cannot resolve requirements.lock against the torch the image ships."\n'
    "            exit 1\n"
    "          fi\n"
)
BOT_UV = "            --constraint tmp/torch-constraint \\\n            --upgrade \\\n"
GATE_OUT = "            --constraint tmp/torch-constraint \\\n            -o /tmp/requirements.lock.check; then"  # tmp-path-literal: allow
GATE_BOTH = "            --constraint requirements.lock \\\n            --constraint tmp/torch-constraint \\\n"
GATE_REFRESH = 'REFRESH="mkdir -p tmp; echo \\"torch==${TORCH_VERSION}\\" > tmp/torch-constraint; uv pip compile pyproject.toml --no-emit-package torch --constraint tmp/torch-constraint --upgrade -o requirements.lock"'

#: (name, file, old, new); old None means "restore main's copy of the file".
MUTANTS: list[tuple[str, str, str | None, str]] = [
    ("main's lockfile-update.yml (torch unpinned)", BOT, None, ""),
    ("main's ci.yml (gate resolves torch unpinned)", CI, None, ""),
    ("main's requirements.lock (header of the unpinned recipe)", LOCK, None, ""),
    ("bot hardcodes torch 2.15.0", BOT, BOT_ECHO, 'echo "torch==2.15.0" > tmp/torch-constraint'),
    ("bot drops the missing-pin guard", BOT, BOT_GUARD, ""),
    ("bot drops --upgrade", BOT, BOT_UV, "            --constraint tmp/torch-constraint \\\n"),
    ("bot writes its constraint under the runner's /tmp", BOT, BOT_UV, "            --constraint /tmp/torch-constraint \\\n            --upgrade \\\n"),  # tmp-path-literal: allow
    ("gate adds --upgrade", CI, GATE_OUT, "            --constraint tmp/torch-constraint \\\n            --upgrade \\\n            -o /tmp/requirements.lock.check; then"),  # tmp-path-literal: allow
    ("gate drops the lock constraint", CI, GATE_BOTH, "            --constraint tmp/torch-constraint \\\n"),
    ("gate drops the torch constraint", CI, GATE_BOTH, "            --constraint requirements.lock \\\n"),
    # uv still runs, but the condition list ends in `! true`, so its exit status never takes the error branch.
    ("gate ignores uv's exit status", CI, GATE_OUT, "            --constraint tmp/torch-constraint \\\n            -o /tmp/requirements.lock.check || true; ! true; then"),  # tmp-path-literal: allow
    ("gate's hint gives the old unpinned recipe", CI, GATE_REFRESH, 'REFRESH="uv pip compile pyproject.toml --no-emit-package torch --upgrade -o requirements.lock"'),
]


def git_show(repo: Path, path: str) -> str:
    proc = subprocess.run(["git", "show", f"origin/main:{path}"], cwd=repo, capture_output=True, text=True, check=True)  # nosec B603 B607
    return proc.stdout


def copy_repo(repo: Path, dest: Path) -> None:
    shutil.copytree(repo, dest, ignore=lambda d, names: [n for n in names if (n == ".git") or (Path(d) == repo and n == "tmp")])


def run_tests(python: str, root: Path) -> tuple[int, str]:
    """pytest's exit status and what it reported: every FAILED/ERROR test id, else its last line (the summary).
    LD_LIBRARY_PATH is dropped: on this host it names a Rust project's libtorch, which breaks ``import torch``."""
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    proc = subprocess.run([python, "-m", "pytest", TEST, "-p", "no:cacheprovider", "-q", "-rfE"], cwd=root, env=env, capture_output=True, text=True, check=False, timeout=600)  # nosec B603
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    failed = [line.split(" - ")[0].split("::")[-1] for line in lines if line.startswith(("FAILED ", "ERROR "))]
    return proc.returncode, ", ".join(failed) if failed else (lines[-1] if lines else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--repo", required=True, type=Path, help="the juniper-cascor-worker worktree under test")
    parser.add_argument("--scratch", required=True, type=Path, help="an empty directory for the copies")
    parser.add_argument("--python", default=sys.executable, help="an interpreter with the repo's test dependencies")
    args = parser.parse_args()
    repo, scratch = args.repo.resolve(), args.scratch.resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    if any(scratch.iterdir()):
        raise SystemExit(f"--scratch must be empty: {scratch}")
    failures = 0
    cases: list[tuple[str, str | None, str | None, str]] = [("control", None, None, "")] + [(n, f, o, w) for n, f, o, w in MUTANTS]
    for index, (name, file, old, new) in enumerate(cases):
        root = scratch / f"case-{index:02d}"
        copy_repo(repo, root)
        if file is not None:
            target = root / file
            if old is None:
                target.write_text(git_show(repo, file), encoding="utf-8")
            else:
                text = target.read_text(encoding="utf-8")
                if text.count(old) != 1:
                    print(f"NOT APPLIED  {name}: the pattern occurs {text.count(old)} times in {file}")
                    failures += 1
                    continue
                target.write_text(text.replace(old, new), encoding="utf-8")
        code, last = run_tests(args.python, root)
        if file is None:
            ok = code == 0
            print(f"{'PASS  ' if ok else 'FAIL  '}  {name}: exit {code} ({last})")
        else:
            ok = code != 0
            print(f"{'KILLED' if ok else 'SURVIVED'}  {name}: exit {code} ({last})")
        failures += not ok
    print("OK: the control passes and every mutant is killed" if not failures else f"FAIL: {failures} case(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
