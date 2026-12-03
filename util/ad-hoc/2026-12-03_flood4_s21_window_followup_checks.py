#!/usr/bin/env python3
"""
Measure the counts the #2733 follow-up states: its test file before and after the refusal, and the mutants it kills.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- the targeted checks for util/ad-hoc/2026-12-03_flood4_s21_build_window_followup.py's output
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py (runs the whole service-core lane; this runs the controls)

Why
---
The follow-up's texts say: 9 cases; against the ``security.py`` before the refusal the two refusal cases fail and the
other seven pass; the six files that use ``AnomalyDetector`` pass; and the new ninth case pins negative windows, which
two guard mutants that also refuse a negative window used to survive. Each of those is a count, so each is measured
here on the files as built.

What it does
------------
``--sc`` is a copy of main's ``juniper-service-core/`` with the follow-up's files laid over it. With ``PYTHONPATH`` at
that copy (each run prints the imported module's path and refuses another), it runs:
1. the six detector files (expect all to pass);
2. the new test file with ``security.py`` swapped for ``--old-security`` (the file before the refusal), then restored;
3. the new test file against each mutant of the refusal's guard (M9, M10: they also refuse a negative window; M1: no
   guard), each applied to the copy's ``security.py`` and reverted.
Prints one line per run; exit 0 when every expectation held.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_window_followup_checks.py --sc DIR --old-security FILE [--python PY]
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess  # nosec B404 - runs pytest with fixed argument lists
import sys
from pathlib import Path

SECURITY = "juniper_service_core/workers/security.py"
NEW = "tests/test_anomaly_detector_window_refusal.py"
SIX = (
    "tests/test_t2_workers.py",
    "tests/test_workers_coverage.py",
    "tests/test_t2_worker_coordinator.py",
    "tests/test_anomaly_detector_edges.py",
    "tests/test_submit_result_anomaly_accepts.py",
    NEW,
)
GUARD = "if duplicate_window in (1, 2):"
MUTANTS = {
    "M9 refuse 1, 2 and every negative": "if duplicate_window != 0 and duplicate_window < 3:",
    "M10 refuse negatives too": "if duplicate_window < 0 or duplicate_window in (1, 2):",
    "M1 no guard": "if False:",
}


def pytest(py: str, sc: Path, files: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONPATH=str(sc))
    proc = subprocess.run([py, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=", "-q", *files], cwd=sc, env=env, capture_output=True, text=True, check=False)  # nosec B603
    out = proc.stdout + proc.stderr
    lines = [line for line in out.splitlines() if re.search(r"\d+ (passed|failed)", line)]
    return proc.returncode, (lines[-1].strip("= ") if lines else out.strip().splitlines()[-1:])


def imported_from(py: str, sc: Path) -> str:
    env = dict(os.environ, PYTHONPATH=str(sc))
    proc = subprocess.run([py, "-c", "import juniper_service_core.workers.security as m; print(m.__file__)"], cwd=sc, env=env, capture_output=True, text=True, check=False)  # nosec B603
    return proc.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--sc", required=True, type=Path)
    ap.add_argument("--old-security", required=True, type=Path)
    ap.add_argument("--python", default=sys.executable)
    args = ap.parse_args()
    sc = args.sc.resolve()
    where = imported_from(args.python, sc)
    print(f"import: {where}")
    if where != str(sc / SECURITY):
        print("REFUSED: the package did not import from the copy")
        return 1
    ok = True
    rc, s = pytest(args.python, sc, list(SIX))
    print(f"[six detector files] rc={rc}: {s}")
    ok &= rc == 0

    sec = sc / SECURITY
    keep = sec.read_text(encoding="utf-8")
    try:
        shutil.copyfile(args.old_security, sec)
        rc, s = pytest(args.python, sc, [NEW])
        print(f"[new file vs the security.py before the refusal] rc={rc}: {s}  (expect 2 failed, 7 passed)")
        ok &= bool(re.search(r"\b2 failed, 7 passed\b", s))
        if keep.count(GUARD) != 1:
            print(f"REFUSED: the guard line occurs {keep.count(GUARD)} times")
            return 1
        for name, line in MUTANTS.items():
            sec.write_text(keep.replace(GUARD, line, 1), encoding="utf-8")
            rc, s = pytest(args.python, sc, [NEW])
            killed = rc != 0
            print(f"[mutant {name}] {'KILLED' if killed else 'SURVIVED'}: {s}")
            ok &= killed
    finally:
        sec.write_text(keep, encoding="utf-8")
    rc, s = pytest(args.python, sc, [NEW])
    print(f"[new file, restored] rc={rc}: {s}  (expect 9 passed)")
    ok &= rc == 0 and bool(re.search(r"\b9 passed\b", s))
    print("ALL EXPECTATIONS HELD" if ok else "AN EXPECTATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
