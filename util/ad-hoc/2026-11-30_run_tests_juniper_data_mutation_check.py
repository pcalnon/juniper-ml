#!/usr/bin/env python3
"""
Mutation check for juniper-data's run_tests thin spec: each mutant must make the test that pins it fail.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-data on 0.10.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_cascor_client_mutation_check.py (the same check for juniper-cascor-client,
         which this one is modeled on); util/ad-hoc/2026-11-28_run_tests_conversion_mutation_check.py (the first)

Why this exists
---------------
juniper-data's juniper_data/tests/unit/test_run_tests.py pins only what is the repo's own: the lanes its workflows give,
the engine pin, the version guard, the docs. A test that passes whatever the code says pins nothing, so each invariant is
broken once here, in place, and the test that should catch it must fail:

- the per-file gate's and dependency-docs' juniper-ci-tools range in ci.yml, the [test] extra's entry, and the
  [all] extra's self-reference to [test] and one job's .[all] install (the pins, and every pytest job getting them);
- ENGINE_REQUIREMENT, strip_suffix, the OPT_IN table, the fallback's exit code and the version guard's two bounds
  (the spec);
- unit-tests' pytest on juniper_data/tests/unit, slow-tests' if: and its report-only exit-5 block (the workflows);
- three facts docs/REFERENCE.md must state, and AGENTS.md's pointer.

Each mutant replaces exactly one occurrence of a string, runs one test with pytest (as the repo's CI runs it), and
restores the file byte for byte, checked by sha256, whatever happens. A mutant is killed only when pytest exits 1
(tests failed, not a collection or usage error) and names that test in a FAILED, SUBFAILED or ERROR line. Every
carrier's sha256 is recorded first and re-checked last. The unmutated suite must pass afterwards, whole. Exit 0 when
every mutant is killed and the control passes.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_juniper_data_mutation_check.py --worktree JD_WORKTREE \
        --python VENV_PYTHON --tmpdir DIR

``--python`` is an interpreter with the repo's [all] extra installed and juniper-ci-tools 0.10.1; ``--tmpdir`` is the
children's TMPDIR, which must not be under the system temp directory. Writes nothing else.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess  # nosec B404 - the repo's own test runner, fixed argv
from pathlib import Path

CI = ".github/workflows/ci.yml"
SPEC = "util/run_tests.py"
SUITE = "juniper_data/tests/unit/test_run_tests.py"
REF = "docs/REFERENCE.md"
PIN = ">=0.10.1,<0.12.0"
OLD = ">=0.9.0,<0.10.0"
GATE = f'pip install "juniper-ci-tools{PIN}"\n          juniper-coverage-gap-map'
DEPDOCS = f'pip install "juniper-ci-tools{PIN}"\n\n      - name: Generate Dependency Documentation'
UNIT_PYTEST = '-m "unit and not slow" \\\n            juniper_data/tests/unit \\\n'
SLOW_IF = "if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'\n\n    steps:\n      - name: Checkout Code\n        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1\n\n      - name: Set up Python\n        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0\n        with:\n          python-version: \"3.14\""
SLOW_BLOCK = '            echo "::error title=Slow Tests::pytest selected no test marked slow (exit 5). A lane that runs nothing must not pass."\n          fi'
INTEGRATION_INSTALL = '          pip install ".[all]"\n\n      - name: Create required directories\n        run: |\n          mkdir -p reports/junit\n'
OPT_IN_ENTRY = '    "security": "needs the gitleaks binary on PATH (or GITLEAKS_BIN): GITLEAKS_PARITY_REQUIRED makes its skip a failure",\n'
GUARD = "if not _release(_FLOOR) <= _release(getattr(rt, \"ENGINE_VERSION\", \"\")) < _release(_CEILING):"
NO_ENGINE = "EngineTest::test_no_job_that_installs_the_test_extra_installs_another_engine"
EXTRA = "EngineTest::test_the_test_extra_asks_for_the_engine_and_every_job_that_runs_pytest_installs_it"
OUT_OF_RANGE = "EngineTest::test_with_an_engine_outside_the_range_the_script_says_so_and_exits_3"
SECTION_FACTS = "DocsTest::test_the_section_names_the_engine_and_its_install"
SYSTEM_TEMP = ("/tmp", "/var/tmp", "/private/tmp", "/private/var/tmp", "/var/folders", "/private/var/folders")  # tmp-path-literal: allow

# (file, the one occurrence to replace, its replacement, the test that must fail)
MUTANTS = [
    (CI, GATE, GATE.replace(PIN, OLD), NO_ENGINE),
    (CI, DEPDOCS, DEPDOCS.replace(PIN, OLD), NO_ENGINE),
    (CI, GATE, GATE.replace(PIN, OLD), "RealWorkflowsTest::test_unit_tests_runs_pytest_on_this_directory_then_the_floor_then_the_per_file_gate"),
    ("pyproject.toml", f'    "juniper-ci-tools{PIN}",\n', "", EXTRA),
    ("pyproject.toml", '"juniper-data[api,arc-agi,equities,mnist,observability,dev,test]"', '"juniper-data[api,arc-agi,equities,mnist,observability,dev]"', EXTRA),
    (CI, INTEGRATION_INSTALL, INTEGRATION_INSTALL.replace(".[all]", ".[api]"), EXTRA),
    (SPEC, f'ENGINE_REQUIREMENT = "juniper-ci-tools{PIN}"', 'ENGINE_REQUIREMENT = "juniper-ci-tools>=0.10.1,<0.13.0"', EXTRA),
    (SPEC, 'strip_suffix="-tests",', 'strip_suffix="",', "RealWorkflowsTest::test_every_alias_names_its_lane"),
    (SPEC, OPT_IN_ENTRY, "", "RealWorkflowsTest::test_all_is_the_lanes_the_test_extra_can_run"),
    (SPEC, "raise SystemExit(3)  # the engine's EXIT_UNAVAILABLE", "raise SystemExit(1)  # the engine's EXIT_UNAVAILABLE", "EngineTest::test_without_the_engine_the_script_says_how_to_install_it_and_exits_3"),
    (SPEC, GUARD, "if False:", OUT_OF_RANGE),
    (SPEC, GUARD, GUARD.replace(") < _release(_CEILING)", ") <= _release(_CEILING)"), OUT_OF_RANGE),
    (CI, UNIT_PYTEST, UNIT_PYTEST.replace("juniper_data/tests/unit \\", "juniper_data/tests/unit/test_split.py \\"), "RealWorkflowsTest::test_unit_tests_runs_pytest_on_this_directory_then_the_floor_then_the_per_file_gate"),
    (CI, SLOW_IF, SLOW_IF.replace("if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'", "if: github.event_name != 'repository_dispatch'"), "RealWorkflowsTest::test_all_is_the_lanes_the_test_extra_can_run"),
    (CI, SLOW_BLOCK, '            exit 0\n          fi', "RealWorkflowsTest::test_no_lane_accepts_exit_5_as_no_workflow_does"),
    (REF, "a thin spec over the shared engine, `juniper_ci_tools.run_tests` (", "a thin spec over the shared engine (", SECTION_FACTS),
    (REF, f"The extra carries `juniper-ci-tools{PIN}`", f"The extra carries `juniper-ci-tools{OLD}`", SECTION_FACTS),
    (REF, "| `slow-tests` (`slow`) |", "| `slow-tests` |", "DocsTest::test_every_lane_and_group_is_documented_in_the_reference_and_the_help"),
    ("AGENTS.md", "python3 util/run_tests.py\n", "python3 util/run_all.py\n", "DocsTest::test_agents_md_points_at_the_runner"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_test(args: argparse.Namespace, test: str) -> subprocess.CompletedProcess:
    target = f"{SUITE}::{test}" if test else SUITE
    argv = [args.python, "-m", "pytest", "-p", "no:cacheprovider", target]  # the repo's addopts carry -q and -ra
    env = {**os.environ, "TMPDIR": str(args.tmpdir)}
    return subprocess.run(argv, cwd=args.worktree, capture_output=True, text=True, timeout=600, check=False, env=env)  # nosec B603


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--worktree", required=True, type=Path, help="the juniper-data worktree that holds the spec")
    parser.add_argument("--python", required=True, help="an interpreter with the repo's [all] extra and juniper-ci-tools 0.10.1")
    parser.add_argument("--tmpdir", required=True, type=Path, help="the children's TMPDIR (never under the system temp directory)")
    args = parser.parse_args()
    args.worktree = args.worktree.resolve()
    args.tmpdir = args.tmpdir.resolve()
    if any(str(args.tmpdir) == root or str(args.tmpdir).startswith(root + "/") for root in SYSTEM_TEMP):
        raise SystemExit(f"--tmpdir {args.tmpdir}: under the system temp directory (Overtoad directive, 2026-10-26)")
    args.tmpdir.mkdir(parents=True, exist_ok=True)
    carriers = sorted({rel for rel, _, _, _ in MUTANTS})
    before = {rel: sha256(args.worktree / rel) for rel in carriers}
    for rel in carriers:
        print(f"carrier  {before[rel][:16]}  {rel}")
    survived = 0
    for rel, old, new, test in MUTANTS:
        path = args.worktree / rel
        original = path.read_bytes()
        text = original.decode("utf-8")
        if text.count(old) != 1:
            print(f"BAD      {rel}: the mutation's text occurs {text.count(old)} times")
            survived += 1
            continue
        try:
            path.write_bytes(text.replace(old, new).encode("utf-8"))
            proc = run_test(args, test)
        finally:
            path.write_bytes(original)
        if sha256(path) != before[rel]:
            raise SystemExit(f"{path} was not restored")
        failed_lines = [line for line in proc.stdout.splitlines() if line.startswith(("FAILED", "ERROR", "SUBFAILED")) and test.split("::")[-1] in line]  # SUBFAILED: pytest 9's subTest
        killed = proc.returncode == 1 and bool(failed_lines)
        survived += not killed
        print(f"{'KILLED  ' if killed else 'SURVIVED'} {rel} -> {test} (rc {proc.returncode}{', ' + failed_lines[0].split(' ', 1)[0] if failed_lines else ', the test is not named as failed'})")
        if not killed:
            print("\n".join(f"    | {line}" for line in proc.stdout.splitlines()[-15:]))
    after = {rel: sha256(args.worktree / rel) for rel in carriers}
    if after != before:
        raise SystemExit(f"carriers changed: {sorted(rel for rel in carriers if after[rel] != before[rel])}")
    control = run_test(args, "")
    summary = next((line for line in reversed(control.stdout.splitlines()) if " passed" in line or " failed" in line), "no summary line")
    print(f"{len(MUTANTS) - survived} of {len(MUTANTS)} mutants killed; every carrier restored (sha256); unmutated {SUITE}: rc {control.returncode} ({summary})")
    return 1 if survived or control.returncode else 0


if __name__ == "__main__":
    raise SystemExit(main())
