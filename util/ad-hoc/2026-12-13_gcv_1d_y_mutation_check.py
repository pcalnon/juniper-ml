#!/usr/bin/env python3
"""
Mutation check for juniper-recurrence#253 item 3: do the new 1-D ``y`` tests fail when the GCV fix does less?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- verification (the mutation evidence for juniper-recurrence#253 item 3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-recurrence#253; juniper-recurrence-model/juniper_recurrence_model/readouts.py (``_gcv_select``);
         juniper-recurrence-model/tests/test_readouts.py (the ``1d_y`` tests)

The fix fits a 1-D ``y`` as the column ``y[:, None]`` and returns a 1-D coefficient. Five variants run: the control
(the fix as it is, which must pass), the negative control M0 (the code as it stood on ``main`` before the fix, which
raised ``IndexError`` on a null-model selection and broadcast the projections on a grid-point one), and three mutants,
M1 to M3, each undoing part of the fix. M0 and every mutant must make at least one of the new tests fail (KILLED).

The variants change readout arithmetic only; none can signal a process. Each runs on its own fresh COPY of the
``juniper-recurrence-model/`` directory, made under this checkout's ``tmp/`` just before it runs, never on the checkout,
so a crash leaves no mutant behind. Every run also deletes ``__pycache__`` and sets PYTHONDONTWRITEBYTECODE=1, so no run
can read bytecode cached from another variant. The copy is removed at the end.

Usage::

    python3 util/ad-hoc/2026-12-13_gcv_1d_y_mutation_check.py --model-dir <juniper-recurrence checkout>/juniper-recurrence-model \\
        --python /opt/miniforge3/envs/JuniperRecurrence/bin/python --out tmp/gcv_1d_y_mutants.json

The interpreter needs numpy, pytest and juniper-model-core, and must NOT have ``juniper_recurrence_model`` installed:
the copy is imported from the working directory, and the script refuses to run when it would not be. Exit 0 when the
control passes and every mutant is KILLED, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess  # nosec B404 - runs the given interpreter on pytest and on an import probe only
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
READOUTS = "juniper_recurrence_model/readouts.py"
SELECT = ["tests/test_readouts.py", "-k", "1d_y"]
BRANCH = "    if y.ndim == 1:\n        selection = _gcv_select(features, y[:, None])\n        return replace(selection, coef=selection.coef[:, 0])\n"
RETURN = "        return replace(selection, coef=selection.coef[:, 0])\n"

# (label, old, new): each old text must occur exactly once in readouts.py.
MUTANTS = [
    ("M0 no 1-D branch (main before the fix)", BRANCH, ""),
    ("M1 1-D coefficient not squeezed", RETURN, "        return selection\n"),
    ("M2 1-D y reshaped as a row", "_gcv_select(features, y[:, None])", "_gcv_select(features, y[None, :])"),
    ("M3 1-D branch drops the null-model flag", RETURN, "        return replace(selection, coef=selection.coef[:, 0], null_model=False)\n"),
]


def run(python: str, sandbox: Path, env: "dict[str, str]") -> "tuple[bool, str]":
    """Run the selected tests in the sandbox; return (passed, pytest's count line). The package's own addopts carry ``-q``."""
    for cache in sorted(sandbox.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    result = subprocess.run(  # nosec B603 - fixed argv
        [python, "-s", "-m", "pytest", "-p", "no:cacheprovider", *SELECT], cwd=sandbox, env=env, capture_output=True, text=True, timeout=600, check=False
    )
    lines = [line for line in result.stdout.strip().splitlines() if line.strip()]
    return result.returncode == 0, f"rc={result.returncode} {lines[-1] if lines else ''}"


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--model-dir", type=Path, required=True, help="the juniper-recurrence-model/ directory carrying the fix")
    parser.add_argument("--python", default=sys.executable, help="the interpreter to run pytest with (default: this one)")
    parser.add_argument("--out", type=Path, help="write the results here as JSON")
    args = parser.parse_args(argv)
    model_dir = args.model_dir.resolve()
    pristine = (model_dir / READOUTS).read_text(encoding="utf-8")
    for label, old, _new in MUTANTS:
        if pristine.count(old) != 1:
            raise SystemExit(f"{label}: the text to mutate occurs {pristine.count(old)} times in {READOUTS}, not once")
    (REPO / "tmp").mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="gcv-1d-y-mutants-", dir=REPO / "tmp"))
    sandbox = root / "juniper-recurrence-model"
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("PYTHONPATH", None)
    results = []
    try:
        for label, old, new in [("control", None, None), *MUTANTS]:
            # A fresh copy for every variant, the control included: nothing one variant wrote can reach the next.
            shutil.rmtree(sandbox, ignore_errors=True)
            shutil.copytree(model_dir, sandbox, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.egg-info", "build", "dist"))
            if old is not None and new is not None:
                (sandbox / READOUTS).write_text(pristine.replace(old, new), encoding="utf-8")
            probe = subprocess.run(  # nosec B603 - fixed argv
                [args.python, "-s", "-c", "import juniper_recurrence_model.readouts as r; print(r.__file__)"], cwd=sandbox, env=env, capture_output=True, text=True, timeout=120, check=False
            )
            imported = Path(probe.stdout.strip()).resolve() if probe.returncode == 0 else None
            if imported != (sandbox / READOUTS).resolve():
                raise SystemExit(f"the copy would not be the module under test: the probe imported {imported} (rc={probe.returncode} {probe.stderr.strip()[-300:]})")
            passed, detail = run(args.python, sandbox, env)
            if old is None:
                verdict = "OK" if passed else "CONTROL FAILED"
            else:
                verdict = "SURVIVED" if passed else "KILLED"
            results.append({"label": label, "passed": passed, "verdict": verdict, "detail": detail})
            print(f"{label}: {verdict} -- {detail}", flush=True)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    if args.out:
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    controls_ok = all(r["passed"] for r in results if r["label"] == "control") and bool(results)
    all_killed = all(r["verdict"] == "KILLED" for r in results if r["label"] != "control")
    return 0 if controls_ok and all_killed else 1


if __name__ == "__main__":
    sys.exit(main())
