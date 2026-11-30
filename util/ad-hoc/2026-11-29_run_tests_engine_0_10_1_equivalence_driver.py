#!/usr/bin/env python3
"""
Capture and compare the five converted repos' run_tests --list / --dry-run / --help output on two engines.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py (the export / capture / compare this drives);
         util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_census.py (where each fix can reach)

Why: the equivalence script captures one runner on one engine at a time. Five repos on two engines is ten captures and
five comparisons, and juniper-ml's runner loads the engine by path from its own tree, so ``--pythonpath`` cannot point
it at another engine. This runs them all the same way every time:

- juniper-data-client, juniper-cascor-client, juniper-cascor-worker and juniper-recurrence (``dc``, ``cc``, ``cw``,
  ``rec``): ``capture`` with ``--pythonpath ENGINE_DIR`` (the candidate), or without it (the interpreter's installed
  engine: the baseline);
- juniper-ml (``ml``): the candidate's ``run_tests.py`` is copied over the export's
  ``juniper-ci-tools/juniper_ci_tools/run_tests.py`` for the capture, and the export's own file is put back after it,
  checked by sha256, so the export stays the ``origin/main`` tree.

Each capture goes to ``WORK/<label>_<key>/`` and each comparison with ``WORK/before_<key>/`` to
``WORK/compare_<label>_<key>.txt``. Usage::

    <venv with juniper-ci-tools 0.10.0>/bin/python util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_equivalence_driver.py \\
        --work tmp/eq --exports tmp/exp --label after --engine-dir juniper-ci-tools

Without ``--engine-dir`` it captures the baseline under ``--label before``. Nothing is written under the system temp
directory, and nothing but the export's engine file (restored) is written into an export.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess  # nosec B404 - the equivalence script, fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
EQUIVALENCE = HERE / "util" / "ad-hoc" / "2026-11-26_run_tests_engine_equivalence.py"
REPOS = {"ml": "juniper-ml", "dc": "juniper-data-client", "rec": "juniper-recurrence", "cc": "juniper-cascor-client", "cw": "juniper-cascor-worker"}
ENGINE_IN_TREE = Path("juniper-ci-tools") / "juniper_ci_tools" / "run_tests.py"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(argv: list[str], log: Path) -> int:
    with log.open("w", encoding="utf-8") as out:
        return subprocess.run(argv, stdout=out, stderr=subprocess.STDOUT, check=False).returncode  # nosec B603


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--exports", required=True, type=Path)
    parser.add_argument("--label", default="before")
    parser.add_argument("--engine-dir", type=Path, help="the candidate juniper-ci-tools/ directory (omit for the baseline)")
    parser.add_argument("--only", nargs="*", default=None, choices=sorted(REPOS))
    parser.add_argument("--no-compare", action="store_true")
    args = parser.parse_args()
    work, exports = args.work.absolute(), args.exports.absolute()
    engine_dir = args.engine_dir.absolute() if args.engine_dir else None
    status = 0
    for key, repo in REPOS.items():
        if args.only is not None and key not in args.only:
            continue
        tree = exports / repo
        out = work / f"{args.label}_{key}"
        if out.exists():
            shutil.rmtree(out)
        argv = [sys.executable, "-B", str(EQUIVALENCE), "capture", "--runner", str(tree / "util" / "run_tests.py"), "--cases", str(work / f"cases_{key}.txt"), "--out", str(out), "--checkout", str(tree)]
        swapped = None
        if engine_dir is not None and key == "ml":
            target = tree / ENGINE_IN_TREE
            swapped = (target, target.read_bytes(), sha256(target))
            shutil.copyfile(engine_dir / "juniper_ci_tools" / "run_tests.py", target)
        elif engine_dir is not None:
            argv += ["--pythonpath", str(engine_dir)]
        try:
            code = run(argv, work / f"{args.label}_{key}.log")
        finally:
            if swapped is not None:
                swapped[0].write_bytes(swapped[1])
                if sha256(swapped[0]) != swapped[2]:
                    raise SystemExit(f"{swapped[0]}: not restored")
        print(f"{key}: capture exit {code} -> {out}")
        status |= code
        if not args.no_compare and args.label != "before":
            compared = run([sys.executable, "-B", str(EQUIVALENCE), "compare", str(work / f"before_{key}"), str(out)], work / f"compare_{args.label}_{key}.txt")
            tail = (work / f"compare_{args.label}_{key}.txt").read_text(encoding="utf-8").strip().splitlines()[-1]
            print(f"{key}: compare exit {compared}: {tail}")
    return status


if __name__ == "__main__":
    sys.exit(main())
