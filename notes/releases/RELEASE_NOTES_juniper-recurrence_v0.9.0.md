# juniper-recurrence v0.9.0 – :lock: SECURITY RELEASE (MINOR)

**Release Date:** 2026-12-08
**Release Type:** MINOR (security-bearing)
**Priority:** Low: the service never configures Sentry, so juniper-observability 0.4.2's fixes cannot reach it; upgrade with the release's other changes
**Package Affected:** juniper-recurrence

---

This is a security-bearing minor release of `juniper-recurrence` v0.9.0. Its image is the first to carry `juniper-observability` 0.4.2 and `juniper-service-core` 0.7.2 (0.8.1's image locked 0.4.1 and 0.7.1; juniper-recurrence#233 moved the lock after 0.8.1, and no image was published in between), and the package now floors `juniper-service-core>=0.7.2,<0.8.0`, and `juniper-observability[prometheus]>=0.4.2,<0.5.0` under its optional `[observability]` extra. juniper-observability 0.4.2's fixes are all in its Sentry module (it scrubs Sentry transactions as well as error events, redacts parsed cookies and filters four more credential headers; its own notes rate them Medium). This service never configures Sentry and installs no `sentry-sdk`, so none of them reaches it: that floor keeps an environment consistent with the sibling services. juniper-service-core 0.7.2, a plain patch, changes the service only where API keys are configured (`JUNIPER_RECURRENCE_API_KEYS` or `JUNIPER_RECURRENCE_API_KEYS_FILE`): the default `FailedAuthThrottle` that its `SecurityMiddleware` builds now rounds a throttled client's `Retry-After` up instead of truncating it, so a client that waits as told is no longer rejected again. The publish workflows now grant `id-token: write` only to the jobs that upload (`### Fixed`); nothing that ships changes with that. The release also adds an opt-in input `alignment` to `POST /v1/train`, `POST /v1/crossval` and the `train` CLI, reported in every `diagnostics` block, which `juniper-recurrence-client` 0.3.1 cannot send yet, and floors `juniper-recurrence-model` at 0.8.0, which that field needs and which carries the GCV default's abstention, so a default fit can differ from 0.8.1's (`### Fixed`). juniper-ml 0.11.5's `[recurrence]` and `[all]` extras still cap `juniper-recurrence<0.9.0`: an install through them gets 0.8.1, and upgrading through them moves 0.9.0 back to 0.8.1 (`### Changed`).

---

## Security Impact (None: not reachable in this service)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-recurrence` |
| **Fixed in** | 0.9.0 |
| **Vulnerability class** | Fixed by juniper-observability 0.4.2, which this release floors under `[observability]` and which its image is the first to lock; not reachable in this service, which never configures Sentry: sensitive information sent to an external service ([CWE-201](https://cwe.mitre.org/data/definitions/201.html)) |
| **Advisory** | None. Internal findings, fixed in juniper-observability 0.4.2, which its own notes rate Medium: round-42 finding F2 (2026-09-24) and the validation of consolidated-plan item P3-07 (2026-11-08); there is no CVE or Dependabot alert |

---

## Changes in v0.9.0

### Added

- **An opt-in input `alignment` on `POST /v1/train`, `POST /v1/crossval` and the `train` CLI, reported in every
  `diagnostics` block** (#247, R3b; the app half of R3, whose model half is juniper-recurrence-model 0.8.0's #261).
  Which observation the LMU memory holds over each interval `(t[k-1], t[k]]`: `"previous"` (the default, and the
  only drive before this field) holds the interval's starting observation, so the state read at a window's last
  step leaves out the window's last row; `"current"` holds its ending observation, so the last row is read and the
  first never enters. A request that omits the field keeps the drive every earlier release used; against 0.8.1 its
  fit can still differ through the model floor (#246 and #245, under `### Fixed`).
  - `TrainRequest.alignment` and `CrossValRequest.alignment`: `Literal["previous", "current"]`, default
    `"previous"`; any other value is a 422. On `/v1/crossval` every fold's model gets it.
  - `build_lmu_regressor` (`_readout.py`), the one translation point for both routes and the CLI, passes it to the
    model on every rung. **No rung refuses `"current"`** (the Overtoad's ruling of 2026-12-04). The linear readout
    with a GCV-selected ridge, explicit or the service's `default_ridge`, logs `CURRENT_ALIGNMENT_GCV_WARNING` at
    WARNING, once per request (the crossval route's per-fold builds pass `warn_alignment=False`): in juniper-ml's
    LMU equities skill study that pairing raised cross-validated r2 on the absolute next-day return by 0.010 to
    0.030 for four scale-free inputs, but took raw level inputs to -295,856 and returns to -208,059 on the next-day
    return.
  - `ReadoutDiagnostics.alignment` (required): the alignment the fit used, read off the fitted model, on the
    `/v1/train` response, on each fold of `/v1/crossval` and in the CLI's `Readout:` print. The routes'
    `training diagnostics` and `cross-validation diagnostics` log lines carry it with the rest of the block. Being
    required, it makes this release's response models (`juniper_recurrence.schemas`) refuse a `diagnostics` body from
    an older service; `juniper-recurrence-client` returns those bodies as served and reads none of their fields, so
    it is unaffected.
  - The CLI's `train --alignment {previous,current}`, and an `alignment` key in the experiment YAML's `train:` block
    (W-11: an explicit flag wins). A YAML value skips argparse's choices; the model refuses a bad one, and the CLI
    exits 2.
  - juniper-ml's experiment runner (`util/experiments/run_experiment.py`) adds `alignment` to its `train:` allowlist
    (juniper-ml#2917, merged 2026-12-07), forwards it to both routes, and stops a run whose service ignored it (an
    app older than this field answers 200 without applying it: pydantic drops a key the request model does not
    define).
  - The HTTP client cannot send the field yet: `juniper-recurrence-client` 0.3.1's `train()` and `crossval()` take a
    fixed set of keyword arguments, and `alignment` is not among them (juniper-recurrence#267, open). A request sent
    without the client can carry it.
  - Also new, through the model floor and with no app code: juniper-recurrence-model 0.8.0's topology meta and
    snapshot meta carry `alignment`, so from this release `GET /v1/model` (`topology.meta.alignment`) and the snapshot
    routes report it, and a snapshot restores with the alignment it was saved with; one saved by an earlier release
    has none and restores as `"previous"`.
  - **Do not restore a snapshot saved with `"current"` into an older service.** 0.8.1 and earlier run
    juniper-recurrence-model 0.6.0 or older, whose loader ignores the key, so such a snapshot loads there without an
    error, as a `"previous"` model whose predictions differ (juniper-recurrence-model 0.8.0's notes say the same).
- **CI runs the app, model, client and bench lanes' tests on Python 3.15 as well, as an informational leg that
  blocks nothing** (repo-wide, recorded here as the bench is). Phase 1 of the ecosystem's Python 3.15 migration (the
  Overtoad's request of 2026-11-14): 3.15 results are reported, and no merge, commit or deployment waits on them.
  - The `test` jobs of `ci-recurrence-app.yml`, `ci-recurrence-model.yml` and `ci-recurrence-client.yml` gain
    `Test (Python 3.15)`, and `ci-recurrence-bench.yml`'s gains `Bench smoke (Python 3.15)`: an `include` entry
    with `experimental: true`, plus a job-level `continue-on-error: ${{ matrix.experimental == true }}` that is
    true on that leg alone. A red 3.15 leg leaves `needs.test.result` unchanged, so `App`, `Model`, `Client` and
    `Bench required checks`, and the `build` / `docker` jobs that need `test`, are unaffected. No 3.15 context is
    in ruleset `20634527`.
  - The pattern was measured on juniper-data#538 (run 43655144734), with its 3.15 leg failed on purpose: the leg's
    check read `failure`, that repo's gate read the job's result as `success`, and every job that needed it ran.
  - The bench's 3.15 leg also runs on a `juniper-data-published` dispatch. The expression does not depend on the
    event, so a red 3.15 leg leaves that run's conclusion unchanged too.
  - `requires-python`, the classifiers, the ruff and mypy targets, the single-version `Pre-commit (all-files)` and
    `test-torch` jobs, and the image's `python:3.13-slim` base are unchanged.
  - The repository's `AGENTS.md` § Testing and its root `README.md` § Development describe the leg.

### Changed

- **`juniper-recurrence-model` is floored at 0.8.0, and the image lock moves to it** (#247, R3b). The three model
  ranges (`dependencies`, `[torch]`, `[bench-torch]`) are `>=0.8.0,<0.9.0`, where 0.8.1 shipped `>=0.6.0,<0.7.0`:
  the `alignment` keyword and read-only property the new field uses first ship in 0.8.0 (#261, on PyPI since
  2026-12-07), and on 0.7.0 every fit would raise `TypeError`. The image lock pins `juniper-recurrence-model` 0.8.0,
  where 0.8.1's pinned 0.6.0.
  - The ranges reached `>=0.8.0,<0.9.0` in four steps on `main`, none of them released on its own: the ceiling went
    to `<0.8.0` (#259) and then to `<0.9.0` (#263), each before that model release was cut; #252 floored them at
    0.7.0 (under `### Fixed`); and R3b floored them at 0.8.0.
  - R3b's lock move was 0.7.0 -> 0.8.0 alone (TARGETED; 31 pins, unchanged count), with a dated header paragraph;
    0.8.0's PyPI `requires_dist` equals 0.7.0's, so no other pin can move. Against 0.8.1's image this release moves
    three pins: the model, and the two under `### Security`.
  - **juniper-ml does not admit this release yet.** Its newest release, 0.11.5, caps the `[recurrence]` extra, and
    so `[all]`, at `juniper-recurrence<0.9.0` and `juniper-recurrence-model<0.7.0`. So `pip install "juniper-ml[all]"`
    installs 0.8.1, asking for `juniper-ml[all]` and `juniper-recurrence==0.9.0` together fails to resolve, and
    `pip install -U "juniper-ml[all]"` over an environment holding 0.9.0 moves the app back to 0.8.1 and the model to
    0.6.0 (see the snapshot warning under `### Added`). `pip install -U juniper-recurrence` in an environment built
    through juniper-ml installs 0.9.0 past those caps with no warning, and `pip check` stays clean: pip does not
    record which extras were installed, so it does not check a requirement that sits under one.
- **The `[bench]` and `[bench-equities]` extras admit `juniper-data` 0.18.0** (ceiling `<0.18.0` -> `<0.19.0`; floor
  unchanged at `>=0.9.0`). juniper-data 0.18.0 is on PyPI since 2026-12-07, cut under the Overtoad's rulings of
  2026-12-04 and 2026-12-05. juniper-ml's `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`
  (§5, R-DATA-2) has these caps widened before juniper-data's Release, which #265 did on 2026-12-05, so a fresh
  `.[bench,bench-equities]` install resolves it.
  - **What in 0.18.0 reaches the bench.** No synthetic generator changed after 0.17.1 (`_sequence.py` gained one
    docstring sentence). The `equities_seq` rows call `EquitiesSeqGenerator.generate()` with the default feature set,
    whose output juniper-data#564's opt-in `feature_set` leaves byte-identical. juniper-data#486 (W5.7) refuses a
    request that loses one of its named symbols (`IncompleteDataError`, the service's 422) where 0.17.1 returned the
    others, so an `equities_seq_panel` run whose download loses AAPL or MSFT now fails instead of benchmarking one
    ticker.
  - **Tested.** CI's bench lane, `python -m pytest bench/ -ra -p no:dash -p no:playwright` over
    `./juniper-recurrence[test,bench,bench-plots]`, on `main` at `d9f1005f` (the code this release ships) resolved
    juniper-data 0.18.0 and juniper-recurrence-model 0.8.0 from PyPI: 40 passed, 1 skipped (torch absent) on
    Python 3.12, 3.13, 3.14 and 3.15 (run 47885053246, 2026-12-07).

### Fixed

- **Each PyPI publish sends TestPyPI and PyPI the same files, and checks them by sha256** (repo-wide:
  `publish-recurrence-app.yml`, `publish-recurrence-client.yml` and `publish-recurrence-model.yml`; recorded here, as
  repo-wide CI changes are). The port of juniper-cascor#763 and juniper-cascor#767, after the Overtoad's directive
  of 2026-11-15:
  "deploy to pypi should send the same artifact that was already sent to testpypi. an identical hash check, of the
  artifacts after testpypi deploy and prior to pypi deploy, might also be helpful here to prevent this from slipping
  through the cracks again." These publishers already built once and gave both publish jobs one artifact, and every
  release before this change was byte-identical on the two indexes (26 versions compared on 2026-11-15), but nothing
  checked it:
  both uploads set `skip-existing`, which silently keeps an earlier file under the same name; the artifact expired
  after 7 days while the `pypi` gate may wait 30; and "Re-run all jobs" re-ran the build, whose artifact every later
  download takes. juniper-ml's run 38045867684 published a second build of juniper-ci-tools 0.9.1 to PyPI that way.
  - The build job records `SHA256SUMS` and uploads it with the dist as one artifact, kept 90 days. A re-run attempt
    finds that artifact and builds nothing.
  - Each publish job checks the downloaded files against `SHA256SUMS` before it uploads. TestPyPI's JSON must list
    exactly those files and sha256 after the TestPyPI upload, before the install check (whose sparse checkout now
    follows it), and again before the PyPI upload; PyPI's JSON must do the same after the PyPI upload. Neither
    upload sets `skip-existing`.
  - Only the three uploading jobs hold `id-token: write`; it was workflow-level, so the build, which runs the package's
    build backend, could mint an OIDC token. The workflow level is `contents: read`.
  - A dispatch from a release tag with `-f republish_from_testpypi=true` runs a new job alone, `Republish the tested
    files (dispatch only)`: behind the `pypi` gate, it copies TestPyPI's files for that version to PyPI, each checked
    by sha256, and builds nothing. It is the first rung of the Overtoad's recovery ladder (the README's Publishing
    section). A dispatch without the input still re-fires the whole publish.
  - The template steps and the republish job are verbatim copies of juniper-cascor's, applied by juniper-ml's
    `util/ad-hoc/2026-11-15_juniper-recurrence_one_artifact_publish_port.py`. `tests/test_publish_one_artifact.py`
    pins the wiring and what each workflow kept, and runs each template step's own Python against a stand-in index
    and GitHub API on 127.0.0.1. `ci-recurrence-app.yml`'s change filter now names the three publish workflows, so it
    runs on a pull request that edits only one of them.
- **A failing informational Python 3.15 leg concludes green and reports its failures as warnings** (repo-wide,
  recorded here as the bench is; a follow-up to the leg under `### Added`, made before any release carried that
  leg; the Overtoad's report of 2026-11-15: the 3.15 checks "are supposed to produce an informational message
  without affecting the ability of code to commit, push, PR, or merge"). juniper-recurrence#234's job-level
  `continue-on-error` keeps each lane's `required checks` aggregate green, but a 3.15 leg that failed would still
  conclude `failure` on its own check: a red X and "Some checks were not successful" on the pull request, a merge
  state of `UNSTABLE`, and a failing `gh pr checks`. All four 3.15 legs passed on `main` when this landed on
  2026-11-15, so it came before the first red one.
  - Every step of the `test` jobs of `ci-recurrence-app.yml`, `ci-recurrence-model.yml`, `ci-recurrence-client.yml`
    and `ci-recurrence-bench.yml` now carries `id:` and `continue-on-error: ${{ matrix.experimental == true }}`, so
    on the 3.15 leg a failing step neither stops the job nor turns its check red, and the steps after it still run.
    A last step, `Report the informational Python 3.15 result`, names the failed steps in one `::warning`
    annotation, writes every step's outcome to a table in the job summary, and emits a `::notice` when every step
    passed. The blocking legs are unchanged: the expression is false on them.
  - Measured first on juniper-ml#2578 (head `91591864`): its `Regression Tests (Python 3.15)` check concluded
    `success` while two of its steps failed, and carried the warning annotation.
  - Applied by juniper-ml's `util/ad-hoc/2026-11-15_py315_informational_green_legs.py`, a textual edit checked by
    re-parsing each workflow (same steps in the same order, plus the report step; no other job changed).
- **The install check runs in a job that cannot mint a credential, and the republish job copies nothing its release run
  did not pass** (repo-wide: `publish-recurrence-app.yml`, `publish-recurrence-client.yml` and
  `publish-recurrence-model.yml`; rulings 1 and 2 of 2026-11-16, on the one-artifact publish above). This ports
  juniper-cascor's sweep of the template (juniper-cascor#777) to the three publishers, template verbatim, applied by
  juniper-ml's `util/ad-hoc/2026-11-26_juniper-recurrence_one_artifact_sweep_port.py`.
  - **The install check has a job of its own** (ruling 2). `Verify the TestPyPI install` needs `Publish to TestPyPI`,
    and `Publish to PyPI` needs both. It holds `contents: read` alone: no environment and no `id-token`. Until now the
    check ran in the TestPyPI job, so the package it imported ran beside that job's OIDC token-request variables. Its
    steps moved with it: the sparse checkout of the package's `_version.py`, which now keeps no credential
    (`persist-credentials: false`), and the same `--no-deps` install from TestPyPI alone and the same import, now run
    from `$RUNNER_TEMP`, with the version read by its path under `$GITHUB_WORKSPACE`. The TestPyPI job holds
    `id-token: write` alone and ends at its JSON check, and the PyPI job holds `id-token: write` alone too. The new
    job's name holds "TestPyPI", so juniper-ml's release-train ceremony reads its failure as `HALT_TESTPYPI`.
  - **After its fifth failed install, the check names the lag.** It fell through to the rest of the check, whose import
    then failed as if the package were broken; now it fails with "… is not installable from TestPyPI after 5 tries
    (index lag?): Re-run failed jobs; a real failure repeats".
  - **The republish job refuses unless the tag's release run passed its TestPyPI jobs** (ruling 1).
    `Find the release run's artifact` takes the tag's newest release run, whether or not its artifact has expired, and
    refuses unless each of its jobs whose name holds "TestPyPI" concluded success in its latest attempt
    (`GET actions/runs/{id}/jobs?filter=all`, each job's record with the highest attempt). It refuses as well when the
    tag has no release run. Rung 1 of the recovery ladder could otherwise copy files whose install check had failed, or
    never ran.
  - **`PUBLISH_TAG_PREFIX`**, the template's third parameter: `juniper-recurrence-v`, `juniper-recurrence-client-v`
    and `juniper-recurrence-model-v`. The republish job takes the version from the tag only after it, so it refuses
    another package's tag before any request. A plain dispatch now builds only from the workflow's own package's tag:
    from another package's it would publish this package's files under that tag's run.
  - **Comments**: the template's (the republish job's no longer says the ceremony never reads a dispatch run, since
    juniper-ml#2592's monitor reads them; the PyPI job's says TestPyPI's record witnesses the files the run built, whose
    wheel the install check installed) and the workflow-level `permissions` comment (a job's own block replaces it,
    rather than adding to it). The trusted-publisher registration header's `owner` field, which a rename on `main`
    changed after 0.8.1, reads `pcalnon` again, as 0.8.1 shipped it.
  - **Docs**: the README's Publishing section describes each workflow's five jobs, and when rung 1 refuses: a TestPyPI
    job that failed on index lag is re-run ("Re-run failed jobs" uploads the same bytes, which the index accepts), a
    failed install check needs a new patch version, a re-cut Release leaves the tag with no run rung 1 accepts, a failed
    `Verify PyPI serves exactly these files` comes after the upload (a mismatch needs a new patch version; a check that
    gave up waiting is index lag, which "Re-run failed jobs" repeats on the run whose check gave up), and each rung acts
    on the workflow file as of the tag. `juniper-recurrence-client/AGENTS.md` follows it.
  - **Pins**, in `tests/test_publish_one_artifact.py`: the new job's name, `needs`, permissions, steps and lack of an
    environment; the PyPI job needing both TestPyPI jobs; each job's keys, runner and exact steps; no
    `continue-on-error` and no `if:` beyond the listed ones; no `PIP_*` variable in any `env`; each build step's
    command; each install step's exact commands, run from `$RUNNER_TEMP`; no `skip_existing` and no
    `attestations: false`; retention of exactly 90 days; each workflow's name ending in "to PyPI", which juniper-ml's
    monitor requires; each tag prefix with its guard; and each action pinned to one ref. The rehearsals run the new
    find step against the stand-in GitHub API (no release run, a failed upload, a failed or unfinished install check, a
    failed build, a job a re-run carried over, a failure a re-run repaired, a "Re-run all jobs" whose second attempt
    failed, each listing order, a listing over two pages, an older run that passed behind a newer one that failed, and
    each publisher's tag prefix against the others' tags), the fetch step against a release run and a TestPyPI that name
    different files, and each install step's own shell against stand-in `pip`, `python` and `sleep`.
- **`juniper-recurrence-model` is floored past 0.6.0, so the GCV default's abstention holds for every new fit** (#252).
  juniper-recurrence-model 0.7.0 (on PyPI since 2026-12-04) carries #246: when GCV finds that the
  intercept-only fit beats every point of its grid (`null_model: true`), the readout returns that intercept-only fit,
  every feature weight 0 and the bias the train mean. Through 0.6.0 it returned the fit at the best grid point, which
  abstains only while the features stay bounded: one fold of juniper-ml's
  `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` scored r² −3.9e13 at λ = 1,000 against
  −0.00017 for the intercept-only fit. 0.8.1's range, `>=0.6.0,<0.7.0`, admits no release with #246, while its
  README said the fit abstains.
  - #252 floored the three model ranges (`dependencies`, `[torch]` and `[bench-torch]`) at 0.7.0 and moved
    `requirements.lock` 0.6.0 -> 0.7.0 and nothing else; R3b then floored and locked 0.8.0 (`### Changed`), which
    carries #246 as well. `tests/test_pyproject_floors.py` passes unchanged at both steps: the three ranges and the
    image lock agree.
  - 0.7.0's PyPI `requires_dist` equals 0.6.0's, as 0.8.0's equals 0.7.0's, so neither move could shift another pin.
    For the shipped lock (model 0.8.0), pip's resolver, run for Python 3.13 with every other pin as a constraint,
    resolved exactly its 31 pins on x86_64 and on aarch64 (its header records the run); the new pin is a
    pure-Python wheel, and the arm64 pre-flight passes for all 31 pins.
  - 0.7.0 also carries #245: on every rung that standardizes the memory block, the default `"gcv"` linear fit
    included, a memory column that is constant on the training fold (a train spread of at most 1e-8 of its feature's
    scale) is held at its train mean instead of being standardized by that spread.
  - Both apply to a new fit. A snapshot saved by 0.8.1 or earlier restores its saved coefficients and train
    statistics, so a null-model fit saved then still predicts with the best grid point's fit until it is refit.
- **The GCV default's abstention is stated as the behavior, with no model version attached** (#252; findings R2R-4 and
  R2R-5 of #251's independent review). The README, `juniper_recurrence/schemas.py` and the `default_ridge` comment
  described the abstention #246 delivers, which 0.6.0 did not; with the floor at 0.8.0 (#252 set 0.7.0), every new
  fit has it.
  - `juniper_recurrence/settings.py`'s comment on `default_ridge` drops −0.195, the W5.1 artifact's aggregate r²
    measured before #246 on the grid ceiling's fit, and says when the fit abstains: when the intercept-only fit beats
    every grid point. `README.md` says the same, and that `ridge_selected` then still names the best grid point, so a
    refit at that fixed penalty gives the grid point's fit, not the abstention. The comment in `tests/test_settings.py`
    follows.
  - `ReadoutDiagnostics` (`juniper_recurrence/schemas.py`): `ridge_selected`'s description says that when
    `null_model` is true it is still the best grid point, often but not always the grid ceiling 1e3, while the fit is
    the intercept-only model, which no finite penalty reproduces. `null_model`'s says what that model predicts (the
    target's train mean) and when the flag is null, and no longer names a model release. #252 changes no field, type
    or value (R3b's new `alignment` field is under `### Added`).
- **The test suite collects again under opentelemetry-api 1.46.0** (#260; test configuration only, the package is
  unchanged). opentelemetry-api 1.46.0 (PyPI 2026-12-04) warns at import of its private `opentelemetry._logs`
  module, which fastapi 0.165.1 imports during `import fastapi`, so under the suite's `filterwarnings = ["error"]`
  every test module that imports fastapi failed at collection: 13 errors on Python 3.12, 3.13 and 3.14.
  `pyproject.toml`'s pytest configuration ignores that one message as a `DeprecationWarning`; every other warning
  still fails the suite.

### Security

- **The image picks up R-OBS-SC-2's two patches; the package floors service-core at 0.7.2, and
  observability at 0.4.2 under its optional `[observability]` extra.** `requirements.lock` moves
  `juniper-observability` 0.4.1 -> 0.4.2 and `juniper-service-core` 0.7.1 -> 0.7.2
  (juniper-recurrence#233 moved those two pins and nothing else; 31 pins; its header records the
  regeneration). Against 0.8.1's lock the model pin moves too (`### Changed`). The image installs
  that lock (`Dockerfile:36`), and 0.9.0's image is the first published with either patch.
  - **service-core 0.7.2** is the one that changes this service. `app.py` adds service-core's
    `SecurityMiddleware` without a `failed_auth_throttle`, so the middleware builds the default
    `FailedAuthThrottle`. Under 0.7.1 its `Retry-After` was truncated: with 9.4 s of the window
    left it said 9, and a client that obeyed it woke while the window was still closed and was
    rejected again. 0.7.2 rounds the wait up, with the same floor of 1. The throttle counts only
    401s, so it acts only where API keys are configured (`JUNIPER_RECURRENCE_API_KEYS` or
    `JUNIPER_RECURRENCE_API_KEYS_FILE`), after 10 failed attempts from one address within 60 s
    (service-core's defaults); without keys nothing changes.
  - **observability 0.4.2**'s fixes are all in its Sentry module (`configure_sentry` and the hook it
    installs). This service calls neither, however it is installed, and the image has no `sentry-sdk`,
    so that pin is consistency with the sibling services.
  - Regenerated with `--upgrade-package` for the two packages only, compiled onto a copy of the
    lock so every other pin is held (juniper-ml `util/ad-hoc/2026-10-10_targeted_lock_refresh.py`).
    Both new pins are pure-Python wheels, and the arm64 pre-flight passes for all 31 pins.
  - **The floors move in this release** (ruling 1 of 2026-11-09; R19 of juniper-ml's
    `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`):
    `juniper-service-core>=0.7.2,<0.8.0` in `dependencies` and
    `juniper-observability[prometheus]>=0.4.2,<0.5.0` in `[observability]`, where 0.8.1 floored 0.7.1
    and 0.4.1. So `pip install -U juniper-recurrence` moves an environment off service-core 0.7.1.
    It leaves observability alone, since pip does not remember an extra installed earlier: only
    `pip install -U "juniper-recurrence[observability]"` moves an environment off 0.4.1. The lock
    already pins both, so it does not move.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-recurrence/blob/juniper-recurrence-v0.9.0/juniper-recurrence/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`
