#!/usr/bin/env python3
"""
Check that juniper-cascor's src/tests/unit/test_cuda_lock_follows_dockerfile_torch.py kills each plausible way of
breaking the torch pin in its lockfile bot and its Lockfile Freshness gate.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the juniper-cascor torch 2.14.0 -> 2.15.0 bump and the port of juniper-cascor-worker#240, ruled by
        the Overtoad on 2026-11-30 ("cascor: 2.15.0 + port #240")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_cascor_worker_lock_bot_mutation_check.py (the worker's check this is modeled on, in the
         shiny-fluttering-squid worktree); util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py (the same steps
         run with the real uv)

What it does
------------
Copies the checkout ``--repo`` (everything but ``.git`` and ``tmp/``) once per case into ``--scratch``, applies the
case's edits, and runs the test module there with ``--python``. The control (no edit) must pass; every mutant must
fail. Three mutants restore ``main``'s copy of a file, read from ``--main-dir`` (copies fetched at a known commit, e.g.
by util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py); the rest are text replacements, each of which must match exactly
once or the case reports NOT APPLIED. cascor's steps differ from the worker's: the bot compiles to a fresh path under
the runner's system temp directory and moves it onto the lock (the worker's compiles onto the lock with ``--upgrade``), and both
cascor steps name the image's four extras and ``--index-strategy``. Writes only under ``--scratch``. Exit 0 when the
control passes and every mutant is killed; 1 otherwise.

pytest runs with ``-s`` semantics for site (``python -s``: no user site-packages) and without ``LD_LIBRARY_PATH`` (on
this host it names a Rust project's libtorch, which breaks ``import torch``), ``JUNIPER_CASCOR_LOG_DIR`` (six unit
tests assert its unset fallback) or ``SENTRY_SDK_DSN``.

Usage:
    python3 util/ad-hoc/2026-11-30_cascor_lock_bot_mutation_check.py --repo WORKTREE --main-dir DIR --scratch DIR \\
        [--python VENV/bin/python]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - pytest, argv lists, no shell
import sys
from pathlib import Path

TEST = "src/tests/unit/test_cuda_lock_follows_dockerfile_torch.py"
BOT = ".github/workflows/lockfile-update.yml"
CI = ".github/workflows/ci.yml"
LOCK = "requirements.lock"
DROP_ENV = ("LD_LIBRARY_PATH", "JUNIPER_CASCOR_LOG_DIR", "SENTRY_SDK_DSN")

BOT_ECHO = 'echo "torch==${TORCH_VERSION}" > tmp/torch-constraint'
BOT_GUARD = (
    '          if [ -z "${TORCH_VERSION}" ]; then\n'
    '            echo "::error::Dockerfile declares no ARG TORCH_VERSION — cannot resolve requirements.lock against the torch the image ships."\n'
    "            exit 1\n"
    "          fi\n"
)
BOT_UV_TAIL = "            --no-emit-package torch \\\n            --constraint tmp/torch-constraint \\\n            -o /tmp/requirements.lock.check\n"  # tmp-path-literal: allow
BOT_EXTRAS = "            --extra juniper-data \\\n            --index-strategy unsafe-best-match \\\n            --no-emit-package torch \\\n            --constraint tmp/torch-constraint \\\n"
BOT_FRESH = "            -o /tmp/requirements.lock.check\n\n          mv /tmp/requirements.lock.check requirements.lock\n"  # tmp-path-literal: allow
GATE_ECHO = 'echo "torch==${TORCH_VERSION}" > tmp/torch-constraint'
GATE_GUARD = (
    '          if [ -z "${TORCH_VERSION}" ]; then\n'
    '            echo "::error::Dockerfile declares no ARG TORCH_VERSION — cannot check requirements.lock against the torch the image ships"\n'
    "            exit 1\n"
    "          fi\n"
)
GATE_OUT = "            --constraint tmp/torch-constraint \\\n            -o /tmp/requirements.lock.check; then"  # tmp-path-literal: allow
GATE_BOTH = "            --constraint requirements.lock \\\n            --constraint tmp/torch-constraint \\\n"
GATE_REFRESH_START = 'REFRESH="mkdir -p tmp; echo \\"torch==${TORCH_VERSION}\\" > tmp/torch-constraint; uv pip compile pyproject.toml'
OLD_REFRESH = 'REFRESH="uv pip compile pyproject.toml --extra ml --extra api --extra observability --extra juniper-data --index-strategy unsafe-best-match --no-emit-package torch --upgrade -o requirements.lock" #'

#: (name, file, edits); edits None means "restore main's copy of the file".
MUTANTS: list[tuple[str, str, list[tuple[str, str]] | None]] = [
    ("main's lockfile-update.yml (torch unpinned)", BOT, None),
    ("main's ci.yml (gate resolves torch unpinned)", CI, None),
    ("main's requirements.lock (header of the unpinned recipe)", LOCK, None),
    ("bot hardcodes torch 2.15.0", BOT, [(BOT_ECHO, 'echo "torch==2.15.0" > tmp/torch-constraint')]),
    ("bot drops the missing-pin guard", BOT, [(BOT_GUARD, "")]),
    ("bot drops the torch constraint", BOT, [(BOT_UV_TAIL, "            --no-emit-package torch \\\n            -o /tmp/requirements.lock.check\n")]),  # tmp-path-literal: allow
    (
        "bot writes its constraint under the runner's /tmp",  # tmp-path-literal: allow
        BOT,
        [(BOT_ECHO, 'echo "torch==${TORCH_VERSION}" > /tmp/torch-constraint'), (BOT_UV_TAIL, BOT_UV_TAIL.replace("--constraint tmp/", "--constraint /tmp/"))],  # tmp-path-literal: allow
    ),
    ("bot compiles onto requirements.lock (no fresh path, no mv)", BOT, [(BOT_FRESH, "            -o requirements.lock\n")]),
    ("bot drops the juniper-data extra", BOT, [(BOT_EXTRAS, BOT_EXTRAS.replace("            --extra juniper-data \\\n", ""))]),
    ("gate hardcodes torch 2.15.0", CI, [(GATE_ECHO, 'echo "torch==2.15.0" > tmp/torch-constraint')]),
    ("gate drops the missing-pin guard", CI, [(GATE_GUARD, "")]),
    ("gate adds --upgrade", CI, [(GATE_OUT, "            --constraint tmp/torch-constraint \\\n            --upgrade \\\n            -o /tmp/requirements.lock.check; then")]),  # tmp-path-literal: allow
    ("gate drops the lock constraint", CI, [(GATE_BOTH, "            --constraint tmp/torch-constraint \\\n")]),
    ("gate drops the torch constraint", CI, [(GATE_BOTH, "            --constraint requirements.lock \\\n")]),
    # uv still runs, but the condition list ends in `! true`, so its exit status never takes the error branch.
    ("gate ignores uv's exit status", CI, [(GATE_OUT, "            --constraint tmp/torch-constraint \\\n            -o /tmp/requirements.lock.check || true; ! true; then")]),  # tmp-path-literal: allow
    # The old hint, then a comment swallowing the rest of the new line.
    ("gate's hint gives the old unpinned recipe", CI, [(GATE_REFRESH_START, OLD_REFRESH)]),
]


def copy_repo(repo: Path, dest: Path) -> None:
    shutil.copytree(repo, dest, symlinks=True, ignore=lambda d, names: [n for n in names if (n == ".git") or (Path(d) == repo and n == "tmp")])


def run_tests(python: str, root: Path) -> tuple[int, str]:
    """pytest's exit status and what it reported: every FAILED/ERROR test id, else its last line (the summary)."""
    env = {k: v for k, v in os.environ.items() if k not in DROP_ENV}
    proc = subprocess.run([python, "-s", "-m", "pytest", TEST, "-p", "no:cacheprovider", "-q", "-rfE"], cwd=root, env=env, capture_output=True, text=True, check=False, timeout=600)  # nosec B603
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    failed = [line.split(" - ")[0].split("::")[-1] for line in lines if line.startswith(("FAILED ", "ERROR "))]
    return proc.returncode, ", ".join(failed) if failed else (lines[-1] if lines else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--repo", required=True, type=Path, help="the juniper-cascor worktree under test")
    parser.add_argument("--main-dir", required=True, type=Path, help="main's copies of the workflows and the lock, at their repo paths")
    parser.add_argument("--scratch", required=True, type=Path, help="an empty directory for the copies")
    parser.add_argument("--python", default=sys.executable, help="an interpreter with the repo's test dependencies")
    args = parser.parse_args()
    repo, scratch, main_dir = args.repo.resolve(), args.scratch.resolve(), args.main_dir.resolve()
    # Absolute, not resolved: a venv's bin/python is a symlink, and following it would leave the venv.
    python = os.path.abspath(args.python)
    scratch.mkdir(parents=True, exist_ok=True)
    if any(scratch.iterdir()):
        raise SystemExit(f"--scratch must be empty: {scratch}")
    failures = 0
    cases: list[tuple[str, str | None, list[tuple[str, str]] | None]] = [("control", None, None), *MUTANTS]
    for index, (name, file, edits) in enumerate(cases):
        root = scratch / f"case-{index:02d}"
        copy_repo(repo, root)
        applied = True
        if file is not None:
            target = root / file
            if edits is None:
                shutil.copyfile(main_dir / file, target)
            else:
                text = target.read_text(encoding="utf-8")
                for old, new in edits:
                    if text.count(old) != 1:
                        print(f"NOT APPLIED  {name}: a pattern occurs {text.count(old)} times in {file}")
                        applied = False
                        break
                    text = text.replace(old, new)
                if not applied:
                    failures += 1
                    continue
                target.write_text(text, encoding="utf-8")
        code, last = run_tests(python, root)
        if file is None:
            ok = code == 0
            print(f"{'PASS  ' if ok else 'FAIL  '}  {name}: exit {code} ({last})")
        else:
            ok = code != 0
            print(f"{'KILLED' if ok else 'SURVIVED'}  {name}: exit {code} ({last})")
        failures += not ok
    total = len(MUTANTS)
    print(f"mutants: {total}; " + ("OK: the control passes and every mutant is killed" if not failures else f"FAIL: {failures} case(s)"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
