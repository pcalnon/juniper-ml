# juniper-cascor-worker v0.7.0 – :lock: SECURITY PATCH RELEASE

**Release Date:** 2026-12-26
**Release Type:** Security Patch
**Priority:** [PRIORITY_LEVEL]
**Package Affected:** juniper-cascor-worker

---

This is a security-bearing release of `juniper-cascor-worker` v0.7.0. It carries a `Security` Keep-a-Changelog category and was drafted by the release-train from the security template; complete the advisory details (CWE, advisory URL, affected versions) before the ceremony.

---

## Security Impact ([SEVERITY])

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-cascor-worker` |
| **Fixed in** | 0.7.0 |
| **Vulnerability class** | [VULNERABILITY_CLASS] ([CWE_ID]) |
| **Advisory** | [DEPENDABOT_ALERT_URL] |

---

## Changes in v0.7.0

### Added

- **`util/run_tests.py` runs any subset of the tests locally, with the commands CI runs** (new, with
  `tests/test_run_tests.py`). It is a thin `RepoSpec` over the shared engine, `juniper_ci_tools.run_tests` in
  juniper-ci-tools 0.10.0, and step 5.2 of § 4.3 in juniper-ml's
  `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` (the Overtoad ruled option A of
  that proposal on 2026-11-26).
  - Every workflow job that runs pytest is a lane, read from the workflows on every run: `unit-tests` (pytest on
    `tests/` with coverage, then the 80% floor and the per-file gate), `integration-tests` (`-m integration`, exit 5
    passes as in CI), and two that `all` leaves out: `security` (needs the gitleaks binary) and the nightly
    `slow-or-integration-tests`. Reports go to a run directory under the primary checkout's `tmp/`, never into
    `reports/`. `docs/REFERENCE.md` § Running Tests Locally documents it; `AGENTS.md` points at it.
  - The script installs nothing, torch included. CI pins torch to the Dockerfile's `ARG TORCH_VERSION` through a
    shell variable, which the engine cannot evaluate, so the preflight checks only that torch is installed and meets
    the package's `torch>=2.10.0` floor.
  - **The `[test]` extra gains `juniper-ci-tools>=0.10.0,<0.11.0`**: every job that collects `tests/` loads the
    runner. `ci.yml`'s two later installs in jobs that install `.[test]`, the per-file gate step and
    `dependency-docs`, move from `>=0.9.0,<0.10.0` to the same range; the old one would have downgraded the engine to
    0.9.1, and `dependency-docs` would have recorded 0.9.1 in `conf/requirements_ci.txt`. The `docs` job,
    `sequence-safety.yml` and `main-verify.yml` keep `>=0.9.0,<0.10.0`: they install juniper-ci-tools alone, and no
    lane reads their installs. `util/run_coverage.bash`'s install hint and the per-file gate's range in
    `docs/REFERENCE.md` and `docs/DEVELOPER_CHEATSHEET.md` (1.1.6) follow the gate, as #193 kept them.
  - `tests/test_run_tests.py` (19 tests) pins the spec against the real workflows and the docs through the engine's
    public API only, so an engine patch release cannot break it. CI's `unit-tests` job collects it.
- **CI runs the tests on Python 3.15 as well, as informational legs that block nothing.** Phase 1 of the ecosystem's
  Python 3.15 migration (the Overtoad's request of 2026-11-14): 3.15 results are reported, and no merge, commit or
  deployment waits on them.
  - `ci.yml`'s `unit-tests` gains `Unit Tests + Coverage (Python 3.15 on ubuntu-latest)`, an `include` entry with
    `experimental: true`. The job's existing `continue-on-error: ${{ matrix.experimental == true }}` applies to that
    leg alone, so a red 3.15 leg leaves `needs.unit-tests.result`, the Quality Gate and `build` unchanged. The context
    is not in ruleset 14250447. The comment above `continue-on-error` no longer says the macOS leg is in its soak,
    which #40 ended on 2026-05-01.
  - `ci.yml`'s `integration-tests` gains `Integration Tests (Python 3.15)` the same way, with a new job-level
    `continue-on-error: ${{ matrix.experimental == true }}`. The ruleset requires the 3.12, 3.13 and 3.14 contexts,
    whose names are unchanged.
  - `scheduled-tests.yml`'s `Slow / Integration Tests` matrix gains the same informational 3.15 leg. Its job name now
    spells out the `(<version>)` suffix GitHub used to append, so the three existing legs post the same names.
  - The pattern was measured on juniper-data#538 (run 43655144734): with the 3.15 leg failed on purpose, the leg's
    check read `failure`, that repository's Quality Gate printed `Unit Tests: success` and passed, and every job that
    `needs: [unit-tests]` ran.
  - Unchanged on purpose: `pre-commit` (3.12-3.14; the Overtoad ruled out a 3.15 pre-commit in phase 1),
    `requires-python`, the classifiers, the black, mypy and ruff targets, and the Docker base.
  - `AGENTS.md` (§ CI/CD) and `docs/DEVELOPER_CHEATSHEET.md` (1.1.2) describe the legs.
- **The publish path asserts that the image serves, and that it is the version it is tagged**
  (`util/check_image_serves.py`, new; `publish-image.yml`). The existing checks cover what the image
  contains and that the application imports. 0.5.0 and 0.6.0 each shipped a package whose
  `__version__` read `0.4.0`, and every one of those checks passed. The new script starts the image
  as deployed, with its own entrypoint and command. It requires the health server to answer
  `/v1/health` with 200 on 127.0.0.1:8210 inside the container. It also requires one version across
  the installed metadata, `__version__` and the health body, and on a release that version is the
  one in the **tag**. An absent `__version__` fails: the class-2 sweep once scored that shape as a
  pass. The check runs on the PR arm against the image just built, and on the publish path against
  each pushed digest before the digest is exported. So a failing arch never reaches the merge job,
  and no tag is written. The same script also goes into the four other image repos. Against the
  published images it passes worker 0.6.1, fails `juniper-cascor:0.11.0` on the stale
  `meta.version` its envelope reports, and fails `juniper-data:0.15.0` when told to expect 0.16.0.
  `tests/test_check_image_serves.py` (new, 24 tests) needs no Docker. Two mutations each fail it:
  an absent version scored as a pass, and a release compared against `pyproject.toml` instead of
  its tag. This is item 5 of the juniper-ml container-registry rollout handoff.

### Changed

- **Both locks pin `juniper-cascor-model` 0.1.1, was 0.1.0** (juniper-cascor#814). `requirements.lock`, and
  `requirements-cpu.lock`, which the image installs, move that one pin and nothing else. 0.1.1's candidate logger obeys
  the level its host sets: in 0.1.0 a `CandidateUnit` printed four INFO lines per epoch whatever
  `CandidateUnit__log_level_name` or `Logger.set_level` said, at 2 to 10 ms a line. An installed copy now logs to
  `$XDG_STATE_HOME/juniper/juniper-cascor/logs` instead of inside the environment, and a log file it cannot write is
  reported once on stderr. With the next entry, the worker's candidates follow its own log level. `pyproject.toml`'s floor
  rises from `>=0.1.0` to `>=0.1.1` in 0.7.0, so `pip install -U juniper-cascor-worker` moves an environment off 0.1.0;
  under 0.1.0 the next entry's fix does nothing.
- **A candidate logs at the worker's own level, not a hard-coded INFO** (juniper-cascor#814; requirements LR-36 and LR-86
  in juniper-ml's `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`). `execute_training_task` passes
  the effective level of its logger, which `--log-level` sets, as `CandidateUnit__log_level_name`, so
  `--log-level WARNING` silences the four INFO lines a candidate prints per epoch. The default, INFO, behaves as before.
  A level cascor's logger cannot name falls back to `CANDIDATE_UNIT_LOG_LEVEL` (INFO). It needs juniper-cascor-model
  0.1.1, which the locks pin; under 0.1.0 the candidate ignores the level. Measured against the 0.1.1 wheel: a 20-epoch
  candidate printed 84 INFO lines at INFO and none at WARNING. The legacy `--legacy` path runs cascor's own worker loop
  and is unchanged.
- **The run_tests engine pin admits juniper-ci-tools 0.11.x: `juniper-ci-tools>=0.10.0,<0.12.0`** (was `<0.11.0`), in
  the `[test]` extra, `util/run_tests.py`'s `ENGINE_REQUIREMENT`, `ci.yml`'s two later installs,
  `util/run_coverage.bash`, `docs/REFERENCE.md` and `docs/DEVELOPER_CHEATSHEET.md` (the runner suite holds every
  stated range equal to the per-file gate's install). Pin policy B, which the Overtoad ruled on 2026-11-30 (§ 9.4 of
  juniper-ml's `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md`): a repo already on the
  shared engine widens its ceiling before engine 0.11.0's Release, so one environment can hold the 0.11.x engine that
  juniper-canopy and juniper-deploy will adopt without this repo's runner suite failing its installed-engine range
  check. The floor stays at 0.10.0; it rises only in the pull request whose spec first uses a 0.11.0 field.
- **torch 2.14.0 → 2.15.0: the Dockerfile's `ARG TORCH_VERSION` and the recipe in `requirements-cpu.lock`'s
  header (Overtoad ruling 2026-11-29).** `lockfile-update.yml` regenerates `requirements.lock` with torch unpinned
  and `--upgrade`. So the regeneration this change's `pyproject.toml` edit set off resolved PyPI's newest torch,
  2.15.0, and its CUDA stack: `cuda-toolkit` 13.2.2 without `curand`, `nvidia-cudnn-cu13` 9.26.0.51,
  `nvidia-nvshmem-cu13` 3.7.2 and `triton` 3.9.0, exactly what torch 2.15.0 requires on Linux. The workflow derives
  `requirements-cpu.lock` from the Dockerfile's pin, though, and 2.14.0 needs `cuda-toolkit` 13.0.3 with `curand`,
  as `main`'s lock had.
  - The GPU lock, the image and CI's unit tests, which install `torch==${TORCH_VERSION}+cpu`, now name one torch.
  - The PyTorch CPU index serves `torch==2.15.0+cpu` for CPython 3.12 to 3.15 on x86_64 and aarch64, which covers
    both image architectures and every CI leg. PyPI serves the macOS arm64 wheels the macOS leg installs.
  - Run locally with uv 0.11.8, the bot's version, the regeneration recipe with the new override reproduces both
    locks' pins exactly.
  - `pyproject.toml`'s pytest `filterwarnings` ignores one torch 2.15 `UserWarning`: `Skipping device ... that does
    not support Metal`, which it emits once per process. On `macos-latest`, whose VM GPU is the "Apple Paravirtual
    device", it fired while a `CandidateUnit` trained, and `error` turned it into a failed task in
    `tests/test_cw05_wave1_candidate_execution.py`. 2.14 did not emit it, and Linux and the image have no Metal
    device. Every other warning is still an error.
  - `lockfile-update.yml` resolved the GPU lock against an unpinned torch, so the next torch release could open the
    same gap. Fixed: the bot and the Lockfile Freshness gate now hold torch at `ARG TORCH_VERSION` (under Fixed).
- **`agents-md-touch-up.yml` pins `actions/checkout` to a commit SHA (Overtoad ruling 2026-11-03).** It checked out with
  the `v7.0.1` tag, the only tag-only `actions/checkout` in `.github/workflows/`. It now uses
  `3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1`, the commit that tag resolves to and the pin every other
  workflow here uses, so behaviour is unchanged. A census of the nine Juniper repositories' `main` on 2026-11-01 found
  249 `actions/checkout` uses, 242 pinned to that SHA; the seven tag-only ones were this workflow's copies, one per
  repository. juniper-data#503 pinned juniper-data's, and this change is one of the seven that pin the rest.
- **A failed Bandit SARIF upload now fails `Security Scans` on a pull request (Overtoad ruling 2026-10-30).**
  `.github/workflows/ci.yml`'s upload step is `continue-on-error: ${{ github.event_name != 'pull_request' }}`, as in
  juniper-cascor#735. The required `Bandit` check is created by code scanning from that upload, so before this a
  failed upload left the PR waiting for a context that never posted while `Security Scans` stayed green. Now the PR
  shows the failure, with the cause in the step log. Every other event still tolerates it. Found in the 2026-10-08
  flood-3 disposition (juniper-ml `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §8).
