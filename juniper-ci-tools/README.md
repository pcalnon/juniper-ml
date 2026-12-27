<!-- markdownlint-disable -->

# juniper-ci-tools

Shared CI / build tooling for the [Juniper ML platform](https://github.com/pcalnon/juniper-ml).

This package is the **single source of truth** for the dependency-documentation
generator that historically lived as `scripts/generate_dep_docs.sh` (or
`util/generate_dep_docs.sh`) in every Juniper repo. Three variants of that
script drifted on `origin/main`; the 2026-05-20 bug fix in
[juniper-cascor#276](https://github.com/pcalnon/juniper-cascor/pull/276)
(switching the conda-dependency extraction from `sed` to `awk` to avoid
emitting an invalid trailing `prefix:` / `variables:` key) shipped in 1 of 8
repos. This package distributes that fix as `pip install`-able tooling so it
cannot drift again.

This work mirrors the
[`juniper-doc-tools` PyPI migration plan](https://github.com/pcalnon/juniper-ml/blob/main/notes/JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md)
that addressed the analogous 2026-05-18 doc-link validator incident.

## Installation

```bash
pip install juniper-ci-tools
```

This installs the following console scripts (see the package's
`[project.scripts]` for the authoritative set):

- `juniper-generate-dep-docs` — dependency-documentation generator (the
  consolidated `scripts/generate_dep_docs.sh` port; see "Usage" below).
- `juniper-lint-workflow-paths` — lints that every
  `python|bash <path>` invocation in `.github/workflows/*.yml`
  references a file that exists on disk. Added in 0.2.0;
  consolidates the 6 byte-identical copies of
  `util/test_workflow_script_paths.py` that existed across consumer
  repos.
- `juniper-lint-agents-md-version` — lints that the `AGENTS.md`
  `**Version**:` header matches `pyproject.toml` `[project].version`
  (added in 0.3.0).
- `juniper-lint-agents-md-header` — lints the `AGENTS.md` canonical
  six-field header schema (added in 0.4.0).
- `juniper-coverage-gap-map` — per-file coverage-gap mapper (added in 0.5.0;
  **enforcing mode added in 0.6.0**): parses a `coverage json` and reports the
  per-file distribution, the files below a threshold (default 90 %), and each
  sub-module's average vs a bar (default 95 %). **Advisory by default** (exit 0
  always — it reports, it never fails a build); the opt-in `--enforce` flag
  turns it into a blocking gate (exit 1 on a per-file statement gap or a
  sub-module pooled gap). Carries a documented numpy-2.x package-form `--cov`
  shim. See "Per-file coverage gate" below.
- `juniper-symbol-loss-check` — AST symbol-loss screen (added in 0.8.0):
  FAILs when a def/class/method (or bash function) is silently deleted, gutted
  past threshold, or duplicated between BASE and HEAD. See "Sequence-safety
  screens" below.
- `juniper-docs-additions-check` — markdown deletion-magnitude screen (added
  in 0.8.0): FAILs on a deleted heading or a run of `>= N` consecutive deleted
  lines. See "Sequence-safety screens" below.

The package requires Python 3.11 or newer and depends on PyYAML and packaging.

## Usage

Run from the root of any Juniper repo that has a `pyproject.toml`:

```bash
juniper-generate-dep-docs
```

Equivalent module form:

```bash
python -m juniper_ci_tools
```

This will:

1. Create `conf/` if needed.
2. Back up any existing `conf/requirements_ci.txt` with a timestamp infix.
3. Render `notes/JUNIPER_2026-03-11_JUNIPER-ML_PIP-DEPENDENCY-FILE-HEADER.md` (substituting placeholders
   like `<X.Y.Z ...>`, `<YYYY-MM-dd ...>`, `<Python Version>`, `<Pip Version>`)
   and append `pip list --format=freeze` output.
4. If `conda` is on `PATH`: back up any existing
   `conf/conda_environment_ci.yaml`, render
   `notes/JUNIPER_2026-03-15_JUNIPER-ML_CONDA-DEPENDENCY-FILE-HEADER.md`, append the dependency block
   extracted from `conda env export --no-builds` (using the awk-equivalent
   logic that produces valid YAML), and validate the result with
   `yaml.safe_load`.

If conda is not available the conda step is skipped with a warning (matches
the legacy bash script). If the generated YAML fails to parse, the command
exits non-zero.

The backup filenames include the time of day, and the rendered headers include
the current date, so a weekly `lockfile-update.yml` run opens a pull request
even when the frozen pins are unchanged. The new snapshot is the pre-rewrite
copy. Reviewers diff the untimestamped files' non-comment lines against it.
Operator steps live in juniper-ml
[REFERENCE — Scheduled Security Scan and Lockfile Update](../docs/REFERENCE.md#scheduled-security-scan-and-lockfile-update).

### CLI options

| Flag | Default | Purpose |
|---|---|---|
| `--repo-root` | cwd | Repo root containing `pyproject.toml` |
| `--conf-dir` | `conf` | Output directory |
| `--notes-dir` | `notes` | Directory containing header templates |
| `--pip-header` | `JUNIPER_2026-03-11_JUNIPER-ML_PIP-DEPENDENCY-FILE-HEADER.md` | Pip header template filename |
| `--conda-header` | `JUNIPER_2026-03-15_JUNIPER-ML_CONDA-DEPENDENCY-FILE-HEADER.md` | Conda header template filename |
| `--pip-filename` | `requirements_ci.txt` | Pip output filename |
| `--conda-filename` | `conda_environment_ci.yaml` | Conda output filename |
| `--no-conda` | off | Skip conda generation even if conda is installed |
| `--no-yaml-validation` | off | Skip `yaml.safe_load` on generated conda file |

## Environment floor-drift check (`juniper-env-drift-check`)

Run from (or against) any Juniper repo to assert the active environment is not
*below* the client floors the repo's `pyproject.toml` declares — the durable,
reusable form of the dependency-satisfaction guard (added in 0.5.0). Unlike
`util/editable_install_drift_check.py`, it reads versions via
`importlib.metadata`, so **plain wheels are checked identically to editable
installs** (the 2026-06-26 canopy "green tests / dead app" incident class).

```bash
# Scan the active interpreter against ./pyproject.toml
juniper-env-drift-check

# Check a specific repo, and also assert its lockfile pins satisfy the floors
juniper-env-drift-check --repo-root /path/to/repo --check-lock

# Scan a specific environment's site-packages (e.g. a conda env), as JSON
juniper-env-drift-check --site-packages /opt/miniforge3/envs/MyEnv/lib/python3.13/site-packages --json
```

Exit codes: `0` (no floor below its requirement), `1` (drift — an installed
wheel, or a `--check-lock` lock pin, below a floor), `2` (usage error — no
`pyproject.toml`, no `juniper-*` floors, or `--check-lock` with no lockfile). A
not-installed floor is a soft note unless `--strict` is given. Every floor (OK
and drifted alike) is listed — no silent truncation.

### Which installed copy is compared

The same `juniper-*` distribution can show up more than once: two
`site-packages` directories, an editable install beside a wheel, or a leftover
`dist-info` from a failed upgrade. The check keeps the **lowest** version.
Import finds the first copy on the path, not the newest, so reporting the
highest could hide the copy that loads (the 2026-06-26 incident class). Path
order does not change which version is kept.

Ordering is PEP 440 (`packaging.version.Version`), not a string compare:

| Versions | Result |
|---|---|
| `0.9.0` and `0.10.0` | `0.9.0` is lower. A string compare says `0.10.0` is lower, so a `>=0.10.0` floor would read OK while `0.9.0` is still installed. |
| `0.10` and `0.10.0`; `1.0` and `1.0.0` | The same release; neither is lower, and the copy seen first is kept. A string compare treats the shorter form as older. |
| `1.0.0a1` and `1.0.0` | The pre-release is lower, in either path order, so a `>=1.0.0` floor stays `BELOW_FLOOR` while both are installed. A string compare says `"1.0.0" < "1.0.0a1"`, keeps the final, and would read OK. |
| `1.0.0` and `1.0.0.post1` | The post-release is higher, so `1.0.0` stays the lowest, in either path order, and a `>=1.0.0.post1` floor stays `BELOW_FLOOR` while the final is installed. A string compare orders this pair the same way; preferring the longer string would keep the post-release and read OK. |
| Either string is not a PEP 440 version | Both sides fall back to a string compare. The two are never compared across types. |

A compare that kept only the leading numeric release would treat `1.0.0a1`,
`1.0.0` and `1.0.0.post1` as one version and keep the first copy seen. This
checker does not do that.

`util/env_floor_drift_check.py` in juniper-ml is a different checker. It keeps
the **highest** copy. A `BELOW_FLOOR` from this command, while a newer copy of
the same distribution is also installed, means the older copy is still present.

### A non-canonical name is still that distribution

`parse_floors`, `parse_lock_pins` and `installed_juniper_versions` each fold
the distribution name with `packaging.utils.canonicalize_name` (PEP 503) before
the `juniper-` prefix check and before the compare. A run of `-`, `_` or `.`
becomes a single `-`, and the name is lowercased. The report shows the folded
name.

`Juniper_Data`, `JUNIPER.DATA` and `juniper-data` are one project.
`Juniper.Cascor` is `juniper-cascor`.

| Written as | Verdict |
|---|---|
| Floor `Juniper_Data>=0.5.0`, lock pin `juniper-data==0.1.0` | Lock `BELOW_FLOOR` on `juniper-data`; the pin is found. |
| Lock pin `JUNIPER.DATA==0.1.0`, floor `juniper-data>=0.5.0` | Lock `BELOW_FLOOR`: the folded pin is `juniper-data==0.1.0`. |
| Installed `Name: Juniper_Data` at `0.1.0`, floor `juniper-data>=0.5.0` | `BELOW_FLOOR`: the package is installed, so the row is not `MISSING`. |
| Floor `Juniper_Service_Core>=0.7.0`, lock `juniper-service-core==0.7.2` | Lock `OK`. |
| Lock `JUNIPER.CASCOR==0.9.0`, floor `juniper-cascor>=0.5.0` | Lock `OK`. |
| Installed `Name: Juniper.Observability` at `0.4.2`, floor `juniper-observability>=0.4.0` | `OK`. |

`MISSING` and lock `ABSENT` are soft unless `--strict`, and the command then
exits 0. That is why the fold matters: a pin or an installed `Name` that did not
fold to the floor's name would be `ABSENT` or `MISSING`, and a below-floor copy
would read as a clean run.

`util/env_floor_drift_check.py` folds less. Its `normalize` lowercases and
replaces each `_` with `-`. A `.` stays, so `JUNIPER.DATA` becomes
`juniper.data` and is not a `juniper-*` name for that script. A run of
separators is not collapsed, so `Juniper__Data` becomes `juniper--data`, which
does not match `juniper-data`.

## Per-file coverage gate (`juniper-coverage-gap-map`)

Parse a `coverage json` (coverage.py / pytest-cov `--cov-report=json`) and map
the per-file coverage gaps. **Advisory by default; enforcing is opt-in.**

```bash
# Advisory (default): report only, exit 0 always.
juniper-coverage-gap-map --coverage-json coverage.json
juniper-coverage-gap-map --coverage-json coverage.json --json   # machine output

# Run the repo's real test command under coverage first (secondary path):
juniper-coverage-gap-map --repo-root . --package my_pkg \
    --test-command "python -m pytest"

# Enforcing gate (opt-in, added 0.6.0): exit 1 if any source file's STATEMENT
# coverage < 90 OR any sub-module's POOLED coverage < 95; exit 0 when clean.
juniper-coverage-gap-map --coverage-json coverage.json --enforce \
    --fail-under-file 90 --fail-under-submodule 95 --omit '*/__main__.py'
```

The enforcing gate deliberately uses different bases than the advisory display,
so it stays apples-to-apples across units (work-unit C-0 of the per-file
coverage rollout):

- **Per-file basis = statement** coverage (`covered_statements /
  num_statements`), **not** the branch-inclusive `percent_covered` the report
  shows (a repo running `branch = true` reports a branch-inclusive percent).
- **Sub-module basis = pooled** (statement-weighted `Σcovered / Σstatements`),
  **not** the mean-of-files average the report shows (the two diverge for small
  files and can flip a sub-module's outcome).
- `--omit <glob>` (repeatable) excludes files from the report **and** the gate,
  applied to the parsed JSON before gating — the tool is the single source of
  truth for what counts. Zero-statement files (re-export `__init__.py`) already
  score 100 %, so `--omit` is for thin `__main__.py` / CLI shims and the like.

Scope the gate to repos or sub-packages with importable source trees. `--omit`
is a measured-file exclusion, not a whole-repo escape hatch: use it for specific
paths that appear in `coverage.json` and match the rollout's exclusion policy
(for example a thin dispatch-only `__main__.py`). Repos with no importable
package, such as the `juniper-ml` meta-package (`packages = []`) or
`juniper-deploy`, are accounted for by the Phase C exemption ledger instead of
by running the mapper against an empty source tree.

Exit codes: `0` (advisory always, or an enforcing run that is clean), `1`
(enforcing only — a file or sub-module is under its floor; every offender is
listed, no silent truncation), `2` (usage / structural error — no input, an
unreadable or malformed `coverage.json`, or a dotted `--package`).

## Sequence-safety screens (`juniper-symbol-loss-check` / `juniper-docs-additions-check`)

Two ref-diff screens (added in 0.8.0) that answer the one question a per-PR check
cannot: what was *silently deleted* between BASE and HEAD. They productionize the
2026-07-28 Cursor-fleet flood census (Proposal P2) and are the single,
PyPI-distributed source of truth for the sequence-safety gates that previously
lived as hand-copied `util/sequence_safety/` trees. Both are pure git + stdlib
(no network, gh, or pip), advisory-capable, and honor a commit-trailer waiver.

```bash
# Symbol-loss screen (gate G1 / G3): FAIL on a silently deleted / gutted /
# duplicated def/class/method (or bash function). Default scope = the historical
# juniper-ml surface (tests/*.py + util/**); pass --scope to screen another tree.
juniper-symbol-loss-check --base origin/main --head HEAD
juniper-symbol-loss-check --base <merge>^1 --head <merge> --scope 'src/**/*.py'

# Docs deletion-magnitude screen (gate G2 / G3): FAIL on a deleted heading or a
# run of >= --min-run (default 5) consecutive deleted lines. Default scope is the
# universal docs cluster (AGENTS.md + docs/**/*.md + notes/**/*.md).
juniper-docs-additions-check --base origin/main --head HEAD
juniper-docs-additions-check --base origin/main --head HEAD --min-run 8

# Advisory mode (print findings but exit 0 even on an unwaived FAIL, unless a lost test remains) + JSON:
juniper-symbol-loss-check --base <b> --head <h> --advisory --json

# Module form (both):
python -m juniper_ci_tools.cli_symbol_loss_check --help
python -m juniper_ci_tools.cli_docs_additions_check --help
```

`--scope GLOB` (repeatable, POSIX path globs with explicit `**` recursion) selects
the screened surface per repo; with no `--scope` each screen reproduces its
historical hard-coded predicate verbatim, so a default run is byte-identical to
the pre-migration util scripts. `--files PATH ...` bypasses scope entirely.

Escape hatches travel in git history (so they work for both the per-PR and the
post-merge gate): an `Allow-Symbol-Loss: <qualified.symbol>[, ...]` /
`Allow-Docs-Rewrite: <path>[, ...]` commit trailer in the BASE..HEAD range waives
the enumerated symbols / files (a `*` symbol wildcard is rejected; a `*` docs
wildcard waives all). Exit codes: `0` clean, `1` >= 1 unwaived FAIL, `2` usage /
invocation error (never masked by `--advisory`).

A lost test is the exception. `Allow-Symbol-Loss` naming a `LOST` test (a `test*`
function or method, or a class named `Test*` / `*Test` / `*Tests` / `*TestCase`, in a
`test_*.py` / `*_test.py` file or under a `tests` / `test` directory) waives nothing
and is reported as `REFUSED`. Only `Allow-Test-Loss: <qualified.symbol>[, ...]` waives
one, and it waives nothing else; write it only with the owner's explicit approval,
quoted in the PR body. Helpers and fakes in a test file, `WEAKENED` and `DUPLICATED`
findings on a test, and a test renamed with the same body keep `Allow-Symbol-Loss`.
`--advisory`, which a consumer workflow passes for a PR carrying the `allow-symbol-loss`
label, does not cover a lost test: the run exits `1` and prints `NOT DOWNGRADED` until an
`Allow-Test-Loss` trailer waives it.

## Local test runner engine (`juniper_ci_tools.run_tests`)

The engine behind every Juniper repo's `util/run_tests.py` (added in 0.10.0): it reads a repo's
workflows on every run and runs any subset of its tests -- everything, a lane, a suite, one test
file or test, the lanes a change touches, the last run's failures -- with the commands CI runs,
each step in its own process group, with one log per step and a `summary.json` (schema 1) under
the primary checkout's `tmp/`. It never writes under the system temp directory and installs
nothing. It imports only the standard library and PyYAML, and nothing from this package, so a
repo can also load the file from a tree of its own (juniper-ml does).

A repo declares only what the workflows cannot say, as a `RepoSpec`, in a thin script:

```python
from juniper_ci_tools import run_tests as rt

SPEC = rt.RepoSpec(
    project="juniper-data-client",           # its pyproject.toml name: the checkout check and the header
    script=__file__,                         # its checkout is the default --checkout
    lanes=(rt.unittest_lane(), rt.job_lanes()),
    opt_in={"security": "needs the gitleaks binary on PATH"},
    lane_python={"observability": "tmp/pyvenv/observability-py3.14/bin/python"},  # a lane's own interpreter; --python overrides it
    strip_suffix="-tests",                   # unit-tests is also "unit"
    docs="docs/REFERENCE.md, 'Running Tests Locally'",
    description="...", epilog="...",        # --help
)

if __name__ == "__main__":
    raise SystemExit(rt.main(SPEC))
```

Three lane strategies cover the ecosystem's shapes: `unittest_lane()` (every `python3 -m unittest`
suite a pull-request workflow runs), `step_lane(name, workflow, job, step)` (one named step's
commands) and `job_lanes(...)` (every job that runs pytest, named by its job id or, with
`name=rt.workflow_stem("ci-")`, by its workflow; `keep=` runs a named environment-check step
alongside the tests). The public API is what `run_tests.__all__` names and follows SemVer; the
rest of the module is internal. The design of record is juniper-ml
`notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`.

## Library API

```python
from juniper_ci_tools import generate_dep_docs

result = generate_dep_docs(repo_root="/path/to/repo")
print(result.pip_file, result.conda_file, result.yaml_validated)
```

See the package's `juniper_ci_tools/generate_dep_docs.py` docstring for the
full surface.

## Development

```bash
cd juniper-ci-tools
pip install -e ".[test]"
pytest
```

## License

MIT. Copyright (c) 2024-2026 Paul Calnon.
