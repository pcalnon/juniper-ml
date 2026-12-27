<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-ci-tools` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.11.1] - 2026-12-27

### Fixed

- **`--advisory` no longer lets a lost test through.** 0.11.0 made `Allow-Test-Loss` the only waiver for a lost test
  and left a second way past the screen: `juniper-symbol-loss-check --advisory` exited `0` on every failing finding, a
  lost test included, and every consumer workflow passes `--advisory` when a pull request carries the
  `allow-symbol-loss` label. A run that still reports a lost test now exits `1` under `--advisory` and prints
  `NOT DOWNGRADED`, with `--json` too; the report's fields are unchanged. A pull request that relies on the label for a deleted or replaced
  test will fail once its CI installs this release. Every other finding stays WARN-only under `--advisory`, including
  a lost helper or fake in a test file, and so does a run whose lost tests an `Allow-Test-Loss` trailer waived.
- **The sdist carries the test suite's helpers.** setuptools puts `tests/test*.py` in an sdist by default and nothing
  else from `tests/`, and the package had no `MANIFEST.in`. 0.11.0's sdist therefore shipped 23 test modules without
  `tests/conftest.py` (their fixtures), `tests/_fs_fence.py` (imported by three of them) and `tests/__init__.py`, so
  the suite could not run from it. `MANIFEST.in` now includes every Python file under `tests/`, and the package's CI
  build job fails when the sdist lacks a tracked file under `tests/`. The wheel is unchanged: it holds
  `juniper_ci_tools` only, and no code in it differs from 0.11.0's.

## [0.11.0] - 2026-12-27

### Changed

- **`juniper-symbol-loss-check` refuses a waiver for a lost test.** An `Allow-Symbol-Loss` trailer naming a `LOST` test
  waives nothing: the finding stays `FAIL`, carries `waiver_refused`, and the human report prints a `REFUSED` line. A
  pull request that today lands a deleted or replaced test under `Allow-Symbol-Loss` will fail once its CI installs
  this release. The owner ruled on 2026-12-26 that a test is never deleted or replaced under a waiver, after
  juniper-cascor#837 did so with a trailer on an empty commit.
  - A test is a `test*` function or method, or a class named `Test*` / `*Test` / `*Tests` / `*TestCase`, in a file
    named `test_*.py` / `*_test.py` or under a `tests` / `test` directory (`is_test_symbol`).
  - Unchanged: a helper, fixture or fake in a test file, a `test*` name outside a test file, and `WEAKENED` or
    `DUPLICATED` findings on a test keep `Allow-Symbol-Loss`. So does a test that was only renamed, which the finding
    now records as `renamed_to`: the same body, apart from its own name, under a new test name in the same file.

### Added

- **`Allow-Test-Loss: <qualified.symbol>[, ...]`, the only waiver for a lost test.** It waives `LOST` test symbols and
  nothing else, takes the same exact names as `Allow-Symbol-Loss`, and rejects `*`. It is for a removal the owner has
  explicitly approved. The report's `stats` gain `waived_test_symbols`, `lost_tests` and `test_waivers_refused`, and a
  failing human report says how many findings are lost tests and what to do about them.

- **`run_tests.RepoSpec.lane_python`: a lane can run under its own interpreter.** Lane name -> interpreter path, a
  relative one resolved against the primary checkout. That interpreter answers the lane's preflight and runs its
  commands, its `bin/` goes first on the lane's `PATH`, the header names it and `summary.json` records it under
  `lane_python`; the other lanes keep the default one. `--python` still names the interpreter for every lane. A path
  that is missing or does not run as Python leaves the lane on the default interpreter, with a note; a name no lane has
  is a usage error. For a lane whose CI job installs what the shared interpreter cannot hold: juniper-ml's
  observability lane, which needs sentry-sdk 3.x.

### Notes

- **Tests only: the nine "no repo root above the fixture" cases pass wherever `TMPDIR` is.** On a Juniper host
  `TMPDIR` is a checkout's `tmp/`, so the walk climbed out of the fixture and found the checkout. The cases in
  `tests/test_lint_agents_md_header.py`, `tests/test_lint_agents_md_version.py` and `tests/test_lint_workflow_paths.py`
  now run inside `tests/_fs_fence.py`'s `fenced()`, which hides every path outside the fixture. The package is
  unchanged.
- **README: which installed copy `juniper-env-drift-check` compares, and how it folds a distribution name**
  (juniper-ml#2844 and #2856, carried by the flood-4 docs carrier). The lowest copy is kept, in either path order,
  ordered by PEP 440 (`0.9.0` below `0.10.0`, `1.0.0a1` below `1.0.0`, `1.0.0.post1` above it); a floor, a lock pin
  and an installed `Name` are folded with PEP 503 (`Juniper_Data`, `JUNIPER.DATA` and `juniper-data` are one
  project). Documentation only; the code is unchanged.

## [0.10.1] - 2026-11-30

### Fixed

`juniper_ci_tools.run_tests`: the bug-class gaps of juniper-ml
`reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` (§ 1, the 0.10.1 list of § 4). No
`RepoSpec` field, public name or `__all__` entry is added; the new helpers are private.

- **G1: `exit_rule()` reads the initialized rc-capture**: `rc=0`; `CMD || rc=$?`; any number of
  `if [ "${rc}" -eq N ]; then ... fi` blocks; `exit "${rc}"`. It is CMD, accepting each N whose block
  exits 0; a block that only reports (its echo lines are dropped already) accepts nothing.
  juniper-data's `slow-tests` step is this shape, and 0.10.0 refused it, so every juniper-data
  `--list` and `--dry-run` exited 2. `CMD || rc=$?` with `rc` never set first stays refused, as
  does an `rc` set to anything but 0; the `CMD; rc=$?` shape is read as before.
- **G2: a lane directory inside a package is imported through its top-most package**, by pytest's
  prepend rule: walk up while the parent has an `__init__.py`, and register that package only when it
  is not registered already and its parent is the checkout or a directory the job installs. 0.10.0
  registered the directory itself (`juniper_data/tests/unit` as `unit`), so the preflight refused
  juniper-data's two gating lanes, juniper-cascor's `conformance` and `performance-smoke`, and
  juniper-canopy's `integration-tests` and `ui-tests`. A package at the checkout root
  (juniper-recurrence's `bench/`) is registered as before.
- **G4: a job that checks this repo out under a `path:`** (its `actions/checkout` step names no other
  `repository:`) has the working directories under that path read from the checkout root.
  juniper-harcot's `contract-tests` job checks itself out as `juniper-harcot/` beside `juniper-ml/`, and
  0.10.0 refused its install of `.[test]`, so every harcot invocation exited 2. The sibling checkout
  stays 0.11.0's (`RepoSpec.siblings`).
- **G5a: a requirement that still names a variable is `unchecked`, never `ok`.** juniper-cascor-worker's
  `torch==${TORCH_VERSION}` (its step reads the Dockerfile) was checked by name alone, so any torch
  passed, and the install command printed the placeholder. The preflight now lists it as `unchecked`,
  naming the variable, the lane WARNs, and it is in no install command and no install hint. Supplying
  the value stays 0.11.0's (`RepoSpec.variables`).
- **G9: `pip install -r FILE` is read**, relative to the step's directory: its requirement lines, a
  nested `-r` (relative to the file naming it, each file once); every other option (`-c`, `-e`,
  `--index-url`, a line's `--hash`) is ignored. A file that is not there gives nothing: CI may write it
  in an earlier step. juniper-deploy's lanes now check `requirements-test.txt`, none of which 0.10.0
  checked.
- **G10: the engine never offers an install that would downgrade or remove it.** A requirement or an
  install hint naming juniper-ci-tools in a range of older releases only (or of none) is left out of the
  install command and of `Step.hints`. The preflight lists it as `pinned` and says the workflow pins a
  range with no run_tests engine (or one that excludes this engine) and to move the pin to the engine's
  minor range (`>=0.10.0,<0.11.0` for 0.10.x); a step whose program is missing says the same. 0.10.0
  offered juniper-deploy `pip install 'juniper-ci-tools>=0.9.0,<0.10.0'`, which removes the engine. A
  range above the engine (`>=0.11.0,<0.12.0` or `==0.11.2` under a 0.10.1 engine) is offered like any
  requirement, in the install command and the hints: installing it upgrades the engine. A range that
  admits older and newer releases but not the engine (a `!=` hole around it) is `pinned` too, since pip
  installs an older release when the index holds no newer one; its note says to install a newer release
  the range admits, not to move a pin that leaves this release out on purpose. The range check is the
  engine's own, exact on plain releases: a range or an engine version it cannot read is treated as
  before.
- **G11: an extra that names the package itself is expanded**, recursively and each extra once, with
  extra names normalized as pip does (`all = ["juniper-data[api,...,test]"]`). juniper-data's and
  juniper-cascor's `.[all]` lanes now check their `[test]` extras: 0.10.0 checked 5 and 9 of their
  requirements.
- **G12: a job whose `if:` runs it only on events no pull request has is optional**, with the reason
  "CI runs it only on <events>", and the unittest lane leaves its suites out, as it leaves out a
  scheduled workflow's. juniper-data's `slow-tests` (`schedule || workflow_dispatch`; its MNIST test
  downloads from the Hugging Face Hub) was in `all`.
- **G16: the test roots come from the lanes' directories**, not the literal `tests/`: a dotted
  selector (`juniper_data.tests.unit.test_api_app`), the refusal of a test file no lane runs, and
  `--changed`'s helper-module rule read `juniper_data/tests` as they read `tests/`. A file only an
  optional lane's directory holds gets the generic refusal, not "is not a suite any lane runs".
- **G17: a symlink to a package already registered is not a second package** (juniper-data's
  `src -> juniper_data`), so the preflight no longer reports `juniper_data, src` and `--changed` no
  longer reads `src/` as the lane's.
- **G18: a run that ran nothing names its cause**: `NO TESTS RAN (-k matched nothing)` with `-k`, and
  `NO TESTS RAN (no test matched the selection)` for a path or node narrowing without it. The exit code
  is 5 either way.
- **G19: inside double quotes, `$NAME` and `${{ env.NAME }}` take any value bash reads literally** (no
  `"`, `\`, `$`, backtick or newline), so `pip install "${CI_TOOLS_PIN}"` with
  `CI_TOOLS_PIN=juniper-ci-tools>=0.9.0,<0.10.0` is read. Outside quotes the plain-word rule stands.