- **Temporary files go in the repo's gitignored `tmp/`, never `/tmp` (Overtoad directive, 2026-10-26), and the
  Overtoad's rulings on it are applied.** `/tmp/` is ignored, the CPU-lock recipe uses `tmp/`, and `AGENTS.md`
  § Temporary files carries the rule and the rulings, retention included. `juniper-check-doc-links` passes
  `--exclude tmp` in the pre-commit hook, in CI and in the `AGENTS.md` command, and `.dockerignore` lists `tmp/`
  (beside the `*.tmp` file suffix); nothing keeps pytest out of it, and counting scripts are to choose their
  scope as to `tmp/` deliberately (the Overtoad's revised ruling). To stay under the memory budget, `AGENTS.md`'s
  Key Files table moved verbatim to `docs/REFERENCE.md`.

### Fixed

- **The WebSocket worker honors `JUNIPER_CASCOR_WORKER_HEALTH_PORT` and `JUNIPER_CASCOR_WORKER_HEALTH_BIND`**
  (#251). `cli.py`'s `_run_websocket` built its `WorkerConfig` without either, so the health server always took
  `127.0.0.1:8210`: a second worker on one host or network namespace exited at startup with `address already in use`,
  and a port set in the environment was ignored without an error. It now resolves both as `WorkerConfig.from_env`
  does, legacy `CASCOR_WORKER_HEALTH_*` names and `_FILE` indirection included. One worker per container was
  unaffected. `tests/test_cli.py` pins the defaults, the canonical and legacy names, and the canonical name winning.
- **`requirements.lock` follows the torch the image ships: the lockfile bot resolves it, and the Lockfile Freshness
  gate checks it, at the Dockerfile's `ARG TORCH_VERSION`.** `lockfile-update.yml` regenerated the GPU lock with torch
  unpinned and `--upgrade`, so the lock took the CUDA stack of PyPI's newest torch, while `requirements-cpu.lock`, the
  image and CI's unit tests follow the Dockerfile's pin. `ci.yml`'s required Lockfile Freshness gate resolved torch
  unpinned as well, and the lock-parity test compares only the pins outside the CUDA stack, so nothing went red.
  #239's `pyproject.toml` edit set the bot off after torch 2.15.0 shipped: the lock gained 2.15.0's stack
  (`cuda-toolkit` 13.2.2, no `nvidia-curand`) under a Dockerfile pinning 2.14.0 (13.0.3, with curand), and the
  Overtoad ruled the torch bump that made them agree.
  - Both steps read `ARG TORCH_VERSION` out of the Dockerfile, refuse when it is absent, and write
    `torch==${TORCH_VERSION}` to `tmp/torch-constraint`, which `uv pip compile` takes as `--constraint`. The path is
    repo-relative because uv writes the bot's command into the lock's header; `tmp/` is gitignored, and the bot
    commits the two locks only.
  - The gate now fails a lock resolved for another torch: its CUDA pins contradict the constraint, so uv finds no
    solution, or the pins differ. Its error gives the constrained recipe; the old hint's command reproduced the defect.
    Measured with uv 0.11.8 against `main`'s lock: the gate passes with the Dockerfile at 2.15.0 and fails at 2.14.0
    (`No solution found`), while the old form passed both.
  - `requirements.lock` is regenerated with the new recipe. Only its header line changes: the pins are identical, at
    2.15.0, with `--upgrade`.
  - `tests/test_cuda_lock_follows_dockerfile_torch.py` (7 tests) runs each step's own `run:` block against a stand-in
    `uv` and a Dockerfile naming torch 9.8.7: the constraint the bot and the gate pass, the gate's three outcomes,
    both refusals, and the lock's header. juniper-ml's
    `util/ad-hoc/2026-11-29_cascor_worker_lock_bot_mutation_check.py` measured it: the control passes, and all 12
    mutants are killed, among them `main`'s copy of each of the three files.
  - Unchanged: the bot still runs only on a `pyproject.toml` change or a Dependabot push. A pull request that bumps
    `ARG TORCH_VERSION` alone now fails the gate whenever the new torch's dependencies differ from the lock's, until
    both locks are regenerated with the recipes in their headers.
- **The nightly `scheduled-tests.yml` lane runs again under pytest 9.2.0: it selects `-m integration`.** The workflow
  came from juniper-ml's `notes/templates/ci/scheduled-tests.yml` and kept the template's default selector,
  `-m "slow or integration"`, although the template's TODO 2 says a repo without `slow` markers should use just
  `integration`. This repo registers no `slow` marker and runs pytest with `--strict-markers`. From pytest 9.2.0 an
  unregistered marker in a `-m` expression is a usage error under `--strict-markers`, so every leg exited 4
  (`ERROR: Unknown marker(s) in '-m' expression: slow`) on every nightly run from 2026-10-28, the first to install
  9.2.0, through 2026-11-15. pytest 9.1.1 had accepted the same expression (both measured on 2026-11-15 against a
  two-test project).
  - The selector is now `integration`. It selects what the old one did, since `--strict-markers` already refused any
    test marked `slow`.
  - A comment on the step says why. Each leg runs the integration tests the lane ran before the break (the last clean
    run, on 2026-10-26: `5 passed, 511 deselected`).
- **A failing informational Python 3.15 leg no longer shows as a failed check** (the Overtoad's report of 2026-11-15:
  the 3.15 tests "are supposed to produce an informational message without affecting the ability of code to commit,
  push, PR, or merge"). The job-level `continue-on-error` that came with the legs keeps the Quality Gate's
  `needs.<job>.result` green, but on its own a failing leg's check still concludes `failure`: the pull request shows
  a red X and "Some checks were not successful", its merge state reads `UNSTABLE`, and `gh pr checks` and any tool
  that reads every check call it failing. `ci.yml`'s two 3.15 legs pass on `main` today, so none shows red yet; the
  first 3.15 failure would have.
  - Every step of `ci.yml`'s `unit-tests` and `integration-tests` and of `scheduled-tests.yml`'s
    `slow-or-integration-tests` now carries an `id` and `continue-on-error: ${{ matrix.experimental == true }}`, so
    on the 3.15 leg a failing step neither stops the job nor turns its check red. A last step, `Report the
    informational Python 3.15 result` (`if: always() && matrix.experimental == true`), reports each failed step as a
    `::warning` annotation and as a table in the job summary, and emits a `::notice` when every step passed. The
    blocking legs are unchanged: the expression is false on them.
  - Measured on juniper-ml#2578 (head `91591864`): its `Regression Tests (Python 3.15)` check concluded `success`
    while two of its steps failed, and carried the warning annotation naming them.
  - Applied by juniper-ml's `util/ad-hoc/2026-11-15_py315_informational_green_legs.py` (juniper-ml#2578), a textual
    edit checked by re-parsing the workflow: the same steps in the same order plus the report step, and no other job
    changed. `tests/test_dockerfile_cpu_torch_pin.py` still finds `unit-tests`' `Install dependencies` step by name.
- **`lockfile-update.yml` regenerated the locks on release-proposal PRs.** Its `pull_request`
  arm fires on any `pyproject.toml` change, and a release proposal's version bump is one, so the
  `--upgrade` regen ran on `release/**` branches and committed whatever upstream had moved. The
  job now skips a head branch that starts with `release/`, the clause juniper-data,
  juniper-cascor and juniper-canopy have carried since juniper-ml#1099. A version bump cannot
  change dependency resolution, and the required Lockfile Freshness gate is constraint-mode, so it
  stays green on such a PR. **0.6.1 shipped an unannounced lock refresh this way**: the 0.6.1
  proposal (#194) picked up `bca33c99`, which moved `filelock` 3.32.6 → 4.0.1, `fsspec`
  2026.7.0 → 2026.9.0 and `networkx` 3.6.1 → 3.7 in the CPU image lock. Neither the `[0.6.1]`
  notes nor the Release body mention it. An import check of the published 0.6.1 amd64 image
  passed for all three and for `juniper_cascor_worker.worker`.
- **`AGENTS.md` called `Sequence Safety` advisory and said neither sequence-safety workflow
  is a required status check.** Ruleset `juniper-cascor-worker-rules` (14250447) requires
  that context on `main`, so a red run blocks the merge. The section is now titled
  *(Required)*. It says the check sits outside `ci.yml`'s Quality Gate `needs:`, so a green
  Quality Gate does not mean mergeable, and it gives the ruleset query. It also says an Overtoad
  label greens the check for one PR, while `main-verify.yml` runs after the merge and is
  cleared only by the commit trailers. The same claim is corrected in the `docs/REFERENCE.md`
  tree, in `main-verify.yml`'s header, and in `sequence-safety.yml`'s concurrency comment.
  Comment text only in the workflows; the parsed YAML is unchanged.
- **`lockfile-update.yml` could commit an empty lockfile, or empty one lock of the pair.** The
  commit step built its `createCommitOnBranch` payload with
  `--arg contents "$(base64 -w0 requirements.lock)"` and
  `--arg cpu_contents "$(base64 -w0 requirements-cpu.lock)"`. A failure inside a command
  substitution used as a command argument does not trip `set -e`, so a failing or silent `base64`
  handed jq an empty string and the step went on to commit it. A failure on one file alone would
  have committed the other lock regenerated and this one empty, splitting the derived pair. Both
  files are now encoded on their own lines, where `set -e` does stop the step, and an empty payload
  for either is refused (`::error::base64 produced an empty payload -- lockfiles NOT committed`)
  before gh is called. **Latent**: the step runs on `ubuntu-latest`, whose GNU `base64` does not
  fail this way. Found by the flood-3 evaluation (juniper-ml
  `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4).
- **The lockfile regen's own failure message never printed: a GraphQL error ended the step at the
  `gh` line** (`lockfile-update.yml`, banner 0.1.1). `gh api graphql` exits 1, not 0, on a response
  that carries GraphQL `errors` (it writes the body to stdout and `gh: <message>` to stderr; cli/cli
  `pkg/cmd/api/api.go`, `processResponse`), and on an HTTP failure. Called bare under
  `set -euo pipefail`, that exit ended the commit step before its `.errors` check, so
  `createCommitOnBranch failed — lockfiles NOT committed:` was unreachable and a failing run would have logged
  only gh's line. The step now captures gh's exit status and stderr, prints gh's message with the
  `CROSS_REPO_DISPATCH_TOKEN` value masked, and fails with its own diagnostic: the GraphQL `errors`,
  gh's exit status and what to do, or, when the response carries no `errors`, `gh api graphql failed`
  and the branch to check, because that log cannot show whether the commit of the lock pair landed.
  A successful run prints what it printed before. The new `tests/test_lockfile_commit_gh_failure.py`
  runs the step's own shell against a stub gh that fails as the real CLI does (the body on stdout,
  then its message on stderr, then the exit status): eight cases pin both diagnostics, the mask and
  gh's exit status, and all eight fail against the old step; a ninth pins a successful run's exact
  output and its one request carrying both locks. A port of juniper-canopy#814, under the Overtoad's
  ruling 26 (2026-11-12) of the Cursor flood-4 evaluation.
- **Two workflow headers described behaviour their workflows do not have.** `main-verify.yml`
  said the catch-up base is the most recent SUCCESSFUL run. Since #171 the resolver takes the
  newest of the last 20 completed runs whose `Assert screens reached a verdict` step passed, so a
  run with a finding advances the base, and it falls back to the last successful run only after
  that. Four more comments in the file repeated the old claim (the `actions: read` notes in the
  header and on the job, and the base comments in the resolver and screens steps) and now match.
  `claude.yml` said `ANTHROPIC_API_KEY` is set at the org level. This repo is user-owned, so no
  organization secret reaches it; the key is a repository secret (added 2026-10-08), and
  `docs/DEVELOPER_CHEATSHEET.md`'s sentence quoting the old header now quotes the new one. Comment
  text only: `claude.yml` parses identically, and `main-verify.yml` differs only in shell comment
  lines inside its `run:` blocks. Both are flood-3 §4 rows; §4 had left this repo's resolver
  unchecked, and it implements the screened tier.
- **Gitleaks scans a pull request's whole `base..head`, merge commits included** (the port of juniper-data#530 under
  ruling 10 in section 8 of juniper-ml's `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  On `pull_request`, `gitleaks/gitleaks-action` at `e0c47f4f` (v3.0.0) lists the pull request's commits with one
  unpaginated request (30 per page) and scans `--no-merges --first-parent <first>^..<last>` across that page, so
  commit 31 onwards is never scanned, a commit a merge brought into the branch is dropped, and no merge commit's own
  changes are scanned. The first two are latent here: of the 227 pull requests before this change (#1 to #229, read
  on 2026-11-15) the largest has 8 commits, and every one of the 25 merge commits merges `main` into its pull request.
  The third gap is real: no pull-request scan here saw what those merge commits changed themselves (#217, six
  commits, three of them merges of `main`, logged `3 commits scanned.`).
  - `ci.yml`'s `security` job (`Security Scans`, a required check; its name, `needs`, `permissions` and checkout are
    unchanged): the action skips `pull_request` and sets `GITLEAKS_VERSION: "8.24.3"`, the version it already
    resolved to, so a bump of the action SHA cannot split the engine between events; `push` and `workflow_dispatch`
    still run it. Two new steps, juniper-data's shell unchanged, install the same 8.24.3 checked against the
    release's SHA-256 and scan every commit of the event's `base..head` with `--remerge-diff`, behind a `git` filter
    that deletes git's `remerge` notes, refusing octopus merges and SHAs the checkout does not hold. The action
    step's comments described v2.3.9 and now describe v3.0.0; `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24` stays.
  - On a pull request the report is `gitleaks.sarif` in the existing `security-reports` artifact. The action's own
    `gitleaks-results.sarif` artifact is still uploaded on `push` and `workflow_dispatch`, and no longer on a pull
    request.
  - `tests/test_gitleaks_pr_scan.py` (new, 26 cases: juniper-data-client#260's file and one case of this
    repository's): seven static cases pin the wiring, a leak failing the required check included; eleven run the scan
    step's own shell with a stand-in engine; eight run it with the real engine. The unit lane's `pytest tests/`
    collects it on every leg, where the real-engine cases skip. After pip-audit, two new steps install the package
    with its `test` extra (`tests/conftest.py` imports it, and the job installed no pytest) and run the file with
    `GITLEAKS_PARITY_REQUIRED=1` on every event. `util/ad-hoc/2026-11-14_verify_gitleaks_pr_scan_tests_are_not_vacuous.py`
    is its mutation check; CI does not call it.
  - `docs/DEVELOPER_CHEATSHEET.md` (1.1.3) gains § Secret scan (Gitleaks). `AGENTS.md` no longer says the weekly
    `security-scan.yml` runs Gitleaks, at 08:00: it runs Bandit and pip-audit, on Mondays at 06:00 UTC.
- **PyPI now receives the files TestPyPI took: `publish.yml` builds once, and the run checks every upload by sha256
  against TestPyPI** (the Overtoad's directive of 2026-11-15: "deploy to pypi should send the same artifact that was
  already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy,
  might also be helpful here to prevent this from slipping through the cracks again."). `publish.yml` ran
  `python -m build` in its TestPyPI job and again in its PyPI job, so PyPI served a second build of every release:
  0.6.1's wheel is `1b5b7fc0…` on PyPI and `c4bfce97…` on TestPyPI, and its sdist `c69d9439…` against `b2d2a3cb…`;
  0.6.0's files differ the same way. This ports juniper-cascor's fix (juniper-cascor#763, #767), template verbatim.
  - **Build once.** A new `build` job, `Build and Validate`, runs the same commands once (`pip install build twine`,
    `python -m build`, `twine check dist/*`, Python 3.12), records the files' sha256 in `SHA256SUMS` and uploads
    `dist/` and `SHA256SUMS` as one artifact, `juniper-cascor-worker-dist`, kept 90 days so it outlives the `pypi`
    gate (at most 30 days) and the 30-day re-run window. On a re-run attempt its first step,
    `Reuse an earlier attempt's artifact`, finds that artifact and skips the rest of the job. It carries the guard
    `startsWith(github.event.release.tag_name, 'v')`; every release of this repository is tagged `v<version>`.
  - **TestPyPI.** `Publish to TestPyPI` downloads the artifact, checks it against `SHA256SUMS`, uploads it, and
    requires TestPyPI's JSON for the version to list exactly those files with those sha256 (polled up to 20 times,
    15 s apart, for CDN lag; another sha256 fails at once). Its checkout, setup-python and install check stay; the
    install check now quotes its requirement, which clears actionlint's SC2086 (info) there.
  - **PyPI.** `Publish to PyPI` keeps its `pypi` environment and gate, no longer checks out or builds anything, and
    uploads the same artifact after checking it against `SHA256SUMS` and TestPyPI's JSON again; PyPI's JSON is
    checked after the upload.
  - **Only the jobs that upload hold `id-token: write`.** The workflow's `permissions` is `{}`: `Build and Validate`
    gets `contents: read` and `actions: read`, `Publish to TestPyPI` `contents: read` and `id-token: write`, and
    `Publish to PyPI` `id-token: write`.
  - **Recovery, in the Overtoad's order (ruling of 2026-11-15).** A `workflow_dispatch` from the release tag with
    `republish_from_testpypi` runs only `Republish the tested files (dispatch only)`, behind the same `pypi` gate: it
    copies TestPyPI's files for the version to PyPI, each checked against TestPyPI's JSON and, while it exists, the
    release run's `SHA256SUMS`, and builds nothing. It copies those files whatever the release run concluded, so it
    applies only when that run's TestPyPI job succeeded or failed on index lag alone, and only tags after v0.6.1
    carry it. If that fails, within 30 days of the release run use "Re-run failed jobs" on it; otherwise cut a new
    patch version, which is also the only fix for a broken package (a TestPyPI job that failed after its upload for
    a real reason). Never "Re-run all jobs". `AGENTS.md` § Publishing states it briefly;
    `docs/DEVELOPER_CHEATSHEET.md` § Publishing and Recovery carries the ladder and the dispatch command.
    `publish-image.yml` is unchanged.
  - Pinned by the new `tests/test_publish_one_artifact.py` (69 cases), ported from juniper-cascor's: the wiring,
    what this workflow kept, each job's exact step list, no `continue-on-error`, the install check's script and the
    uploads' inputs exactly, every template block and the republish job byte-identical to juniper-cascor's, and
    rehearsals that run each template step's own Python against a stand-in index and GitHub API on 127.0.0.1.
- **The republish job copies nothing a release run did not pass, and the install check can mint no credential**
  (rulings 1 and 2 of 2026-11-16; the port of juniper-cascor#777, the one-artifact template's sweep, to the entry
  above, template verbatim).
  - **The install check has a job of its own** (ruling 2). `Verify the TestPyPI install` needs `Publish to TestPyPI`,
    and `Publish to PyPI` needs both. It installs the package TestPyPI serves, so it holds `contents: read` alone: no
    environment and no `id-token`. Until now the check ran in the TestPyPI job, so pip and the check ran with that
    job's OIDC token-request variables in their environment (the check read only the package's metadata). It keeps
    its `setup-python` (3.12), its `--no-deps` install from TestPyPI alone and its metadata check, now run from
    `$RUNNER_TEMP`; it reads the release's tag through the step's `env`, never pasted into the script by an
    expression, and it checks nothing out. `Publish to TestPyPI` drops its checkout and `setup-python` and holds
    `id-token: write` alone, so the job that can mint runs only the template steps and the upload. The new job's name
    holds "TestPyPI", so juniper-ml's release-train ceremony reads its failure as `HALT_TESTPYPI`.
  - **The install retries, then names index lag.** After its 30 s wait it makes the template's 5 tries, 10 s apart,
    and after the fifth failed install fails with "… is not installable from TestPyPI after 5 tries (index lag?):
    Re-run failed jobs; a real failure repeats".
  - **The check finds the package, not only its metadata** (R4-5 of the sweep's review). `importlib.util.find_spec`
    locates `juniper_cascor_worker` without running it (an import needs the package's runtime dependencies,
    `juniper-config-tools` and `numpy` among them, absent under `--no-deps`), and the check fails unless it is found
    with an origin, through `SystemExit`, which `PYTHONOPTIMIZE` keeps where it would strip an `assert`. It prints
    juniper-cascor's neutral line (`TestPyPI install <version> package at <origin>`), with no "OK" before the check
    has passed. A wheel that held the metadata alone passed before.
  - **The republish job refuses unless the tag's release run passed its TestPyPI jobs** (ruling 1).
    `Find the release run's artifact` takes the tag's newest release run, whether or not its artifact has expired, and
    refuses unless `Publish to TestPyPI` and `Verify the TestPyPI install` concluded success in their latest attempt
    (`GET actions/runs/{id}/jobs?filter=all`, each job's record with the highest attempt); it refuses as well when the
    tag has no release run. Until now it copied TestPyPI's files whatever the release run's jobs concluded.
  - **`PUBLISH_TAG_PREFIX: v`**, the template's third parameter: the republish job takes the version from a tag only
    after it, so a `juniper-cascor-worker-v<version>` tag is refused before any request. The build guard repeats the
    prefix, since a job-level `if:` cannot read `env`, and its comment notes that a future `rc*` or `hf*` tag
    convention must widen it.
  - **Comments**, from the template: the republish job's no longer says the ceremony never reads a dispatch run (since
    juniper-ml#2592 its monitor does), and the PyPI job's says TestPyPI's record witnesses the files the run built,
    whose wheel the install check installed.
  - **Docs.** `AGENTS.md` § Publishing and `docs/DEVELOPER_CHEATSHEET.md` (1.1.5) § Publishing and Recovery
    state the install job and the republish job's gate, and the ladder's new facts: when rung 1 refuses; that a
    TestPyPI job which failed on index lag is re-run ("Re-run failed jobs" uploads the same bytes, which the index
    accepts) while a real install-check failure needs a new patch version; that a Release deleted and published again
    leaves rung 1 refusing the tag; that a failed `Verify PyPI serves exactly these files` comes after the upload, and
    needs a new patch version when PyPI lists files this run did not build, but "Re-run failed jobs" on the run whose
    check gave up waiting for the index (the release run, or the republish's dispatch run); and which tags the ladder
    covers.
  - **Pins**, in `tests/test_publish_one_artifact.py` (121 cases, 69 before): the new job's name, `needs`,
    permissions and lack of an environment; the PyPI job needing both TestPyPI jobs; each job's keys, runner and exact
    steps; no `continue-on-error` and no `if:` beyond the listed ones; no `PIP_*` variable in any `env`; each build
    step's command; the install step's exact script and commands, run from `$RUNNER_TEMP`; no `skip_existing` and no
    `attestations: false`; retention of exactly 90 days; the workflow's name ending in "to PyPI"; and the prefix with
    its guard. The template blocks and the republish job are pinned by the sha256 of each with every `uses:` line
    reduced to its action's name (SWEEP item 23), so a Dependabot bump of an action needs no re-port, and a new case
    pins each action to one ref. The rehearsals run the new find step against the stand-in GitHub API (no release run,
    a failed upload, a failed or unfinished install check, a failed build, a job a re-run carried over, with and without
    GitHub's copies, a failure a re-run repaired, a "Re-run all jobs" whose second attempt failed, each listing order, a
    listing over two pages, an older run that passed behind a newer one that failed, and both prefixes), the fetch step
    against a release run and a TestPyPI that name different files, the install step's own shell against stand-in
    `pip`, `python` and `sleep`, and its package check against a real interpreter, `PYTHONOPTIMIZE` set or not. Each of
    59 edits to a copy of the workflow, one at a time, fails the tests.

### Security

- **`.env.example` no longer ships a guessable `CASCOR_AUTHKEY`.** It set `juniper`, a value
  anyone who reads this public repo knows. The legacy mode's multiprocessing manager checks this
  key before it exchanges pickles, so a manager configured with the sample value accepts pickles
  from anyone who can reach its port. Nothing needed the value. The worker has no default, and
  legacy mode refuses to start without a key. How cascor stores and restores its own manager key is
  cascor's concern, tracked in juniper-cascor#691. At current cascor that key is latent, because
  nothing starts a manager. The line is now empty, with a comment on generating a key, and
  `docs/DEVELOPER_CHEATSHEET.md` no longer describes the sample. The image is unchanged, because
  its Dockerfile copies neither file.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-cascor-worker/blob/v0.7.0/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-worker_v0.7.0.md`
