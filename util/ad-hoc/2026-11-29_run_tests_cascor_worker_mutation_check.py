#!/usr/bin/env python3
"""
Mutation check for juniper-cascor-worker's run_tests spec: each mutant must make the test that pins it fail.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests rollout, step 5.2 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_run_tests_conversion_mutation_check.py (the model: data-client's and recurrence's
         conversions)

Why this exists
---------------
juniper-cascor-worker's new tests/test_run_tests.py pins what is that repo's own: the lanes its workflows give, the
engine pin, the docs. A test that passes whatever the code says pins nothing, so each invariant is broken once here,
in place, and the test that should catch it must fail:

- the pins: the per-file gate's and dependency-docs' juniper-ci-tools range in ci.yml, the [test] extra's entry, and
  the range util/run_coverage.bash prints as its install hint;
- ENGINE_REQUIREMENT, strip_suffix and the OPT_IN key in util/run_tests.py;
- a fact docs/REFERENCE.md must state (the engine's name), and ci.yml's exit-5 rule, which the integration lane must
  read as CI does.

Each mutant replaces exactly one occurrence of a string, runs the one test that pins it with pytest (as CI's
unit-tests job runs the file), and restores the file byte for byte, checked by sha256, whatever happens. A mutant
counts as killed only when pytest exits 1 (a test failed or errored): any other code (4: no such test, 5: none
collected) is a broken check, not a kill. The whole unmutated file must pass before and after. Every carrier's sha256
is recorded first and checked last. Exit 0 when every mutant is killed and both controls pass.

Writes nothing under the system temp directory; the only files it writes are the carriers, each restored.

Usage:
    python3 util/ad-hoc/2026-11-29_run_tests_cascor_worker_mutation_check.py --wt CASCOR_WORKER_WORKTREE \
        --python VENV_PYTHON
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess  # nosec B404 - the repo's own test runner, fixed argv
from pathlib import Path

CI = ".github/workflows/ci.yml"
GATE = 'pip install "juniper-ci-tools>=0.10.0,<0.11.0"\n          juniper-coverage-gap-map'
DEPDOCS = 'pip install "juniper-ci-tools>=0.10.0,<0.11.0"\n\n      - name: Generate Dependency Documentation'
HINT = 'Install it with: pip install \\"juniper-ci-tools>=0.10.0,<0.11.0\\""'
NO_OTHER_ENGINE = "EngineTest::test_no_job_that_installs_the_test_extra_installs_another_engine"

# (file, old text, new text, the test that must fail)
MUTANTS = [
    (CI, GATE, GATE.replace(">=0.10.0,<0.11.0", ">=0.9.0,<0.10.0"), NO_OTHER_ENGINE),
    (CI, DEPDOCS, DEPDOCS.replace(">=0.10.0,<0.11.0", ">=0.9.0,<0.10.0"), NO_OTHER_ENGINE),
    ("pyproject.toml", '    "juniper-ci-tools>=0.10.0,<0.11.0",\n', "", "EngineTest::test_the_test_extra_asks_for_the_engine"),
    ("util/run_coverage.bash", HINT, HINT.replace(">=0.10.0,<0.11.0", ">=0.9.0,<0.10.0"), "EngineTest::test_the_documented_per_file_gate_range_is_the_engines"),
    ("util/run_tests.py", 'ENGINE_REQUIREMENT = "juniper-ci-tools>=0.10.0,<0.11.0"', 'ENGINE_REQUIREMENT = "juniper-ci-tools>=0.11.0,<0.12.0"', "EngineTest::test_the_installed_engine_is_in_the_specs_range"),
    ("util/run_tests.py", 'strip_suffix="-tests",', 'strip_suffix="",', "RealWorkflowsTest::test_every_alias_names_its_lane"),
    ("util/run_tests.py", '    "security": "needs the gitleaks binary', '    "security-x": "needs the gitleaks binary', "RealWorkflowsTest::test_all_is_the_lanes_the_test_extra_can_run"),
    ("docs/REFERENCE.md", "a thin spec over the shared engine, `juniper_ci_tools.run_tests`", "a thin spec over the shared engine", "DocsTest::test_the_section_names_the_engine_and_its_install"),
    (CI, 'if [ "$rc" = "5" ]; then', 'if [ "$rc" = "4" ]; then', "RealWorkflowsTest::test_each_integration_lane_accepts_the_exit_codes_its_workflow_does"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_test(args: argparse.Namespace, test: str) -> int:
    target = "tests/test_run_tests.py" + (f"::{test}" if test else "")
    argv = [args.python, "-m", "pytest", "-q", "-p", "no:cacheprovider", target]
    return subprocess.run(argv, cwd=args.wt, capture_output=True, text=True, timeout=600, check=False).returncode  # nosec B603


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wt", required=True, type=Path, help="the juniper-cascor-worker worktree")
    parser.add_argument("--python", required=True, help="an interpreter with the [test] extra and juniper-ci-tools 0.10")
    args = parser.parse_args()
    carriers = sorted({args.wt / rel for rel, _old, _new, _test in MUTANTS})
    before = {path: sha256(path) for path in carriers}
    control_before = run_test(args, "")
    print(f"control (unmutated tests/test_run_tests.py) before: rc {control_before}")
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
            rc = run_test(args, test)
        finally:
            path.write_bytes(original)
        if sha256(path) != digest:
            raise SystemExit(f"{path} was not restored")
        verdict = "KILLED  " if rc == 1 else ("SURVIVED" if rc == 0 else "BAD     ")
        survived += rc != 1
        print(f"{verdict} {rel} -> {test} (rc {rc})")
    control_after = run_test(args, "")
    changed = [str(path) for path in carriers if sha256(path) != before[path]]
    print(f"control after: rc {control_after}; carriers restored: {'all ' + str(len(carriers)) if not changed else 'NOT ' + ', '.join(changed)}")
    print(f"{len(MUTANTS) - survived} of {len(MUTANTS)} mutants killed")
    return 1 if survived or control_before or control_after or changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