- **G20: `step_lane()` reads its step as `job_lanes()` does**: the workflow's and the job's `env:`
  blocks are the lane's environment and the step's own block each command's, `${{ env.X }}` and `$X`
  are expanded (in its `deps` step too), and a step variable only CI can evaluate is refused by name.
  juniper-ml's `unittest` and `bash` lanes now run with ci.yml's `PYTHON_TEST_VERSION`, as in CI.
- **Deferred.** G16's log-file names: `_slug()` still strips only a `tests/` prefix, since no repo runs
  a unittest suite from another root and the change would rename log files without correcting a result.
  `unittest_lane()` still gives its suites no `env:` blocks: a suite the lane merges from several jobs
  would take one job's, and no repo's suites need one. G3, G6 to G8, G13 to G15, G21, G22, G4's siblings
  and G5b are the survey's 0.11.0 list.
- Its suite, `tests/test_run_tests.py`, has 114 tests (21 new; one assertion now expects the fixture's
  `<0.10.0` gate pin withheld from the step's hints) and passes on Python 3.11 and 3.14; `run_tests.py`
  measures 98.9% statement coverage (98.8% in 0.10.0). In the five converted repos (juniper-ml,
  juniper-recurrence, juniper-data-client, juniper-cascor-client, juniper-cascor-worker) every `--list`
  and `--help` case is unchanged, and the `--dry-run` cases change only by G20 (juniper-ml), G11
  (juniper-recurrence's `[test]` extra names its own `[observability]`) and G5a
  (juniper-cascor-worker): juniper-ml `util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_equivalence_explain.py`
  assigns every differing line to its fix. `util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_mutation_check.py`
  reverts each fix, and a few half-fixes, and the suite kills every mutant.

## [0.10.0] - 2026-11-26

### Added

- **`juniper_ci_tools.run_tests`: the engine behind every Juniper repo's `util/run_tests.py`.**
  Extracted from juniper-data-client's `util/run_tests.py` (juniper-data-client#273), the superset of
  the three per-repo copies (juniper-ml#2629, juniper-recurrence#240), as the Overtoad ruled on
  2026-11-26 (option A of juniper-ml
  `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`). It reads a
  repo's workflows on every run and runs any subset of its tests with CI's commands: process groups,
  timeouts, a parallel re-run of failures alone, `-k`, `--changed`, `--failed`, the child
  environment and the `TMPDIR` rule, `summary.json` (schema 1, which now records the engine's module
  and version) and the exit codes 0/1/2/3/5/130.
  - A repo declares a `RepoSpec` (project, lanes, opt-in table, alias suffix, docs pointer, help
    text, `EnvFlag` options) in a thin script that calls `main(SPEC)`.
  - Three lane strategies: `unittest_lane()`, `step_lane()` (juniper-ml's `unittest` and `bash`
    lanes) and `job_lanes()` (data-client's jobs by id; recurrence's and juniper-ml's by workflow,
    with `workflow_stem()`). `job_lanes(keep=...)` runs a named step that runs no test, such as
    ci-observability.yml's sentry-sdk 3.x check.
  - Behavior beyond the copies: a lane's directory may be declared (`directory="juniper-{name}"`);
    its test-file scan skips hidden, build and install directories; a bare test-file name two places
    share is refused until it is given by its path; `--changed` also picks the commands that run a
    changed file; a workflow whose `jobs:` is not a mapping is skipped instead of crashing the
    unittest lane; a unittest suite that ran nothing under `-k` is NO-TESTS on Python 3.11 too, whose
    unittest exits 0 where 3.12 and later exit 5.
  - The public API is `run_tests.__all__`; every other name is internal.
  - Measured against the three copies on their `main` trees: every `--dry-run` case is identical,
    and the `--list` cases differ only in the groups line, one optional lane's stated reason and
    four messages (juniper-ml `util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py`).
  - Its suite, `tests/test_run_tests.py` (93 tests), runs in-process on three fake checkouts, one per
    shape; the engine measures 98% statement coverage.

## [0.9.1] - 2026-10-10

### Fixed

- **`juniper-docs-additions-check` no longer reads a `#` comment inside a fenced code block as a
  heading.** The heading rule matched `^\s{0,3}#{1,6}\s` on every deleted and added line, so deleting
  `# then run the suite` from a ```` ```bash ```` block was reported as a `heading-deletion` FAIL on
  the required `Sequence Safety` check. Five of juniper-cascor#704's six findings were exactly this.
  The rule is now fence-aware, following CommonMark: `fenced_lines()` maps each side's file
  (BASE for deleted lines, HEAD for added ones) to the lines inside ```` ``` ```` / `~~~` fences. A
  fence closes only on the same character, at least as long and with no info string, so a longer
  outer fence can quote a shorter one; an unclosed fence runs to the end of the file. `Hunk` gains
  `old_start` / `new_start` from the hunk header, and `classify_file()` gains optional
  `base_fenced` / `head_fenced` maps. A hand-built `Hunk` without positions keeps the old
  pattern-only behavior. Two consequences:
  - A fenced `# ...` line added in the same hunk no longer passes for a retitle, so replacing a
    heading with a code block still FAILs.
  - The deletion-run rule is unchanged: a removed code block of five or more lines still FAILs.

  Pinned by six new tests and one extended test (`test_parse_hunks_splits_and_counts` now checks
  the positions). Six of those seven fail against 0.9.0. The seventh, a real heading after a closed
  fence, is the over-suppression guard and passes on both. Found by the 2026-10-08 Cursor
  flood-3 evaluation (juniper-ml
  `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4).

## [0.9.0] - 2026-09-09

### Fixed

- **`juniper-lint-workflow-paths` reported a missing script path whenever a job ran in a
  working directory** (juniper-ml#1836). Resolution was `repo_root / path` unconditionally, so
  every monorepo lane with a nested package was a false positive: juniper-recurrence's
  `ci-recurrence-model.yml` sets `working-directory: juniper-recurrence-model` and runs
  `pytest tests/test_readouts_mlp.py`, which exists at
  `juniper-recurrence-model/tests/test_readouts_mlp.py` — the lane was green while the lint
  disagreed. Paths are now resolved against the step's effective working directory, in GitHub's
  own precedence: step `working-directory`, then the job's `defaults.run.working-directory`, then
  the workflow's, then the repo root. A path is reported missing only when it exists at **neither**
  its working directory **nor** the repo root, which is deliberately permissive — paths also appear
  in strings that are not `run:` bodies, and a rename (the failure class this lint exists for)
  removes the file from both places.
- **The failure report now names both searched locations and warns against the wrong repair.** The
  old message led directly to prefixing the path in the workflow, which *breaks* the lane: the step
  already runs in that directory, so the prefix is applied twice.

### Added

- `extract_script_references()` and `ScriptReference` — a structured extractor that walks
  `jobs` → `steps` instead of flattening the YAML tree, so `working-directory` context survives.
  `extract_script_paths()` is unchanged and still returns bare path strings.
- `LintFinding.working_directory` — the directory a finding was resolved against, `""` when none
  applies. Additive with a default, so no existing consumer breaks.

## [0.8.0] - 2026-08-08

### Added

- Two sequence-safety ref-diff screens migrated from the two hand-copied inline
  `util/sequence_safety/` trees (juniper-ml + juniper-cascor) into this package as
  the single, PyPI-distributed source of truth (Wave 0 of the sequence-safety
  ecosystem rollout, plan
  `notes/JUNIPER_2026-08-07_JUNIPER-ECOSYSTEM_SEQUENCE-SAFETY-ROLLOUT-PLAN.md`):
  - `juniper_ci_tools.symbol_loss_check` + `juniper-symbol-loss-check` console
    script — AST symbol-loss screen (gate G1 / G3): FAIL on a silently deleted
    (LOST), gutted-past-threshold (WEAKENED), or duplicated (DUPLICATED)
    def/class/method (or bash function) between BASE and HEAD, with
    qualified-name / body-similarity relocation downgrade, the
    `@property`/`@x.setter` accessor-pair guard (`_accessor_suffix`), and an
    `Allow-Symbol-Loss:` commit-trailer waiver (a `*` wildcard is rejected).
  - `juniper_ci_tools.docs_additions_check` + `juniper-docs-additions-check`
    console script — markdown deletion-magnitude screen (gate G2 / G3): FAIL on a
    deleted heading or a run of `>= --min-run` (default 5) consecutive deleted
    lines, WARN on small in-place swaps, with an `Allow-Docs-Rewrite:`
    commit-trailer waiver. `--min-run` is tunable.
- `--scope GLOB` — a new, repeatable POSIX-path-glob argument on both screens
  (Overtoad-decided scope-delivery design; plan D2). With no `--scope`, each screen
  reproduces its historical hard-coded predicate **verbatim** (symbol:
  `tests/*.py` + `util/**`; docs: `AGENTS.md` + `docs/**` + `notes/**`), so a
  default run is byte-identical to the pre-migration util scripts; a caller may
  instead scope a different surface (e.g. `--scope 'src/**/*.py'`). A tested
  3.11-floor-safe `_match_scope` implements explicit `**` recursion (no
  `PurePath.full_match`, which is 3.13+). `--files` still bypasses scope entirely.
- Both screens ship the logic module + a thin `cli_*.py` argparse wrapper per the
  house pattern; the `cli*.py` → `[project.scripts]` class guard covers both new
  console scripts automatically.

## [0.7.1] - 2026-07-28

### Fixed

- `juniper_ci_tools/_version.py` `__version__` healed `0.6.0` -> `0.7.0` (the ml#701 stale-dunder class, first live instance; healed in juniper-ml#684). The 0.7.0 wheel on PyPI carries correct metadata but its `__version__` dunder reports `0.6.0`; this patch release ships the corrected dunder. The release-train now bumps a static package's `_version.py` in lockstep with `pyproject.toml` (juniper-ml#710), so the class cannot recur.

## [0.7.0] - 2026-07-19

### Changed

- Default header-template filenames for `juniper-generate-dep-docs` renamed to
  track the 2026-07-04 notes/ naming convention: `--pip-header` now defaults to
  `JUNIPER_2026-03-11_JUNIPER-ML_PIP-DEPENDENCY-FILE-HEADER.md` (was
  `PIP_DEPENDENCY_FILE_HEADER.md`) and `--conda-header` to
  `JUNIPER_2026-03-15_JUNIPER-ML_CONDA-DEPENDENCY-FILE-HEADER.md` (was
  `CONDA_DEPENDENCY_FILE_HEADER.md`); the matching `generate_dep_docs()`
  `pip_header_name` / `conda_header_name` parameters default to the same new
  names. This keeps a default (no-flag) invocation resolving the header
  template in `--notes-dir` after the notes/ files were renamed (juniper-ml's
  own `ci.yml`, `lockfile-update.yml`, and `docs-full-check.yml` all invoke the
  console script without the header flags); callers that pass the header
  filenames explicitly are unaffected.

## [0.6.0] -- 2026-06-30

Adds an **opt-in enforcing mode** to `juniper-coverage-gap-map` (non-breaking:
the advisory exit-0-always behavior remains the default; no other console
script is affected). This is work-unit **C-0** of the per-file coverage rollout
(`notes/JUNIPER_2026-06-30_JUNIPER-ECOSYSTEM_PER-FILE-COVERAGE-ROLLOUT-SCOPING.md`).

### Added

- `juniper-coverage-gap-map --enforce` — opt-in blocking gate. When set, the
  CLI exits `1` if, after `--omit` exclusions, **any** source file's
  **statement** coverage is below `--fail-under-file` (default `90`) **or**
  **any** sub-module's **pooled** (statement-weighted) coverage is below
  `--fail-under-submodule` (default `95`); it exits `0` when clean and lists
  every offending file and sub-module (no silent truncation). Without
  `--enforce` the output and exit code are unchanged (advisory, exit 0 always).
- `--fail-under-file` / `--fail-under-submodule` — enforcing thresholds,
  independent of the advisory `--file-threshold` / `--submodule-bar` display
  cuts.
- `--omit GLOB` (repeatable) — `fnmatch` exclusion applied to the parsed
  `coverage.json` **before** aggregation and gating (the report and the gate
  both honor it), so the tool is the single source of truth for what counts
  (it does not rely on coverage's own `[report] omit`). For thin `__main__.py`
  / CLI shims etc. per the rollout's excluded-files policy.
- `FileCoverage.statement_percent` (property) — statement-only coverage
  (`covered_statements / num_statements`); the enforcing per-file basis,
  distinct from the branch-inclusive advisory `percent_covered` display. Also
  surfaced in the `--json` per-file objects.
- `SubmoduleCoverage.below_pooled_bar(bar)` and
  `CoverageReport.files_below_statement_threshold(threshold)` /
  `CoverageReport.submodules_below_pooled_bar(bar)` — the enforcing query
  methods (statement / pooled bases), alongside the unchanged advisory
  `below_bar` / `files_below_threshold` / `submodules_below_bar`.
- `parse_coverage_json` / `load_coverage_json` / `run_coverage` gained an
  `omit=` parameter (forwarded from the CLI's `--omit`).
- New enforcing-mode tests in `tests/test_coverage_gap_mapper.py` (clean→0,
  per-file statement gap→1, sub-module pooled gap→1, `--omit` exclusion,
  advisory-default→0, and the two basis distinctions: branch<90/statement≥90
  PASSES, mean≥95/pooled<95 FAILS). Both changed modules stay at 100 % line
  coverage; the suite's `--cov-fail-under=85` gate stays green.

### Rationale (the two enforcing bases)

The enforcing gate uses different bases than the advisory display so the gate
is apples-to-apples across units regardless of each unit's branch setting:
per-file gates on **statement** coverage (not the branch-inclusive
`percent_covered` a `branch = true` repo reports), and per-sub-module gates on
the **pooled** statement-weighted figure (not the mean-of-files average) — the
two diverge for small files and can flip outcomes.

### Migration context

Additive minor bump. juniper-ml's own workflow pins (`ci.yml`,
`lockfile-update.yml`, `docs-full-check.yml`) are widened from `<0.6.0` to
`<0.7.0` in the same PR to admit 0.6.0; the dogfood gate
`juniper-ml tests/test_coverage_gap_mapper_drift.py` gains a structural check
(the `--enforce` flag is wired) and an end-to-end synthetic-`coverage.json`
invocation of the shipped entry point. **No `--enforce` invocation is turned on
as a blocking gate on any unit's CI yet** — that is work-unit C-1+.

## [0.5.1] -- 2026-06-29

### Fixed

- Restored the `juniper-env-drift-check` console-script entry point in
  `[project.scripts]` (and the package description suffix), inadvertently
  dropped in 0.5.0 by a semantic merge conflict between #579 and #580 — the
  0.5.0 wheel shipped the `env_drift_check` module but not the
  `juniper-env-drift-check` script (exit 127; reachable only via
  `python -m juniper_ci_tools.cli_env_drift_check`).

### Added

- `tests/test_env_drift_check_drift.py` (wired into the always-on pytest job) —
  a structural drift gate with a **class guard** that **every**
  `juniper_ci_tools/cli*.py` module has a corresponding `[project.scripts]`
  entry, so a future concurrent-merge clobber that drops any tool's console
  script fails loudly in CI rather than silently at publish.

## [0.5.0] -- 2026-06-28

Adds the advisory per-file coverage-gap mapper as a fifth console script
(non-breaking; existing `juniper-generate-dep-docs`,
`juniper-lint-workflow-paths`, `juniper-lint-agents-md-version`, and
`juniper-lint-agents-md-header` callers are unaffected).

### Added

- `juniper_ci_tools.coverage_gap_mapper` — Python library that parses a
  `coverage json` (coverage.py / pytest-cov `--cov-report=json`) and emits
  three views: (a) the per-file coverage distribution (a histogram of file
  percentages), (b) the list of files below a threshold (default 90 %), and
  (c) each sub-module's average coverage vs a bar (default 95 %). A
  *sub-module* is the directory a file lives in. Public API:
  `FileCoverage`, `SubmoduleCoverage`, `CoverageReport`,
  `parse_coverage_json`, `load_coverage_json`, `run_coverage`,
  `package_cov_pytest_args`, `write_include_coverage_config`.
- `juniper-coverage-gap-map` console script (plus the
  `python -m juniper_ci_tools.cli_coverage_gap_mapper` module form). Supports
  **both** inputs: `--coverage-json PATH` parses a pre-generated report (the
  primary, deterministic path), and `--repo-root . --package PKG
  --test-command "..."` runs the repo's real test command under coverage
  first. Flags: `--include` (report-scoping glob, repeatable),
  `--file-threshold`, `--submodule-bar`, `--json`, `--version`.
- **Advisory-first posture (exit-code contract):** the CLI exits `0` whenever
  it produces a report — **always**, regardless of how many files are below
  the threshold or sub-modules are under the bar. It reports; it never fails a
  build on coverage findings. Exit `2` is reserved for structural / usage
  errors (no input, an unreadable or malformed `coverage.json`, a dotted
  `--package`). Promotion to a blocking per-file gate is a separate, per-repo,
  Overtoad-signed decision.
- **numpy-2.x dotted-`--cov` shim (documented):** `package_cov_pytest_args`
  builds coverage invocations with the **package-form** `--cov=<package>` and
  scopes any narrowing through a `[report] include=` config written by
  `write_include_coverage_config` — never the dotted `--cov=pkg.submodule`
  form, which trips numpy 2.x's "cannot load module more than once per
  process" guard at pytest-cov startup (hit 2026-06-25, juniper-recurrence
  #70). The helper refuses a dotted package argument outright.
- 28 new tests under `tests/test_coverage_gap_mapper.py` driving synthetic
  `coverage.json` fixtures (no real coverage run): the per-file distribution,
  the strict `<90` list, the sub-module mean-vs-bar classification,
  exit-0-always, the full CLI exit-code matrix, JSON output shape, the
  package-form shim (including dotted-rejection), and the run-coverage path
  via a monkeypatched subprocess.

### Migration context

Hosts enhancement **E-4** of the juniper-ml custom-agent-suite enhancement
plan (`notes/JUNIPER_2026-06-27_JUNIPER-ML_CUSTOM-AGENT-SUITE-ENHANCEMENTS-PLAN.md`
§6.7, Phase-2 PR-6). Addresses the systemic gap surfaced by the 2026-06-26
ecosystem test-suite audit: no per-file coverage gate exists anywhere across
the Juniper repos. juniper-ml's own workflow pins (`ci.yml`,
`lockfile-update.yml`, `docs-full-check.yml`) are widened to admit 0.5.0 in
the same PR; the dogfood gate is `juniper-ml tests/test_coverage_gap_mapper_drift.py`.

## [0.4.0] -- 2026-05-22

Adds the AGENTS.md header-schema lint as a fourth console script
(non-breaking; existing `juniper-generate-dep-docs`,
`juniper-lint-workflow-paths`, and `juniper-lint-agents-md-version`
callers are unaffected).

### Added

- `juniper_ci_tools.lint_agents_md_header` — Python library that
  validates a repo's `AGENTS.md` header bullet block against the
  canonical six-field schema (`**Project**`, `**Repository**`,
  `**Author**`, `**License**`, `**Version**`, `**Last Updated**` in
  that relative order; each non-empty; `**Last Updated**` formatted
  as `YYYY-MM-DD`). Extra fields (e.g. `**Python**:`) are permitted
  and may be interleaved freely.
- `juniper-lint-agents-md-header` console script. Auto-discovers the
  repo root by walking up looking for `AGENTS.md` next to `.github/`
  (unlike the version-drift sibling, no `pyproject.toml` is
  required, so the lint applies to `juniper-deploy` as well).
  Supports `--repo-root`, `--exit-zero`, `--json`, `--version`. Exit
  codes: 0 (conformant), 1 (schema drift), 2 (structural error:
  missing AGENTS.md, repo root not found).
- Public API additions: `REQUIRED_FIELDS`,
  `AgentsMdHeaderLintResult`, `RepoRootNotFoundError`,
  `extract_header_bullets`, `find_agents_md_header_repo_root`,
  `lint_agents_md_header`.
- 24 new tests under `tests/test_lint_agents_md_header.py` covering
  walk-up discovery, header termination at `---` / `## `, missing /
  empty / mis-ordered required fields, freely-interleaved extras,
  bad `Last Updated` format, missing `AGENTS.md`, walk-up
  auto-discovery, and the full CLI exit-code matrix (including JSON
  output on success and drift).

### Migration context

This release is Phase 4 (per
`juniper-ml notes/JUNIPER_2026-05-22_JUNIPER-ECOSYSTEM_AGENTS-MD-HEADER-STANDARDIZATION-PLAN.md`)
of the AGENTS.md header standardization initiative kicked off in
juniper-ml#316. The canonical inline lint at
`juniper-ml tests/test_agents_md_header_schema.py` and the auto-bump
workflow at `juniper-ml .github/workflows/agents-md-touch-up.yml`
shipped first; this release packages the lint logic for ecosystem
fanout. Subsequent PRs in each sibling repo will bump the
`juniper-ci-tools>=...,<X.Y.Z` pin range to admit 0.4.0, adopt the
`juniper-lint-agents-md-header` invocation in `ci.yml`, copy the
`agents-md-touch-up.yml` workflow file, and bump `**Last Updated**`
to today.

## [0.3.0] -- 2026-05-21

Adds the AGENTS.md version-drift lint as a third console script
(non-breaking; existing `juniper-generate-dep-docs` and
`juniper-lint-workflow-paths` callers are unaffected).

### Added

- `juniper_ci_tools.lint_agents_md_version` — Python library that
  reads a repo's `AGENTS.md` `**Version**:` header and compares it to
  `pyproject.toml`'s `[project].version`. Catches the same drift class
  that motivated `juniper-ml#304` (pyproject 0.4.1 → 0.5.0 shipped
  while AGENTS.md stayed at 0.4.0 for 6 days).
- `juniper-lint-agents-md-version` console script. Auto-discovers the
  repo root by walking up looking for both `pyproject.toml` and
  `AGENTS.md`; supports `--repo-root`, `--exit-zero`, `--json`,
  `--version`. Exit codes: 0 (in sync OR opted out by omitting the
  header), 1 (drift), 2 (structural error: missing file, multiple
  headers, missing `[project].version` key).
- Public API additions: `AgentsMdLintResult`,
  `MultipleVersionHeadersError`, `RepoRootNotFoundError`,
  `find_agents_md_repo_root`, `lint_agents_md_version`.
- 18 new tests under `tests/test_lint_agents_md_version.py` covering
  in-sync detection, drift detection, opt-out (no header), multiple
  headers, missing files, missing pyproject `[project].version`,
  walk-up auto-discovery, full CLI exit-code matrix, and JSON output.

### Migration context

Replaces the byte-identical inline copies of
`util/test_agents_md_version_drift.py` that exist across 6 consumer
repos (juniper-canopy, juniper-cascor, juniper-cascor-client,
juniper-cascor-worker, juniper-data, juniper-data-client) plus
juniper-ml's `tests/test_agents_md_version_drift.py`. A follow-up
consumer-adoption PR series will swap the inline copies for
`pip install "juniper-ci-tools>=0.3.0,<0.4.0"` +
`juniper-lint-agents-md-version`.

## [0.2.0] -- 2026-05-21

Adds the workflow-script-path lint as a second console script
(non-breaking; existing `juniper-generate-dep-docs` callers are
unaffected).

### Added

- `juniper_ci_tools.lint_workflow_paths` — Python library that walks
  every `*.yml` / `*.yaml` file under a repo's `.github/workflows/`
  and validates that every `python <path.py>` / `bash <path.{sh,bash}>`
  invocation references a file that exists on disk. Catches the
  failure class that broke 3 juniper-X CIs on 2026-05-18 (script
  rename without workflow update).
- `juniper-lint-workflow-paths` console script. Auto-discovers the
  repo root via `.github/workflows/`; supports `--repo-root`,
  `--workflows-dir`, `--exit-zero`, `--json`, `--version`. Exit
  codes: 0 (clean), 1 (missing paths), 2 (repo root or workflows
  dir not discoverable).
- Public API additions: `LintResult`, `LintFinding`,
  `lint_workflow_paths`, `extract_script_paths`, `is_validatable`,
  `find_repo_root`, `DEFAULT_ECOSYSTEM_SIBLING_PREFIXES`.
- 23 new tests under `tests/test_lint_workflow_paths.py` covering
  extraction edge cases (YAML parse failure, multi-version python,
  bash invocations, unittest positional args), cross-repo prefix
  skipping with configurable sibling list, repo-root walk-up
  discovery, end-to-end lint runs against synthetic repos, and full
  CLI exit-code matrix including JSON output.

### Migration context

Replaces the 6 byte-identical copies of
`util/test_workflow_script_paths.py` that existed across consumer
repos. A future consumer-adoption PR series will swap the inline
copies for `pip install "juniper-ci-tools>=0.2.0,<0.3.0"` +
`juniper-lint-workflow-paths` (or `python3 -m unittest` of the
in-package test, depending on each repo's preferred runner).

## [0.1.0] -- 2026-05-20

Initial PyPI scaffold (Wave 0 of the `juniper-ci-tools` migration; plan doc
`notes/JUNIPER_2026-05-20_JUNIPER-ML_CI-TOOLS-PYPI-MIGRATION-PLAN.md` in the juniper-ml repo).

### Added

- `juniper_ci_tools.generate_dep_docs` -- Python port of the legacy
  `scripts/generate_dep_docs.sh` that drifted across 8 Juniper repos. The
  cascor 2026-05-20 awk-extraction fix is the canonical implementation;
  the pre-fix sed pipeline has been deliberately abandoned.
- `juniper-generate-dep-docs` console script and `python -m juniper_ci_tools`
  module form.
- `juniper_ci_tools.render_header` helper exposed for tests and ad-hoc
  callers; substitutes the historical `<X.Y.Z ...>`, `<YYYY-MM-dd ...>`,
  `<Python Version>`, `<Pip Version>` placeholders.
- 40+ pytest-based regression tests under `juniper-ci-tools/tests/` covering
  the awk-extraction fix (trailing `prefix:` / `variables:` exclusion,
  uppercase-key termination, nested pip indent preservation, empty inputs),
  end-to-end happy path, backup behavior, no-conda / no-validation paths,
  error cases (missing or malformed pyproject), and CLI exit codes.
- `ci-ci-tools.yml` and `publish-ci-tools.yml` GitHub Actions workflows in
  the juniper-ml repo (the package's home), mirroring the doc-tools
  precedent.
