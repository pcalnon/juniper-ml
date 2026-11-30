#!/usr/bin/env python3
"""
Run the five unconverted repos' candidate specs statically on two engines: --help, --list and --dry-run only.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-11-29_run-tests-engine-gap-survey/findings.txt § 2 (the candidate specs, SPEC = what each repo
         would declare on a fixed engine); util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py (its ``capture`` and
         ``compare``, which this drives)

Why: the 0.10.1 fixes exist to unblock juniper-data, juniper-cascor and juniper-harcot with no wrapper, and to make
juniper-deploy's preflight honest; juniper-canopy stays blocked until 0.11.0. This shows each, before and after, from
the outside: each repo's candidate spec (``--spec-dir``) runs against its exported tree with the engine the
interpreter has installed (``--baseline-dir``, the published 0.10.0 copied out of a venv) and with the candidate
(``--engine-dir``), both through PYTHONPATH so the two runs differ in the engine alone. The interpreter for each repo
is an overlay venv (``--system-site-packages``) on that repo's conda env, so the preflight asks the env the repo's
developers use, and nothing is installed into a conda env.

No test runs: every case is ``--help``, ``--list`` or ``--dry-run``, and a dry run writes nothing. In particular
juniper-deploy's pytest (which drives live services on :8050) is only ever listed and planned. GIT_OPTIONAL_LOCKS=0
keeps the runner's ``git status`` from refreshing an index, so a reference worktree read here is not written.

Usage::

    python3 util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_unconverted_probe.py --work tmp/u5 --exports tmp/exp \\
        --spec-dir tmp/specs --venvs tmp --baseline-dir tmp/pub-engine --engine-dir juniper-ci-tools \\
        [--data-worktree DIR] [--only data cascor ...]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - the equivalence script, fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
EQUIVALENCE = HERE / "util" / "ad-hoc" / "2026-11-26_run_tests_engine_equivalence.py"
# key -> (repo, overlay venv name under --venvs, cases file stem, spec file stem). canopy-no-unit is the survey's
# NO_UNIT spec (canopy without its unit-tests job, which 0.10.x cannot read: G3), so G2 shows for canopy too.
REPOS = {
    "data": ("juniper-data", "ov-data", "data", "juniper-data"),
    "data-wt": ("juniper-data", "ov-data", "data", "juniper-data"),
    "cascor": ("juniper-cascor", "ov-cascor", "cascor", "juniper-cascor"),
    "harcot": ("juniper-harcot", "ov-harcot", "harcot", "juniper-harcot"),
    "canopy": ("juniper-canopy", "ov-canopy", "canopy", "juniper-canopy"),
    "canopy-no-unit": ("juniper-canopy", "ov-canopy", "canopy", "juniper-canopy-no-unit"),
    "deploy": ("juniper-deploy", "ov-cascor", "deploy", "juniper-deploy"),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--exports", required=True, type=Path)
    parser.add_argument("--spec-dir", required=True, type=Path)
    parser.add_argument("--venvs", required=True, type=Path)
    parser.add_argument("--baseline-dir", required=True, type=Path)
    parser.add_argument("--engine-dir", required=True, type=Path)
    parser.add_argument("--data-worktree", type=Path, help="juniper-data's reference worktree (read, never written)")
    parser.add_argument("--only", nargs="*", default=None, choices=sorted(REPOS))
    args = parser.parse_args()
    work = args.work.absolute()
    env = {key: value for key, value in os.environ.items() if key != "LD_LIBRARY_PATH"}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    for key, (repo, venv, cases, stem) in REPOS.items():
        if args.only is not None and key not in args.only:
            continue
        if key == "data-wt" and args.data_worktree is None:
            continue
        tree = args.data_worktree.absolute() if key == "data-wt" else (args.exports / repo).absolute()
        python = (args.venvs / venv / "bin" / "python").absolute()
        spec = (args.spec_dir / f"{stem}_run_tests.py").absolute()
        if not spec.is_file():
            print(f"{key}: no spec {spec}: skipped")
            continue
        for label, engine in (("before", args.baseline_dir), ("after", args.engine_dir)):
            out = work / f"{label}_{key}"
            if out.exists():
                shutil.rmtree(out)
            argv = [str(python), "-B", str(EQUIVALENCE), "capture", "--runner", str(spec), "--cases", str(work / f"cases_{cases}.txt"), "--out", str(out), "--checkout", str(tree), "--pythonpath", str(engine.absolute())]
            with (work / f"{label}_{key}.log").open("w", encoding="utf-8") as log:
                code = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT, env=env, check=False).returncode  # nosec B603
            print(f"{key} {label}: capture exit {code}: " + " ".join(line.strip() for line in (work / f"{label}_{key}.log").read_text(encoding="utf-8").splitlines()))
        with (work / f"compare_{key}.txt").open("w", encoding="utf-8") as log:
            subprocess.run([sys.executable, "-B", str(EQUIVALENCE), "compare", str(work / f"before_{key}"), str(work / f"after_{key}")], stdout=log, stderr=subprocess.STDOUT, env=env, check=False)  # nosec B603
        print(f"{key}: " + (work / f"compare_{key}.txt").read_text(encoding="utf-8").strip().splitlines()[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
