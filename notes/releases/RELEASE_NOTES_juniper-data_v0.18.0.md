# juniper-data v0.18.0 – :lock: SECURITY RELEASE (MINOR)

**Release Date:** 2026-12-05
**Release Type:** MINOR (security-bearing)
**Priority:** High: upgrade every juniper-data deployment that reports to Sentry (`JUNIPER_DATA_SENTRY_DSN` set)
**Package Affected:** juniper-data

---

This is a security-bearing minor release of `juniper-data` v0.18.0. Its image moves from `juniper-observability` 0.4.1 to 0.4.4, and its `[api]` extra now floors `juniper-observability>=0.4.3` and `juniper-service-core>=0.7.2`. Since 0.4.2, `configure_sentry`, which the service calls at startup, scrubs Sentry transactions as well as error events, redacts the request's parsed cookies and filters four more credential headers. Under 0.4.1, which the 0.17.1 image installs, once `JUNIPER_DATA_SENTRY_DSN` was set, a request's `Sec-WebSocket-Protocol`, `X-CSRF-Token` and `X-XSRF-Token` headers reached Sentry in every error event and transaction, whatever `send_pii` said. With `JUNIPER_DATA_SENTRY_SEND_PII` on (opt-in, off by default), every sampled transaction also carried the raw `X-API-Key`, and a cookie under any name the SDK's denylist lacks reached events and transactions alike. A deployment with no Sentry DSN sent nothing to Sentry. Not fixed here, and left by juniper-observability 0.4.4's notes for 0.4.5 (R-OBS-SC-3) to decide: with a DSN set, a client address in a `Forwarded`, `X-Client-IP`, `CF-Connecting-IP`, `True-Client-IP` or `X-Cluster-Client-IP` header reaches error events and sampled transactions (spans, on sentry-sdk 3.x) raw, whatever `send_pii` says, and a Sentry Log carries a log record's `extra` fields raw. Where sentry-sdk 2.x is installed (the image installs 3.0.2), a request-body field whose name the SDK's denylist lacks is sent raw too. The release's other `Security` entries harden CI's Gitleaks scans and change nothing that ships. It also changes a default: an `equities` or `equities_seq` request that loses some of the symbols it names now gets 422, where 0.17.1 minted a dataset without them (`### Changed`).

---

## Security Impact (Medium)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-data` |
| **Fixed in** | 0.18.0 |
| **Vulnerability class** | Fixed by juniper-observability 0.4.2, which this release's image supersedes (it installs 0.4.4) and its `[api]` extra floors past (`>=0.4.3`): sensitive information sent to an external service ([CWE-201](https://cwe.mitre.org/data/definitions/201.html)) |
| **Advisory** | None. Internal findings, fixed in juniper-observability 0.4.2, which its own notes rate Medium: round-42 finding F2 (2026-09-24) and the validation of consolidated-plan item P3-07 (2026-11-08); there is no CVE or Dependabot alert |

---

## Changes in v0.18.0

### Changed

- **A correction to 0.17.0's notes: #437 changed a contract, and they did not mark it breaking** (P3 D-07,
  Overtoad ruling 2026-11-06). Since 0.17.0, `equities_seq` is a `regression` generator at `generator_version`
  6.0.0, so an artifact minted at 6.0.0 stores `null` for `n_classes` and `class_distribution`, which a 5.0.0
  artifact filled in. A client that reads either field from an `equities_seq` artifact minted by 0.17.0 or later
  gets `null`; one minted earlier keeps its values under its own `dataset_id`. `CHANGELOG.md`'s `[0.17.0]` entry
  for #437 now carries the BREAKING tag; the 0.17.0 Release body and its artifacts are unchanged.
- **BREAKING (default): the equities generators record every symbol they lose, refuse a lost requested one by
  default, guard the return targets, and say whether the price response carried the action
  columns** (W5.7 of juniper-ml
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`:
  F-P5, F-P6, F-P8; the motivating case is
  `notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md` §1.1, two mints
  of one `dataset_id` 85 s apart, the second lacking the action columns and served as complete).
  - **The default changes.** A request that names its symbols and loses some of them now gets **422**, where
    0.17.1 minted a silently partial dataset; one that gets no usable data for any of them still gets the older
    `No data could be retrieved` (400). A caller that relied on the silent shrink sends `allow_truncation: true`
    (or the deployment sets `JUNIPER_DATA_EQUITIES_ALLOW_TRUNCATION`) and reads `data_quality.dropped_symbols`.
  - **Lost symbols (F-P5).** Both generators let the universe shrink in silence: a ticker whose
    download raised was logged and skipped, one that returned nothing was logged at INFO and
    skipped, and the artifact was indistinguishable from a complete one. The conditioning loop is
    now one shared `EquitiesGenerator._condition_universe`, which records each lost ticker with its
    reason, and `_apply_incomplete_policy` treats a lost **requested** symbol like an unrescued
    fundamental: **422** `IncompleteDataError` under the shut gate (`rows_affected` 0; the message
    offers `allow_truncation` only, since no rows exist for `incomplete_rows` to accept or drop),
    minted without it and recorded under **`data_quality.dropped_symbols`** (symbol → reason) with a
    WARNING under the open gate. A lost ticker of the default universe is recorded, never refused.
    For `equities_seq` a ticker that conditions to too few rows for one window is a loss too,
    classified before the policy; it keeps its `ticker_vocab` slot with zero windows, so the code
    allocation — and every existing `dataset_id`'s arrays — are unchanged.
  - **The close guard (F-P6).** `return` / `log_return` over a zero, negative or non-finite
    `close` / `next_close` produced ±Inf / NaN in `y_reg`, caught only by the recurrence reader
    after the artifact was minted and cached. `_check_return_target_inputs` refuses per ticker,
    before the target is computed, with a **400** `ValueError` naming the symbol, the row count
    and the first offending session. `next_close` is not guarded (a zero price is a value there).
  - **The action columns (F-P8).** `_condition_one` zero-filled `dividend` / `split_ratio` when the
    response lacked them, with no log line, under the comment "absent means none happened".
    yfinance adds both columns, zero-filled, under `actions=True`, so an absent column is an
    anomalous response (or a cache file written from one). The zero-fill is unchanged; the
    generator now logs it at WARNING and records **`data_quality.actions_present`** (symbol → bool,
    every symbol in the arrays). It cannot tell an incomplete response from "no actions in range",
    so this is recorded, never refused: refusal is a request-level choice. The `equities_seq`
    module docstring and `docs/REFERENCE.md` § Equities Data Quality Annotation document that
    **`dataset_id` is request-addressed** and the meta `checksum` is the content fingerprint.
  - `build_data_quality_meta` gains `dropped` / `actions_present` and returns `None` only when every
    category is clean; the block gains `dropped_symbols` and `actions_present` (both always present
    when the block exists). The `symbols` field description states the rule.
  - **`generator_version` is not bumped** (`equities` 5.0.0, `equities_seq` 6.0.0), as for W1.8: a
    refused request mints nothing, and every request that still mints emits the arrays it emitted
    before. An artifact whose `data_quality` has no `actions_present` key predates this change.
  - Pins: `juniper_data/tests/unit/test_equities_producer_guards.py` (new, 35 tests). The OHLCV
    fixtures of the equities test modules now carry `Dividends` / `Stock Splits` columns — the
    real shape of a yfinance response — so a fixture without them is the anomaly under test;
    `test_absent_action_columns_mean_zero_not_missing` asserts the annotation, and the four
    skip-branch tests (`test_unknown_symbol_skipped_not_fatal`,
    `test_generate_skips_ticker_whose_download_raises`, `test_generate_handles_ticker_with_no_data`,
    `test_generate_skips_ticker_shorter_than_lookback`) open the gate and assert the record.
  - Applied by juniper-ml `util/ad-hoc/2026-10-19_apply_w5_7_producer_guards.py`.
- **The CI/CD and product docs record the `@claude` checkout pin, what `Documentation Links` runs, the Gitleaks
  ruleset, and all 16 generators with their sequence windowing.** Four Cursor fleet drafts (juniper-data#509, #510,
  #511, #515) from juniper-ml's 2026-11-06 flood-4 census, carried as one change on `main` at `28078558`, with 70 of
  their claims re-checked against `main` and the pinned upstream sources. Each touched doc's stamp is bumped once.
  - `@claude` on an open pull request (#509): claude-code-action v1.0.265 checks out the head SHA it loaded, and fails
    with `was updated after the trigger` when the branch moved at or after the mention.
    `docs/ci_cd/CICD_REFERENCE.md` § Open pull request checkout, plus troubleshooting in the manual and quick start.
  - `Documentation Links` is four commands, and pre-commit runs only the first (#510): the link check, then
    `juniper-lint-workflow-paths`, `juniper-lint-agents-md-version` and `juniper-lint-agents-md-header`
    (`juniper-ci-tools` 0.9.1). `agents-md-touch-up.yml` verifies the date and never commits.
  - The Gitleaks ruleset, the 8.24.3 engine pin and each event's scan range (#511): `CICD_MANUAL.md` § Gitleaks
    ruleset and `CICD_REFERENCE.md` § Gitleaks engine.
  - All 16 registered generators, and a new `docs/REFERENCE.md` § Sequence Windowing (#515), linked from
    `DEVELOPER_CHEATSHEET.md`, `DOCUMENTATION_OVERVIEW.md`, `QUICK_START.md` and `USER_MANUAL.md`.
  - **Corrected on the way in.**
    - `CICD_REFERENCE.md`'s pin table still had `actions/setup-python` at v7.0.0 (`5fda3b95…`), although #507 moved
      all seven workflows that use it to v7.1.0 (`6d4fd22b…`). #509 also called the other rows unchanged since
      2026-10-29, but #503 had added `agents-md-touch-up.yml` to the `actions/checkout` row. The table was re-derived
      from all 14 workflows: 15 rows (18 pinned actions), and no other row disagrees.
    - #511 quoted gitleaks' refusal of a rule with no regex as `both regex and path are empty`. 8.24.3 prints
      `both |regex| and |path| are empty, this rule will have no effect` (`config/rule.go`), which the manual now
      quotes. Its troubleshooting entry said the self-test fails before collection; with parity required and no
      binary, collection succeeds and the tests that need the binary error at setup.
    - The claude-code-action version and the `0.17.1` versions are dated rather than stated as the current pins. A
      closed pull request's branch comes from the default branch, not its base. Locally the link-check hook runs only
      when the commit includes a `.md` file; CI's `Pre-commit` job runs it on every push, so there a red link check
      beside a green `Pre-commit` points at the two resolving different `juniper-doc-tools` releases.
- **The docs record how the failed-auth throttle keeps and drops rows, the image `Publish manifest` gates, the
  TestPyPI install check and `scripts/check_module_coverage.py`'s two `PASS` lines.** One Cursor fleet draft
  (juniper-data#521) from round 2 of juniper-ml's flood-4 disposition, carried on `main` at `4f04fc8d`, with its
  claims re-checked against `main`'s code and workflows. Each touched doc's stamp is bumped once.
  - `docs/REFERENCE.md` § Failed-Auth Throttle Retention: when a window ends, what cleanup keeps, the 10,000-row cap,
    and the six `test_middleware.py` tests that pin them. `DEVELOPER_CHEATSHEET.md` links it from two rows.
  - `docs/REFERENCE.md` § TestPyPI install check and § Publish manifest gates, linked from `CICD_MANUAL.md`,
    `CICD_REFERENCE.md` and `DEVELOPER_CHEATSHEET.md` (`CICD_QUICK_START.md` links the manifest gates only).
  - The pre-push coverage hook's `PASS` lines, in `docs/REFERENCE.md` § Coverage Gates, the three CI/CD docs and
    the cheat sheet.
  - **Corrected on the way in.**
    - #521's pin table missed the three `FailedAuthThrottle` tests juniper-data#518 added, which pin the section's
      rollover, cleanup and cap claims. All six are listed.
    - It said the cap keeps "the most recently recorded" rows. The trim keys on `window_start`, the first failure
      of a window, so a source that keeps failing inside one window can be dropped before sources that failed
      less recently.
    - A cheat-sheet row's symptom was `PASS: All` printed with a module under 85%, which the script never prints.
      The symptom is now a push that passes with a module under 85%.
    - Three troubleshooting entries explained `manifest list references ... verified build digests` by the pushed
      digest being an OCI index. The merge job already resolves that, so they now say the error means the list
      does not name exactly the images the build jobs verified.
    - "Four checks ... fail the run for a reason the job used to be able to miss" now reads "Five checks ... can fail
      the run": the workflow's history does not show the four listed as fixes, and the CPU-only `docker run` that ends
      `Verify published image is CPU-only` is a fifth.
    - It said `latest` is added only on a release, and that a manual run adds only `dispatch-<sha>` because the semver
      rules match nothing on that event. metadata-action's semver rules read the ref, not the event, and its default
      `latest=auto` flavor adds `latest` to a non-prerelease match, so a manual run from a `vX.Y.Z` tag re-points
      `X.Y.Z`, `X.Y` and `latest`.
    - A release whose tag the semver rules missed has already pushed `:latest` when the version-tag check fails it.
      `docs/REFERENCE.md` says so, in place of a "Do not" about a green merge job that applied only `:latest`,
      which that check makes impossible.
- **`make coverage` runs CI's per-file coverage gate too, so it can now fail where it used to pass (Overtoad ruling
  2026-11-01).** `util/run_coverage.bash` (0.2.0) adds `--cov-report=json:reports/coverage.json` to the unit-lane run.
  After the aggregate gate and `scripts/check_module_coverage.py`'s advisory listing, it runs
  `juniper-coverage-gap-map --coverage-json reports/coverage.json --enforce`, the `Unit Tests + Coverage` step: 90%
  statement coverage per file, 95% pooled per sub-module.
  - **The tool.** `juniper-ci-tools` was not a project dependency. When `juniper-coverage-gap-map` is not on `PATH`,
    the script exits 2 before the tests and names CI's pin, which was then
    `pip install "juniper-ci-tools>=0.9.0,<0.10.0"`. Since #555 (under `### Added`) the `test` extra carries
    `juniper-ci-tools>=0.10.1,<0.12.0`, which the script names instead.
  - **The docs.** `Makefile`, `AGENTS.md` and `docs/REFERENCE.md` § Coverage Gates said it skipped the per-file gate,
    and now say it runs it.
  - **Measured locally.**
    - Without the tool on `PATH`, the script exits 2 at once and runs no test.
    - With `juniper-ci-tools` 0.9.1 on `PATH`, the whole script exits 0 in 114 s. The results: 2,213 tests passed,
      aggregate 97.82%, and `Enforcing gate: PASS  (per-file statement >= 90.0%, sub-module pooled >= 95.0%)`.
  - **Where it was found.** juniper-data#500's lane, carried in juniper-ml's flood-3 record
    (`notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4).
- **`agents-md-touch-up.yml` pins `actions/checkout` to a commit SHA (Overtoad ruling 2026-11-01).** It checked out with
  the `v7.0.1` tag, the one exception to the SHA pins in `.github/workflows/`. It now uses
  `3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1`, the SHA that tag resolves to and the one the other workflows
  use. `docs/ci_cd/CICD_REFERENCE.md` drops the exception and lists the workflow in the pin table. The same tag pin
  stood then in the other seven repositories' copies of this workflow, juniper-ml's included; each of the seven
  has since moved to the same SHA pin.
- **A failed Bandit SARIF upload, or a missing SARIF, now fails `Security Scans` on a pull request (Overtoad ruling
  2026-10-30).** `.github/workflows/ci.yml`'s upload step is `continue-on-error: ${{ github.event_name != 'pull_request' }}`,
  as in juniper-cascor#735, and on a PR it runs even when bandit wrote no SARIF. The required `Bandit` check is created
  by code scanning from that upload, so before this a failed upload, or a bandit that wrote no file
  (juniper-canopy#780's failure), left the PR waiting for a context that never posted while `Security Scans` stayed
  green. Every other event keeps the old tolerance: the `hashFiles` guard skips the step when there is no SARIF, and a
  failed upload leaves the job green. `docs/REFERENCE.md` § GitHub Actions Workflows says so. Found in the 2026-10-08
  flood-3 disposition (juniper-ml `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §8).
- **`notify-consumers.yml` tells juniper-canopy about a release too.** The matrix is
  `[juniper-recurrence, juniper-canopy]`: canopy's `juniper-data Schema Drift` workflow (juniper-canopy#777,
  merged 2026-10-27) listens for `juniper-data-published`, sets no `run-name:`, and checks the released
  version's generator schemas against its snapshots. `docs/REFERENCE.md`, `docs/ci_cd/CICD_MANUAL.md` and
  `docs/ci_cd/CICD_REFERENCE.md` name both consumers, and `test_notify_consumers_dispatch.py` pins the two-repo
  matrix. `CROSS_REPO_DISPATCH_TOKEN` can dispatch into canopy: the `workflow_dispatch` re-send for 0.17.1, run
  just after the merge (2026-10-30, run 41027844552), started canopy's `juniper-data Schema Drift` for 0.17.1
  (run 41027857909), which passed.
