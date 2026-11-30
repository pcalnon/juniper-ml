#!/usr/bin/env python3
"""
Regenerate juniper-cascor's two lockfiles with its own lockfile-update.yml steps, and run its Lockfile Freshness gate
step against a chosen lock and torch, both with the real uv and with the runner's temp-directory paths moved into a
scratch dir.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the juniper-cascor torch 2.14.0 -> 2.15.0 bump and the port of juniper-cascor-worker#240 (the lockfile
        bot and the Lockfile Freshness gate hold torch at the Dockerfile's ARG TORCH_VERSION), ruled by the Overtoad on
        2026-11-30 ("cascor: 2.15.0 + port #240")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_cascor_worker_lock_compare.py (checks a lock pair against a torch release's
         PyPI metadata); juniper-cascor-worker#240 (the change this ports); juniper-cascor#744 (the regen that gave
         requirements.lock torch 2.15.0's CUDA stack under a Dockerfile pinning 2.14.0)

Why
---
The bot (``.github/workflows/lockfile-update.yml``) is the only recipe of record for both locks, and the gate
(``ci.yml``'s ``lockfile-check``) is what CI enforces. Running their own ``run:`` blocks, rather than a retyped copy,
regenerates the locks exactly as the bot would and measures the gate exactly as CI would. The steps write under the
runner's system temp directory (``RUNNER_TMP``); this host writes nothing there (the ecosystem's temp-file rule), so
every such prefix is rewritten into ``--scratch`` first and a step that would still name one is refused.

Subcommands
-----------
``regen --repo R --scratch S``: run the bot's ``Regenerate requirements.lock`` step, then its ``Regenerate
requirements-cpu.lock (derived from the GPU lock)`` step, in checkout R (they rewrite both locks there, and write
``R/tmp/torch-constraint``). uv records the GPU step's ``-o`` path in the lock's header, so the relocated
``S/requirements.lock.check`` is rewritten back to the bot's runner path (``RUNNER_TMP`` + that name): the committed header is
then byte-identical to the one the bot writes on its runner. Copies of both locks, the step scripts and their output go
to S.

``gate --ci CI_YML --lock LOCK --pyproject P --torch V --scratch S [--label L]``: build a throwaway checkout in S
holding P, LOCK and a Dockerfile whose only line is ``ARG TORCH_VERSION=V``, and run CI_YML's ``Check lockfile
freshness`` step there. Prints the exit status, the step's ``::error::`` / ``::notice::`` lines and uv's resolution
error, if any. An old ``ci.yml`` that does not read the Dockerfile runs the same way.

uv is the one on PATH (``--uv`` overrides; the workflows pin ``uv==0.11.8``). uv resolves for the interpreter it
discovers, so both subcommands print ``uv --version`` and ``uv python find`` first. Exit 0 = the step(s) exited 0.

Usage
-----
    python3 util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py regen --repo WORKTREE --scratch DIR
    python3 util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py gate --ci WORKTREE/.github/workflows/ci.yml \\
        --lock LOCK --pyproject WORKTREE/pyproject.toml --torch 2.14.0 --scratch DIR [--label main-lock-at-2.14.0]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - bash runs the workflows' own extracted steps; uv with fixed argv
import sys
from pathlib import Path

import yaml

RUNNER_TMP = "/tmp/"  # nosec B108 - the prefix the steps hardcode; every run rewrites it into --scratch  # tmp-path-literal: allow
BOT_JOB = "update-lockfile"
BOT_GPU_STEP = "Regenerate requirements.lock"
BOT_CPU_STEP = "Regenerate requirements-cpu.lock (derived from the GPU lock)"
GATE_JOB = "lockfile-check"
GATE_STEP = "Check lockfile freshness"
GPU_CHECK = "requirements.lock.check"


def step_script(workflow: Path, job: str, name: str) -> str:
    with workflow.open(encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    found = [step for step in doc["jobs"][job]["steps"] if step.get("name") == name]
    if len(found) != 1:
        raise SystemExit(f"expected one step named {name!r} in job {job!r} of {workflow}, found {len(found)}")
    return found[0]["run"]


def relocated(script: str, scratch: Path) -> str:
    executed = script.replace(RUNNER_TMP, f"{scratch}/")
    if "/tmp" in executed.replace(str(scratch), ""):  # tmp-path-literal: allow
        raise SystemExit("the step names a system temp-directory path the relocation does not cover")
    return executed


def tool_env(uv: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    env["PATH"] = f"{Path(uv).resolve().parent}{os.pathsep}{env.get('PATH', '/usr/bin:/bin')}"
    env["LANG"] = env.get("LANG", "C.UTF-8")
    return env


def describe_uv(uv: str, cwd: Path, env: dict[str, str]) -> None:
    for argv in ([uv, "--version"], [uv, "python", "find"]):
        proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=120)  # nosec B603
        print(f"$ {' '.join(argv[1:]) if argv[0] == uv else ' '.join(argv)} -> {(proc.stdout + proc.stderr).strip()}")


def run_step(script: str, cwd: Path, env: dict[str, str], record: Path) -> subprocess.CompletedProcess[str]:
    record.write_text(script, encoding="utf-8")
    # A step that names no shell runs under ``bash -e {0}``.
    return subprocess.run(["bash", "-e", str(record)], cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=1800)  # nosec B603 B607


def cmd_regen(args: argparse.Namespace) -> int:
    repo, scratch = args.repo.resolve(), args.scratch.resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    if any(scratch.iterdir()):
        raise SystemExit(f"--scratch must be empty (the GPU step's -o path must be fresh): {scratch}")
    workflow = repo / ".github" / "workflows" / "lockfile-update.yml"
    env = tool_env(args.uv)
    describe_uv(args.uv, repo, env)
    for label, name in (("gpu", BOT_GPU_STEP), ("cpu", BOT_CPU_STEP)):
        proc = run_step(relocated(step_script(workflow, BOT_JOB, name), scratch), repo, env, scratch / f"step-{label}.sh")
        (scratch / f"step-{label}.out").write_text(proc.stdout + proc.stderr, encoding="utf-8")
        print(f"step {name!r}: exit {proc.returncode}")
        if proc.returncode != 0:
            print((proc.stdout + proc.stderr)[-4000:])
            return 1
    lock = repo / "requirements.lock"
    text = lock.read_text(encoding="utf-8")
    local, runner = f"-o {scratch}/{GPU_CHECK}", f"-o {RUNNER_TMP}{GPU_CHECK}"
    if text.count(local) != 1:
        print(f"ERROR: the GPU lock's header does not name {local!r} exactly once")
        return 1
    lock.write_text(text.replace(local, runner), encoding="utf-8")
    print(f"GPU header: {local!r} -> {runner!r}")
    print("GPU header line: " + lock.read_text(encoding="utf-8").splitlines()[1])
    for name in ("requirements.lock", "requirements-cpu.lock"):
        shutil.copy2(repo / name, scratch / f"result-{name}")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    scratch = args.scratch.resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    if any(scratch.iterdir()):
        raise SystemExit(f"--scratch must be empty: {scratch}")
    checkout, runner_tmp = scratch / "repo", scratch / "runner-tmp"
    checkout.mkdir()
    runner_tmp.mkdir()
    shutil.copy2(args.pyproject, checkout / "pyproject.toml")
    shutil.copy2(args.lock, checkout / "requirements.lock")
    (checkout / "Dockerfile").write_text(f"ARG TORCH_VERSION={args.torch}\n" if args.torch else "", encoding="utf-8")
    env = tool_env(args.uv)
    describe_uv(args.uv, checkout, env)
    proc = run_step(relocated(step_script(args.ci, GATE_JOB, GATE_STEP), runner_tmp), checkout, env, scratch / "step.sh")
    out = proc.stdout + proc.stderr
    (scratch / "step.out").write_text(out, encoding="utf-8")
    label = args.label or f"{args.lock.name}@{args.torch}"
    print(f"GATE {label}: exit {proc.returncode} ({'PASS' if proc.returncode == 0 else 'FAIL'})")
    # The step's own verdicts, and uv's resolution error (its "No solution found" block); not the lock uv echoes.
    in_error = False
    for line in out.splitlines():
        if "No solution found" in line:
            in_error = True
        elif in_error and not (line.startswith("  ") and not line.lstrip().startswith("#")):
            in_error = False
        if in_error or line.startswith(("::error::", "::notice::", "::warning::")) or line.startswith(("-", "+")) and "==" in line:
            print(f"  | {line[:600]}")
    return 0 if proc.returncode == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--uv", default=shutil.which("uv") or "uv", help="the uv binary (default: the one on PATH)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("regen")
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--scratch", required=True, type=Path)
    p.set_defaults(func=cmd_regen)
    p = sub.add_parser("gate")
    p.add_argument("--ci", required=True, type=Path, help="the ci.yml whose lockfile-check step runs")
    p.add_argument("--lock", required=True, type=Path, help="the requirements.lock to check")
    p.add_argument("--pyproject", required=True, type=Path)
    p.add_argument("--torch", required=True, help="the Dockerfile's ARG TORCH_VERSION, or '' for a Dockerfile without it")
    p.add_argument("--scratch", required=True, type=Path)
    p.add_argument("--label")
    p.set_defaults(func=cmd_gate)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
