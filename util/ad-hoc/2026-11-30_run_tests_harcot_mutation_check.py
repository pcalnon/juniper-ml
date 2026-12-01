#!/usr/bin/env python3
"""
Mutation check for juniper-harcot's run_tests thin spec: each mutant must make the test that pins it fail.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.4 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-harcot)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_cascor_client_mutation_check.py (the same check for juniper-cascor-client,
         which this one is modeled on)

Why this exists
---------------
juniper-harcot's tests/test_run_tests.py pins only what is the repo's own: the lanes its workflow gives, the engine
pin, the docs. A test that passes whatever the code says pins nothing, so each invariant is broken once here, in
place, and the test that should catch it must fail:

- the [test] extra's entry and its range, and a later juniper-ci-tools install in a job that installs .[test];
- unit-tests' pytest on tests/, its marker expression and its floor; contract-tests' HARCOT_REQUIRE_CONTRACT; the
  JUnit report the run directory must receive;
- ENGINE_REQUIREMENT, strip_suffix, the OPT_IN table (its entry removed, so contract-tests joins `all`, and its key
  renamed, which the engine refuses as a stale name), the docs pointer, the no-engine fallback's exit code, and the
  version guard's ceiling and its default for an engine that names no version;
- facts README.md must state (the engine, the range, a lane alias, an option) and the pointer AGENTS.md must hold.

Each mutant replaces exactly one occurrence of a string (or, marked ALL, every occurrence, where a fact is stated
more than once), runs one test with pytest (as the repo's CI runs it), and restores the file byte for byte, checked
by sha256, whatever happens. A mutant is killed only when pytest exits 1 (tests failed, not a collection or usage
error) and names that test in a FAILED, SUBFAILED or ERROR line. One mutant is killed another way, by design: an
ENGINE_REQUIREMENT that excludes the installed engine is refused by the spec's version guard while the suite loads the
runner, so pytest stops at collection (exit 3, INTERNALERROR) after printing the guard's message; that mutant is
killed when pytest exits non-zero and prints that message.

Bytecode: a same-length mutant restored within the same second leaves a .pyc that Python still treats as current
(juniper-harcot AGENTS.md, Hazards). So util/__pycache__ and tests/__pycache__ are cleared first, and every pytest
runs with PYTHONDONTWRITEBYTECODE=1. Every carrier's sha256 is recorded first and re-checked last. The unmutated
suite must pass afterwards, whole. Exit 0 when every mutant is killed and the control passes.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_harcot_mutation_check.py --worktree HARCOT_WORKTREE \
        --python VENV_PYTHON --tmpdir DIR

``--python`` is an interpreter with the repo's [test] extra installed (juniper-ci-tools 0.10.1); ``--tmpdir`` is the
children's TMPDIR, which must not be under the system temp directory. Writes nothing else.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess  # nosec B404 - the repo's own test runner, fixed argv
from pathlib import Path

CI = ".github/workflows/ci.yml"
SUITE = "tests/test_run_tests.py"
RANGE = ">=0.10.1,<0.12.0"
TEST_EXTRA_INSTALL = 'pip install -e ".[test]"\n\n      - name: Create required directories'
UNIT_TARGET = 'tests/ \\\n            -m "not integration"'
JUNIT = "            --junitxml=reports/junit/junit-unit.xml \\\n"
OPT_IN_ENTRY = '    "contract-tests": "needs a juniper-ml checkout beside this one'
# The whole entry, so that removing it leaves an empty table: contract-tests then joins `all`.
OPT_IN_LINE = OPT_IN_ENTRY + " (../juniper-ml, or ../../juniper-ml from a worktree), and tests the runner that checkout holds, where CI takes juniper-ml's main: HARCOT_REQUIRE_CONTRACT makes a missing checkout a failure\",\n"
GUARD = "if not _release(_FLOOR) <= _release(_ENGINE) < _release(_CEILING):"
TAIL_ROW = "| `--tail N` | lines of a failing step's output to print (default 30) |\n"
SYSTEM_TEMP = ("/tmp", "/var/tmp", "/private/tmp", "/private/var/tmp", "/var/folders", "/private/var/folders")  # tmp-path-literal: allow

REAL = "RealWorkflowsTest::"
ENGINE = "EngineTest::"
DOCS = "DocsTest::"
GUARD_MESSAGE = "this spec needs juniper-ci-tools>=0.11.0,<0.12.0; the installed engine is "

# (file, the text to replace, its replacement, the test that must fail, ALL: replace every occurrence)
MUTANTS = [
    ("pyproject.toml", f'    "juniper-ci-tools{RANGE}",\n', "", ENGINE + "test_the_test_extra_asks_for_the_engine", False),
    ("pyproject.toml", f'"juniper-ci-tools{RANGE}"', '"juniper-ci-tools>=0.10.0,<0.11.0"', ENGINE + "test_the_test_extra_asks_for_the_engine", False),
    (CI, TEST_EXTRA_INSTALL, TEST_EXTRA_INSTALL.replace('".[test]"\n', '".[test]"\n          pip install "juniper-ci-tools>=0.9.0,<0.10.0"\n', 1), ENGINE + "test_no_job_that_installs_the_test_extra_installs_another_engine", False),
    (CI, UNIT_TARGET, UNIT_TARGET.replace("tests/ ", "tests/test_cli.py "), REAL + "test_unit_tests_runs_pytest_on_tests_then_the_floor", False),
    (CI, '-m "not integration" \\', '-m "not integration and not unit" \\', REAL + "test_unit_tests_runs_pytest_on_tests_then_the_floor", False),
    (CI, "--fail-under=${COVERAGE_FAIL_UNDER}", "--fail-under=80", REAL + "test_unit_tests_runs_pytest_on_tests_then_the_floor", False),
    (CI, 'HARCOT_REQUIRE_CONTRACT: "1"', 'HARCOT_REQUIRE_CONTRACT: "0"', REAL + "test_contract_tests_runs_in_the_checkout_root_with_the_variable_that_makes_a_skip_a_failure", False),
    (CI, JUNIT, "", REAL + "test_dry_run_writes_nothing_and_routes_the_reports", False),
    ("util/run_tests.py", f'ENGINE_REQUIREMENT = "juniper-ci-tools{RANGE}"', 'ENGINE_REQUIREMENT = "juniper-ci-tools>=0.11.0,<0.12.0"', "", False),
    ("util/run_tests.py", 'strip_suffix="-tests",', 'strip_suffix="",', REAL + "test_every_alias_names_its_lane", False),
    ("util/run_tests.py", OPT_IN_LINE, "", REAL + "test_all_is_unit_tests_and_contract_tests_is_opt_in", False),
    ("util/run_tests.py", OPT_IN_ENTRY, '    "contract-tests-x": "needs a juniper-ml checkout beside this one', REAL + "test_all_is_unit_tests_and_contract_tests_is_opt_in", False),
    ("util/run_tests.py", "raise SystemExit(3)  # the engine's EXIT_UNAVAILABLE", "raise SystemExit(1)  # the engine's EXIT_UNAVAILABLE", ENGINE + "test_without_the_engine_the_script_says_how_to_install_it_and_exits_3", False),
    ("util/run_tests.py", GUARD, "if not _release(_FLOOR) <= _release(_ENGINE):", ENGINE + "test_an_engine_outside_the_range_is_refused_with_exit_3", False),
    ("util/run_tests.py", 'getattr(rt, "ENGINE_VERSION", "unknown")', 'getattr(rt, "ENGINE_VERSION", "0.10.1")', ENGINE + "test_an_engine_outside_the_range_is_refused_with_exit_3", False),
    ("util/run_tests.py", "docs=\"README.md, 'Running tests locally'\",", "docs=\"README.md, 'Running Tests Locally'\",", DOCS + "test_the_section_exists_and_the_spec_names_it", False),
    ("README.md", "a thin spec over the shared engine, `juniper_ci_tools.run_tests` (", "a thin spec over the shared engine (", DOCS + "test_the_section_names_the_engine_and_its_install", False),
    ("README.md", f"juniper-ci-tools{RANGE}", "juniper-ci-tools>=0.10.0,<0.11.0", DOCS + "test_the_section_names_the_engine_and_its_install", True),
    ("README.md", "| `unit-tests` (`unit`) |", "| `unit-tests` (unit) |", DOCS + "test_every_lane_and_group_is_documented_in_the_readme_and_the_help", False),
    ("README.md", TAIL_ROW, "", DOCS + "test_every_option_is_documented", False),
    ("AGENTS.md", "util/run_tests.py", "util/run_tests", DOCS + "test_agents_md_points_at_the_runner", True),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_test(args: argparse.Namespace, test: str) -> subprocess.CompletedProcess:
    target = f"{SUITE}::{test}" if test else SUITE
    argv = [args.python, "-m", "pytest", "-p", "no:cacheprovider", "--no-cov", target]  # the repo's addopts carry -q and -ra
    ceiling = os.pathsep.join(part for part in (str(args.tmpdir), os.environ.get("GIT_CEILING_DIRECTORIES", "")) if part)
    env = {**os.environ, "TMPDIR": str(args.tmpdir), "GIT_CEILING_DIRECTORIES": ceiling, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(argv, cwd=args.worktree, capture_output=True, text=True, timeout=600, check=False, env=env)  # nosec B603


def verdict(proc: subprocess.CompletedProcess, test: str) -> tuple[bool, str]:
    if not test:  # the guard's mutant: the suite stops while it loads the runner
        output = proc.stdout + proc.stderr
        killed = proc.returncode != 0 and GUARD_MESSAGE in output and " passed" not in proc.stdout
        return killed, "collection stopped by the spec's version guard" if killed else "the guard's message is missing"
    failed_lines = [line for line in proc.stdout.splitlines() if line.startswith(("FAILED", "ERROR", "SUBFAILED")) and test.split("::")[-1] in line]  # SUBFAILED: pytest 9's subTest
    killed = proc.returncode == 1 and bool(failed_lines)
    return killed, failed_lines[0].split(" ", 1)[0] if failed_lines else "the test is not named as failed"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--worktree", required=True, type=Path, help="the juniper-harcot worktree that holds the spec")
    parser.add_argument("--python", required=True, help="an interpreter with the repo's [test] extra and juniper-ci-tools 0.10.1")
    parser.add_argument("--tmpdir", required=True, type=Path, help="the children's TMPDIR (never under the system temp directory)")
    args = parser.parse_args()
    args.worktree = args.worktree.resolve()
    args.tmpdir = args.tmpdir.resolve()
    if any(str(args.tmpdir) == root or str(args.tmpdir).startswith(root + "/") for root in SYSTEM_TEMP):
        raise SystemExit(f"--tmpdir {args.tmpdir}: under the system temp directory (Overtoad directive, 2026-10-26)")
    args.tmpdir.mkdir(parents=True, exist_ok=True)
    for cache in ("util/__pycache__", "tests/__pycache__"):
        shutil.rmtree(args.worktree / cache, ignore_errors=True)
    carriers = sorted({rel for rel, _, _, _, _ in MUTANTS})
    before = {rel: sha256(args.worktree / rel) for rel in carriers}
    for rel in carriers:
        print(f"carrier  {before[rel][:16]}  {rel}")
    survived = 0
    for rel, old, new, test, every in MUTANTS:
        path = args.worktree / rel
        original = path.read_bytes()
        text = original.decode("utf-8")
        count = text.count(old)
        if count == 0 or (count != 1 and not every):
            print(f"BAD      {rel}: the mutation's text occurs {count} times")
            survived += 1
            continue
        try:
            path.write_bytes((text.replace(old, new) if every else text.replace(old, new, 1)).encode("utf-8"))
            proc = run_test(args, test)
        finally:
            path.write_bytes(original)
        if sha256(path) != before[rel]:
            raise SystemExit(f"{path} was not restored")
        killed, how = verdict(proc, test)
        survived += not killed
        scope = f" (all {count})" if every else ""
        print(f"{'KILLED  ' if killed else 'SURVIVED'} {rel}{scope} -> {test or 'collection'} (rc {proc.returncode}, {how})")
        if not killed:
            print("\n".join(f"    | {line}" for line in (proc.stdout + proc.stderr).splitlines()[-15:]))
    after = {rel: sha256(args.worktree / rel) for rel in carriers}
    if after != before:
        raise SystemExit(f"carriers changed: {sorted(rel for rel in carriers if after[rel] != before[rel])}")
    control = run_test(args, "")
    summary = next((line for line in reversed(control.stdout.splitlines()) if " passed" in line or " failed" in line), "no summary line")
    print(f"{len(MUTANTS) - survived} of {len(MUTANTS)} mutants killed; every carrier restored (sha256); unmutated {SUITE}: rc {control.returncode} ({summary})")
    return 1 if survived or control.returncode else 0


if __name__ == "__main__":
    raise SystemExit(main())