- **Temporary files go in the repo's gitignored `tmp/`, never `/tmp` (Overtoad directive, 2026-10-26), and the
  Overtoad's rulings on it are applied.** `/tmp/` is ignored, the one test that wrote under `/tmp` uses
  `tmp_path`, and `AGENTS.md` § Temporary files carries the rule and the rulings, retention included.
  `juniper-check-doc-links` passes `--exclude tmp` in the pre-commit hook and in CI, and `.dockerignore` lists
  `tmp/` (beside the `*.tmp` file suffix); nothing keeps pytest out of it, and counting scripts are to choose
  their scope as to `tmp/` deliberately (the Overtoad's revised ruling).
- **The image's dependency lock moved** (`requirements.lock`): Dependabot #480, #485, #491, #504, #506, #526, #544,
  #548 and #557, the lock moves in #525 (under `### Security`), #554 and #555, and #561. From 0.17.1's image to this
  one, 56 pins differ. The wheel's declared requirements move only where this release's other entries say (#554's
  floors, #555's `juniper-ci-tools` in the `test` extra, and the `juniper-service-core>=0.7.2` floor under
  `### Security`); this entry is the image (`Dockerfile:33` installs the lock).
  - **Replaced or removed.** `huggingface-hub` 1.33.0 -> 2.5.0 takes `httpx2` and `httpcore2` (2.17.0, with
    `truststore` 0.10.5) in place of `httpx` 0.28.1 and `httpcore` 1.0.9 (#480). `aiohttp`, which `fsspec` pulled,
    leaves with `aiohappyeyeballs`, `aiosignal`, `attrs`, `frozenlist`, `multidict`, `propcache` and `yarl` (#544,
    which also moved `fsspec` to 2026.9.0 and `datasets` to 5.2.0). `python-dateutil` 4.0.0 drops `six` and takes
    `tzdata` 2026.6, and `yfinance` 1.8.0 drops `multitasking` (#491, #504, #506).
  - **Major versions.** `sentry-sdk` 2.71.0 -> 3.0.2: 3.0.0 came with #548, and the Sentry DSN entry under `### Fixed`
    has what it broke and how #554 repaired it. Also `pillow` 12.3.0 -> 13.0.0, `pyarrow` 25.0.1 -> 26.0.1,
    `python-dateutil` 2.9.0.post0 -> 4.0.0, `cachetools` 7.2.0 -> 8.0.5 and `soupsieve` 2.10 -> 4.1.4.
  - **The service stack.** `fastapi` 0.142.2 -> 0.165.0, `starlette` 1.7.0 -> 1.10.0, `uvicorn` 0.54.0 -> 0.55.0,
    `pydantic` 2.13.5 -> 2.14.4, `pydantic-settings` 2.15.0 -> 2.16.3, `juniper-observability` 0.4.1 -> 0.4.4 (0.4.4
    came with #557) and `juniper-service-core` 0.7.1 -> 0.7.2 (`### Security` has the two patches).
  - **The data stack.** `pandas` 3.0.6 -> 3.1.2, `numpy` 2.5.3 -> 2.5.5, `datasets` 5.0.1 -> 5.2.0, `yfinance`
    1.7.0 -> 1.8.0 and `curl-cffi` 0.16.3 -> 0.17.0. The other 20 pins move by a minor or patch version.

### Added

- **`equities_seq` takes an opt-in scale-free `feature_set` (juniper-data#560).** `"levels"`, the default, is the 15
  level columns, unchanged. `"log_return_range"` replaces them with `log_return` = ln(close_t / close_{t-1}) (a
  ticker's first row uses its own open) and `log_range` = ln(high_t / low_t). It is R4 of juniper-ml's
  `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` (D, F.1), whose prototype of these two
  inputs raised the LMU's linear/GCV mean cross-validated r² on the absolute next-day return from -0.934 to +0.077.
  - **Only the columns of `X` change.** The rows, windows, dates, `dt`, `target_dt` and both targets are what the same
    request returns under `"levels"`. The fundamentals options still decide which rows exist.
  - **No existing `dataset_id` moves.** `EquitiesSeqParams` leaves the field out of `model_dump()` while it holds
    the default, so a request that omits it or states `"levels"` hashes, and stores `meta.params`, exactly as before.
    Pinned against three ids computed on `main` before the field. `generator_version` stays `6.0.0`.
  - **Refusals (400):** `normalize_features=true` with the scale-free set, decided before the cache; and a ticker with
    a non-positive or non-finite price that a column reads.
  - It matches the study's `ret_range` prototype, to float32 rounding, on every step of a window but the first, where the prototype used the
    window's own open as the previous close. `docs/REFERENCE.md` § equities_seq Feature Set and the API reference
    document it; `tests/unit/test_equities_seq_feature_set.py` pins it.
- **`util/run_tests.py` runs any subset of the tests locally, with the commands CI runs.** A thin `RepoSpec` over the
  shared engine, `juniper_ci_tools.run_tests` in juniper-ci-tools 0.10.1: step 5 of § 4.3 of juniper-ml's
  `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`. It reads the lanes from the
  workflows on every run: `unit-tests` and `integration-tests` (`all`), and `security`, `slow-tests` and
  `slow-or-integration-tests` (`optional`). `slow-tests` is optional because its `if:` runs it only on a schedule or by
  hand; `security` is opted in, since it needs the gitleaks binary. `docs/REFERENCE.md` § Running Tests Locally
  documents it, and `AGENTS.md` lists it in place of the coverage command, which `docs/REFERENCE.md` keeps.
  - **The pin is `juniper-ci-tools>=0.10.1,<0.12.0`** (the Overtoad's ruling B of 2026-11-30, § 9.4 of juniper-ml's
    `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md`): in the `[test]` extra, which
    every job that runs pytest installs through `.[all]`, in the script's `ENGINE_REQUIREMENT`, and in `ci.yml`'s per-file
    gate and `dependency-docs` installs, which were `>=0.9.0,<0.10.0` and would have replaced the engine with 0.9.1.
    0.10.0 cannot read `slow-tests`' `rc=0` / `|| rc=$?` step, so the script refuses it, and an engine at 0.12.0 or later,
    as it refuses a missing one: it names the install and exits 3. `ci.yml`'s `docs` job, `sequence-safety.yml` and
    `main-verify.yml` keep `>=0.9.0,<0.10.0`: they install juniper-ci-tools alone, and no lane reads them.
  - `util/run_coverage.bash` (0.2.1) names the new range when `juniper-coverage-gap-map` is missing, and
    `test_run_coverage_gates.py` pins it. `docs/REFERENCE.md` § Coverage Gates, `docs/testing/TESTING_QUICK_START.md`
    and the three CI/CD docs name it for the per-file gate and `dependency-docs`; each touched doc's stamp is bumped once.
  - `juniper_data/tests/unit/test_run_tests.py` (`unit` marker, so `unit-tests` collects it) pins the spec against the
    real workflows and the docs, through the engine's public API only.
- **CI runs the unit tests on Python 3.15 as well, as an informational leg that blocks nothing.** Phase 1 of the
  ecosystem's Python 3.15 migration (the Overtoad's request of 2026-11-14): 3.15 results are reported, and no merge,
  commit or deployment waits on them.
  - `unit-tests` gains `Unit Tests + Coverage (Python 3.15 on ubuntu-latest)`, an `include` entry with
    `experimental: true`. The job's existing `continue-on-error: ${{ matrix.experimental == true }}` applies to that
    leg alone, so a red 3.15 leg leaves `needs.unit-tests.result`, the Quality Gate and the jobs that
    `needs: [unit-tests]` unchanged. The context is not in ruleset 14748749.
  - Measured on juniper-data#538 (run 43655144734), with the 3.15 leg failed on purpose by a temporary last step: the
    leg's check read `failure`, the Quality Gate printed `Unit Tests: success` and passed, and `build`,
    `integration-tests`, `dependency-docs` and `docker-build` ran. Every real step of that leg passed on CPython
    3.15.2: 2401 passed, 14 skipped, 98.12% coverage.
  - `scheduled-tests.yml`'s `Slow / Integration Tests` matrix gains the same informational 3.15 leg. Its job name now
    spells out the `(<version>)` suffix GitHub used to append, so the three existing legs post the same names.
  - `requires-python`, the classifiers, the mypy and ruff targets, pre-commit and the Docker base are unchanged.
  - `docs/ci_cd/CICD_MANUAL.md`, `docs/ci_cd/CICD_REFERENCE.md` and `docs/REFERENCE.md` describe the leg.
- **The daily `Scheduled Tests` workflow also runs the 41 benchmarks, untimed, as a smoke run.** The Overtoad's ruling
  of 2026-11-14: `scheduled-tests.yml`'s selector `-m "slow or integration"` becomes
  `-m "slow or integration or performance"`, so the pytest-benchmark benchmarks in `juniper_data/tests/performance/`
  (marked `performance`, which no workflow selected) run on each of its daily legs: 3.12, 3.13, 3.14 and the
  informational 3.15 leg. The lane now collects 130 tests (was 89): the 41 are added and none is lost.
  - Timing stays off. `pyproject.toml`'s addopts pass `--benchmark-disable` and the workflow passes no
    `--benchmark-enable`, so pytest-benchmark calls each benchmarked function once and records no statistics. The lane
    catches a benchmark that breaks, not one that slows down.
  - It gates no pull request: the workflow runs only on its schedule and on manual dispatch, and no ruleset requires
    its contexts. A failure on the 3.15 leg fails neither its job nor the run (`continue-on-error`).
  - Measured with the step's own command in fresh virtual environments holding the `[all]` dependencies (pytest
    9.2.0, pytest-benchmark 5.3.1): 130 passed, the 41 included, on CPython 3.14.4, 3.12.16 and 3.15.2. The 41 took
    about 0.2 s of test time there, and the lane's wall time moved by less than its run-to-run spread, because the
    lane already imports every test module before it deselects any. Run on their own, they took 2.2 s (3.14) and
    1.4 s (3.12).
  - `juniper_data/tests/unit/test_scheduled_tests_selector.py` (new, 4 tests, in the unit lane) pins the selector,
    the untimed run, the default shell and the two triggers. Seven mutants of the workflow and of the addopts each
    fail it.
  - `AGENTS.md`, `docs/testing/TESTING_MANUAL.md` and `docs/testing/TESTING_REFERENCE.md` said that no workflow runs
    the benchmarks; they now say that this lane runs them, untimed. `docs/REFERENCE.md`'s Scheduled Tests row, the two
    testing documents and a comment in `juniper_data/tests/integration/test_security_integration.py` quote the new
    selector.
- **Tests pin the coverage gates, the Bandit SARIF upload, the image `Publish manifest` job, the TestPyPI install
  check and the failed-auth throttle.** Five Cursor fleet drafts (juniper-data#512, #513, #514, #516, #517) from
  juniper-ml's 2026-11-06 flood-4 census, carried as one change on `main` at `28078558`.
  - `test_bandit_sarif_upload.py`, `test_check_module_coverage.py` and `test_run_coverage_gates.py` (#512) pin the
    upload step's `if` and `continue-on-error`, `scripts/check_module_coverage.py`'s pass-with-warnings summary, and
    `util/run_coverage.bash` behind `make coverage` (#502, #503).
  - `test_publish_image_manifest_identity.py` (#513) and `test_publish_manifest_tag_gates.py` (#514) run
    `publish-image.yml`'s own shell under `bash -e`, as the runner does, with a stub `docker`: the digest-identity
    check, then the tag gates (no tags, both linux arches, a release's `X.Y.Z` tag) and the job's `if` and `needs`.
  - `test_testpypi_install_verify.py` (#516) runs `publish.yml`'s `Verify TestPyPI install` step with stub `sleep`,
    `pip` and `python`: TestPyPI only, `--no-deps`, and a failed install or version check fails the step.
  - `test_middleware.py` gains three `FailedAuthThrottle` tests (#517): the cap drops the oldest rows, cleanup keeps a
    row until two windows have passed, and a rolled-over window counts the next failure as 1.
  - **Fixed on the way in.**
    - #514 ran `/usr/bin/bash`, which macOS does not have, so the required `Python 3.12 on macos-latest` lane failed
      it. It now resolves `bash` from the `/usr/bin:/bin` its shell sees, as #513 does, and fails rather than skips
      when there is none there.
    - #513 and #514 ran the steps under `bash -eo pipefail` and called that GitHub's default. A step that names no
      `shell:` runs as `bash -e {0}` (the v0.17.1 `Publish manifest` log shows `/usr/bin/bash -e {0}`); naming
      `shell: bash` is what adds pipefail. Both now run `bash -e`, and their docstrings say so.
    - #516's docstrings said the step compares the installed version with the tag. It only reads the installed
      metadata; pip's `juniper-data==<version>` pin is what matches the tag. Its assert message said a named shell
      drops `-e`: `shell: bash` and `shell: sh` keep it, and only a custom template such as `bash {0}` drops it.
- **Tests pin the request-body cap at exactly `max_bytes`, the lost-symbol refusal under an explicit `false`, the
  sequence-window cut equalities and the three-way temporal clamp.** Four Cursor fleet drafts (juniper-data#520, #522,
  #523, #524) from round 2 of juniper-ml's flood-4 disposition, carried as one change on `main` at `4f04fc8d`.
  Production behaviour is unchanged.
  - `test_request_body_exact_cap.py` (#520): `RequestBodyLimitMiddleware` delivers a body of exactly `max_bytes`,
    declared or chunked with no `Content-Length`, and answers 413 one byte later without running the route; a cap of
    0 still accepts an empty body. `test_middleware.py` sends no body at the cap or one byte over it, so it stays
    green when either comparison becomes `>=`.
  - `test_equities_lost_symbol_gate.py` (#522): an explicit `allow_truncation=false` still refuses a lost requested
    symbol with `IncompleteDataError` on `equities` and `equities_seq` while `JUNIPER_DATA_EQUITIES_ALLOW_TRUNCATION`
    is on, `incomplete_rows='drop'` included. The 422 body names the alphabetically first eight symbols, and
    `IncompleteDataError.unrescued` keeps every one. `docs/REFERENCE.md` § Equities Data Quality Annotation says so
    under "A lost requested symbol is refused by default", and its Pins table lists the class.
  - `test_sequence_windowing_cut_boundary.py` (#523): `window_one_ticker` puts a target that lands on a cut in the
    later split, and the embargo keeps a window whose first step is on the cut. `test_sequence_windowing_leakage.py`
    stays green when those `<` comparisons become `<=`; the `_sequence.py` module docstring now says so.
  - `test_temporal_split_indices.py` (#524): `temporal_split_indices` keeps a row in each partition from three rows
    up (and not below), rounds half to even, and refuses ratios that sum to 1.0.
  - **Fixed on the way in.**
    - #520's chunked-body docstring said checking each chunk on its own, or using `>=`, "accepts the cross and rejects
      the exact landing". Each mistake does one of the two: a per-chunk check accepts the cross, and `>=` rejects the
      exact landing. The docstring now says which.
    - #522 put its pin row above `TestCloseGuard` and `TestDescriptorAndError`, whose File cell reads "same", so both
      would have named the new file. The row now follows them.
    - #522's docstring said the explicit-`false` tests stay green if the lost-symbol site ORs an explicit `false`
      with the deployment opt-in. The gate is shared: an `or` in `_resolve_incomplete_policy` already fails
      `test_equities_seq_deployment_policy.py`. What they miss is the lost-symbol branch itself, and the docstring
      now says that.
    - #524's docstring said the leakage property test stays green if this helper stops reserving a row for each
      partition. It asserts a non-empty validation split, and failed when the validation row was dropped. It misses
      the train and test rows, which is what the docstring now says.
- **A telemetry test that runs on every FastAPI the floor admits.** In
  `juniper_data/tests/unit/test_api_app.py`, #454's `test_create_app_disables_fastapi_native_telemetry` reads
  `app._telemetry` and skips below FastAPI 0.142. There `telemetry=` is not a parameter, and FastAPI keeps it, as
  given, in `app.extra`. The new `test_create_app_passes_the_telemetry_opt_out_on_every_fastapi` reads whichever the
  installed FastAPI has, so it runs there too. It sets `FASTAPI_OTEL_AUTO_CONFIGURE=true` before building the app:
  from 0.143 an omitted `auto_configure` takes its default from that variable, so a dropped `auto_configure` reads
  `True`; the other four switches default to `True` anyway.
  - Measured against 11 mutants of `create_app`'s `telemetry=` (the keyword removed, each switch dropped, each turned
    on), under `JuniperData`'s FastAPI 0.137.0 and under 0.163.1. The new test fails on all 22 runs and passes on the
    unmutated source. The ported test skips on 0.137.0 and passes on 0.163.1 with `auto_configure` dropped.

### Fixed

- **The republish job copies nothing a release run did not pass, and the install check can mint no credential**
  (rulings 1 and 2 of 2026-11-16; the port of juniper-cascor#777, the one-artifact template's sweep, to
  juniper-data#543's entry below, template verbatim).
  - **The install check has a job of its own** (ruling 2). `Verify the TestPyPI install` needs `Publish to TestPyPI`,
    and `Publish to PyPI` needs both. It installs the package TestPyPI serves, so it holds `contents: read` alone: no
    environment and no `id-token`. Until now the check ran in the TestPyPI job, so pip and the check ran with that
    job's OIDC token-request variables in their environment (the check read only the package's metadata). It keeps its
    `setup-python` (3.12), its `--no-deps` install from TestPyPI alone and its metadata check, now run from
    `$RUNNER_TEMP`; it reads the release's tag through the step's `env`, never pasted into the script by an expression,
    and it checks nothing out. `Publish to TestPyPI` drops its checkout and `setup-python` and holds `id-token: write`
    alone, so the job that can mint runs only the template steps and the upload. The new job's name holds "TestPyPI",
    so juniper-ml's release-train ceremony reads its failure as `HALT_TESTPYPI`.
  - **The install retries, then names index lag.** After its 30 s wait it makes the template's 5 tries, 10 s apart,
    and after the fifth failed install fails with "… is not installable from TestPyPI after 5 tries (index lag?):
    Re-run failed jobs; a real failure repeats".
  - **The check finds the package, not only its metadata** (R4-5 of the sweep's review). `importlib.util.find_spec`
    locates `juniper_data` without running it (an import needs `python-dotenv`, absent under `--no-deps`), and the
    check fails unless it is found with an origin, through `SystemExit`, which `PYTHONOPTIMIZE` keeps where it would
    strip an `assert`. A wheel that held the metadata alone passed before. The line it prints names the version and
    where the package was found, with no "OK" before the check has passed.
  - **The republish job refuses unless the tag's release run passed its TestPyPI jobs** (ruling 1).
    `Find the release run's artifact` takes the tag's newest release run, whether or not its artifact has expired, and
    refuses unless `Publish to TestPyPI` and `Verify the TestPyPI install` concluded success in their latest attempt
    (`GET actions/runs/{id}/jobs?filter=all`, each job's record with the highest attempt); it refuses as well when the
    tag has no release run. Until now it copied TestPyPI's files whatever the release run's jobs concluded.
  - **`PUBLISH_TAG_PREFIX: v`**, the template's third parameter: the republish job takes the version from a tag only
    after it, so a `juniper-data-v<version>` tag is refused before any request. The build guard repeats the prefix,
    since a job-level `if:` cannot read `env`, and its comment notes that a future `rc*` or `hf*` tag convention must
    widen it.
  - **Comments**, from the template: the republish job's no longer says the ceremony never reads a dispatch run (since
    juniper-ml#2592 its monitor does), and the PyPI job's says TestPyPI's record witnesses the files the run built,
    whose wheel the install check installed.
  - **`notify-consumers` is unchanged** (`needs: pypi`) and `notify-consumers.yml` is not touched: a republish dispatch
    still skips it, and `docs/ci_cd/CICD_MANUAL.md` gives the `gh workflow run notify-consumers.yml` command that
    re-sends it once the republish's `Verify PyPI serves exactly these files` passes.
  - **Docs.** `docs/ci_cd/CICD_MANUAL.md` (0.4.10), `docs/ci_cd/CICD_REFERENCE.md` (0.4.10), `docs/REFERENCE.md`
    (0.4.13), `docs/ci_cd/CICD_QUICK_START.md` (0.4.7) and `docs/DEVELOPER_CHEATSHEET.md` (0.4.9) state the install
    job and the republish job's gate, and the ladder's new facts: when rung 1 refuses; that a TestPyPI job which failed
    on index lag is re-run ("Re-run failed jobs" uploads the same bytes, which the index accepts) while a failed
    install check needs a new patch version; that a failed `Verify PyPI serves exactly these files` comes after the
    upload, where a mismatch needs a new patch version and a check that gave up waiting takes "Re-run failed jobs" on
    the run whose check gave up (the release run, or the republish's dispatch run), within 30 days of that run; and
    which tags the ladder covers.
  - **Pins**, in `juniper_data/tests/unit/test_publish_one_artifact.py` (125 cases, 67 before): the new job's
    name, `needs`, permissions and lack of an environment; the PyPI job needing both TestPyPI jobs; each job's keys,
    runner and exact steps, each by its name and action; no `continue-on-error` and no `if:` beyond the listed ones;
    no `PIP_*` variable in any `env`; each build step's command; the install step's exact script and commands, run from
    `$RUNNER_TEMP`; no `skip_existing` and no `attestations: false`; retention of exactly 90 days; the workflow's name
    ending in "to PyPI"; and the prefix with its guard. The template steps and the republish job are pinned, as
    before, by the digest of each parsed step, now taken at `f5ed30177766` (#777's merge), and, new, by the sha256 of
    each block's text, comments included: a YAML comment outside a run script was invisible to the parsed digests and
    to juniper-ml's cross-repo checker, which compares parsed YAML. Both are taken with every `uses:` reduced to its
    action's name (SWEEP item 23), so a Dependabot bump of an action needs no re-port, and a new case pins each action
    to one ref. The rehearsals run the new find step against the stand-in GitHub API (no release run, a failed
    upload, a failed or unfinished install check, a failed build, a job a re-run carried over, with and without
    GitHub's copies, a failure a re-run repaired, a "Re-run all jobs" whose second attempt failed, each listing order,
    a listing over two pages, an older run that passed behind a newer one that failed, and both prefixes), the fetch
    step against a release run and a TestPyPI that name different files, the install step's own shell against stand-in
    `pip`, `python` and `sleep`, and its package check against a real interpreter, `PYTHONOPTIMIZE` set or not.
    The new `juniper_data/tests/unit/test_publish_docs_bounds.py` (2 cases), the port of #777's, reads the JSON
    checks' polls, interval and request timeout and the install check's tries and waits from `publish.yml`, and
    requires the docs to state them. `test_testpypi_install_verify.py` follows the step into its job: the tag
    through `RELEASE_TAG`, the check run from `$RUNNER_TEMP`, and five failed installs before the lag error. Each of
    51 edits to a copy of the workflow (five of them to a copy of a doc), one at a time, fails the tests.
- **`AGENTS.md` no longer lists `/docs`, `/openapi.json` and `/redoc` as auth-exempt.** `EXEMPT_PATHS`
  (`juniper_data/api/constants.py`) holds the three health paths, `/metrics` and `/metrics/` (APD-DATA-024). The API
  Documentation list no longer says the explorers can be "disabled via configuration". It now says what
  `create_app` does: `/docs` and `/redoc` are mounted only while no API key is set, and `/openapi.json` is always
  served, behind the key once one is set. The file is 8 characters shorter, within its memory budget.
- **PyPI now receives the files TestPyPI took: `publish.yml` builds once, and the run checks every upload by sha256
  against TestPyPI** (the Overtoad's directive of 2026-11-15: "deploy to pypi should send the same artifact that was
  already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy,
  might also be helpful here to prevent this from slipping through the cracks again."). The `testpypi` and `pypi` jobs
  each ran `python -m build`, so PyPI served a second build of every release: the 0.17.1 wheel is `cce2c167…` on PyPI
  and `3b8f1a84…` on TestPyPI, 0.17.0's `680c37b5…` against `2842d5b1…`, and 0.16.0's `8560d60c…` against
  `ead4708d…`, and each of those sdists differs too (both indexes' JSON, read on 2026-11-15). A port of
  juniper-cascor#763 and #767, whose template steps it copies verbatim.
  - **Build once.** A new job, `Build and Validate`, runs the commands both publish jobs ran (`pip install build
    twine`, `python -m build`, `twine check dist/*`) once, records `SHA256SUMS`, and uploads `dist/` and `SHA256SUMS`
    as one artifact, `juniper-data-dist`, kept 90 days so it outlives the `pypi` gate (at most 30 days) and the 30-day
    re-run window. Its guard, `startsWith(github.event.release.tag_name, 'v')`, matches every juniper-data release
    tag (the 15 before this release, and `v0.18.0`) and the guard `publish-image.yml` applies to the same release
    event; a dispatch has no release tag, so it
    builds nothing. On a re-run attempt its first step, `Reuse an earlier attempt's artifact`, finds the run's
    artifact and skips every later step: download-artifact takes the newest artifact of a name, so a rebuild would
    become the file PyPI receives.
  - **TestPyPI.** `Publish to TestPyPI` checks the downloaded files against `SHA256SUMS`, uploads them, and requires
    TestPyPI's JSON for the version to list exactly those files with those sha256. It polls up to 20 times, 15 s
    apart, while a file is missing, and fails at once on another sha256 or a file the run did not build. The install
    check follows, unchanged.
  - **PyPI.** `Publish to PyPI` keeps its `pypi` environment and gate and no longer checks out or builds anything. It
    checks the same artifact against `SHA256SUMS`, checks TestPyPI's JSON again, uploads, and checks PyPI's JSON.
  - **Only the jobs that upload hold `id-token: write`.** The workflow-level grant becomes `permissions: {}`.
    `Build and Validate` gets `contents: read` and `actions: read`, `Publish to TestPyPI` `contents: read` and
    `id-token: write`, and `Publish to PyPI` `id-token: write`, so the build, which runs the build backend, can mint no
    OIDC token.
  - **Recovery, in the Overtoad's order (ruling of 2026-11-15).** A `workflow_dispatch` from the release tag with
    `republish_from_testpypi` runs only the new job `Republish the tested files (dispatch only)`, behind the same
    `pypi` gate. It builds nothing: it downloads the version's files from TestPyPI, checks each against TestPyPI's JSON
    and, while the release run's artifact exists, against its `SHA256SUMS`, uploads them, and checks PyPI's JSON. If
    that fails, within 30 days of the release run, "Re-run failed jobs" on it; after that, cut a new patch version.
    Never "Re-run all jobs". A dispatch runs the workflow file at its tag, so a tag cut before this change has no
    republish dispatch.
  - **`notify-consumers` is unchanged** and still runs only after the `pypi` job of a release run. A republish
    dispatch skips it, because it needs `pypi` and sends the release's tag; `docs/ci_cd/CICD_MANUAL.md` gives the
    `gh workflow run notify-consumers.yml` command that re-sends it.
  - Unchanged too: the `release: published` trigger (no `push: tags`), the `testpypi` and `pypi` environments, the job
    names `Publish to TestPyPI` and `Publish to PyPI` (juniper-ml's release-train ceremony tells the publish jobs apart
    by them), the build commands, the install check, and `publish-image.yml`. A build failure now fails
    `Build and Validate` rather than `Publish to TestPyPI`.
  - **Pins**: the new `juniper_data/tests/unit/test_publish_one_artifact.py` (67 cases), ported from
    juniper-cascor's. The static cases pin the wiring, each job's exact steps in order, what the workflow kept, and
    each template step and the republish job, by digest, to juniper-cascor's `publish.yml` at `675884888f5a`. That is
    a snapshot: a template change in juniper-cascor must be re-ported here and the digests updated with it. The
    rehearsals run each template step's own Python, extracted from `publish.yml`, against a stand-in index and GitHub
    API on 127.0.0.1. 17 mutations of the workflow, applied one at a time, each fail it.
    `test_notify_consumers_dispatch.py` passes unchanged. `test_testpypi_install_verify.py` passes too, and gains a
    comment on its tag-without-`v` case: the build's guard now keeps such a tag from a release run's install check,
    and the case stays because it pins the step's own `${VERSION#v}`, which strips at most one `v` and needs none.
  - Docs: `docs/ci_cd/CICD_MANUAL.md` (0.4.9) § One artifact, checked against TestPyPI and § Recovering a release that
    did not reach PyPI; `docs/ci_cd/CICD_REFERENCE.md` (0.4.8), `docs/REFERENCE.md` (0.4.12),
    `docs/ci_cd/CICD_QUICK_START.md` (0.4.6) and `docs/DEVELOPER_CHEATSHEET.md` (0.4.8).
- **A failing informational Python 3.15 leg no longer shows as a failed check** (the Overtoad's report of 2026-11-15:
  the 3.15 tests "are supposed to produce an informational message without affecting the ability of code to commit,
  push, PR, or merge"). juniper-data#538 measured the gap here: with its 3.15 leg failed on purpose (run
  43655144734), the Quality Gate passed but the leg's own check read `failure`. A pull request with such a leg shows
  a red X and "Some checks were not successful", its merge state reads `UNSTABLE`, and `gh pr checks` and any tool
  that reads every check call it failing. The 3.15 unit leg passed on `main` when this merged (2026-11-15), so none showed red then.
  - Every step of `ci.yml`'s `unit-tests` and of `scheduled-tests.yml`'s `slow-or-integration-tests` now carries an
    `id` and `continue-on-error: ${{ matrix.experimental == true }}`, so on the 3.15 leg a failing step neither stops
    the job nor turns its check red. A last step, `Report the informational Python 3.15 result`
    (`if: always() && matrix.experimental == true`), reports each failed step as a `::warning` annotation and as a
    table in the job summary, and emits a `::notice` when every step passed. The blocking legs are unchanged: the
    expression is false on them. The Quality Gate and its `needs:` are untouched.
  - Measured on juniper-ml#2578 (head `91591864`): its `Regression Tests (Python 3.15)` check concluded `success`
    while two of its steps failed, and carried the warning annotation naming them.
  - Applied by juniper-ml's `util/ad-hoc/2026-11-15_py315_informational_green_legs.py` (juniper-ml#2578), a textual
    edit checked by re-parsing the workflow: the same steps in the same order plus the report step, and no other job
    changed.
- **`scripts/check_module_coverage.py` no longer prints `PASS: All N modules >= 85.0%` right after listing modules
  below 85%.** The per-module threshold only warns, so when any module was warned the closing line now reads
  `PASS: aggregate >= 80.0%; K of N modules below 85.0% (warned above, not enforced)`. Exit codes are unchanged.
  Left over from juniper-data#500.
- **A rate-limited or throttled caller is told to wait until the window actually rolls over: `Retry-After` and
  `X-RateLimit-Reset` round up and are never 0 (the Overtoad's flood-4 round-2 ruling, "Both in round 2").**
  `juniper_data/api/security.py`:
  - `RateLimiter.check` returned `int(window - elapsed)` on the rejected and the allowed path, with no floor. A
    sub-second remainder became `0`, so the 429 in the last second of every window said `Retry-After: 0`, telling the
    client to retry at once into the same rejection; any other fractional remainder was under-reported (9.4 s left
    said 9). Both paths now return `RateLimiter._seconds_until_reset`, `max(1, math.ceil(window - elapsed))`.
  - `FailedAuthThrottle.check` floored its wait at 1, so it never said 0, but it truncated too: 9.4 s left said 9,
    and a client obeying `Retry-After` woke while the window was still closed. It now rounds up with the same floor.
    A caller who is not blocked still gets `retry_after` 0.
  - This is juniper-service-core's formula (APD-SVCCORE-004 for its `RateLimiter`, juniper-ml#2524 in 0.7.2 for its
    `FailedAuthThrottle`); juniper-data keeps its own copy of that code. For every window a float holds exactly, a
    remainder is never 0 at either call, so the floor is defensive.
  - `test_retry_after_rounds_up.py` pins it with a frozen clock, through `SecurityMiddleware`'s headers too. 31 of its
    47 tests fail on the old code. `docs/REFERENCE.md` (§ Rate-Limit Window, § Failed-Auth Throttle Retention,
    § Non-ASCII API Keys) and `docs/DEVELOPER_CHEATSHEET.md` say how the wait is rounded.
- **The CI/CD documentation's other stale lines, left over from juniper-data#500.**
  - `docs/ci_cd/CICD_MANUAL.md`: the trigger matrix no longer says `ci.yml` runs on feature/fix pushes (removed
    2026-08-13). The job graph and count cover all 14 jobs, with new sections for `async-route-audit`, `docker-build`
    and `memory-budget`. The `docs` job runs `juniper-check-doc-links`, not the removed `scripts/check_doc_links.py`.
    The publish stages read as they run: neither sets `attestations`, so the pinned action's default (`true`)
    applies; the TestPyPI check reads the installed version instead of importing; and the PyPI stage has no install
    check.
  - `docs/ci_cd/CICD_REFERENCE.md`: the jobs table adds `async-route-audit`, `docker-build`, `memory-budget` and the
    macOS leg, gives `security` Python 3.12, and names the Quality Gate's nine `needs:`. The hook table gives bandit
    1.9.4 and adds markdownlint and the two missing local hooks. Ruff's settings are 320 and `py312`.
  - `docs/ci_cd/CICD_QUICK_START.md`: step 4 runs the CI docs job's `juniper-check-doc-links` command.
  - `.github/workflows/ci.yml`: a comment no longer says the removed inline link checker is kept as a revert path.
- **The Quality Gate no longer reads a cancelled conditional lane as a pass**
  (`.github/workflows/ci.yml`; juniper-ml
  `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4).
  `dependency-docs`, `security`, `integration-tests` and `docker-build` failed the gate only on
  exactly `failure`, so a lane cut short by a newer push or a manual cancel, or any result other
  than `failure`, printed `Quality Gate PASSED`. They now pass on `success` or `skipped` only.
  `skipped` stays a pass because these lanes do not run on every event: the "failure=error,
  skipped=OK" design that `5147f6a` recorded. Nothing cancels one of them by design, so accepting
  `cancelled` was a side effect of the `== "failure"` test, not a choice. Each lane is also its own
  required context, so a cancelled one already blocked the merge; the gate now agrees.
  - Pin: `juniper_data/tests/unit/test_quality_gate_results.py` asserts that `cancelled`, `""`,
    `Failure` and `Success` fail the gate for each of the four lanes (16 new cases, each failing
    against the old predicate) and that `success` and `skipped` pass. Its earlier assertion that
    `cancelled` passes is the one this change reverses.
  - `docs/ci_cd/CICD_MANUAL.md` § Quality Gate and § Job: `required-checks` say the same. The
    latter also listed `dependency-docs` and `security` as success-only and omitted `docker-build`.
- **44 of `test_security.py`'s 116 tests never ran in CI; the module is now marked `unit`**
  (`juniper_data/tests/unit/test_security.py`; the Overtoad's ruling 17 of 2026-11-09 in juniper-ml's Cursor flood-4
  arc, recorded in §8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`). CI's unit lane runs
  `pytest -m "unit and not slow" juniper_data/tests/unit` and no conftest auto-marks, so the four classes that
  carried no `unit` mark -- `TestAPIKeyAuth` (18 tests), `TestRateLimiter` (15), `TestSecurityModuleFunctions` (5)
  and `TestApiKeysSettingsValidator` (6) -- were collected, deselected and never run there; only a local `pytest`
  ran them. The module now sets `pytestmark = pytest.mark.unit` (62 of the 103 unit modules carry a module-level `pytestmark` that includes `unit`), so a class
  added later cannot repeat the gap. The three class decorators it makes redundant are gone, and the two
  docstrings that described the gap are corrected.
  - Selection, collected on main `272ff615`: the unit lane took 2,271 of the unit directory's 2,411 tests and now
    takes 2,315. The 44 it adds are exactly the module's deselected tests; no other lane's selection moves.
  - The 44 pass on Python 3.12, 3.13 and 3.14 under the unit lane's marker selection (the whole lane on a local free-threaded 3.14), and
    in 20 repeated runs. Two of the 44 sleep 1.1 s each. Each of three one-line breaks of the code they pin fails at least one of them: `APIKeyAuth`
    keeping blank keys (APD-DATA-003), `RateLimiter._get_key`'s `ip:unknown` fallback, and
    `Settings._parse_api_keys`' list-branch filter. With each break in place, the unit lane as main selected it
    still passed (all 2,271 selected; 2,264 passed, 7 skipped locally): only the 44 caught any of the three.
  - Not changed here: 178 more tests in 9 other files ran in no CI lane (an unmarked class or module, or a
    class marked only `api` or `performance`, which no lane selected). This release carries both follow-ups: the
    next entry gives 137 of them a lane, and under `### Added` the daily `Scheduled Tests` workflow runs the
    other 41, the benchmarks.
- **137 more tests ran in no CI lane; each now runs in the unit lane or the integration lane** (the Overtoad's ruling
  of 2026-11-12 in juniper-ml's Cursor flood-4 arc, ruling 25 in §8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`; the method is juniper-data#529's). A
  lane selects by directory and by marker, `pyproject.toml` sets `--strict-markers`, and no conftest marks a test by
  its directory, so these tests were collected, deselected and never run in CI; only a local `pytest` ran them.
  - 96 in five `juniper_data/tests/unit/` modules lacked the `unit` mark: all of `test_phase1d_security.py` (35),
    `test_local_fs_path_traversal.py` (28) and `test_r2_1_2_wire_compat.py` (7), plus `TestCacheAgainstRealStores`
    in `test_metadata_cache.py` (17) and `TestErrorSurfaceContract` in `test_api_app.py` (9). Each module now sets
    `pytestmark = pytest.mark.unit`, so a class added later cannot repeat the gap, and the seven class decorators
    that makes redundant are gone.
  - 29 sat in `juniper_data/tests/api/test_batch_operations.py`, a directory no pull-request lane collects (its
    classes carried `api` marks at most, which no lane selects). The module is now
    `juniper_data/tests/unit/test_batch_operations.py` with the `unit` mark. It needs nothing the unit lane lacks: a
    `TestClient` over an in-memory store, like `test_api_routes.py` beside it. The `tests/api/` package, then empty,
    is removed, and `TestBatchEndpoints`' docstring in `test_api_routes.py`, which described the gap, is corrected.
  - 12 in `juniper_data/tests/integration/test_security_integration.py` lacked the `integration` mark. The module
    now sets `pytestmark = pytest.mark.integration`, so the integration lane and `scheduled-tests.yml` run it.
  - Selection, collected on main `3cf8867c`: the unit lane takes 2,540 tests (was 2,415), the integration lane 74
    (was 62) and `scheduled-tests.yml` 89 (was 77). Each of the 137 added was selected by no lane before. No lane
    loses a test, and no test body changed.
  - All 137 passed as they stood on main. They pass in their lanes on Python 3.12 and 3.14, and in 20 repeated
    runs on each; one sleeps 1.05 s. The unit lane's coverage gates do not move (one more line of
    `storage/local_fs.py` is covered). For each of the seven modules, a one-line break of the code it pins fails
    at least one of its newly run tests: `/metrics` mounted without its trusted-IP wrapper, `_validate_dataset_id`
    without its `..` check, `LocalFSDatasetStore.save` without its cache invalidation, the app's
    `RequestValidationError` handler left unregistered, a renamed readiness dependency key, `SecurityMiddleware`
    exempting no path, and batch-create answering 201 after creating nothing. With the break in place, the first
    four pass the unit lane and the integration lane as main selected them: only the newly run tests see them.
  - Left in no lane by this change: the 41 benchmarks in `juniper_data/tests/performance/` (marked `performance`,
    which no workflow then selected). `docs/testing/TESTING_MANUAL.md` and `docs/testing/TESTING_REFERENCE.md` gave
    "Benchmarks disabled by default" as their CI behaviour; both then said that no workflow runs them, as did
    `AGENTS.md`. The `Scheduled Tests` entry under `### Added` gives the benchmarks a lane, and all three now say
    so. The manual states the directory-and-marker rule. `docs/REFERENCE.md` and `AGENTS.md` no longer list
    `tests/api/`.
- **The lockfile regen can no longer commit an empty `requirements.lock`**
  (`.github/workflows/lockfile-update.yml`). The GraphQL payload was built with
  `--arg contents "$(base64 -w0 requirements.lock)"`. A failure inside a command substitution that
  is passed as an argument does not trip `set -e`, so a failed encode would have become a signed
  commit of an empty lockfile (latent: GNU `base64` does not fail on `ubuntu-latest`). The encode
  is now its own assignment, which `set -e` does stop, and an empty result is refused with
  `::error::base64 produced an empty payload -- lockfile NOT committed` before `gh` runs.
  - Pins: `juniper_data/tests/unit/test_lockfile_signed_commit.py` gains three cases, each
    asserting a non-zero exit, no `gh` call and no payload file: a `base64` stub that exits 1, one
    that exits 0 and prints nothing, and an emptied lockfile under the real GNU `base64` (skipped
    off Linux where `base64` has no `-w`, like the payload case beside it). All three fail against
    the old step, which exits 0 and prints `Signed lockfile commit`.
  - On a runner whose `base64` has no `-w` (CI's macOS leg), the encode now stops the step, where
    the old step went on with an empty payload. So the suite installs a stand-in for exactly
    `base64 -w0 FILE` there, and the cases about what follows the encode (a GraphQL error, a
    failing `gh`, a missing target) still reach their path. Without it,
    `test_graphql_errors_are_not_a_signed_commit` and `test_a_failing_gh_is_not_a_signed_commit`
    failed on that leg. Linux always runs the real `base64`.
- **The lockfile regen's own failure message never printed: a GraphQL error ended the step at the `gh` line**
  (`.github/workflows/lockfile-update.yml`, banner 0.1.1, which `docs/ci_cd/CICD_REFERENCE.md` 0.4.9's workflow table now gives). `gh api graphql` exits 1, not 0, on a response that
  carries GraphQL `errors` (it writes the body to stdout and `gh: <message>` to stderr; cli/cli
  `pkg/cmd/api/api.go`, `processResponse`), and on an HTTP failure. Called bare under `set -euo pipefail`, that
  exit ended the commit step before its `.errors` check, so
  `createCommitOnBranch failed — lockfile NOT committed:` was unreachable and a failing run would have logged only gh's line.
  The step now captures gh's exit status and stderr, prints gh's message with the `CROSS_REPO_DISPATCH_TOKEN`
  value masked, and fails with its own diagnostic: the GraphQL `errors`, gh's exit status and what to do, or,
  when the response carries no `errors`, `gh api graphql failed` and the branch to check, because that log
  cannot show whether the commit landed. A successful run prints what it printed before. A port of
  juniper-canopy#814, under the Overtoad's ruling 26 (2026-11-12) of the Cursor flood-4 evaluation.
  - Pins: the stub `gh` in `juniper_data/tests/unit/test_lockfile_signed_commit.py` now fails as the real CLI
    does (the body on stdout, then its message on stderr, then the exit status). Five new tests (eight cases) pin
    both diagnostics, the mask and gh's exit status; all eight fail against the old step, where the 31 existing
    cases pass. The compare-and-swap case also pins a successful run's exact stdout and empty stderr.
- **Docs and workflow comments that described behaviour the code does not have** (same record,
  §4):
  - `docs/DEVELOPER_CHEATSHEET.md` linked `../AGENTS.md#adding-new-generators`. The section moved to
    `docs/REFERENCE.md` § Adding New Generators, and the link now points there.
    `juniper-check-doc-links` checks an anchor only when the link stays in the same file, which is
    how the dead one survived. No other cross-file anchor in `docs/`, `notes/`, `AGENTS.md` or
    `README.md` is dead.
  - The cheatsheet's workflow list named 7 of the 14 files in `.github/workflows/`. It now names all
    14, and says that `sequence-safety.yml` is a required check and that `main-verify.yml` runs
    after a merge.
  - `docs/ci_cd/CICD_MANUAL.md` § Troubleshooting said CodeQL findings "are informational and don't
    block the merge quality gate". The `main` ruleset (`juniper-data-rules`, id `14748749`) has a
    `code_scanning` rule for CodeQL and Bandit (alerts at `errors`, security alerts at
    `high_or_higher`), requires `Analyze (python)`, and requires review threads to be resolved.
  - `pr-budget-alarm.yml`'s header said a `gh` or `jq` failure is downgraded to a warning and a
    green run. Only a failed `gh pr list` is. A `jq` failure fails the step under
    `set -euo pipefail`, as `test_non_json_stdout_is_not_a_quiet_zero` already pins. Comment only.
  - `claude.yml`'s header said `ANTHROPIC_API_KEY` is set at the org level. juniper-data is
    user-owned, so no organization secret can reach it; the key is a repository secret.
    `docs/ci_cd/CICD_MANUAL.md` § claude.yml and `docs/ci_cd/CICD_REFERENCE.md` § Secrets Reference
    repeated the claim. Comment only in the workflow.
- **`docs/REFERENCE.md` § GitHub Actions Workflows lists all 14 workflows, each grounded in its file and
  the live ruleset** (juniper-ml `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md`
  §4). The table had 10 rows: `agents-md-touch-up.yml`, `pr-base-branch-guard.yml`, `pr-budget-alarm.yml`
  and `scheduled-tests.yml` were missing. Each row now names the workflow as the Actions tab does, gives
  its triggers as declared, and names the required contexts it posts. Ruleset `juniper-data-rules` (id
  `14748749`) requires 22: 18 from `ci.yml`, `Bandit` from code scanning, and one each from
  `codeql.yml`, `sequence-safety.yml` and `pr-base-branch-guard.yml`.
  - Wrong rows. `security-scan.yml` was listed as running on push and pull request, with Gitleaks and
    Bandit SARIF. It runs weekly and on manual dispatch, runs Bandit and pip-audit, keeps its SARIF as a
    run artifact, and has no Gitleaks step: that row described `ci.yml`'s required `Security Scans` job.
    `ci.yml`'s triggers omitted the `data-client-updated` dispatch and manual runs, and `codeql.yml`'s
    did not say its pull-request trigger is `main` only and its schedule weekly. Neither row named a
    required context.
  - Notes under the table record what a row cannot hold. `Slow Tests` is required but runs only on
    scheduled and manual runs, so a pull request reports it skipped, and its `|| echo` means it cannot
    fail. `Memory Budget` runs only on pull requests. `Bandit` is posted by code scanning from a
    `continue-on-error` SARIF upload. A `data-client-updated` dispatch cancels an in-flight push run on
    `main` and tests the same commit.
- **The Codecov upload is documented as it behaves: tokenless, and rejected until 2026-10-27** (same
  record, §8, where it was an unverified lead). No `CODECOV_TOKEN` secret existed then in the Actions,
  Dependabot or environment stores, so the Python 3.14 leg uploaded with an empty token. Codecov answered
  `Token required - not valid tokenless upload` on push, pull-request, Dependabot, scheduled and dispatch
  runs, from the oldest log GitHub then kept (2026-07-30) to 2026-10-27 22:51 UTC, and held no coverage for
  the repository. At 23:47 UTC it accepted one, from a pull request in this repository, with nothing
  changed here (the action's inputs differed only in the commit SHA), so the change is on Codecov's side.
  `fail_ci_if_error: false` keeps the step green either way and it posts no annotation, so it gates
  nothing. `docs/ci_cd/CICD_MANUAL.md` § Job: `unit-tests` and `docs/ci_cd/CICD_REFERENCE.md`
  § Secrets Reference described the secret as in use; both then said it was not set. The workflow is
  unchanged: only the Overtoad can add the secret, or remove the step. The secret is now in the Actions store
  (since 2026-10-29: the next entry's Codecov item) and the Dependabot store (since 2026-11-04).
- **The required `Slow Tests` job can fail, and the CI claims juniper-data#499's lane found stale now
  say what the workflows do** (juniper-ml
  `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4: the row of stale
  claims found by juniper-data#499's lane, and the Codecov row).
  - **`Slow Tests` (`.github/workflows/ci.yml`).** Its pytest call ended
    `|| echo "No slow tests found"`, so a failing slow test, a collection error and a run that
    selected no test all reported success on a context ruleset `14748749` requires. pytest's exit
    status is now the step's, and exit 5 (no test selected) fails it too, with an
    `::error title=Slow Tests::` annotation: a lane that runs nothing must not pass. The job still
    runs only on scheduled and manual runs. The 2026-10-29 06:17 UTC scheduled run selected 15 of
    2,511 tests (`15 passed, 2496 deselected`), and the same command passes locally, so the schedule
    stays green. Pin: `juniper_data/tests/unit/test_slow_tests_step.py` (new, 8 tests) runs the
    step's own shell under `bash -e` with a stand-in `python`. Its five failure cases (pytest exits
    1 to 5) fail against the old step, which exits 0 for each.
  - **Coverage thresholds.** `AGENTS.md`, `docs/REFERENCE.md` § Coverage Gates and
    `docs/ci_cd/CICD_MANUAL.md` said an 85% per-module floor is enforced, all three in CI, and so
    did `docs/DEVELOPER_CHEATSHEET.md`, `docs/ci_cd/CICD_QUICK_START.md`,
    `docs/ci_cd/CICD_REFERENCE.md`, the three `docs/testing/` documents, the `coverage-check` hook's
    comment and name in `.pre-commit-config.yaml`, and `scripts/check_module_coverage.py`'s header.
    No CI job has run that script since per-file rollout C-5, and it never failed on a module below
    85%: it prints `WARN`, and fails only below the 80% aggregate or on a measured test file. CI
    enforces, on all four unit legs, the 80% aggregate (`coverage report --fail-under`, branches
    counted) and, through `juniper-coverage-gap-map --enforce` at its juniper-ci-tools 0.9.x
    defaults, 90% statement coverage per file and 95% pooled statement coverage per sub-module
    (directory). § Coverage Gates now states both gates, their scope and the commands that reproduce
    the per-file one; `util/run_coverage.bash` and the `Makefile`'s `coverage` help line, which
    claimed to reproduce CI's gates, say they run only the unit lane and the aggregate gate. No gate
    changes.
  - **`docs/ci_cd/CICD_REFERENCE.md`.** The pinned-actions table named 9 actions, several majors old
    (`actions/checkout` v4.2.2, where v7.0.1 is in use). It is re-derived from all 14 workflows: 15
    actions, each SHA checked against the tag in its `# vX.Y.Z` comment, and the one tag pin
    (`agents-md-touch-up.yml`'s `actions/checkout@v7.0.1`) named. The `testpypi` environment has no
    wait timer and no reviewer, only a tag policy; this file and `CICD_MANUAL.md` said 5 minutes. The
    Secrets Reference gains `SLACK_WEBHOOK_URL`, which `main-verify.yml` and `pr-budget-alarm.yml`
    read and which is not set, and its `GITHUB_TOKEN` row names `publish-image.yml` too.
  - **Workflow comments.** `ci.yml`'s `unit-tests` comment said the macOS leg runs in
    continue-on-error mode for a soak. juniper-data#63 ended the soak on 2026-05-01, and ruleset
    `14748749` requires the leg. `pr-base-branch-guard.yml` said `ci.yml` carries a `merge_group`
    trigger. It does not, and the guard is the only workflow here that declares one. Comments only.
  - **Codecov (Overtoad ruling, 2026-10-29).** The Overtoad added the `CODECOV_TOKEN` Actions secret on
    2026-10-29 (22:15:30 UTC), so the upload juniper-data#499 documented as tokenless now carries a
    token. The Dependabot secret store did not hold it then, so a run that Dependabot triggered still
    uploaded without one, and `docs/REFERENCE.md`, `docs/ci_cd/CICD_MANUAL.md` and
    `docs/ci_cd/CICD_REFERENCE.md` say so. That store holds it since 2026-11-04 (11:18:44 UTC): a run Dependabot
    triggered on 2026-11-30 (run 46514726722) uploaded with it, and the three docs have not caught up. The step
    is unchanged and still cannot fail (`fail_ci_if_error: false`).
- **The service starts with a Sentry DSN set: `juniper-observability>=0.4.3`, `sentry-sdk[fastapi]>=2.35.0,<4`, and
  a test that starts the app on the real SDK** (R15 of juniper-ml's R-OBS-SC-2 follow-ups,
  `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`).
  - **The defect.** `requirements.lock` pinned `sentry-sdk==3.0.0` beside `juniper-observability==0.4.2`. 0.4.2's
    `configure_sentry`, which the lifespan calls (`api/app.py:46`), passes `send_default_pii` and three more init
    options that sentry-sdk 3.0.0 removed. So once `JUNIPER_DATA_SENTRY_DSN` was set, `sentry_sdk.init` raised
    `TypeError: Unknown option 'send_default_pii'` and the service did not start. The image installs that lock
    (`Dockerfile:33`). No deployment sets a DSN, so nothing failed in service.
  - **The floors.** `juniper-observability>=0.4.3` (was `>=0.4.1`): 0.4.3 (PyPI, 2026-11-27) passes 3.x's options on
    3.x and 0.4.2's on 2.x. `sentry-sdk[fastapi]>=2.35.0,<4` (was `>=2.0.0`): below 2.35.0, 0.4.3's
    `configure_sentry` raises `TypeError: Unknown option 'enable_logs'`, and no 4.x has been measured. `AGENTS.md`'s
    dependency table follows.
  - **The lock**, regenerated with `lockfile-update.yml`'s own command (uv 0.11.8 on Python 3.14, `--upgrade`), moves
    `juniper-observability` 0.4.2 -> 0.4.3 and `sentry-sdk` 3.0.0 -> 3.0.1. Seven pins drift with them:
    `cachetools` 8.0.2 -> 8.0.3, `filelock` 4.3.0 -> 4.3.2, `huggingface-hub` 2.4.0 -> 2.5.0, `lxml` 6.1.3 -> 6.2.0,
    `packaging` 26.3 -> 26.4, `platformdirs` 4.14.8 -> 4.14.9 and `uvicorn` 0.54.0 -> 0.55.0.
  - **The test.** `juniper_data/tests/unit/test_sentry_real_init.py` starts the app (`create_app` and its lifespan)
    with a DSN set, once with `send_pii` off and once on, and checks the client the lifespan left. It runs in a child
    interpreter, because the SDK's FastAPI and Starlette integrations patch those classes for the whole process. The
    SEC-10 tests in `test_phase1d_security.py` replace `sentry_sdk` with a stand-in that juniper-observability reads
    as 2.x, so they pass on every pair. Measured before the floors moved: the new test fails both cases on
    observability 0.4.2 with sentry-sdk 3.0.0 (`send_default_pii`) and on 0.4.3 with 2.34.1 (`enable_logs`), and
    passes on 0.4.3 with 3.0.1 and with 2.54.0.

### Security

- **The image picks up R-OBS-SC-2's two security patches.** `requirements.lock` moves
  `juniper-observability` 0.4.1 -> 0.4.2 and `juniper-service-core` 0.7.1 -> 0.7.2, and nothing
  else: 69 pins, which CI's constraint-mode freshness resolution reproduces. The image installs
  that lock (`Dockerfile:33`).
  - **observability 0.4.2** fixes `configure_sentry`, which `api/app.py:46` calls. Under 0.4.1,
    once a Sentry DSN was set, a request's `Sec-WebSocket-Protocol`, `X-CSRF-Token` and
    `X-XSRF-Token` headers reached Sentry in every error event and transaction, whatever
    `send_pii` said. With `JUNIPER_DATA_SENTRY_SEND_PII` on (opt-in, off by default), every
    sampled transaction also carried the raw `X-API-Key`, and a cookie under any name the SDK's
    denylist lacks reached events and transactions alike. 0.4.2 runs its scrubbing hook on
    transactions too (`before_send_transaction`), redacts the parsed cookies, and filters those
    three headers and `Proxy-Authorization`.
  - **service-core 0.7.2** rounds `FailedAuthThrottle`'s `Retry-After` up instead of truncating
    it. juniper-data imports only `enforce_auth_posture` from service-core, so the change does not
    reach its own throttle in `api/security.py`, and the pin is consistency with the sibling
    services. That throttle rounds up in this release all the same, through its own copy of the formula (the
    `Retry-After` entry under `### Fixed`).
  - Regenerated with `--upgrade-package` for the two packages only, compiled onto a copy of the
    lock so every other pin is held (juniper-ml `util/ad-hoc/2026-10-10_targeted_lock_refresh.py`).
    The `pyproject.toml` floors move in this release: `juniper-service-core>=0.7.2,<0.8.0` (ruling 1 of
    2026-11-09), and `juniper-observability>=0.4.3`, which #554 set (under `### Fixed`), is already above 0.4.2.
- **CI's Gitleaks step loaded zero rules and could not fail; it now loads gitleaks' built-in
  ruleset.** `.gitleaks.toml` held an `[allowlist]` and no `[extend]` table, and a gitleaks v8
  config without `[extend] useDefault = true` loads only its own `[[rules]]`, of which it had none.
  Every push, pull-request, scheduled and dispatched scan therefore passed vacuously: a fabricated
  GitHub token went through the config while gitleaks' built-in config flags it (the defect
  juniper-ml#2203 fixed there). The table is added; the existing commit allowlist is kept.
  - **History measured.** A `schedule` or `workflow_dispatch` run scans every commit reachable from
    every remote branch and tag. Measured with gitleaks 8.24.3 over exactly that scope (90 head/tag
    SHAs, 1140 commits): 27 findings, all false positives -- 22 conda `<package>=<version>=<build>`
    hashes, 1 documented placeholder API key in `docs/USER_MANUAL.md` and 4 prose matches in
    `docs/IMPLEMENTATION_PLAN.md`. Each is a commit-scoped entry in the new `.gitleaksignore`, under
    a comment naming its class; the rescan finds none.
  - **Conda build strings get a narrow allowlist, because they recur.** Every conda-env refresh
    rewrites the `<package>=<version>=<build>` lines under a new commit, which no commit-scoped
    entry can name in advance, so the next refresh would have failed the PR scan and then the push
    scan of `main`. `.gitleaks.toml` adds an AND-scoped allowlist to `generic-api-key` alone: a
    finding is dropped only when its file is `conf/conda_environment*.y(a)ml` or
    `conf/requirements-conda.txt` AND its whole secret is `<version>=<build>` with a conda build
    string (`h<7 hex>_<n>`, `pyh<7 hex>_<n>` or `py<NNN>h<7 hex>_<n>`). gitleaks 8.24.3 has no
    top-level `[[allowlists]]` or `targetRules`, which its config loader would drop silently, and its
    global `[allowlist]` is OR-only. So the allowlist is a rule allowlist, merged into the default
    `generic-api-key` rule, which keeps its regex, entropy and own allowlists. Without the ignore
    file the full-history scan now reports 5 findings (the non-conda ones), down from 27: the
    allowlist alone covers all 22 conda findings. Their commit-scoped entries stay.
  - **The engine is pinned**: `GITLEAKS_VERSION: "8.24.3"` on the gitleaks-action step, the version
    its v3.0.0 installs by default, so a bump of the action SHA cannot change it silently.
  - Pins: `juniper_data/tests/unit/test_gitleaks_config.py` (new, 11 tests):
    - the config extends the defaults;
    - the conda allowlist is AND-scoped, on `generic-api-key` only, over exactly those two path
      patterns;
    - the real engine fires the built-in `github-pat` rule on a runtime-built fabricated token
      through the auto-discovered and the explicit config (with a no-config control);
    - in a conda file the real engine allowlists a build string, but still fires on the same line
      in any other file and on a real-looking value in a conda file, under `generic-api-key` and
      `github-pat` alike;
    - the ignore file is commit-scoped and classed;
    - CI pins the engine and runs this file.

    Its real-engine cases skip in the unit-test job (no binary) and run in the Security Scans job,
    after pip-audit, with `GITLEAKS_PARITY_REQUIRED=1`, which turns a missing binary into a failure.
- **A pull request's Gitleaks scan now covers every commit in its `base..head` range; gitleaks-action stopped at the
  30th, and dropped what merges brought in (juniper-ml's Cursor flood-4
  record, `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` §4, the juniper-data row; Overtoad ruling
  "Fix now", 2026-11-08).** gitleaks-action v3.0.0 lists a pull
  request's commits with one unpaginated `GET /repos/{owner}/{repo}/pulls/{pull_number}/commits`, which returns 30
  per page by default, oldest first, and at most 250 in all. It then scans
  `--no-merges --first-parent <page[0]>^..<page[-1]>` (`src/gitleaks.js` at `e0c47f4f…`; the bundled
  `dist/index.js` it runs has no `paginate` call). Commit 31 onwards was never scanned, and on a pull request of any length `--first-parent` from the page's last
  commit dropped every commit a merge had brought into the branch. On juniper-ml#1797 (88 commits) the action logged `12 commits scanned.`: one commit
  of the pull request and 11 already on `main`. No juniper-data pull request has had more than 18 commits (507 of
  them, to 2026-11-08), so the 30-commit page never cut a scan short here, but `--first-parent` did: on #370 (18
  commits, nine of them merges) the action logged `14 commits scanned.`, one of its nine non-merge commits and 13
  already on `main`. Each of the other eight headed its own single-commit pull request (#337, #338, #341, #344, #346,
  #352, #356 and #360), but those pull requests' scans, like #370's own, ran before 2026-10-25, when `.gitleaks.toml`
  loaded no rules (the entry above), so none of them could have found anything.
  - **The fix.** `.github/workflows/ci.yml` skips the action on `pull_request`. `Install Gitleaks (pull request)`
    downloads the same 8.24.3 release tarball and checks it with `sha256sum --check --strict` against
    `GITLEAKS_SHA256` (`9991e0b2…`, the release's `linux_x64` checksum) before unpacking it. `Run Gitleaks over the
    pull request` scans `<base>..<head>` from the event payload with the action's detect flags (not its
    `--no-merges --first-parent`) and the auto-discovered `.gitleaks.toml` and `.gitleaksignore`. With
    `--remerge-diff` it also scans what each two-parent merge commit in the range changed itself, such as a conflict
    resolution: until now a pull request's scan never saw that, a squash merge's `push` scan saw it only after the
    merge, and after a merge-commit merge no event did. A clean merge prints nothing, so merging `main` into a pull
    request does not scan `main`'s side again. git prints no such patch for an octopus merge
    (`diff: warning: Skipping remerge-diff for octopus merges.`), so the step refuses a range that holds one. The
    engine reads `git log` through a filter that deletes the notes `--remerge-diff` writes into a merge's file
    headers (`remerge CONFLICT ...`): gitleaks 8.24.3's patch parser otherwise names a finding in the conflicted file
    `b/<path>`, and when a note holds the word `commit` (the path `.pre-commit-config.yaml`, or a parent subject such
    as `pre-commit autoupdate`) drops the merge's SHA from that finding and every later one in the merge, leaving
    file-scoped fingerprints that no `.gitleaksignore` entry can match. It fails the way the action does: a leak with
    1, any other gitleaks failure with its own code. It refuses a base or head the checkout does not hold, logs the
    range's commit count beside the payload's, and leaves the redacted SARIF in the `security-reports` artifact.
    `push`, `schedule` and `workflow_dispatch` still run the action, unchanged; none of them lists commits through
    the API. Not covered on a pull request, as before: a commit a force-push removed before any run scanned it, and
    whatever the pull request's own `.gitleaks.toml` or `.gitleaksignore` allows.
  - **Reproduced** on a scratch clone with no remote, with gitleaks 8.24.3 and fabricated tokens built at runtime
    (`util/ad-hoc/2026-11-08_reproduce_gitleaks_pr_commit_window.py`). Over 35 commits with a token in commit 1 and
    in commit 35, the action's argv over its first page finds only commit 1, the same argv over the newest 30
    commits finds only commit 35, and the new step finds both. A token on a side branch merged into a five-commit
    pull request passes the action's argv and fails the new step.
  - **Pins**, in `juniper_data/tests/unit/test_gitleaks_config.py` (35 tests, from 11):
    - the action skips pull requests; the install's version and digest; the scan's event range, its step order
      and the job's `fetch-depth: 0`;
    - the scan step's own shell under `bash -e` with a stand-in engine: its argv, `--remerge-diff` included, the
      action's exit mapping, a refused range, the count warning, a refused octopus merge, and the engine's `git`,
      which drops the `remerge` notes and nothing else;
    - the same shell with the real engine: a token in the 1st and the 35th commit, one a merge brought in, one that
      only a merge commit's own changes hold (added during the merge, or written into a conflict resolution), the
      same under the merge's SHA and the file's own path when the conflict note says `commit`, whose `Fingerprint:`
      lines, appended to `.gitleaksignore`, clear the next run, a clean range whose base commit holds a token, and a
      clean merge of a base branch that holds one.

    `util/ad-hoc/2026-11-08_verify_gitleaks_pr_scan_tests_are_not_vacuous.py` makes fourteen edits of `ci.yml`, one
    at a time, each undoing one property of the fix (among them the 30-commit cap, `--first-parent`,
    `--remerge-diff` dropped or replaced by a first-parent patch, the octopus refusal, the `git` filter and the exit
    status it passes on), and the tests catch each.
  - **The same action ran the same way on `pull_request`** in seven other repositories' CI: juniper-ml,
    juniper-canopy, juniper-cascor, juniper-data-client, juniper-cascor-client, juniper-cascor-worker and
    juniper-deploy. Each has since merged a port of this change: juniper-data-client#260 (2026-11-13), then on
    2026-11-15 juniper-cascor-client#196, juniper-cascor-worker#230, juniper-cascor#761, juniper-deploy#277,
    juniper-canopy#822 and juniper-ml#2587.
  - Docs: `docs/ci_cd/CICD_MANUAL.md` § Gitleaks ruleset (the event table, what each event does with a merge commit's
    own changes, **Pull requests** and its force-push limit, the self-test, three new troubleshooting entries) and
    `docs/ci_cd/CICD_REFERENCE.md` § Gitleaks engine, its `GITHUB_TOKEN` row and the artifact-retention rows.
- **The Gitleaks test now pins what keeps a leak failing the required `Security Scans` check.** Nothing in
  `juniper_data/tests/unit/test_gitleaks_config.py` did. Each of twelve one-line edits of `ci.yml` left the file green
  in both of its lanes, the unit lane and the self-test with the real engine: `continue-on-error` on the job, on
  `Install Gitleaks (pull request)` or on `Run Gitleaks over the pull request`; a job-level `if:`; the job renamed; the
  self-test's command with `|| true` or with `-k "not real_engine"`; the digest check with `|| true`, or against a hash
  of the downloaded file itself; the report upload without `if: always()`, or with its path narrowed to
  `bandit.sarif`; and a `git` filter that deletes every line holding the word `remerge`, not only git's notes. They
  are the twelve that the review of juniper-data-client#260, the first port of the pull-request scan, found its first
  tests left alive; here they were re-run against `main`'s `ci.yml` before this change.
  - **Pins**, in the existing cases (still 35 tests): the job's name, and no job-level `if` or `continue-on-error`;
    no `continue-on-error` on the install, the scan or the self-test; the self-test's whole command and its one
    condition, `github.event_name != 'repository_dispatch'`; the digest line, whole; the report upload under
    `if: always()`, with `path: reports/security/`, after the scan. The stand-in engine's merge line now holds the
    word `remerge`, and has to reach the engine. `ci.yml` is unchanged.
  - `util/ad-hoc/2026-11-08_verify_gitleaks_pr_scan_tests_are_not_vacuous.py` gains those twelve edits and three
    more (`continue-on-error` on the self-test, a self-test condition that also skips `pull_request`, and the upload
    moved ahead of the scan), 29 in all, and a `--backup` option; the tests catch each.
  - Docs: `docs/ci_cd/CICD_MANUAL.md` § Gitleaks ruleset (**Pull requests** and **Self-test**).

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-data/blob/v0.18.0/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-data_v0.18.0.md`
