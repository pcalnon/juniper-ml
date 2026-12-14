#!/usr/bin/env python3
"""
Mutation check for juniper-ml#2965: does each preflight test fail when the imported-model check does LESS?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-14
Status: ad-hoc -- verification (the mutation evidence for juniper-ml#2965's import-probe line)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2965; util/recurrence_env_preflight.bash; tests/test_recurrence_env_preflight.py;
         tests/test_recurrence_env_preflight_script_silence.py; tests/recurrence_env_fakes.py

The recurrence env preflight's import probe now names the juniper-recurrence-model it imported (``__version__``,
``__file__``, and the git state of the checkout that tracks the file) and refuses when that version is not the
installed metadata's. Each mutant below weakens one part of that, and names the tests that must catch it. A control
run with no mutation must pass first.

Every mutant edits text in ``util/recurrence_env_preflight.bash`` and nothing here signals a process. Mutants are
applied to a COPY of ``tests/`` and ``util/`` in a fresh directory under this checkout's ``tmp/``, never to the
checkout, so a crash leaves no mutant behind; the copy is removed at the end. Bytecode is neither written nor read.

Usage::

    python3 util/ad-hoc/2026-12-14_imported_model_version_mutation_check.py --out tmp/imported_model_mutants.json

Exit 0 when the control passes and every mutant is KILLED, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess  # nosec B404 - runs python3 -m unittest only
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PREFLIGHT = "util/recurrence_env_preflight.bash"
CHECK = ["tests.test_recurrence_env_preflight", "tests.test_recurrence_env_preflight_script_silence"]

# (label, old, new): each old text must occur exactly once in the preflight.
MUTANTS = [
    ("M1 a moved checkout is no finding", "        same) ;;\n", "        same | differ) ;;\n"),
    (
        "M2 a version that cannot be compared is no finding",
        '            finding "the imported juniper-recurrence-model\'s version (${imported}) cannot be checked against its installed metadata (${installed})"\n',
        "            :\n",
    ),
    ("M3 a probe that names no model is no finding", "    if (( found == 0 )); then\n", "    if false; then\n"),
    ("M4 versions compared as strings only", "            if Version(imported) == Version(installed):\n", "            if False:\n"),
    ("M5 an unreadable version counts as the same", '    verdict = "unknown"\n', '    verdict = "same"\n'),
    (
        "M6 the module's version read from its metadata",
        'imported = token(getattr(juniper_recurrence_model, "__version__", None))\n',
        'imported = token(metadata.version("juniper-recurrence-model"))\n',
    ),
    (
        "M7 any file under a checkout names its HEAD",
        '    if ! git -C "${dir}" ls-files --error-unmatch -- "${file}" >/dev/null 2>&1; then\n',
        '    if ! git -C "${dir}" rev-parse --git-dir >/dev/null 2>&1; then\n',
    ),
    ("M8 a dirty checkout reads as clean", '    if [[ -n "${status}" ]]; then\n', "    if false; then\n"),
    (
        "M9 the F-E1 import dropped from the probe",
        'IMPORT_PROBE_CODE="# recurrence_env_preflight import probe\n${IMPORT_PROBE}\n$(\n',
        'IMPORT_PROBE_CODE="# recurrence_env_preflight import probe\n$(\n',
    ),
    (
        "M10 the imported line not printed",
        '    say "ENV PREFLIGHT: imported juniper-recurrence-model ${imported} from ${file} ($(module_git_state "${file}"))"\n',
        "    :\n",
    ),
]


def run_check(sandbox: Path, env: "dict[str, str]") -> "tuple[bool, str]":
    """Run the preflight suites in the sandbox; return (passed, detail)."""
    # Two mutants of one file can share its size, and a rewrite within the same second then matches an older .pyc's
    # (mtime, size) stamp; ``env`` also carries PYTHONDONTWRITEBYTECODE=1.
    for cache in sorted(sandbox.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    result = subprocess.run(  # nosec B603 - fixed argv
        [sys.executable, "-m", "unittest", *CHECK], cwd=sandbox, env=env, capture_output=True, text=True, timeout=900, check=False
    )
    last = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
    return result.returncode == 0, f"rc={result.returncode} {last}"


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--out", type=Path, help="write the results here as JSON")
    args = parser.parse_args(argv)
    (REPO / "tmp").mkdir(exist_ok=True)
    sandbox = Path(tempfile.mkdtemp(prefix="imported-model-mutants-", dir=REPO / "tmp"))
    env = dict(os.environ)
    # A directory inside a checkout makes git, run under it, find the enclosing repository (AGENTS.md § Temporary files).
    ceilings = [part for part in env.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if part]
    env["GIT_CEILING_DIRECTORIES"] = os.pathsep.join([str(sandbox), *ceilings])
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    results = []
    try:
        for part in ("tests", "util"):
            shutil.copytree(REPO / part, sandbox / part, ignore=shutil.ignore_patterns("__pycache__"))
        pristine = (REPO / PREFLIGHT).read_text(encoding="utf-8")
        passed, detail = run_check(sandbox, env)
        results.append({"label": "control", "passed": passed, "verdict": "OK" if passed else "CONTROL FAILED", "detail": detail})
        print(f"control: {'OK' if passed else 'FAILED'} -- {detail}", flush=True)
        for label, old, new in MUTANTS:
            if pristine.count(old) != 1:
                raise SystemExit(f"{label}: the text to mutate occurs {pristine.count(old)} times in {PREFLIGHT}, not once")
            (sandbox / PREFLIGHT).write_text(pristine.replace(old, new), encoding="utf-8")
            passed, detail = run_check(sandbox, env)
            verdict = "SURVIVED" if passed else "KILLED"
            results.append({"label": label, "passed": passed, "verdict": verdict, "detail": detail})
            print(f"{label}: {verdict} -- {detail}", flush=True)
        (sandbox / PREFLIGHT).write_text(pristine, encoding="utf-8")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    if args.out:
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    controls_ok = all(r["passed"] for r in results if r["label"] == "control")
    all_killed = all(r["verdict"] == "KILLED" for r in results if r["label"] != "control")
    return 0 if controls_ok and all_killed else 1


if __name__ == "__main__":
    sys.exit(main())
