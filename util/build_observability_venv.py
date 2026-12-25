#!/usr/bin/env python3
"""Build, or bring up to date, the venv util/run_tests.py runs the observability lane in.

Project: juniper-ml
Sub-Project: developer tooling (local test runs)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-24
Status: permanent utility
Related: util/run_tests.py (LANE_PYTHON, the venv's path); .github/workflows/ci-observability.yml (the test job whose
         installs this repeats); tests/test_build_observability_venv.py; docs/REFERENCE.md § "The observability lane's
         own venv"

Why this exists
---------------
ci-observability.yml's test job installs sentry-sdk 3.x and fails on 2.x. Every shared conda env on the Linux
workstation holds 2.x, so util/run_tests.py runs that lane under its own interpreter: the path LANE_PYTHON names,
under the PRIMARY checkout's gitignored tmp/. That venv exists only on a host that built it. This script builds it
with the same installs as the CI job, from the primary checkout even when run from a linked worktree.

What it does
------------
1. Finds the primary checkout and the venv path from util/run_tests.py's LANE_PYTHON["observability"].
2. Creates the venv from ``/usr/bin/python<minor>`` (the minor in the venv's name, ``observability-py3.14``), or
   ``--python``. An existing venv is reused; ``--recreate`` removes it first. A directory at that path without a
   ``pyvenv.cfg`` is never removed: the script exits 2 and names it.
3. Installs ``pip>=26.1.1``, then ``juniper-observability[test]`` editable from the primary's tree, with the
   juniper-ci-tools range the CI job installs.
4. Checks the venv's sentry-sdk is 3.x, as the CI job does.

Usage
-----
    python3 util/build_observability_venv.py [--recreate] [--python PATH] [--dry-run]

Exit codes: 0 the venv is ready; 1 an install or the sentry-sdk check failed; 2 usage error, a missing interpreter,
or a non-venv directory in the way.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import shutil
import subprocess  # nosec B404 - runs the interpreter, venv and pip with fixed argv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LANE = "observability"
PACKAGE_DIR = "juniper-observability"
# The CI job's installs (.github/workflows/ci-observability.yml, test job); tests/test_build_observability_venv.py
# fails when the workflow stops carrying either string.
PIP_SPEC = "pip>=26.1.1"
CI_TOOLS_SPEC = "juniper-ci-tools>=0.9.0,<0.11.0"
SENTRY_CHECK = "import sentry_sdk, sys; print('sentry-sdk', sentry_sdk.VERSION); sys.exit(sentry_sdk.VERSION.split('.')[0] != '3')"


def load_spec_module():
    """util/run_tests.py, for LANE_PYTHON and its engine's primary_checkout()."""
    spec = importlib.util.spec_from_file_location("juniper_ml_run_tests_spec", REPO_ROOT / "util" / "run_tests.py")
    if spec is None or spec.loader is None:
        raise SystemExit("build_observability_venv.py: cannot load util/run_tests.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def plan(checkout: Path, interpreter: str | None) -> tuple[Path, Path, Path, str]:
    """Return (primary checkout, venv dir, venv python, base interpreter)."""
    spec = load_spec_module()
    primary = spec.rt.primary_checkout(checkout)
    venv_python = primary / spec.LANE_PYTHON[LANE]
    venv = venv_python.parent.parent
    if interpreter is None:
        match = re.search(r"py(\d+\.\d+)$", venv.name)
        if match is None:
            raise SystemExit(f"build_observability_venv.py: cannot read a Python version from {venv.name}; pass --python")
        interpreter = f"/usr/bin/python{match.group(1)}"
    return primary, venv, venv_python, interpreter


def commands(primary: Path, venv: Path, venv_python: Path, interpreter: str, create: bool) -> list[tuple[list[str], Path]]:
    steps: list[tuple[list[str], Path]] = []
    if create:
        steps.append(([interpreter, "-m", "venv", str(venv)], primary))
    steps.append(([str(venv_python), "-m", "pip", "install", "--upgrade", PIP_SPEC], primary))
    steps.append(([str(venv_python), "-m", "pip", "install", "-e", ".[test]", CI_TOOLS_SPEC], primary / PACKAGE_DIR))
    steps.append(([str(venv_python), "-c", SENTRY_CHECK], primary))
    return steps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--checkout", type=Path, default=REPO_ROOT, help="any checkout of juniper-ml (default: this one); the venv goes under its primary")
    parser.add_argument("--python", help="the interpreter to build the venv from (default: /usr/bin/python<minor in the venv's name>)")
    parser.add_argument("--recreate", action="store_true", help="remove the venv first (only a directory holding pyvenv.cfg)")
    parser.add_argument("--dry-run", action="store_true", help="print the commands and change nothing")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(line_buffering=True)  # type: ignore[union-attr]  # each command line before its own output

    primary, venv, venv_python, interpreter = plan(args.checkout.resolve(), args.python)
    is_venv = (venv / "pyvenv.cfg").is_file()
    if venv.exists() and not is_venv:
        print(f"ERROR: {venv} exists but holds no pyvenv.cfg; not a venv, so it is left alone. Move it and run again.", file=sys.stderr)
        return 2
    if not args.dry_run and not Path(interpreter).is_file() and shutil.which(interpreter) is None:
        print(f"ERROR: no interpreter at {interpreter}; pass --python", file=sys.stderr)
        return 2

    remove = args.recreate and is_venv
    create = remove or not is_venv
    print(f"venv      {venv} ({'recreate' if remove else 'create' if create else 'reuse'})")
    print(f"python    {interpreter}")
    if remove:
        print(f"$ rm -rf {venv}")
        if not args.dry_run:
            shutil.rmtree(venv)
    for argv_, cwd in commands(primary, venv, venv_python, interpreter, create):
        print(f"$ (cd {cwd} && {' '.join(argv_)})")
        if args.dry_run:
            continue
        if subprocess.run(argv_, cwd=cwd).returncode != 0:  # nosec B603 - fixed argv
            print(f"FAILED: {' '.join(argv_)}", file=sys.stderr)
            return 1
    if not args.dry_run:
        print(f"OK: util/run_tests.py runs the {LANE} lane under {venv_python}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
