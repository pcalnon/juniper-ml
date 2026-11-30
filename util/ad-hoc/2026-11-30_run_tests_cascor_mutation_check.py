#!/usr/bin/env python3
"""
Mutation check for juniper-cascor's run_tests spec: each mutant must make the test that pins it fail.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_cascor_worker_mutation_check.py and
         util/ad-hoc/2026-11-28_run_tests_conversion_mutation_check.py (the models)

Why this exists
---------------
juniper-cascor's new src/tests/unit/test_run_tests.py pins what is that repo's own: the lanes its six workflows give,
the engine pin, the version guard, the removal of JUNIPER_CASCOR_LOG_DIR, the docs. A test that passes whatever the
code says pins nothing, so each invariant is broken once here, in place, and the test that should catch it must fail:

- the pins: dependency-docs' juniper-ci-tools range in ci.yml, the [test] extra's entry, [all]'s self-reference to
  [test], and a sub-package extra that starts carrying the engine (the exclusion of the package jobs must not be
  vacuous);
- the spec: ENGINE_REQUIREMENT, strip_suffix, the OPT_IN entry, each workflow list, the packages group, the version
  guard, the fallback's exit code, UNSET_ENV, main()'s removal and the __main__ block's use of main();
- the workflows as the spec must read them: unit-tests' marker expression, conformance's torch pin expansion, golden's
  single process, scheduled-tests.yml staying off pull requests;
- the docs: the engine's name and an alias in docs/REFERENCE.md, the runner and its range in AGENTS.md, a lane in the
  --help epilog, and the engine range three of the hand-install guides state (a stale one, another, and none).

Each mutant replaces exactly one occurrence of a string, runs the one test that pins it with pytest (as CI's
unit-tests job runs the file, with its marker expression), and restores the file byte for byte, checked by sha256,
whatever happens. A mutant counts as killed only when pytest exits 1 AND the expected test is reported FAILED,
SUBFAILED or ERROR (for a mutant that breaks loading the script, the file's collection ERROR): a different failure is
a mis-aimed check, not a kill. The whole unmutated file must pass before and after, and every carrier's sha256 is
recorded first and checked last. Exit 0 when every mutant is killed and both controls pass.

Writes nothing under the system temp directory; the only files it writes are the carriers, each restored.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_mutation_check.py --wt CASCOR_WORKTREE --python VENV_PYTHON \
        [--drop-env NAME ...]
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess  # nosec B404 - the repo's own test runner, fixed argv
from pathlib import Path

SUITE = "src/tests/unit/test_run_tests.py"
CI = ".github/workflows/ci.yml"
RUNNER = "util/run_tests.py"
ENGINE = "juniper-ci-tools>=0.10.1,<0.12.0"
OLD = "juniper-ci-tools>=0.9.0,<0.10.0"
DEPDOCS = f'pip install "{ENGINE}"\n\n      - name: Generate Dependency Documentation'
SECURITY_ENTRY = '    "security": "needs the gitleaks binary on PATH (or GITLEAKS_BIN): GITLEAKS_PARITY_REQUIRED makes its skip a failure",\n'
AGENTS_LINES = "python3 util/run_tests.py                            # CI's own test commands, any subset (docs/REFERENCE.md § Running Tests Locally)\npython3 util/run_tests.py --list all optional        # Every lane and its commands; runs nothing\n"

NO_OTHER_ENGINE = "EngineTest::test_no_job_that_installs_this_checkouts_test_extra_installs_another_engine"
EXTRA = "EngineTest::test_the_test_extra_asks_for_the_engine_and_all_takes_it"
EVERY_JOB = "RealWorkflowsTest::test_every_job_that_runs_pytest_is_a_lane_and_only_those"
ALL = "RealWorkflowsTest::test_all_is_the_lanes_a_pull_request_gates_on"
LOG_DIR = "EngineTest::test_the_script_removes_juniper_cascor_log_dir_before_the_engine_starts"
OUTSIDE = "EngineTest::test_an_engine_outside_the_range_is_refused_with_exit_3"
WITHOUT = "EngineTest::test_without_the_engine_the_script_says_how_to_install_it_and_exits_3"
WS6 = "RealWorkflowsTest::test_the_ws6_gates_run_serially_on_the_torch_their_workflow_pins"
LANES_DOCUMENTED = "DocsTest::test_every_lane_and_group_is_documented_in_the_reference_and_the_help"
AGENTS_TEST = "DocsTest::test_agents_md_points_at_the_runner_and_its_engine"
RANGES = "DocsTest::test_every_stated_engine_range_is_the_specs"

# (file, old text, new text, the test that must fail). A test of "" means: the mutant breaks loading util/run_tests.py,
# so the whole file must fail to collect (the whole file is run, and the kill is its collection ERROR).
MUTANTS = [
    (CI, DEPDOCS, DEPDOCS.replace(ENGINE, OLD), NO_OTHER_ENGINE),
    ("pyproject.toml", f'    "{ENGINE}",\n', "", EXTRA),
    ("pyproject.toml", '"juniper-cascor[ml,api,observability,test,debug,juniper-data]"', '"juniper-cascor[ml,api,observability,debug,juniper-data]"', EXTRA),
    ("juniper-cascor-protocol/pyproject.toml", '    "pytest-cov>=5.0",\n]', f'    "pytest-cov>=5.0",\n    "{ENGINE}",\n]', NO_OTHER_ENGINE),
    (RUNNER, f'ENGINE_REQUIREMENT = "{ENGINE}"', 'ENGINE_REQUIREMENT = "juniper-ci-tools>=0.11.0,<0.12.0"', ""),
    (RUNNER, 'strip_suffix="-tests",', 'strip_suffix="",', "RealWorkflowsTest::test_every_alias_names_its_lane"),
    (RUNNER, SECURITY_ENTRY, "", ALL),
    (RUNNER, 'PACKAGE_WORKFLOWS = ("ci-cascor-model.yml", "ci-protocol.yml")', 'PACKAGE_WORKFLOWS = ("ci-cascor-model.yml",)', EVERY_JOB),
    (RUNNER, '"golden-regression.yml", "scheduled-tests.yml")', '"scheduled-tests.yml")', EVERY_JOB),
    (RUNNER, 'groups=("packages",)),', "groups=()),", "RealWorkflowsTest::test_each_package_lane_runs_in_its_directory_then_gates_per_file"),
    (RUNNER, "if not _release(_FLOOR) <= _release(_ENGINE) < _release(_CEILING):", "if False:", OUTSIDE),
    (RUNNER, "return SystemExit(3)", "return SystemExit(1)", WITHOUT),
    (RUNNER, 'UNSET_ENV = ("JUNIPER_CASCOR_LOG_DIR",)', 'UNSET_ENV = ("JUNIPER_CASCOR_LOG_DIRS",)', LOG_DIR),
    (RUNNER, "    for name in UNSET_ENV:\n        os.environ.pop(name, None)\n", "", LOG_DIR),
    (RUNNER, "    raise SystemExit(main())", "    raise SystemExit(rt.main(SPEC))", LOG_DIR),
    (CI, '-m "unit and not slow" \\', '-m "not slow" \\', "RealWorkflowsTest::test_unit_tests_runs_pytest_on_src_tests_unit_then_the_floor"),
    (".github/workflows/conformance.yml", 'pip install "torch==${TORCH_CONFORMANCE_VERSION}"', 'pip install "torch==${TORCH_CONFORMANCE_PIN}"', WS6),
    (".github/workflows/golden-regression.yml", '  CASCOR_NUM_PROCESSES: "1"', '  CASCOR_NUM_PROCESSES: "2"', WS6),
    (".github/workflows/scheduled-tests.yml", "  workflow_dispatch:\n    inputs:", "  pull_request:\n  workflow_dispatch:\n    inputs:", "RealWorkflowsTest::test_the_scheduled_lanes_are_optional_because_no_pull_request_runs_their_workflow"),
    ("docs/REFERENCE.md", "the shared engine, `juniper_ci_tools.run_tests` (", "the shared engine (", "DocsTest::test_the_section_names_the_engine_its_install_and_what_differs_locally"),
    ("docs/REFERENCE.md", "`slow-unit-tests` (`slow-unit`)", "`slow-unit-tests` (slow-unit)", LANES_DOCUMENTED),
    ("AGENTS.md", AGENTS_LINES, "", AGENTS_TEST),
    ("AGENTS.md", f"# Its engine is {ENGINE} (the [test] extra)", "# Its engine is juniper-ci-tools (the [test] extra)", AGENTS_TEST),
    (RUNNER, "                            its skip a failure; slow-unit-tests, slow-integration-tests,", "                            its skip a failure; slow-unit-tests, slow-integration,", LANES_DOCUMENTED),
    ("docs/testing/ENVIRONMENT_SETUP.md", f"pytest-xdist '{ENGINE}'\n```", "pytest-xdist 'juniper-ci-tools>=0.10.0,<0.11.0'\n```", RANGES),
    ("docs/ci_cd/ENVIRONMENT_SETUP.md", f"RUN pip install pytest pytest-cov pytest-timeout pytest-xdist '{ENGINE}'", "RUN pip install pytest pytest-cov pytest-timeout pytest-xdist 'juniper-ci-tools>=0.9.0,<0.10.0'", RANGES),
    ("docs/install/ENVIRONMENT_SETUP.md", f"pip install pytest pytest-cov '{ENGINE}'", "pip install pytest pytest-cov", RANGES),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_test(args: argparse.Namespace, env: dict[str, str], test: str) -> subprocess.CompletedProcess:
    target = SUITE + (f"::{test}" if test else "")
    argv = [args.python, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:warnings", "-q", "-rfE", "--tb=line", "-m", "unit and not slow", target]
    return subprocess.run(argv, cwd=args.wt, capture_output=True, text=True, timeout=900, check=False, env=env)  # nosec B603


def reported(proc: subprocess.CompletedProcess, test: str) -> bool:
    """The expected test, or for a load-breaking mutant the suite file, is reported FAILED, SUBFAILED or ERROR."""
    name = test.rsplit("::", 1)[-1] if test else SUITE
    lines = proc.stdout.splitlines()
    return any(line.startswith(("FAILED", "SUBFAILED", "ERROR")) and name in line for line in lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wt", required=True, type=Path, help="the juniper-cascor worktree")
    parser.add_argument("--python", required=True, help="an interpreter with the [all] extra's test needs and juniper-ci-tools 0.10.1")
    parser.add_argument("--drop-env", nargs="*", default=["JUNIPER_CASCOR_LOG_DIR"], help="variables removed from every child")
    args = parser.parse_args()
    env = {key: value for key, value in os.environ.items() if key not in set(args.drop_env)}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    carriers = sorted({args.wt / rel for rel, _old, _new, _test in MUTANTS})
    before = {path: sha256(path) for path in carriers}
    control_before = run_test(args, env, "").returncode
    print(f"control (unmutated {SUITE}) before: rc {control_before}")
    survived = 0
    for rel, old, new, test in MUTANTS:
        path = args.wt / rel
        original = path.read_bytes()
        digest = hashlib.sha256(original).hexdigest()
        text = original.decode("utf-8")
        if text.count(old) != 1:
            print(f"BAD      {rel}: the mutation's text occurs {text.count(old)} times")
            survived += 1
            continue
        try:
            path.write_bytes(text.replace(old, new).encode("utf-8"))
            # A load-breaking mutant runs the whole file: a node id inside a module that cannot import is "not found"
            # (exit 4), which says nothing; the file's own collection ERROR is the kill.
            proc = run_test(args, env, test)
        finally:
            path.write_bytes(original)
        if sha256(path) != digest:
            raise SystemExit(f"{path} was not restored")
        killed = proc.returncode == 1 and reported(proc, test)
        verdict = "KILLED  " if killed else ("SURVIVED" if proc.returncode == 0 else "BAD     ")
        survived += not killed
        print(f"{verdict} {rel} -> {test or SUITE + ' (collection)'} (rc {proc.returncode})")
    control_after = run_test(args, env, "").returncode
    changed = [str(path) for path in carriers if sha256(path) != before[path]]
    print(f"control after: rc {control_after}; carriers restored: {'all ' + str(len(carriers)) if not changed else 'NOT ' + ', '.join(changed)}")
    print(f"{len(MUTANTS) - survived} of {len(MUTANTS)} mutants killed")
    return 1 if survived or control_before or control_after or changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
