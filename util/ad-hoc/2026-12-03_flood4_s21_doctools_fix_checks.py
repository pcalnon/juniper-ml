#!/usr/bin/env python3
"""
Run juniper-doc-tools' suite the way ci-doc-tools.yml runs it, on a copy carrying #2735's fix-up, on three Pythons.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- the doc-tools checks for #2735's fix-up commit (util/ad-hoc/2026-12-03_flood4_s21_doctools_fix_build.py)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: .github/workflows/ci-doc-tools.yml (the job this mirrors); util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py

Why
---
The pull request's head fails its doc-tools suite (``NameError``), so the fix-up must be shown to pass the suite the
way CI runs it before it is pushed, and the counts its texts state (21 cases; 10 of them fail against 0.1.2's checker)
must be measured on the file as built, not carried over from the lens's copy.

What it does
------------
``--copy`` is a copy of ``juniper-doc-tools/`` with the fix-up's files laid over it; ``--venv`` (repeatable) names a
virtual environment holding pytest and pytest-cov. For each venv, with ``PYTHONPATH`` set to the copy (the run prints
``juniper_doc_tools.__file__`` to prove the import), it runs ``pytest --cov=juniper_doc_tools --cov-fail-under=85``
and the per-file gate (``juniper-coverage-gap-map --enforce`` when the venv has it). Then it runs the new test file
alone against ``--old-pkg`` (an unpacked 0.1.2) and prints its pass and fail counts. Exit 0 only when every suite run
passed.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_doctools_fix_checks.py --copy DIR --venv DIR [--venv DIR ...] --old-pkg DIR
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess  # nosec B404 - runs pytest from the given virtual environments with fixed argument lists
import sys
from pathlib import Path

NEW_TEST = "tests/test_cross_file_anchors.py"


def run(cmd: list[str], cwd: Path, pythonpath: Path) -> tuple[int, str]:
    env = dict(os.environ, PYTHONPATH=str(pythonpath))
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False)  # nosec B603
    return proc.returncode, proc.stdout + proc.stderr


def summary(out: str) -> str:
    lines = [line for line in out.splitlines() if re.search(r"\d+ (passed|failed)", line)]
    return lines[-1].strip("= ") if lines else "(no summary line)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--copy", required=True, type=Path)
    ap.add_argument("--venv", required=True, type=Path, action="append")
    ap.add_argument("--old-pkg", required=True, type=Path)
    args = ap.parse_args()
    copy = args.copy.resolve()
    ok = True
    for venv in args.venv:
        py = str(venv.resolve() / "bin" / "python")
        rc, out = run([py, "-c", "import sys, juniper_doc_tools; print(sys.version.split()[0], juniper_doc_tools.__file__)"], copy, copy)
        print(f"[{venv.name}] import: {out.strip()}")
        if not out.strip().endswith(str(copy / "juniper_doc_tools" / "__init__.py")):
            print(f"[{venv.name}] REFUSED: the package did not import from the copy")
            ok = False
            continue
        cov_json = copy.parent / f"coverage_{venv.name}.json"
        # No -q here: pyproject's addopts already carry one, and a second (-qq) drops pytest's summary line.
        rc, out = run([py, "-m", "pytest", "-p", "no:cacheprovider", "--cov=juniper_doc_tools", "--cov-report=term-missing", f"--cov-report=json:{cov_json}", "--cov-fail-under=85"], copy, copy)
        total = re.findall(r"Total coverage: ([\d.]+)%", out)
        print(f"[{venv.name}] suite rc={rc}: {summary(out)}; coverage {total[-1] if total else '?'}%")
        ok &= rc == 0
        gap = venv.resolve() / "bin" / "juniper-coverage-gap-map"
        if gap.exists():
            rc, out = run([str(gap), "--coverage-json", str(cov_json), "--enforce"], copy, copy)
            print(f"[{venv.name}] gap map --enforce rc={rc}: {out.strip().splitlines()[-1] if out.strip() else ''}")
            ok &= rc == 0
    # The control runs in its own copy of 0.1.2 holding the new test file: run from --copy, the copy's own package
    # would shadow 0.1.2 (the working directory and the rootdir come before PYTHONPATH on sys.path).
    py = str(args.venv[-1].resolve() / "bin" / "python")
    old = copy.parent / "old_control"
    if old.exists():
        shutil.rmtree(old)
    shutil.copytree(args.old_pkg.resolve(), old, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(copy / NEW_TEST, old / NEW_TEST)
    rc, out = run([py, "-c", "import juniper_doc_tools; print(juniper_doc_tools.__file__)"], old, old)
    print(f"[0.1.2 control] import: {out.strip()}")
    if not out.strip().endswith(str(old / "juniper_doc_tools" / "__init__.py")):
        print("[0.1.2 control] REFUSED: the package did not import from the 0.1.2 copy")
        return 1
    rc, out = run([py, "-m", "pytest", "-p", "no:cacheprovider", NEW_TEST], old, old)
    print(f"[0.1.2 control] {NEW_TEST} against 0.1.2: {summary(out)}")
    for line in out.splitlines():
        if line.startswith("FAILED "):
            print("   " + line.split(" - ")[0])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
