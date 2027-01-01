# Changelog

All notable changes to the `juniper-ml` meta-package are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Duplicati is restarted after each finished operation, only while it is idle**, to give back the memory 2.4.0.0
  keeps (8.4 GB of swap on 2026-12-31): `util/ad-hoc/yamaguchi_idle_restart.py`, its deploy script and
  `util/systemd/yamaguchi-idle-restart.{service,timer}`. Not installed by merging. Tests:
  `tests/test_yamaguchi_idle_restart.py`. `docs/REFERENCE.md` 0.6.171 § Idle restart.

- **`wake_the_claude.bash` runs each session in its own memory-capped systemd scope** where `util/systemd/agents.slice`
  is installed: 16G a session (`AGENT_MEM` changes it), 56G for all of them. On 2026-12-30 `systemd-oomd` killed every
  terminal session at once, because they shared one unit. Without the slice, `claude` starts directly, as before.
  Tests: `tests/test_wake_the_claude.py`. `docs/REFERENCE.md` 0.6.168 § Session memory cap.

### Changed

- **Undoing `util/close_merged_branches.py` is documented**: bringing back one branch, every branch closed on one day,
  or a deleted recovery tag (`docs/REFERENCE.md` 0.6.169 § Bringing a branch back, and the cheat sheet). The docs now
  also warn that `git push --follow-tags` publishes recovery tags, and the R1-04 runbook pushes its release tag by name.

- **The ruleset scope guard audits all 14 Juniper repos, and all 14 carry the standard ruleset pair.**
  `util/ruleset_scope_guard.py`'s `FLEET` gains juniper-orchestrator and the four private repos (juniper-harcot,
  juniper-cambium, juniper-k8s, juniper-slacker), which got their rulesets on 2026-12-27. A private repo answers 404 to
  a caller that cannot read it, so the guard reads those four with `JUNIPER_RULESET_READ_TOKEN` (or `GITHUB_TOKEN` /
  `GH_TOKEN` when it is unset), sends that token to them alone, and reports an unreadable one as exit 2. A repo with no
  rulesets now fails a `--fleet` run on its own: before, one bare repo passed behind the others' rulesets. The weekly
  sweep in `.github/workflows/docs-full-check.yml` passes the secret of that name, which the Overtoad creates.
  `util/ad-hoc/2026-12-27_private_repo_rulesets.py` built the private repos' rulesets from juniper-ml's.
  `tests/test_ruleset_scope_guard.py`, `docs/REFERENCE.md` 0.6.170, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` 1.0.82.
  `notes/JUNIPER_2026-12-27_JUNIPER-ECOSYSTEM_RULESET-PARITY-ALL-14-REPOS.md` records it.

## [0.13.0] - 2026-12-30

### Added

- **`util/close_merged_branches.py` closes local branches whose content is provably on `main`**, in one repository or
  every active one (`--all-repos`). It reports unless given `--apply`, and tags each branch
  `archive/branch/<branch>--<sha8>` before deleting it; the tags stay local. Tests:
  `tests/test_close_merged_branches.py`. Documented in `docs/REFERENCE.md` (0.6.166) § Closing Merged Local Branches,
  the cheat sheet and `docs/DOCUMENTATION_OVERVIEW.md`; designed in
  `notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_LOCAL-BRANCH-CLOSING-DESIGN.md`. It replaces
  `util/prune_git_branches_without_working_dirs.bash`, now marked do not run.

- **Dependabot alerts on timestamped lockfile snapshots are dismissed daily, and a lowered pin in
  `conf/requirements_ci.txt` fails the Pre-commit job.** `exclude-paths` in `.github/dependabot.yml` does not apply
  to security updates (dependabot/dependabot-core#14408). Alerts on old `conf/requirements_ci_<stamp>.txt` snapshots
  made Dependabot open #3062, which merged on 2026-12-24 and moved the live `pip` pin from 26.3.1 down to 26.2 until
  the weekly refresh (#3181), and #3184, which was closed. The new `.github/workflows/dependabot-snapshot-alerts.yml`
  runs `util/dependabot_snapshot_alert_dismiss.py --apply` at 15:00 UTC: it dismisses open alerts whose manifest is
  a snapshot and leaves every other alert open. It needs the release-train GitHub App to hold "Dependabot alerts:
  Read and write", because the built-in token can only read alerts. The new `lockfile-pin-downgrade` pre-commit hook
  runs `util/lockfile_pin_downgrade_check.py`, which compares each pin with the pull request's base in PEP 440 order;
  an intended downgrade names the package in an `Allow-Pin-Downgrade` commit trailer. Dependabot security updates
  stay enabled. Tests: `tests/test_dependabot_snapshot_alert_dismiss.py`,
  `tests/test_lockfile_pin_downgrade_check.py`. `docs/REFERENCE.md` 0.6.164.

### Changed

- **Ollama 0.40.26 on yamaguchi** (was 0.40.22): `util/ollama/install_ollama_verified.bash` and
  `util/ollama/verify_ollama.bash` pin 0.40.26, and `conf/hosts/yamaguchi/ollama.yaml` records it with the release
  archive's sha256 (`af4d3fd9…`). The 0.40.23 to 0.40.26 release notes change nothing the service sets or the local
  routes use. `tests/test_ollama_config_stage.py`'s stubs now answer the version `verify_ollama.bash` pins.

- **`[recurrence]` admits juniper-recurrence 0.11.0: the pin is `juniper-recurrence>=0.9.2,<0.12.0`**, from `<0.11.0`
  (release 9 of §3.1 of `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). 0.11.0 logs
  through juniper-logging (juniper-recurrence#289): records go to stdout in juniper-logging's line, and an unknown
  level or format stops startup. It also binds `juniper-recurrence serve` to `127.0.0.1` by default, was `0.0.0.0`
  (juniper-recurrence#288), a breaking change for a host install that other machines reach. Neither touches a launch
  this repository makes: `util/experiment_stack.bash` and `util/isolated_stack.bash` pass `--host 127.0.0.1` and
  capture stdout and stderr in one file. The floor stays at 0.9.2, so an environment on 0.9.2 or 0.10.0 keeps
  resolving. 0.11.0 reached PyPI on 2026-12-30. A new `[recurrence]` or `[all]` install resolves 0.11.0, was 0.10.0, and
  no other extra resolves differently from 0.12.1 (`util/ad-hoc/2026-12-30_juniper_ml_0_13_0_resolution_check.py`,
  Python 3.14.7, 2026-12-30). `pyproject.toml`, `tests/test_pyproject_extras.py`, the extras tables in `AGENTS.md`,
  `README.md` and `docs/QUICK_START.md`, and `docs/REFERENCE.md` 0.6.165.

### Fixed

- **`docs/QUICK_START.md`'s sample `pip list` shows what juniper-ml 0.12.1 resolved to on 2026-12-30** (0.3.50). It
  still listed 0.11.7's resolution: juniper-cascor 0.14.x, juniper-service-core 0.7.x, and no juniper-logging, which
  the servers now bring in. `[all]==0.12.1` resolves the same 19 juniper packages on Python 3.12, 3.13 and 3.14.
- **juniper-ml 0.12.0 is verified as published** (PyPI 2026-12-25 20:51Z, publish run 51806015294), with
  `util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py`, run with `--version 0.12.0` and 0.12.0's pins as
  `--expect`. PyPI's wheel and sdist carry TestPyPI's sha256, the sdist's 297 source files are blob-identical to tag
  `v0.12.0` (`7f4a331f`), and `[servers]`, `[recurrence]` and `[all]` resolve inside the new pins on Python 3.12, 3.13
  and 3.14. The control, `--version 0.11.7` with the same pins, fails only the pin checks.

## [0.12.1] - 2026-12-30

### Removed

- **The orchestrator moved to its own repository, [pcalnon/juniper-orchestrator](https://github.com/pcalnon/juniper-orchestrator)**
  (phase O7). `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/`'s `tiers`, `triage`, `gates` and
  `services` files, the `juniper-orch-*` systemd units and four test suites (`tests/test_orchestrator.py`,
  `tests/test_orchestrator_bounds.py`, `tests/test_orchestrator_git_containment.py`, `tests/test_local_llm.py`) left
  juniper-ml, with their CI steps and `docs/REFERENCE.md` (0.6.145) entries. The plan, the task decompositions and
  the persona stay here; the persona now runs the CLI from `../juniper-orchestrator`. The services deploy from there.
  `util/ollama/check_host_record.py` compares the installed MCP server with juniper-orchestrator's copy. §9.15 of
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.20.0) reports it.

### Changed

- **Tier 3 no longer archives the parent-level `backups` directory** (the Overtoad's ruling of 2026-12-29).
  `util/systemd/juniper-backup-full.service`'s `--repos` list drops it, so the monthly full set is fifteen entries: the
  eleven application repositories, `juniper-legacy`, `notes`, `prompts` and `util`. No tier holds a copy of
  `Juniper/backups` now. Re-run `bash util/install_juniper_backup_timer.bash --lane full` to install the unit.
  `tests/test_juniper_backup_tier3_lane.py`, `util/ad-hoc/2026-10-25_juniper_backup_tier3_mutation_check.py` (T22
  inverted) and `docs/REFERENCE.md` 0.6.160.

- **`[tools]` and `[doc-tools]` admit juniper-doc-tools 0.2.0: the pin is `juniper-doc-tools>=0.1.0,<0.3.0`**, from
  `<0.2.0` (the Overtoad's ruling of 2026-12-29). 0.2.0 (PyPI 2026-12-30) adds the cross-file anchor check and GitHub's
  heading ids and keeps the CLI. `util/ad-hoc/2026-12-29_doc_tools_0_2_0_consumer_census.py` ran 0.1.2 and the 0.2.0
  build over eleven repos' `origin/main`: the same exit code and output in all 22 runs. The floor stays at 0.1.0, so
  an environment on 0.1.x keeps resolving. This release publishes the pin: a new `[doc-tools]`, `[tools]` or `[all]`
  install resolves 0.2.0, was 0.1.2. `pyproject.toml`, `tests/test_pyproject_extras.py`, the extras tables in
  `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and `docs/REFERENCE.md` 0.6.162.

- **`[tools]` admits juniper-service-core 0.9.0: the pin is `juniper-service-core>=0.7.2,<0.10.0`**, from `<0.9.0`
  (juniper-ml#3166, on `main` since 2026-12-27; it had no entry here). 0.9.0 (PyPI 2026-12-27) defines
  `workers.AUDIT_LEVEL` as juniper-logging's `AUDIT`, the same value, and so depends on juniper-logging. The floor
  stays at 0.7.2. A new `[tools]` install resolves 0.9.0, was 0.8.2. A new `[servers]`, `[recurrence]` or `[all]`
  install still resolves 0.8.2, because the three servers and juniper-recurrence 0.10.0 cap it `<0.9.0`.
  `util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py` measured each extra on Python 3.14 on 2026-12-30.

- **`[recurrence]` admits juniper-recurrence 0.10.0: the pin is `juniper-recurrence>=0.9.2,<0.11.0`**, from `<0.10.0`.
  0.10.0 (PyPI 2026-12-26) ranks environment variables above the experiment YAML's `service:` block for every setting
  (juniper-recurrence#282), a breaking change for a deployment whose YAML and environment disagree; its census found
  no tracked config or recorded launch that does. The floor stays at 0.9.2, so an environment on 0.9.2 keeps resolving.
  This release publishes the pin: a new `[recurrence]` or `[all]` install resolves 0.10.0, was 0.9.2. `pyproject.toml`,
  `tests/test_pyproject_extras.py`, the extras tables in `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and
  `docs/REFERENCE.md` 0.6.149.

- **The fork-drift gate's worker-pool guards hold in the shared pool alone** (stage 5 of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`). juniper-cascor#824 deleted
  cascor's own pool, so `tests/test_service_fork_drift.py` drops its 16 cascor worker-pool sites and the `KNOWN_GAP`
  row `worker-result-total-byte-budget-cascor`. The 12 worker-pool rows keep their shared-package sites, which
  juniper-cascor and juniper-recurrence both import; the gate holds 21 guards at 49 sites, none `KNOWN_GAP`. Without
  this, the weekly `docs-full-check.yml` run failed `test_fork_files_named_by_the_registry_exist` on every deleted
  cascor file. `docs/REFERENCE.md` (0.6.143) has the counts.

## [0.12.0] - 2026-12-24

### Added

- **The symbol-loss screen refuses a waiver for a lost test** (juniper-ci-tools, unreleased; the Overtoad's ruling of
  2026-12-26). `Allow-Symbol-Loss` naming a `LOST` test waives nothing and is reported `REFUSED`; a new trailer,
  `Allow-Test-Loss: <qualified.symbol>`, is the only waiver for one, waives nothing else, and is written only on the
  Overtoad's explicit approval, quoted in the PR body. Helpers and fakes in a test file, `WEAKENED` and `DUPLICATED`
  findings, and a test renamed with the same body keep `Allow-Symbol-Loss`. It takes effect in a repo when its CI
  installs the next juniper-ci-tools release. `docs/REFERENCE.md` (0.6.151) defines a test and narrows the stop in
  the rule below to `LOST`; `juniper-ci-tools/CHANGELOG.md` and `juniper-ci-tools/README.md` describe the trailer.

- **A test is never deleted or replaced under a waiver** (the Overtoad's ruling of 2026-12-26). `docs/REFERENCE.md`
  (0.6.148) states it under "Waivers: trailers vs PR labels", with a pointer from the "Sequence-safety CLIs"
  constraints: a superseded test is changed in place under its name or kept beside the new one, and a `LOST` or
  `WEAKENED` finding on a test is a stop and a report, never an `Allow-Symbol-Loss:` trailer, an empty commit carrying
  one, or the `allow-symbol-loss` label without his explicit approval. juniper-cascor#837 replaced a test and waived
  the loss with a trailer on an empty commit; the screens honor a trailer whoever writes it, so nothing mechanical
  stood in the way. No screen changes.

- **Orchestrator phase O6 met its done-when: the first certified category ran live.** Row 22's tasks 1 to 3 were
  moved to the dict-entry category (`util/ad-hoc/2026-12-24_orch_o6_row22_dict_entry.py`,
  `conf/orchestrator/decompositions/2026-10-03_logging-arc.yaml`) and run live by qwen2.5-coder:7b. All three passed
  every gate and the lead's review, and landed as one commit that adds three `EXCLUDED_FILES` entries to
  `util/ad-hoc/2026-09-22_p04_log_marker_census.py`. The worker's run of each task's check then passed. §9.8 of
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.12.0) reports it.

- **Orchestrator: the `scope` gate fails an edit to a file the task only reads.** A file in a task's
  `gates.optional_files` is now read-only: `util/orchestrator/gates.py` fails an attempt that changes it, naming it,
  as well as one that leaves a required file unchanged, and a local model's prompt (`local_attempt.user_message`)
  lists such files as ones to read but not change. qwen3:8b's attempt 137 wrote a comment into a read-only file and
  passed every gate (the orchestrator plan's §9.6). Tests: `tests/test_orchestrator.py`, with a task of three
  required files and a self-checking attempt told which of its two files it missed; seven more mutants in
  `util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py`.

- **Orchestrator phase O6: qwen2.5-coder:7b is certified for dict-entry edits, and certified tasks run live.** On the
  Overtoad's go, `conf/orchestrator/tiers.yaml` certifies `{tier: T1, category: dict-entry}` for qwen2.5-coder:7b
  since 2026-12-23. A certification now names its model and start date, because T1's alias is gpt-oss:20b: triage
  routes a matching task live to that model, and a T1 certification covers the category's T0 tasks too. A live
  attempt still runs in a sandbox and pushes nothing. A pass leaves its task `review`, with its diff for the lead to
  land; a failure escalates the task to T2 with a new triage. A model that fails 3 of its last 10 live attempts in the
  category since its certification loses it: the next live attempt is refused, a re-triage sends the task to the
  cloud, and `juniper-orch status` lists each certification with its live record (`util/orchestrator/triage.py`,
  `local_attempt.py`, `db.py`, `cli.py`, `config.py`).

- **Orchestrator phase O5, shadow round 2: categories by edit shape.** On the Overtoad's no-go for round 1's four
  pairs, `util/ad-hoc/2026-12-23_orch_o5_round2_build.py` writes
  `conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml`: 27 tasks in four shapes (dict-entry,
  call-insert, line-edit, wrapped-edit). They are round 1's shadowable tasks, three with checks tightened against the
  rework they admitted, and eight new single-fact fixes from the logging handoff's B-findings, all run from round 1's
  base. Each check fails on the base and passes on the lead's reference
  (`util/ad-hoc/2026-12-23_orch_o5_round2_references.yaml`), and the tightened ones reject round 1's reworked replies
  (`util/ad-hoc/2026-12-23_orch_o5_round2_controls.yaml`): 32 of 32. In 84 attempts, qwen2.5-coder:7b and qwen3:8b
  reached 9 and 10 of 10 lead-approved dict-entry edits, over the bar of 8; no other shape came close.
  `util/ad-hoc/2026-12-23_orch_o5_round2_loose_match_replay.py` shows a looser SEARCH match would have turned 10 of
  the 26 all-malformed attempts into approvable ones. §9.7 of
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.11.0) reports it;
  the evidence is in `reports/orchestrator-o5-shadow-round2-2026-12-23/`.

- **Orchestrator phase O5, its second half: shadow mode on rows 10, 17, 11 and 22.** Four hand decompositions
  (`conf/orchestrator/decompositions/2026-11-16_python-3-15-phase-3.yaml`, `2026-10-03_ci-tools-reevaluation.yaml`,
  `2026-11-12_incomplete-work-arc-inventory.yaml`, `2026-10-03_logging-arc.yaml`) give 61 tasks; triage sends 22 to a
  local shadow. Each shadowed task's check tests what it asks for, and
  `util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py` shows each fails on its base and passes on the lead's
  reference answer (`util/ad-hoc/2026-12-23_orch_o5_shadow_references.yaml`), 24 of 24.
  `util/ad-hoc/2026-12-23_orch_o5_shadow_intake.bash` took the arcs in and queued 46 attempts. qwen2.5-coder:7b and
  qwen3:8b each reached 7 of 13 lead-approved attempts in docs and 5 of 10 in test-tooling, under the certification bar
  of 8 of 10; the lead's verdicts are in `reports/orchestrator-o5-shadow-2026-12-23/lead-verdicts.tsv` and the results
  in the orchestrator plan's §9.6. New suite `tests/test_p04_log_marker_census_tables.py` pins
  `util/ad-hoc/2026-09-22_p04_log_marker_census.py`'s `EXCLUDED_FILES` and `CURATED` tables.

- **Orchestrator: a `scope` gate fails a local attempt that leaves one of its task's files unchanged.**
  `util/orchestrator/gates.py` judges it before P3 and names each untouched file, so a self-checking round's feedback
  says what is still missing. Both gate passes on row 1's task 8 (the orchestrator plan's §9.5) changed
  `docs/REFERENCE.md` and left `CHANGELOG.md` alone, and every other gate passed them. A task's gate spec may list
  files it only reads in `optional_files`; an entry ending in `/` is a directory; a task naming no files skips the
  gate. `probe.py` does not count a `scope` pass as partway. Tests: `tests/test_orchestrator.py`, with six more
  mutants in `util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py`.

- **Orchestrator phase O5, its first half: local attempts check themselves.** A local attempt
  (`util/orchestrator/local_attempt.py`) now runs up to `retry.max_local_attempts` rounds
  (`conf/orchestrator/gates.yaml`, 2). When a round's reply is malformed or fails a gate, the same model gets that
  reply back in the same conversation with the reason: the parse error, or each failed gate's reason and log tail.
  The sandbox is reset to the base commit, and the model answers again in full. All 15 local runs of O4's 48-hour run
  were malformed, so the malformed case goes back too, not only gate failures. A SEARCH the file lacks is answered with
  the file's own lines around its likeliest match: told only what was wrong, qwen2.5-coder:7b and qwen3:8b repeated
  their reply word for word, and shown the text, qwen2.5-coder passed the gates in round 2 in 2 of 3 runs on row 1's
  task 8 (the orchestrator plan's §9.5). One `attempts` row records every round
  (`result.rounds`), with the last round's verdict; a probe (`probe.py`) still runs one round per model. Tests:
  `tests/test_orchestrator.py`; `util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py` runs 12 mutants of the loop,
  and the suite fails each.

- **`util/ad-hoc/2026-12-22_parent_agents_released_paragraph_writeup_and_reprobe.py`** writes up, in the parent
  `Juniper/AGENTS.md`'s RELEASED paragraph, the ten releases since its 2026-11-15 re-probe: juniper-observability 0.4.3
  and 0.4.4, juniper-data 0.18.0, juniper-recurrence-model 0.7.0, 0.8.0 and 0.8.1, juniper-recurrence 0.9.0 and 0.9.1,
  juniper-recurrence-client 0.4.0 and juniper-service-core 0.8.0. The paragraph's parenthesis named the first nine;
  the re-probe of 2026-12-22 (`util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py`, exit 0) found
  service-core 0.8.0 (PyPI 2026-12-21 07:25Z) and nothing else. So the paragraph's date moves to 2026-12-22 and the
  parenthesis goes. Three exact-text edits, each of which must match once; applied on 2026-12-22, and `--check` exits
  0. The 0.11.7 script's `--check` now exits 1, because `**Last Updated**` moved past its target.
- **`util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py`** checks the release the Overtoad's gate published
  on 2026-12-21 (07:04Z, publish run 50733051882). It is the 0.11.6 script with 0.11.7's expectation: juniper-ml
  0.11.7's `requires_dist` and its wheel's `METADATA` carry `juniper-recurrence-client<0.5.0,>=0.3.0` under
  `extra == "recurrence"`, and PyPI's wheel and sdist carry TestPyPI's sha256. The sdist's 295 source files are
  blob-identical to the tag `v0.11.7` (`fd18f3d0`). `--resolve` dry-runs `[recurrence]` (33 packages) and `[all]`
  (97) on Python 3.12, 3.13 and 3.14: each resolves juniper-recurrence-client 0.4.0 with juniper-recurrence 0.9.1 and
  juniper-recurrence-model 0.8.1. All 27 checks pass. `--version 0.11.6` is the control: it fails exactly the 2 pin
  checks; its resolve checks pass, because its client 0.3.1 is also inside the new range.
- **`util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py`** moves the parent `Juniper/AGENTS.md`'s
  meta-package bullet to 0.11.7, and its `[recurrence]` sub-bullet to the new client cap. That file is unversioned,
  so this script is its record: four exact-text edits, each of which must match once; applied on 2026-12-21. The
  paragraph's "re-probed" date stays 2026-11-15, and the parenthesis under it now also names juniper-recurrence-model
  0.8.1, juniper-recurrence-client 0.4.0 and juniper-recurrence 0.9.1 (all 2026-12-21) as not yet written up.

- **The shared worker pool gains the four settings juniper-cascor needs to run on it** (stage 2 of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, rows 3, 12, 14 and 19; the
  Overtoad's rulings Q5, Q9 and Q10 of 2026-12-20). juniper-service-core's `attach_worker_pool` takes `admission`
  (a hook admitted before `accept` and released once after), `endpoint` (the connection bucket and channel name) and
  `max_total_binary_size` (the total attachment budget), and `WorkerCoordinator.collect_round_results` returns each
  result with the round of the task the coordinator dispatched (`RoundResult`). Its `CHANGELOG.md` has the detail.
  `tests/test_service_fork_drift.py`'s `worker-result-total-byte-budget` reads the configured budget's fallback to
  the constant. `docs/REFERENCE.md` 0.6.131.

### Changed

- **`[servers]` and `[all]` install juniper-cascor 0.15 with juniper-service-core 0.8, and `[recurrence]` admits it.**
  `[servers]` floors `juniper-canopy[juniper-cascor,juniper-data]>=0.11.0` (was `>=0.9.0`) and
  `juniper-data[api]>=0.18.1` (was `>=0.17.1`), and `[recurrence]` floors `juniper-recurrence>=0.9.2,<0.10.0` (was
  `>=0.9.0`). juniper-cascor 0.15.0 and later require `juniper-service-core>=0.8.0,<0.9.0`, and these three are the
  first releases of their packages that admit it. A fresh `juniper-ml[all]` 0.11.7 resolves juniper-cascor 0.14.0 and
  service-core 0.7.2 without an error, because its `[tools]` caps service-core `<0.8.0`; a fresh `[servers]` 0.11.7
  has reached 0.15.1 since the three were published on 2026-12-24. With this release's pins, a new `[servers]` or
  `[all]` install resolves juniper-cascor 0.15.1 and service-core 0.8.1 on Python 3.12, 3.13 and 3.14 (2026-12-24).
  In an existing environment, `pip install -U` moves the three floored packages and keeps an
  installed juniper-cascor 0.14.0 and service-core 0.7.2, which the pins still allow; add
  `--upgrade-strategy eager` to move them too (juniper-canopy#875, juniper-data#577, juniper-recurrence#279).
- **`python3 util/run_tests.py` runs the observability lane in its own venv,
  `tmp/pyvenv/observability-py3.14/bin/python` under the primary checkout, so a full local run needs no `--python`.**
  `ci-observability.yml` wants sentry-sdk 3.x and every shared conda env here holds 2.x. The spec names the venv
  through the engine's new `RepoSpec.lane_python` (`juniper-ci-tools/CHANGELOG.md`); the other lanes keep the default
  interpreter, `--python` still overrides every lane, and a host without the venv runs the lane on the default one
  with a note. `docs/REFERENCE.md` 0.6.134 says how to build the venv and marks all five known local-only failures
  fixed.
- **`[tools]` admits juniper-service-core 0.8.0: its pin widens from `>=0.7.2,<0.8.0` to `>=0.7.2,<0.9.0`.**
  juniper-service-core goes to 0.8.0 (stage 2 of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`), and
  `tests/test_service_core_drift.py` requires the `[tools]` pin to admit the in-repo version. The floor stays, so
  `pip install -U juniper-ml[tools]` moves no environment off 0.7.2 by itself. When the pin widened, `[all]` still
  resolved 0.7.x, because juniper-cascor and juniper-recurrence capped service-core `<0.8.0`; a new install of this
  release resolves 0.8.1 (the entry above). `README.md`, `docs/QUICK_START.md`,
  `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `AGENTS.md` and `docs/REFERENCE.md` 0.6.132 state the new pin.

- **The shared worker pool's releases take juniper-cascor's key and a shared cap** (stage 2 of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, rows 4, 8 and 18 and
  juniper-cascor#792; the Overtoad's rulings Q3, Q4 and Q7 of 2026-12-20). juniper-service-core's
  `release_refused_result` requeues only the named task while the worker's registry slot holds it or nothing; the two
  soft aborts go through it; a parse reject spends the same once-per-round count; and the new
  `WorkerCoordinator.handle_worker_disconnect` requeues and deregisters in one hold of the lock. Its `CHANGELOG.md` has
  the detail. `tests/test_service_fork_drift.py`'s `worker-refused-result-keyed-release` holds both pools to one
  marker set for the locked release (`_coordinator_sites` gains `forbidden=`). `docs/REFERENCE.md` 0.6.130.

### Fixed

- **juniper-service-core: a worker that disconnects is logged as a disconnect, not as an unexpected error**
  (#3072). The `/ws/workers` message loop and attachment-frame loop called Starlette's `receive()` again after the
  peer's `websocket.disconnect` message, so every disconnect ended in `RuntimeError` and an `ERROR` with a traceback.
  Both loops now raise `WebSocketDisconnect` on that message (`_receive` in `worker_stream.py`). Released in 0.8.1; the
  `juniper-service-core/CHANGELOG.md` entry has the detail. `tests/test_service_fork_drift.py`: the shared pool's two
  `_handle_task_result` sites now mark `await _receive(websocket)`, the call that replaced `await websocket.receive()`.
- **The orchestrator's context pack now shows a local model the lines its task names.** In O5's first shadow round,
  20 of the 46 packs (§9.6 of `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md`)
  left out the lines the lead's reference answer copies its SEARCH from, so those attempts failed for want of text to
  copy rather than for their edit. Every attempt at row 22's `curate()` tasks (4 to 10) was one of them.
  `util/orchestrator/context_pack.py` now ranks two more things in a task's prose as identifiers: a call name written
  `name()`, matched as `name(`, and a quoted phrase, matched whole. It drops the words of the file's own directory
  path, which tied with the target on every line naming a sibling handoff. When no line names an
  identifier (a phrase a line wrap splits), it falls back to prose matches. Rebuilt from round 1's bases,
  46 of 46 packs show the reference's lines (`util/ad-hoc/2026-12-23_orch_o5_pack_anchor_census.py`). The pack cache
  key carries a `PACK_VERSION`, so packs cached by the old selection are not served again. Four tests in
  `tests/test_orchestrator_bounds.py` pin it, each failing on the mutant it names.

- **Six test files no longer depend on where `TMPDIR` is, so they pass under `python3 util/run_tests.py` on a
  Juniper host.** The runner and the session hooks put `TMPDIR` in the primary checkout's `tmp/` (the 2026-10-26 repo
  `tmp/` rule), and each suite's fixture looked past itself at its surroundings, so the result depended on the host
  rather than on the code under test.
  - `tests/test_workflow_script_paths.py` and the nine root-discovery cases in `juniper-ci-tools/tests/`
    (`test_lint_agents_md_header.py`, `test_lint_agents_md_version.py`, `test_lint_workflow_paths.py`) expect no repo
    above their fixture, and the walk found `juniper-ml`. The cases now hide every path outside the fixture
    (`juniper-ci-tools/tests/_fs_fence.py`; an inline patch in the juniper-ml suite).
  - `tests/test_e2e_f037_render_census.py`'s one-sibling case walked up to the real `Juniper/`, which holds both
    sibling repos. The walk is fenced the same way.
  - `tests/test_replay_redrive_stack_refusal.py` ran the wrapper with its literal `ECOSYSTEM_ROOT`, so every fixture
    under `juniper-ml/tmp/` was refused as a primary and 13 of 17 cases failed. Every case now runs the copy
    `_script_rooted_at()` already made for the guard test, rooted at a fixture directory, with `ML_ROOT` pinned to the
    checkout so the pass-through cases still reach `util/isolated_stack.bash`.

  No production code changed. Each fence was checked against a broken finder or guard, and the suite still fails.
- **The 30 timestamped pip lockfile snapshots hold the environments they are named for again, and Dependabot can no
  longer rewrite them.** `conf/requirements_ci_<stamp>.txt` is a historical record of a past CI environment, but
  Dependabot's pip updater scanned the snapshots as live requirements files: eleven merged PRs, #899 (2026-08-04)
  through #2971 (2026-12-15), bumped pins inside all 30, and #3054 was set to do it again. `.github/dependabot.yml`
  now lists `conf/requirements_ci_*.txt` under the pip entry's `exclude-paths`; `conf/requirements_ci.txt` stays in
  scope. The new `util/lockfile_snapshot_check.py` fails when any pip or conda snapshot differs from the blob of the
  commit that added it, and runs in ci.yml's Pre-commit job (full history). Its `--restore` put the 30 snapshots
  back; the 23 conda snapshots were never touched. Tests: `tests/test_lockfile_snapshot_check.py`.
  `docs/REFERENCE.md` 0.6.133.
- **`docs/QUICK_START.md`'s sample `pip list` shows what juniper-ml 0.11.7 resolved to on 2026-12-21** (0.3.48).
  From the cut, the extras table above it admitted juniper-recurrence-client 0.4.x, which the sample listed as
  0.3.x. The sample now lists juniper-ml 0.11.7 and juniper-recurrence-client 0.4.x; every other line is unchanged,
  as `[all]==0.11.7` resolves on Python 3.12, 3.13 and 3.14.

## [0.11.7] - 2026-12-21

### Added

- **Orchestrator phase O4: the work queue, the serial worker, the watchdog and its metrics.** The `queue` table holds
  local attempts, probes and verify jobs with leases (`juniper-orch queue add|list`). `juniper-orch worker run` is the
  serial local worker (`util/orchestrator/worker.py`): it leases one job at a time, renews the lease while it works,
  waits while free VRAM plus what Ollama holds is under `conf/orchestrator/services.yaml`'s floor, prefers the loaded
  model, and on SIGTERM puts its job back. A `done` report on a task with a check no longer finishes it on the
  session's word: the task is `verifying` until the worker runs the check in the session's worktree. `juniper-orch
  watchdog` (`util/orchestrator/watchdog.py`) returns expired leases, alerts on a silent worker, a dead Ollama, a stuck
  attempt, a stranded `verifying` task, an orphaned sandbox and low disk, records each pass and writes a Prometheus
  textfile. `util/orchestrator/deploy_services.bash` installs `util/systemd/juniper-orch-worker.service` and
  `juniper-orch-watchdog.{service,timer}` as systemd user units running a copy unpacked from a merged commit. From the
  first real launch (2026-12-19): a launch whose `claude` has died after `gates.yaml`'s `cloud.launch_settle_seconds`
  is recorded failed with its log's words, `ANTHROPIC_API_KEY` is dropped from launches unless
  `cloud.keep_anthropic_api_key`, a full handoff quotes the latest note of every finished task its work follows, and
  `juniper-orch session external` records work done outside the orchestrator. `juniper-orch arc close` closes a
  finished arc. Fixed from O3's first real follow-up (2026-12-20): a session counted as running when any process named
  its id, so a shell that named its log path refused the follow-up; and `arc add` stored a handoff under a primary
  checkout's `tmp/` by a relative path that a dispatch from a worktree resolved to nothing. Tables `queue`, `workers`
  and `watchdog_runs` and `sessions.kind` are schema version 4. Tests: `tests/test_orchestrator.py`, with 22 mutants of
  the new code each failing it. `docs/REFERENCE.md` 0.6.126.

- **A test pins that a link never protects the run it names** (the Overtoad's ruling S24-Q4 of 2026-12-13).
  juniper-ml#2956 made `util/experiments/list_runs.py --prune` skip a symbolic-link run id and prune the rest, and left
  one case open: a link naming a run inside the run root that is a candidate under its own name. The ruling keeps
  #2956's behavior: the run's own state decides, so that run is pruned as itself, and the link is left, pointing at
  nothing. `test_a_link_never_protects_the_run_it_names` in `tests/test_list_runs.py` pins it for a `down` and a
  `stale` run, a relative link sorting after its run and an absolute one sorting before it, under `--yes`,
  `--yes --json`, `--dry-run` and a prune without `--yes`. Thirteen mutants that let a link protect its run,
  mislabel the preview, touch the link or prune through it pass every `main` suite and fail it.
  `docs/REFERENCE.md` 0.6.124 follows.
- **The fork-drift gate guards both worker pools** (the Overtoad's ruling S24-Q2, "Guard the two pools", after
  juniper-cascor#794 ported R53-F1). `tests/test_service_fork_drift.py` gains 17 rows at 33 sites in juniper-cascor's
  pool (`src/api/workers/coordinator.py`, `src/api/websocket/worker_stream.py`) and the shared package's
  (`workers/coordinator.py`, `websocket/worker_stream.py`), so the gate held 26 guards at 65 sites (22 at this release, under Changed). Seven guards (eleven at this release) held
  in both pools and were `ENFORCED` in each: the busy-worker refusal, the round-boundary and `cancel_round` releases,
  result ownership, the stale-round refusal, the 32-attachment bound, and R53-F1's keyed, once-per-round release of a
  refused result. Five held in one pool only (one at this release, cascor's total-byte budget), by design differences the cascor worker-pool migration assigns to its stages (stage 1 and the first part of stage 2, both under Changed, settled the other four); each was a pair of rows, one
  `ENFORCED` and one `KNOWN_GAP`: the sweep's holder check and queue guard and the total-byte budget
  (`APD-SVCCORE-001`) in the shared pool, the non-object JSON refusal and the dispatch-send rollback in cascor. Rows
  without a defect-register row cite `juniper-<repo>#<number>`, which the registry's structural test now accepts (a
  full match; a negative control refuses `juniper-#1` and `juniper-ml#²`). The module docstring says the gate covers
  the worker pool, and the shared-package failure message no longer says that juniper-recurrence imports every guarded
  copy (no Juniper service imports the shared worker pool; juniper-cascor runs its own). Each new row was
  mutation-checked in copies of both pools: 39 mutants, each failing its own guard; of an independent review's 18
  marker-preserving regressions, 10 fail the gate and 8 need branch semantics no marker can state (the row comment
  lists them). `juniper-service-core/CHANGELOG.md`'s `[Unreleased]` busy-refusal entry no longer says cascor's
  manifest-size refusal does not free the worker; since juniper-cascor#794 it frees it when the result names the task
  the worker holds, once per task per round. `docs/REFERENCE.md` 0.6.125.

- **Orchestrator and local-model test pins merged from the Cursor pull requests juniper-ml#2987, #2989 and #2991.**
  `tests/test_orchestrator.py` pins gate restore, attempt recording and sandbox ownership (#2987), and gate
  commands, push URLs and probe estimates (#2989); `tests/test_local_llm.py` pins route refusals, the GPU floor
  and the context cap (#2991).

- **Orchestrator bounds: test pins and the constraints of `juniper-orch`**
  `tests/test_orchestrator_bounds.py` pins what `tests/test_orchestrator.py` leaves open in `util/orchestrator/`: the
  context pack's byte cutoff, excerpt ranking, memory fit, conventions and budget-keyed cache; P3's deleted paths and
  closing markers; the gate log's tail; the gate-spec check before any attempt row; refusal by the newest triage; an
  errored model in the probe's estimate; the output-cap flag; sandbox naming; `sandbox.run`'s bubblewrap command
  (captured, so CI checks it without bubblewrap); `./` prefixes, numeric slugs and boolean raise scores. Each test
  fails under a one-line change the main suite passes. `docs/REFERENCE.md`'s `util/orchestrator/cli.py` entry
  records the O2 and O3 constraints (0.6.122). Carried from the Cursor pull requests juniper-ml#2988, #2990, #2992, #2993,
  #2995, #2997, #2999, #3002 and #3008, re-derived against `main`.
- **Ollama test pins: the benchmark's graders and bars, the `--config-only` stage, verify's KV check (flood-5 carrier of
  juniper-ml#2996, #2998 and #3000).** `tests/test_ollama_bench_grades.py` pins `util/ollama/bench_models.py` against the
  Ollama plan's section 5.4 table: each bar at and just past its bound, the 8k row as the only speed figure, a failed tool
  request counted against validity, tool-call validity, and each grader's edges. `tests/test_ollama_config_stage.py` runs
  `util/ollama/install_ollama_verified.bash --config-only` with stand-in `sudo` from a throwaway repository: staged files
  are installed (not `/dev/stdin`), `--dry-run` calls no `sudo`, and a failed install stops before the restart; and
  `util/ollama/verify_ollama.bash` passes its KV check only with both settings. No production code changes. Both suites
  run in ci.yml and main-verify.yml's Regression Battery. `docs/REFERENCE.md` (0.6.123) documents the `local_llm_draft`
  checks, triage rules and JSON-RPC answers that juniper-ml#2991 pinned.

- **Orchestrator phase O3: generated handoffs, cloud dispatch and follow-ups, reports and decisions, the agent persona**
  `juniper-orch dispatch ARC [--seq N]` starts a cloud session on a task, or on the whole arc as its lead: a worktree
  on `feature/orch-<arc>-<task>`, a full handoff rendered from the database (`util/orchestrator/handoff.py`) that must
  pass the rubric's mechanical checks, and a headless launch through `scripts/wake_the_claude.bash`
  (`util/orchestrator/cloud_dispatch.py`). `juniper-orch follow-up SESSION` resumes the same Claude Code session with
  only what changed since its last message. Sessions write `report` rows; `decision` records what the Overtoad holds,
  and `status` lists waiting decisions first. `gates.yaml` gains `cloud` caps (running sessions, T4 sessions per day).
  The new `decisions`, `sessions` and `messages` tables are schema version 3. `.claude/agents/orchestrator.md` operates
  the CLI and never writes code or merges. Row 1's decomposition gains S-Q1's launch change, ml#2763's acceptance,
  runnable sandbox checks and `judged_by`, from an independent rubric review of its generated handoff. Tests:
  `tests/test_orchestrator.py`.

- **Orchestrator phase O2: local attempts and the multi-model probe, in sandboxes, judged by gates P3 to P7**
  `juniper-orch attempt ARC SEQ --model M` runs one local Ollama model on a task and `juniper-orch probe ARC SEQ` runs
  two or three in turn and records a first-order difficulty (`util/orchestrator/local_attempt.py`, `probe.py`). Each
  works in a sandbox (`util/orchestrator/sandbox.py`): a `git clone --shared` under `Juniper/worktrees/` whose own push
  URL is DISABLED, with gate commands under bubblewrap (no network, no credentials, nothing writable outside it). The
  model gets a compiled context pack with every AGENTS.md hazard verbatim (`context_pack.py`) and answers with
  SEARCH/REPLACE edit blocks; `gates.py` runs pre-commit, the task's check and tests, `diff-cover` on changed lines,
  the fails-on-base regression check and integration commands. A hard exclusion is refused. Results:
  `tmp/orchestrator/attempts/`, and the new `attempts` and `probes` tables (schema version 2). Task 8 of row 1's
  decomposition gets a check that passes on its base. Tests: `tests/test_orchestrator.py`.

- **Orchestrator phase O1: `juniper-orch`, its state database and five-dimension triage**
  `util/orchestrator/cli.py` takes in a work arc from its handoff file, adds a hand decomposition, triages each task on
  size, complexity, criticality, difficulty and creativity, and reports status. Each triage picks a tier (T0/T1 local
  Ollama, T2/T3 Opus, T4 Fable), an effort and a route, with reasons; hard exclusions force criticality 3, and an
  uncertified local tier runs in shadow. State is SQLite in WAL mode under `~/.local/state/juniper/orchestrator/`;
  thresholds are in `conf/orchestrator/`. Row 1's decomposition is
  `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`. Tests: `tests/test_orchestrator.py`.

- **Orchestrator agent design**: `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md`
  (O0 approved: the Overtoad answered its §11 questions on 2026-12-18 and 2026-12-19). A control plane in code (SQLite state, five-dimension triage, tiers from local Ollama models to
  Opus and Fable), compiled context packs because the AGENTS.md chain does not fit a local model's 32k window, shadow-mode
  certification before any local work on a live repository, and phases O0 to O9 (O8 and O9 added under Changed). It replaces §7 of the Ollama plan.

- **Host-state gates on Linux; yamaguchi's `conf/hosts/yamaguchi/expected.yaml`**
  `util/host_state_probe.bash` picks its sections by `uname -s`. On Linux it collects lscpu, lsmem, `/proc/meminfo`,
  `ip -j addr show`, ufw.conf, the root filesystem's device stack, `nvidia-smi` and `systemctl is-active` / `is-enabled`
  for each `--unit`. `util/host_state_check.py` reads `platform: linux` files: no VM block, two new gates (G-GPU, G-SVC),
  and every gate either configured or named under `not_adopted` with its reason. yamaguchi adopts seven; G-ALIAS and
  G-SIGN encode turing's deploy-key and signing layouts. turing's file and verdicts are unchanged. The JSON gains
  `platform` and `not_adopted`. Tests extend `tests/test_host_state_probe.py` and `tests/test_host_state_check.py`.

- **yamaguchi's host record, `conf/hosts/yamaguchi/ollama.yaml`, and its checker**
  `util/ollama/check_host_record.py` compares the live host with the record: the GPU, the Ollama version, the service's whole
  environment, `ProtectSystem`, every model by digest, the role aliases, and the `juniper-local-llm` MCP server's installed copy
  and registrations. Exit 1 on drift, 2 for an invalid record or another machine. Tests: `tests/test_ollama_host_record.py`.

- **Local LLM routing, phases 4 to 6: model benchmark, task triage, and an MCP server for Claude Code, Amp and Cursor**
  (`notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md` §5 and §6).
  `util/ollama/bench_models.py` measures models against the plan's approved thresholds (speed by context size and GPU
  share, agentic prefill, Anthropic-API tool-call validity, 12 mechanically graded coding tasks); its results are under
  `reports/ollama-bench/2026-12-16/` (default settings) and `reports/ollama-bench/2026-12-16-fa-q8/` (flash attention and
  an 8-bit KV cache, which keep `qwen2.5-coder:7b` on the GPU to 32k). `util/local_llm/triage.py` sorts tasks into local draft, local session with
  cloud review, or cloud, with the AGENTS.md hazards as hard exclusions. `util/local_llm/mcp_server.py` (stdlib only)
  gives any MCP client `local_llm_draft`, `local_llm_triage` and `local_llm_status`; it refuses hazards, an unreachable
  server and a busy GPU, and logs each call to `~/.local/state/juniper/local_llm/calls.jsonl`.
  `util/local_llm/install_mcp.bash` installs it outside every checkout and registers it with all three tools.
  `util/ollama/install_ollama_verified.bash` gains `--config-only` and turns on flash attention and an 8-bit KV cache.
  `docs/REFERENCE.md` gains § Local Models (Ollama); `tests/test_local_llm.py` pins the triage rules and the server.
- **Local LLM hosting with Ollama on yamaguchi, phases 0 to 3** (the Overtoad's rulings of 2026-12-15).
  `notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md` reviews the official
  installer, records the host's hardware, and plans model selection, task triage,
  routing to local models from Claude Code, Amp and Cursor, and an orchestrator agent.
  `util/ollama/install_ollama_verified.bash` performs the installer's Linux steps from a GitHub release verified
  against its `sha256sum.txt`, refuses archive members outside `bin/` and `lib/ollama/` and links out of the tree,
  writes a unit with a fixed `PATH` instead of the invoking shell's, and adds a sandboxing drop-in bound to
  localhost; it has `--download-only`, `--dry-run` and `--uninstall`. `util/ollama/verify_ollama.bash` checks the
  install (`--smoke` adds a GPU model run and an Anthropic-API tool request). Ollama v0.40.22 is installed on
  yamaguchi and passes every check.
- **Operator documentation from eleven Cursor flood-4 docs pull requests, every sentence re-derived against `main`**
  (juniper-ml#2794, #2796, #2833, #2837, #2839, #2844, #2848, #2856, #2857, #2859 and #2876, with #2849's text as
  #2844 carried it; the Overtoad's ruling S22-Q1). `docs/REFERENCE.md` 0.6.109 gains "A juniper-ci-tools pin the
  preflight withholds", "What a workflow variable becomes", "Shared checker keeps the lowest copy", "A non-canonical
  name is still that distribution", "The relay start time", "A queue id with no task is dropped" and "A plain-text TSV
  is invisible to spelling verify"; `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.78),
  `docs/DOCUMENTATION_OVERVIEW.md` (0.2.59) and `juniper-ci-tools/README.md` follow. It corrects `main` where it was
  wrong or silent: F-CANOPY-037 is closed (the ledger's 2026-09-05 close; triage prints `FIXED`), not open; the run
  lister's state table gains `not_stopped`; and the suite driver's operator section gives the launcher transcript's
  `0600` mode and its symlink rules. Where a pull request had gone stale (juniper-ml#2956 replaced the symlinked-prune
  abort #2876 described, and #2792, #2843, #2845, #2846, #2847, #2854, #2855 and #2958 landed tests the pull requests
  do not name) or was wrong, the text says what `main` does.
- **`util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py`** checks the release the Overtoad's gate published
  on 2026-12-12 (00:36Z, publish run 48831088708), in 34 checks. juniper-ml 0.11.6's `requires_dist` and its wheel's
  `METADATA` carry `juniper-recurrence<0.10.0,>=0.9.0` and `juniper-recurrence-model<0.9.0,>=0.8.0` under
  `extra == "recurrence"`, and PyPI's wheel and sdist carry TestPyPI's sha256. The sdist's 273 source files are
  blob-identical to the tag `v0.11.6` (`bd15d75e`); the wheel's license file and description are that tag's `LICENSE`
  and `README.md`, and its `Requires-Dist` is what that tag's `pyproject.toml` declares. `--resolve` dry-runs `[recurrence]` (33 packages, juniper-ml
  itself included) and `[all]` (97) on Python 3.12, 3.13 and 3.14: on 2026-12-12 each resolved juniper-recurrence 0.9.0 with
  juniper-recurrence-model 0.8.0. `--version 0.11.5` is the control, run with 0.11.6's expectations: it fails exactly
  the 16 floor checks and passes the other 18.
- **`util/ad-hoc/2026-12-11_measure_juniper_ml_0_11_6_upgrade_claims.py`** measures the 0.11.6 notes' claims about
  environments that already hold something, in two throwaway venvs with pip 26.2.1's dry-run reports; all 35
  expectations held on 2026-12-12, before the recurrence releases of 2026-12-21. Then, under 0.11.6, `pip install -U "juniper-ml[recurrence]"` and `[all]` moved app 0.8.1 to 0.9.0,
  model 0.6.0 to 0.8.0 and service-core 0.7.1 to 0.7.2, and `pip install -U juniper-ml` moves none of them. Under
  0.11.5, an environment that holds app 0.9.0 moves back to 0.8.1 with model 0.6.0, and `pip check` passes there.
- **`util/ad-hoc/2026-12-11_parent_agents_released_paragraph_0_11_6.py`** moves the parent `Juniper/AGENTS.md`'s
  meta-package bullet to 0.11.6 (finding B-09 of the 0.11.6 cut's review). That file is unversioned, so this script is
  its record: four exact-text edits, each of which must match once. The paragraph's "re-probed" date stays
  2026-11-15: four packages it names had released since (at the 2026-12-12 re-probe) and were not written up, and a parenthesis under the date
  now names them.
- **Regression tests carried from the 2026-12-04/05 Cursor flood's test PRs (the Overtoad's ruling S22-Q1, "Hybrid",
  2026-12-10), each mutation-checked against the code it pins.** Eight new suites, wired into `ci.yml`,
  `main-verify.yml` and `docs/REFERENCE.md` (283 in all then; 290 at this release): `util/experiments/list_runs.py --prune --yes` leaves a
  directory outside the run root that a symlinked run id names (#2869), leaves a run id that is not a calendar date
  when it prunes by age (#2875), and is not stopped by a symlinked run that is not a candidate, a dangling symlink or
  a symlink to a file (#2878); `util/experiments/run_suite.py`'s `_keep_stack_log` makes a missing `logs/` under a
  real run directory a real directory and keeps only the transcript in it, writing nothing in the cell directory
  (#2842); `util/env_floor_drift_check.py` folds case and an underscore in a floor and in an installed `Name` (#2860)
  and reads `Name` and `Version` only from the `METADATA` header (#2863); `recurrence_up` takes `0.5` and `0.50` as a
  data timeout and records them as JSON numbers, and refuses `300.5.1`, `0.5.0` and `00.5` (#2881); and the spelling
  sweep's `verify` (#2836). In `juniper-ci-tools`: an engine pin is compared with both releases zero-padded, a short
  pin (`==0.10`, `!=0.10`, `>0.10`) and one longer than the engine's release (`<0.10.0.0`, `>=0.10.0.0,<=0.10.0`)
  alike (#2816), and a version at an exclusive ceiling is outside the declared range (#2851). `main-verify.yml`
  mirrors the eight, as the Overtoad ruled for the last tests carrier (ruling 34 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`). `docs/REFERENCE.md` 0.6.108 follows.
  - **Fixed before carrying.** #2869's test read the `rmtree` refusal from `str(exc)`, which CPython 3.12, 3.13 and
    3.14 render as `[Errno None] None: '<path>'` (`rmtree` sets the error's filename), so it failed on all three; it
    reads `exc.args[0]` now. #2836's suite failed mypy (the attributes `setUpClass` sets are annotated now) and built
    its git environment as a plain dict copied from `os.environ` (a `RedactedEnv` now); `verify`, which runs git with
    the caller's environment, turned the suite red under a global `diff.noprefix` or `color.diff=always` or an
    inherited `GIT_DIR`, so the suite now runs `verify` under its own isolated environment too. The pinned black
    (#2860, #2863, #2881) and ruff-format (#2851) reformatted four files; #2863's `METADATA` strings are one literal
    each and #2881's two script builders list one part per line, with the generated scripts unchanged. #2816's
    docstring said that comparing without the zero pad, or cutting both sides to the shorter one, stays green in the
    other suites, which fail 5 and 2 tests under those changes; it now names, comparison by comparison, which ones the
    other suites catch when made without the pad and which ones only #2816's file catches. A fourth test, from the
    code review, covers a pin longer than the engine's release: `<` or `>=` compared as written failed no suite before
    it, and each fails that test now. #2881's docstring now says that `tests/test_run_suite.py` fails a dropped `0|`
    alternative, and names two more changes both suites miss (a run of zeros for the `0`, and a not-all-zeros check
    that wants a nonzero first digit). #2836's lines sit before `tests/test_run_tests.py`, because the end of the list
    moved on `main`, and #2842's after #2834's `tests/test_stack_log_file_mode.py`, which landed first at the same
    spot. The #2869 and #2878 texts hold with juniper-ml#2956's skip, and #2878's suite is
    `tests/test_list_runs_symlink_non_candidates.py`, named for what it pins.
  - **Not carried.** #2878's first test pinned the prune abort on a symlinked candidate (an uncaught `OSError`, the
    later candidates kept, no `SKIP` lines and no `--json` output) as the contract; the Overtoad ruled the skip
    instead (S23-Q3, 2026-12-12, "Skip it, keep going"), which juniper-ml#2956 landed. #2860's first two tests pinned
    that the local floor checker keeps a dot and a doubled separator in a name, which PEP 503 folds (the PEP 503 fold
    fails exactly those two), so that a wheel whose `Name` is `JUNIPER.DATA` reads as a soft `MISSING`.

### Changed

- **The shared worker pool takes four of juniper-cascor's behaviors, and the fork-drift gate joins two pairs** (stage 2
  of `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, rows 9, 10, 11 and 20; the
  Overtoad's ruling Q2 of 2026-12-20). juniper-service-core (unreleased: first in its 0.8.0, which this release's `[tools]` cap `<0.8.0` excludes) rolls a failed `task_assign` send back at once
  (`WorkerCoordinator.requeue_after_dispatch_failure`), skips an orphaned queue id and sends the task behind it in the
  same call, answers a message that is not a JSON object without ending the session, and drops a worker's anomaly
  history when its session ends; its `CHANGELOG.md` has the detail. `tests/test_service_fork_drift.py` promotes
  `worker-non-object-json-refused-shared` and `worker-dispatch-send-rollback-shared`: their `ENFORCED` twins gain the
  shared pool as a second site, so the gate holds 22 guards at 65 sites, one of them `KNOWN_GAP` (cascor's total-byte
  budget). `docs/REFERENCE.md` 0.6.129.

- **`[recurrence]` admits juniper-recurrence-client 0.4.0: the pin is `juniper-recurrence-client>=0.3.0,<0.5.0`**, from
  `<0.4.0`. 0.4.0 (cut 2026-12-20) adds `alignment` to `train` and `crossval`, which juniper-recurrence 0.9.0 accepts;
  0.11.6's cap kept every `juniper-ml[recurrence]` and `[all]` install on 0.3.1. The floor stays at 0.3.0. The pin
  reaches PyPI with this release: a new install resolves 0.4.0, while `pip install -U "juniper-ml[recurrence]"` keeps an installed 0.3.1 (see Known Issues). `pyproject.toml`, `tests/test_pyproject_extras.py`, the extras tables
  in `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and `docs/REFERENCE.md` 0.6.127.

- **The fork-drift gate's reassignment-sweep guards hold in both worker pools** (stage 1 of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, the Overtoad's rulings Q2 and Q7 of
  2026-12-20). juniper-cascor's sweep now frees a worker only while its registry slot holds the timed-out task and
  queues a task only once (juniper-cascor#800), phrased as the shared pool phrases it, so
  `tests/test_service_fork_drift.py` promotes both `KNOWN_GAP` rows: `worker-sweep-frees-only-the-holder` and
  `worker-sweep-queue-guard` gain cascor as a second site, and their `-cascor` rows go. The gate then held 24 guards at 65
  sites, three of them `KNOWN_GAP` (22 and one at this release, in the entry above). Its docstring and the ownership guard's comment say that a wrong-worker reject
  frees nothing in either pool since juniper-cascor#793 was fixed (juniper-cascor#799). The plan records stage 1 as
  done (0.3.0). `docs/REFERENCE.md` 0.6.128.

- **Orchestrator: T1 also needs complexity at most 2** (the Overtoad's answer to question 8 of
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` §11), so concurrency
  work never reaches a local model by its low criticality alone. `conf/orchestrator/triage.yaml` gains
  `tiers.T1.max_complexity`, which `util/orchestrator/config.py` requires and `util/orchestrator/triage.py` applies.
  The plan records every §11 answer (§11.3) and adds phases O8 (local role agents) and O9 (the cloud budget). Tests:
  `tests/test_orchestrator.py`.

- **The recurrence env preflight names the juniper-recurrence-model it imported, and refuses a moved editable
  checkout** (juniper-ml#2965). `util/recurrence_env_preflight.bash`'s pin check judges the installed metadata, which
  for an editable install is the version at install time, so a checkout moved since then served other code while every
  launch log named the old version. The import probe now also prints
  `ENV PREFLIGHT: imported juniper-recurrence-model <__version__> from <__file__> (<git state>)`, the git state being
  the HEAD and dirty state of the checkout that tracks that file, as a run's `manifest.json` records a repository's.
  A `__version__` that is not the metadata's (compared as PEP 440 versions), one the probe cannot read, and an exit 0
  without that line are findings. On `JuniperCascor1` today the line names 0.6.0 from the juniper-recurrence primary
  checkout at `f8536a1f`, clean. `__version__` moves only at a release bump, so a checkout between a change and its bump
  still imports the old number (juniper-recurrence#251 lands five commits before the 0.7.0 bump); the line's git HEAD
  names that code. `util/ad-hoc/2026-12-14_imported_model_version_mutation_check.py` kills 10 of 10 mutants.
  REFERENCE 0.6.112.
- **`juniper-doc-tools`: a fragment is checked against the ids GitHub gives the rendered file** (the Overtoad's
  rulings S22-Q3 of 2026-12-10 and S22-Q6 of 2026-12-11, "Follow GitHub", in the Cursor flood-4 arc). The checker
  folded accents, trimmed a hyphen at either end, gave a repeated heading no `-1`, counted a heading inside fenced
  code and knew no `<a id>` or `<a name>` target; it now builds GitHub's ids (`juniper-doc-tools/CHANGELOG.md`
  [Unreleased] lists the rules), and `docs/REFERENCE.md` § Heading anchors states them with the places it still
  differs; its scan's work grows linearly with a line. It inverts merged juniper-ml#2801's accent and hyphen pins,
  carries the true parts of juniper-ml#2805 and #2815 and #2810's three tests inverted, and the true sentences of the docs PRs juniper-ml#2806,
  #2809, #2819 and #2824. A count over the `main` of all ten Juniper repositories on 2026-12-11 found no link that
  breaks and none that newly passes.
  Unreleased: the doc-links lanes install `juniper-doc-tools>=0.1.0,<0.2.0` from PyPI, so the change reaches a lane
  only through a release, which is the Overtoad's.

- **`docs/REFERENCE.md` follows juniper-service-core's R53-F1 change** (the Overtoad's rulings S23-Q1 and
  S24-Q1; unreleased, first in juniper-service-core 0.8.0, which this release's `[tools]` cap `<0.8.0` excludes): a worker result refused for its attachments frees the worker and requeues its task when it names the
  task the worker holds, once per task per round; one that names no task or another task waits for the
  reassignment sweep, as a result with no `task_id` or an unknown one does. The `/ws/workers` frame table,
  § Shared Service-Core Contracts, the One task per worker bullet and the row for two `task_assign` frames say so,
  a troubleshooting row is added, and a new section, "A refused result that names the held task frees its worker
  once per task per round", carries the detail and the paths it leaves unchanged (the per-frame oversize and
  text-for-bytes aborts, a parse failure). It also carries juniper-ml#2822's section on an accepted failure and
  juniper-ml#2827's on an empty round, re-derived against the change, and corrects the three sentences of
  juniper-ml#2859's section "A queue id with no task is dropped" (landed in juniper-ml#2961) that the change makes
  false. Reference version 0.6.110.

### Fixed

- **The orchestrator's deployed copy can queue and launch work, and a clean worker stop no longer reads as a failure.**
  `util/orchestrator/deploy_services.bash` unpacks a commit to a directory that is not a git repository, so on
  2026-12-20 `juniper-orch queue add` run from it failed with `no commit 'HEAD'`; `attempt`, `probe` and `dispatch`
  (whose launcher is not in the copy) failed the same way. The script now writes the copy a `.deployed-from` file
  naming the primary checkout, and `config.checkout()` resolves revisions, worktrees and the launcher there; config is
  still read from beside the code. `util/systemd/juniper-orch-worker.service` gains `SuccessExitStatus=143`: the
  worker's SIGTERM handler exits 128 + 15 after it puts its job back, which systemd logged as `Failed` on every
  restart. Tests: `tests/test_orchestrator.py`. `docs/REFERENCE.md` 0.6.135.

- **The orchestrator database migrates once when several processes open it together.** O4 is new in this release. Its first deploy
  (2026-12-20) started the worker and the watchdog at the same moment on a version-3 database; both read version 3,
  both ran migration 4, and the watchdog died on `table queue already exists`. `util/orchestrator/db.py`'s `connect()`
  now holds an exclusive lock on `<db>.migrate.lock` while it switches the file to WAL and migrates. The worker's
  process-group test also treats a process reaped mid-read as gone. Tests: `tests/test_orchestrator.py`.

- **`util/experiment_stack.bash` runs each service in its own process group, and teardown signals only a group whose
  recorded leader verifies** (juniper-ml#2763; ruling S-Q1, and the Overtoad's ruling of 2026-12-19 for a leader that
  is gone). A server that lost a port race held no socket and was never recorded, so teardown could not reach it, and
  `teardown.json` still listed its service under `services_stopped`. Each leg (data, cascor, recurrence and each
  Grafana relay) now launches as `( … exec setsid nohup <server> … ) &`, so `$!` is the server and the leader of its
  own session and group, and records it at once in `<svc>.leader.pid` and `<svc>.leader.start` (a relay:
  `relays/<svc>.group`), before the health gate. After the gate (a relay: a bounded poll) the leg fails unless that
  pid still leads its own session and group with its recorded start time, since `setsid` forks when job control is
  on. The pidfile still holds the listener (F-6). Teardown sends `kill -- -PGID` before the pid path, and only when the
  leader is alive, owned by this uid, at its recorded start time, still the leader of its group and this run's. A group
  whose leader is gone or does not verify is never signaled: `kill -0` asks whether it has members, and if it does
  the service goes under `not_stopped` and `--down` exits 1. `group_kill_refused`, a bash port of
  `group_kill_refusal`, refuses ids of 1 or less and the launcher's own and ancestor groups, and every group when
  `/proc/self/stat` does not name `$BASHPID`. A service with nothing of the run's to stop is no longer listed as
  stopped. `tests/test_experiment_stack_script.py` covers the gone and unverified leaders, relay groups, the bash
  refusal alone (it signals nothing) and a forking `setsid`, and `_run_own_group` cleans up every recorded group
  (`tests/process_cleanup.py`'s docstring follows). `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` replaces M1
  and M2 with L1 to L11, C0 and C1, and refuses (exit 2) outside a private PID namespace with its own `/proc`
  (`util/ad-hoc/2026-12-14_kill_group_linux_only_check.py`'s C5 drives that check); in the sandbox, 8 controls pass,
  20 of 20 mutants are killed, and the Linux-only check holds 6 of 6. REFERENCE 0.6.120.
- **A command in an orchestrator sandbox can no longer make the host run code or write outside the sandbox**
  (O2 is new in this release; carries juniper-ml#2994, #3003, #3004, #3007, #3001 and #3005). The gates run git and file I/O on the host between
  sandboxed commands, and bubblewrap left the sandbox's `.git` writable. A gate's test could set `core.fsmonitor`, a
  filter, `core.hooksPath` or a hook, `include.path`, `commondir`, `diff.external` or a textconv driver, or symlink
  an object fan-out directory, and the host's next `git add`, `git checkout` or `git diff` ran it or wrote outside. It
  could also leave a symlink where P6 read, restored or removed a changed file, or where the host created `tmp/run`
  or `tmp/gates`. Fourteen such escapes ran a marker payload on `bdafbf8e`. `util/orchestrator/sandbox.py`'s `run` now
  mounts the sandbox's `.git` read-only after every writable bind, which closes the ten that went through `.git` without
  listing git's keys. `run` and P5 refuse a `tmp` or `tmp/run`/`tmp/gates` that is not a real directory
  (`sandbox.real_dir`). `util/orchestrator/gates.py`'s P6 reads, restores and removes the changed files one directory
  at a time with `O_NOFOLLOW` and `O_NONBLOCK`: it fails on a symlink, FIFO or directory where a changed file was, and
  raises instead of writing or removing through a symlinked directory. A task command that writes its own sandbox's
  `.git` now fails its gate. Tests: `tests/test_orchestrator_git_containment.py`. REFERENCE 0.6.121.

- **`kill_group`'s check refuses every group where `/proc` does not show this process, and juniper-ml#2947's tools run
  on Linux only** (juniper-ml#2954's follow-ups). `group_kill_refusal` (`tests/process_cleanup.py`) reads the ancestors'
  groups from `/proc`; with no `/proc`, as on macOS, the walk found no group and the check admitted every group, the
  runner's own included. It now first reads this process's own group there, and refuses every group when that is not
  `os.getpgrp()`. `TestKillGroup` runs on Linux only, and `util/ad-hoc/2026-12-13_kill_group_mutation_check.py`
  refuses (exit 2) elsewhere: its M6 switches the check off before the suite hands `kill_group` the id `-4242`, which
  glibc's `killpg` refuses with `EINVAL` while FreeBSD's and Apple's compute `kill(4242, SIGKILL)`. On Linux it first
  probes `killpg(-4242, 0)`; signal 0 delivers nothing. `util/ad-hoc/2026-12-12_stack_test_leak_census.py` now only
  reports: it scanned every process for its run's `TMPDIR` and SIGKILLed the matches, the shape the module forbids for
  a cleanup. The mutation check killed 10 of 10 mutants then, two of them new for the check's `/proc` read, and
  `util/ad-hoc/2026-12-14_kill_group_linux_only_check.py` drives the macOS paths from Linux. REFERENCE 0.6.111.
- **`tests/test_experiment_stack_script.py` no longer leaves directories and processes behind** (juniper-ml#2947).
  `TestHealthGateLiveness` left nine temporary directories per run in `TMPDIR`, the primary checkout's `tmp/`, which
  nothing ages; each test's directory is now removed whatever its outcome. `TestDoUpFailClosedTeardown` left three
  `sleep 60` stub processes running for up to a minute: the teardown under test kills each stub's bash, and the stub's
  reparented child escaped `force_kill`. The launcher now runs as the leader of its own process group, and a new
  `tests/process_cleanup.py` helper, `kill_group`, killed what was left of that group at cleanup; `TestKillGroup` pins it.
  `util/ad-hoc/2026-12-12_stack_test_leak_census.py` counted 9 directories and 3 processes on `main` and none with the
  fix, and `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` killed 8 of 8 mutants then (20 of 20 at this release), each applied to a copy of the
  tree. The first draft scanned every process for an environment entry; mutation-testing it on 2026-12-12 SIGKILLed
  every process the user owned, twice. So `kill_group` signals only the group it is handed, and the values it must
  refuse are tested through a check that signals nothing. REFERENCE 0.6.106.
- **`docs/REFERENCE.md` gives the recurrence service's `default_ridge` as `gcv`, as it has been since juniper-recurrence
  0.7.0 (2026-10-19)** (juniper-ml#2943). It said the code default was 0.0 and that the E-H suite's base file,
  juniper-recurrence's `conf/experiments/irregular-sine-rff.yaml`, sets `default_ridge: 0.0`; the file has set `gcv`
  since juniper-recurrence `5fb7dbf` (2026-10-18). The precedence it describes still holds (the copied YAML's
  `service:` block, then the environment, then the class default). The October measurements under the old default (the
  E-H replay pair, the E-H listener pitfall, the troubleshooting row, the dataset-id section's bare-body pitfall, and the
  crossval instruments' two recorded runs and recorded pair) stay as history, each now stating the app version it ran
  on. REFERENCE 0.6.105.
- **`docs/QUICK_START.md`'s sample `pip list` shows what juniper-ml 0.11.6 resolved to on 2026-12-12** (0.3.47). From
  the cut, the extras table above it excluded the sample's recurrence 0.8.x and model 0.6.x. The sample now lists
  recurrence 0.9.x and model 0.8.x, with canopy 0.10.x, cascor 0.14.x, ci-tools 0.10.x and data 0.18.x, as
  `[all]==0.11.6` resolves on Python 3.12, 3.13 and 3.14.
- **`docs/REFERENCE.md`'s compatibility paragraph no longer says that 0.7.0/0.7.1 changed no floor** (finding B-06 of
  the 0.11.6 cut's review). 0.7.0 raised `juniper-cascor-client` from 0.6.0's `>=0.4.0` to `>=0.5.0`, so the `0.6.x`
  row shows 0.7.x's floors. 0.7.0 also added the `recurrence` extra, and 0.7.1 (0.7.0 never reached PyPI) published
  its first pins, which the paragraph's history left out. Checked against the tags and PyPI's `requires_dist`.
- **`util/local_main_sync.py repair` moves `main` only where it can show where `main` is checked out.** It learned
  that from `git worktree list` and ran every git command with the caller's environment. On throwaway repositories
  that moved the wrong ref in 25 of 48 layouts (`main` under a live rebase or checkout, or another branch or
  repository's), and exited 2 with a raw OS error in 6 more. The local-main cluster of the 2026-12-04/05
  Cursor flood (40 pull requests) is carried here in one change, by the Overtoad's rulings S22-Q7 and S22-Q8 of
  2026-12-11; each refusal now changes nothing, and all but the `could not be ruled out`, two-holder and main-worktree
  ones say how to recover.
  - **A rebase of `main`** detaches HEAD, so the list said `main` was checked out nowhere and `update-ref` moved it
    under the running rebase; `git rebase --continue` then could not lock `main`. **A linked checkout of `main` the
    list omits** (its `gitdir` file missing, empty or unreadable) got the same `update-ref`, which left its index as
    a staged revert of `origin/main`. `repair` now reads the worktree registry itself, every admin dir's `HEAD` (a `ref:` line, or a symlink
    naming the ref, as git reads it) and `rebase-*/head-name`, and refuses both. A `HEAD`, `head-name`, admin dir or registry it cannot read refuses too, on every Python, as do two
    worktrees holding `main` and a reftable repository (`git rev-parse --show-ref-format`), whose HEAD files do not
    name the branch.
  - **A registered path that is not that worktree** (its `.git` gone or empty, a gitfile or symlink naming the
    primary's git dir, another clone, a `core.worktree` elsewhere) made `reset --keep` or `merge --ff-only` move the
    enclosing checkout's branch or another repository's. `repair` now checks that git, started there, uses that
    worktree's git dir, that directory as its work tree and `main` as HEAD. A submodule's main worktree, which
    `git worktree list` places at its git dir, is reset from there, where git finds its work tree (`core.worktree`).
  - **An inherited `GIT_DIR`** fast-forwarded the primary's branch instead of `main`. Every git command now drops
    `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`,
    `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_IMPLICIT_WORK_TREE` and `GIT_PREFIX`.
  - **A registered checkout of `main` whose directory was moved or deleted** made `repair` exit 2 with a raw OS
    error. It is refused, with the recovery the Overtoad ruled on 2026-12-12 (S23-Q4): for a moved checkout,
    `git worktree repair` in the new location (or move it back); for a deleted one, `git worktree remove <path>`
    when nothing is at the path (`git worktree unlock <path>` first when the registration is locked, since `remove`
    refuses a locked one), and otherwise deleting that registration's admin directory, which the refusal names;
    neither for a moved checkout, whose admin directory either deletes. No refusal advises `git worktree prune`: it
    also deletes the admin directory of every other unlocked worktree moved with `mv` and not repaired. An
    operation in progress there is refused first, named by the worktree's admin dir.
  - **From git 2.54 a fetch or a merge starts automatic maintenance**, whose worktree-prune task deletes the
    registration of a checkout whose gitdir file is empty, or that was moved and whose admin index is three months
    old. On git 2.56.1 (CI's) the previous tool's own fetch (`status`, and `repair` without `--no-fetch`) and
    fast-forward did exactly that, to the checkouts the refusals say not to prune. Every git command the tool runs now
    carries `-c maintenance.auto=false -c gc.auto=0` (`git gc --auto` was the trigger before git 2.29).
  - `status`'s first line names the holder from the same scan, instead of saying `not checked out in any worktree`
    above a refusal. The docs carry #2870's hook forms and #2871's 40-commit window.
  - **Tests.** Seven suites, CI-wired (the regression list then held 275; it holds 290 at this release): `tests/test_local_main_rebase_repair.py`,
    `tests/test_local_main_registry_hold.py` and `tests/test_local_main_missing_checkout.py` (the fixes; 66 of their
    88 tests fail against the previous tool on git 2.56.1, 64 on git 2.53.0, three of them only on the
    first line's new wording), and
    `tests/test_local_main_repair_arms.py`,
    `tests/test_local_main_hook_edges.py`, `tests/test_local_main_guard_hook_state.py` and
    `tests/test_local_main_status_report.py` (22 pins of behavior that was already right). A code review and a
    claims review of the first version added 17 of these tests: a `HEAD` symlink naming `main`, a submodule, the ref
    format, unreadable directories on every Python, an operation in progress in a moved checkout, a main worktree's
    refusals without `git worktree` advice, three more location variables (one a no-op pin), a bare repository and
    a stray registry file. A second review added four: git 2.54's automatic maintenance (two, which skip on an older
    git) and a locked registration (two). The ruling S23-Q4 added three: no refusal advises prune, and a file or a
    dangling link at a deleted checkout's path is cleared by deleting the registration the refusal names; the
    removed and locked tests now run the advised step, then the tool again. The fixture in
    `tests/test_local_main_sync.py` turns git 2.54's automatic maintenance off for its own git commands: on git 2.56.1 its fetch pruned the registrations two carried tests build.
    Of 82 one-line mutants of the tool and both hooks, run on git 2.56.1 (CI's), 72 fail a carried
    test. The other 10 change nothing a test can see: keeping `GIT_ALTERNATE_OBJECT_DIRECTORIES`,
    `GIT_IMPLICIT_WORK_TREE` or `GIT_PREFIX` (the previous tool, which drops none, levels under each), `ref:` without
    a space (git always writes one), an older git's echo of `--show-ref-format` (git 2.53 and 2.56 know the
    option), either maintenance setting alone (each keeps the registrations on git 2.56.1; `gc.auto=0` is for a git
    before 2.29), and three checks only a race could fail (the identity check's HEAD comparison, git failing to
    start in the path, and a `HEAD` link vanishing between two reads). `docs/REFERENCE.md` 0.6.103 and
    `notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md` §5 follow.
- **`util/experiments/list_runs.py --prune` skips a run id that is a symbolic link, and prunes the rest** (the
  Overtoad's ruling S23-Q3 of 2026-12-12). `scan` lists such a link, since `Path.is_dir` follows it, so a link to a
  `down` or `stale` run was a prune candidate, and `shutil.rmtree` refuses a symlink: `--prune --yes` stopped at the
  link with an uncaught `OSError` (exit 1), kept every candidate after it, and printed neither its `SKIP` lines nor
  `--json`, while `--dry-run` had listed the link as `WOULD PRUNE`. Cursor's unmerged juniper-ml#2878 would have pinned that stop as the
  contract. Prune now prints `SKIP (symbolic link, not followed): <run_id>` for the link, leaves it, never follows it,
  prunes the other candidates and exits 0; `--dry-run`, and a prune without `--yes`, print the same line.
  Four tests in `tests/test_list_runs.py` pin it, and fail on the old prune. `docs/REFERENCE.md` 0.6.107 follows.

## [0.11.6] - 2026-12-11

### Added

- **The experiment runner takes a recurrence `train.alignment` key, and stops a run whose service ignored it**
  (juniper-recurrence#247, R3b). `util/experiments/run_experiment.py` adds `alignment` to `TRAIN_KEYS_RECURRENCE`
  and to `_SAVE_MODEL_FLAG_MAP` (`--alignment`), so it reaches `POST /v1/train`, `POST /v1/crossval` and the
  `save_model` CLI re-run. `previous` (the default) or `current`: which observation the LMU memory holds over each
  interval. juniper-recurrence takes it from app 0.9.0; an older service drops a key its request model does not
  define and answers 200 for a `previous` fit. So `_train_alignment_mismatch` compares the train response's
  `diagnostics.alignment` (absent before 0.9.0, read as `previous`) with the config, and a mismatch stops the run
  with exit 2 before predict or crossval run; `train_response.json` is kept. `tests/test_run_experiment.py` gains
  `RecurrenceAlignmentTest` and a config-validation case; 5 of 5 targeted mutants of the change are killed.
  `docs/REFERENCE.md` 0.6.102 follows.
- **`util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py`** checks the two releases the Overtoad's gates
  published on 2026-12-07 (17:11Z): juniper-recurrence-model 0.8.0 and juniper-data 0.18.0 are on PyPI, each file's
  sha256 equals TestPyPI's, and every file of each wheel and sdist is blob-identical to the release tag's tree; it
  also finds each release's own change inside (the model's `alignment`; data's `[api]` floor
  `juniper-service-core>=0.7.2` and `feature_set="log_return_range"`). `--control` runs it on model 0.7.0 and data
  0.17.1, which must fail the content checks (they do).
- **`util/local_main_sync.py` keeps a checkout's local `main` a mirror of `origin/main`.** On 2026-11-29 the
  primary's `main` held two commits, and `git push` was refused (GH013, pull requests only). Both would have
  deleted work since landed on `main`: a revert of the change #2701 merged, and the deletion of the handoff #2705
  added. `pull.rebase=true` had replayed them onto every new `origin/main`, and the rebase had dropped each
  original as already upstream while keeping its undo. Root causes and timeline:
  `notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md`.
  - `status` (read-only, the default) says whether local `main` is level, behind or diverged. It lists each
    local-only commit and shows what landing them would do to `origin/main`'s files, naming the upstream commit
    each change would undo. That comes from a `git merge-tree` of the two, so upstream-only changes drop out.
  - `repair --apply` keeps local-only commits on `backup/main-<UTC time>`, then levels `main` with
    `git reset --keep origin/main` (or a fast-forward), keeping untracked files and unrelated edits. It refuses,
    changing nothing, when an edit is in the way or an operation is in progress.
  - `guard --apply` installs `util/git_hooks/prepare-commit-msg` and `util/git_hooks/pre-rebase` and sets
    `branch.main.rebase=false` and `branch.main.mergeoptions=--ff-only`. The hooks refuse commit (with
    `--no-verify` too), amend, revert, cherry-pick and a merge commit on `main`, and a rebase of a `main` holding
    local commits; a plain `git pull` on a diverged `main` then fails instead of replaying. It is the Overtoad's
    step, never an agent's, and `--remove` takes out only what it installed.
  - `tests/test_local_main_sync.py` replays both halves of the incident on throwaway repositories and pins all
    three subcommands and each hook (CI suite 265).

- **`juniper_ci_tools.run_tests`, the shared engine, and `util/run_tests.py` as a thin spec over it.** The Overtoad
  ruled option A of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` on
  2026-11-26: the engine moves into juniper-ci-tools (`juniper-ci-tools/CHANGELOG.md`, 0.10.0; on PyPI since
  2026-11-29), and each repo keeps a `util/run_tests.py` that declares a `RepoSpec`.
  - juniper-ml's spec: ci.yml's two regression steps as `step_lane`s, the six `ci-<pkg>.yml` test jobs as
    `job_lanes` named by their workflow with `juniper-<pkg>/` as their directory, ci-observability.yml's sentry-sdk
    3.x check kept, and `--force-drift` as an `EnvFlag`. The script loads the engine from this checkout's
    `juniper-ci-tools/` tree, never an installed juniper-ci-tools.
  - What changed for juniper-ml, measured with `util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py` over 27
    cases: every `--dry-run` is identical; `--list`'s groups line names each group's lanes (and an `optional`
    group, empty here); four messages are reworded. New selectors reach a package test file by its name, stem or a
    glob, and refuse a name two packages share until it is given by its path. `--changed` also narrows the package
    lanes to their test files that name a changed file.
  - `tests/test_run_tests.py` now pins the spec against the real workflows and docs/REFERENCE.md; the fake-checkout
    suite moved to `juniper-ci-tools/tests/test_run_tests.py`.

- **`util/run_tests.py` runs any subset of juniper-ml's tests locally, with the commands CI runs.** There was no local
  wrapper: ci.yml's regression step was a hand-maintained list of 261 `python3 -m unittest` commands under `bash -e`,
  each in-repo package has its own pytest workflow, and at least ten one-off runners in `util/ad-hoc/` re-ran those
  lists by hand.
  - It reads the lists from the workflows on every run:
    - ci.yml's `Run Python regression tests` is the `unittest` lane: one job per suite, plus the step's other commands;
    - its `Run bash regression tests` is the `bash` lane;
    - the `test` job of every `ci-<package>.yml` is one lane per package: pytest with its coverage floor, then the
      per-file gate.
  - Selectors: `all` (the default), `regression`, `unittest`, `bash`, `packages`, a package, a suite by any spelling,
    globs, `<suite>::<Class>::<test>`, a package test path or node id, `--changed` (the jobs a change touches, against
    a merge base) and `--failed` (the last run's failures). Options include `-k`, `-x`, `--list`, `--dry-run`,
    `--stream` and `--quiet`.
  - How it runs them:
    - It keeps going past failures, runs `-j auto` jobs at once (half the CPUs, at most 8), and re-runs a failed job
      alone (`RERUN-PASS`).
    - Each step runs in its own process group, which is killed on a timeout (900 s by default), on Ctrl-C or SIGTERM,
      and when the step leaves processes behind.
    - Children get a D-Bus guard (the juniper-ml#2559 class), no `DISPLAY` or `PYTHONPATH`, and a `TMPDIR` that is
      never the system temp directory.
  - Package lanes run with `PYTHONPATH` naming this checkout's editable directories, and the preflight refuses a lane
    that would still import from elsewhere.
    - Why: in `JuniperCascor1` on 2026-11-23, four of the six packages imported from releases in site-packages and two
      from the primary checkout's editable installs, so a plain pytest in a worktree tested other code.
    - Coverage files go to the run directory, because `coverage.json` is not gitignored.
    - It installs nothing; the preflight prints the `pip install` command for whatever is missing.
  - Records: each step's log, `summary.json` (schema 1) and `summary.txt` under the primary checkout's
    `tmp/run-tests/<checkout name>/<UTC stamp>/`. Exit codes: 0 passed, 1 failed, 2 usage, 3 unavailable, 5 no test ran,
    130 interrupted.
  - First full run, 2026-11-23: 269 jobs in 5m32s at `-j 8`, with five local-only failures.
    - Four come from `TMPDIR` sitting inside a checkout; a `--tmpdir` outside the tree made them pass.
    - `tests/test_a0_restore_scripts.py`'s `install` stub refused every `/home/` path, so it could not pass on this
      host. Fixed since (see Fixed).
    - docs/REFERENCE.md § Test Suite Reference, "Running tests locally", records all five; it is the operator
      documentation (docs version 0.6.81).
  - `tests/test_run_tests.py` is wired into ci.yml (263 suites). It checks that the real workflows parse the way CI runs
    them, and drove the script end to end on a fake checkout until that suite moved to
    `juniper-ci-tools/tests/test_run_tests.py` (above). Mutation-checked: eight deliberate breaks of the runner each
    failed their test.
  - `tests/test_release_train_registry.py`'s `pyproject.toml` walk now skips every `tmp/` directory, with a negative
    control.
    - Section 11 of `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` listed it as owed
      under the counting-scope ruling.
    - The second full run (270 jobs, 6m20s) caught it: run alongside the new suite, it counted that suite's fixture
      package and failed, then passed alone.
    - A full-tree copy kept in the primary's `tmp/` broke it the same way.

- **Local Python-version checks: `util/python_version_check.py` runs a repo's own tests under Python 3.15 (or any
  listed version) in a venv kept at a fixed path, and reports without blocking.** The local half of phase 1 of the
  Python 3.15 migration (the Overtoad's request and ruling of 2026-11-14; juniper-ml#2567 was the CI half).
  - `conf/python_versions.yaml` holds the ecosystem's version lists, `blocking` 3.12, 3.13 and 3.14 and
    `informational` 3.15, and one recipe per repo: its CI's install commands and its existing local wrapper.
  - For each repo and version the helper builds a venv from `/usr/bin/python<version>` at
    `{root}/{repo}/tmp/pyvenv/py{version}`, the primary checkout's gitignored `tmp/`, runs the recipe with the venv
    first on PATH, and writes `summary.json` and each step's log under juniper-ml's primary `tmp/`. It exits 0
    whatever the results unless `--strict`, reports a missing interpreter as `unavailable`, and is not a pre-commit
    hook. `/usr/bin/python3` stays 3.14.
  - Two suites are wired into ci.yml: `tests/test_python_version_check.py` (stubs only, no real venv, pip or repo)
    and `tests/test_python_version_matrix_drift.py` (every CI Python matrix runs each informational version as an
    experimental `include` entry and never in its plain list; the juniper-ml recipe installs exactly what ci.yml's
    `tests` job installs). `util/ad-hoc/2026-11-15_wire_python_version_check.py` writes this entry and the other
    shared-file edits from the current base, so the counts and the docs version are derived, not remembered.
  - First real run, juniper-data-client on 3.15.2: passed (537 passed, 19 skipped; coverage 99.68%).

- **CI runs the regression tests and every sub-package's tests on Python 3.15 as well, as informational legs that
  block nothing.** Phase 1 of the ecosystem's Python 3.15 migration (the Overtoad's request of 2026-11-14): 3.15
  results are reported, and no merge, commit or deployment waits on them.
  - `ci.yml`'s `Regression Tests` and the `test` job of all six `ci-<pkg>.yml` workflows gain an `include` entry,
    Python `"3.15"` with `experimental: true`, and the job-level `continue-on-error: ${{ matrix.experimental == true }}`,
    which is true on that leg alone. A red 3.15 leg leaves the job's result, and so the Quality Gate's
    `needs.tests.result`, at `success`; no ruleset requires the new contexts. Measured on juniper-data#538 (run
    43655144734): with the 3.15 leg failed on purpose, the gate printed `Unit Tests: success` and passed.
  - Pre-commit stays on 3.12-3.14 (the Overtoad's ruling the same day), and `requires-python`, the classifiers and the
    tool targets are unchanged: 3.15 is tested, not yet supported.
  - `util/ad-hoc/2026-11-14_py315_informational_edits.py` applies this change and juniper-data#538's as exact,
    re-runnable replacements. `docs/REFERENCE.md` § Shared-Package CI Workflows says so.

- **Backup Phase D, step 14: the remaining checks become two tools with tested predicates
  (2026-11-11).** Until now each step of the sitting was a command block written by hand for one use,
  and four of the sitting's corrections were defects in those blocks: a count of a log line the
  wrapper never writes, a `--since` cut placed after the event it was for, a warning filter that
  matched path text, and a parser that met a UTF-8 BOM and reported 0 entries without an error.
  - `util/ad-hoc/yamaguchi_acceptance_probe.py` (new) prints one verdict line per acceptance
    criterion of the backup design's section 9: AC-1, AC-2, AC-13, the job's option names, AC-5,
    AC-6a, AC-7, AC-12, the newest run and its age, off-schedule starts, and the destination's
    census and modes. It is read-only, runs as the operator, and never prints a warning's text, a
    URL, the server's answer to a refused login, or an option value outside its allow-list.
    `util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash` and
    `util/systemd/yamaguchi-acceptance-probe.{service,timer}` put it on a daily user timer; the unit
    runs copies under `~/.local/lib/yamaguchi-acceptance/`, not a checkout.
  - `util/ad-hoc/2026-11-11_phase_d_finish.{bash,py}` (new) run the root steps as verbs: `plan`,
    `drill {1,2}`, `aside`, `ac6`, `status`, `shred`. A drill's output must be one complete driver
    run; its verdict is then recomputed from its numbers with AC-4's floors and must agree with the
    driver's own result. `aside` copies every dlist of the destination, through descriptors on the
    opened directory and the opened source. `plan` predicts what the first retention pass deletes,
    from the retention port and the destination's real dlist list. The wrapper runs
    `/usr/bin/python3 -I` under `env -i` with an allow-listed environment.
  - A review on 2026-11-12, before any verb had run on the host, found three ways a drill could
    read `PASS` without having passed (a `FATAL` beside a `RESULT`, a second run in the same file,
    a sampled path with a newline in it), a stale snapshot that passed AC-6b by matching itself, a
    prediction that sampled eight pass times and could miss a deletion between two of them, and a
    probe whose `RESULT` could never read `PASS`. Each is fixed and is a test.
    `util/ad-hoc/2026-10-08_backup-phase-b-fold-in/retention_table.py` gains a dated correction:
    Duplicati 2.4.0.0 keeps a partial fileset inside a frame without measuring the next interval
    from it, so a partial one can change which fileset is deleted. That is why `aside` no longer
    copies a predicted list.
  - Tests, all CI-wired: `tests/test_yamaguchi_acceptance_probe.py` (92),
    `tests/test_phase_d_finish.py` (128) and `tests/test_ac4_restore_drill.py` (23). The last one
    absorbs the AC-4 driver's self-test, which lived in a gitignored `tmp/`; the regression job now
    installs `cryptography` for it. `util/ad-hoc/2026-11-11_phase_d_tools_mutation_check.py` seeds
    208 defects into the two tools, the wrapper and the deploy script; the suites kill all of them.
  - `docs/REFERENCE.md` records the three suites (242 in all) and the two tools.

- **The fork-drift gate's ninth guard, `retry-after-rounds-up`, and defect-register row `APD-ECO-016`, filed
  already fixed (2026-11-15).** The three forks' `RateLimiter` truncated the seconds until a window resets, so a
  rejection in a window's last second said `Retry-After: 0`, and juniper-data's and juniper-cascor's
  `FailedAuthThrottle` truncated its wait too, after the shared package had rounded both up (juniper-ml#1300 and
  juniper-ml#2524). The Overtoad ruled on 2026-11-09 to file the row, fix all three forks and add a guard naming it; the
  fixes merged on 2026-11-13 (juniper-data#537, juniper-cascor#757 and juniper-canopy#817).
  - `tests/test_service_fork_drift.py` gains the guard: eleven scoped sites in the four copies (canopy has no
    throttle), at `RateLimiter._seconds_until_reset`, the two returns of `RateLimiter.check` that carry a remainder,
    and `FailedAuthThrottle.check`, with eight wrong roundings forbidden in each scope. Its site loops key each
    subtest by scope as well, so a copy's three sites do not share one subtest header.
  - `util/ad-hoc/2026-11-12_retry_after_guard_mutation_check.py` (new) runs the real gate on a synthetic ecosystem
    root. The five pre-fix copies fail it, and so do 151 mutations of the current copies, each at the one scope it
    edits; in 88 of them a forbidden form beside the kept markers is the only thing that catches the mutation.
  - `notes/JUNIPER_2026-08-14_JUNIPER-ECOSYSTEM_DEFECT-REGISTER.md` files the row in §4.9 and §5.1, adds it to §2.3's
    copy-drift table and moves every count it changes. `docs/REFERENCE.md` (0.6.72) counts nine guards, and it and the
    fork-drift comments in `.github/workflows/ci.yml` and `.github/workflows/docs-full-check.yml` name canopy's
    `RateLimiter` as a site.

- **Regression tests carried from 18 Cursor fleet drafts of the flood-4 round 2 (Overtoad rulings "Fold into round 2",
  2026-11-08, and "Carry + extend propose.py", 2026-11-09), each mutation-checked against the code it pins.** Fifteen
  new suites, wired into `ci.yml` and `docs/REFERENCE.md` (259 in all): the agent guard's 12-deep nesting cap (#2469),
  `git push --signed=<value>` (#2489), ANSI-C `\u`, `\U` and octal escapes that spell `.ssh` (#2491),
  `git -c *.gpgsign=<value>` (#2492), and a later `-c` gpgsign on-switch and the subcommands whose `-S` signs (#2515);
  the launchers' empty `claude --version` (#2478), a prompt file of `0` or `1` (#2495), a directory as the prompt file
  (#2503), the `--` spacer (#2509), and prompt-over-file precedence with a non-first version flag (#2472);
  `predict_merge`'s scratch on a shallow linked worktree, a sha256 source and its two LFS protections (#2481), the
  common directory's shallow graft read from a linked worktree (#2484), a missing boundary parent, inherited git
  location variables, unrelated histories and a failed prepare (#2496, whose first test is also #2480's, carried
  once), and an `ERROR` row's screen coverage (#2512); and a measured zero and `enabled` in the cascor eval blocks
  (#2499). All fifteen are mirrored into `main-verify.yml`'s Regression Battery too, in `ci.yml`'s order (the
  Overtoad's ruling of 2026-11-14, "Add all fifteen"); no test compares that battery with `ci.yml`. In `juniper-ci-tools`:
  the symbol-loss WEAKENED arms at equality (#2475). In existing suites: `tests/test_predict_merge.py` checks that a
  non-shallow source's scratch gets no graft (#2480), and `tests/test_pyproject_extras.py` pins four
  `docs/REFERENCE.md` sites to `pyproject.toml`: the Package Overview Version cell, the "declares the following pins"
  sentence, the current Ecosystem Compatibility row and the recurrence "sets them to" clause (#2507).
  `util/release_train/propose.py` renders those four sites since juniper-ml#2579, which landed first.
  - **Fixed before carrying.** mypy in #2469, #2472 and #2491 (class attributes set in `setUpClass`, and a tuple of
    cases, annotated), flake8 C420 in #2499, black in #2472, #2478, #2495, #2496, #2503 and #2509, and a CodeQL alert
    in #2496 (`unittest` imported both ways). #2481's LFS case passed with either of the scratch's two LFS protections
    removed, so it pinned neither: it is now two tests, one for `* -filter` and one for `GIT_LFS_SKIP_SMUDGE=1`; and
    its fixture built a git environment with `os.environ.copy()`, which `tests/test_env_repr_safety.py` refuses, so it
    is a `RedactedEnv` now. #2484 keeps its first test; its second pinned a refusal only #2480's code makes, and `main`
    already copies the graft (#2474). #2507's text said `util/release_train/propose.py` does not edit those four
    sites; it now states the rule, that a change moving the version or one of those floors rewrites them in the same
    change. Two of #2507's parser tests took live pins as fixture input (two `[servers]` pins, and `pyproject.toml`'s
    `juniper-data` floor as the value a stale cell must differ from): both now use floors and series labels no
    release declares, so a floor raise, which replaces a pin string exactly, cannot move what they prove. #2515's git
    behavior was re-checked on git 2.53.0; its docstring said no suite names the signing flag on `pull`, `am`,
    `revert`, `cherry-pick` and `commit-tree`, and now says which do: juniper-ml#2554's
    `tests/test_claude_agent_guard_git_sign_abbrev.py` names the long option, and this suite the short `-S`. #2512's
    `ERROR` row in `docs/REFERENCE.md` now says how `screen_coverage` counts it.
  - **ci.yml's `host-tooling-macos` job runs every agent-guard suite**, by the Overtoad's ruling of 2026-11-12
    (ruling 24 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
    `HOST_TOOLING_SUITES` gains the eight that ran in the Linux step alone: `tests/test_claude_agent_guard_brace_cap.py`
    (juniper-ml#2517), juniper-ml#2554's `tests/test_claude_agent_guard_git_sign_abbrev.py` and
    `tests/test_claude_agent_guard_push_signed_abbrev.py`, and the five carried here; 20 suites in all (21 with
    `tests/test_host_state_gate_boundaries.py`, below).
    `tests/test_ci_host_tooling_macos.py` pins the list and, new, compares it with the
    `tests/test_claude_agent_guard*.py` files on disk, so a later guard suite cannot be left to the Linux step. None of
    the eight starts a shell, git or GnuPG (an exec census under `strace`), and each passes under CPython 3.9, the
    version of macOS's `/usr/bin/python3`; the job itself runs them under its Python 3.12.
  - **Not carried.** #2480's code and its copy of #2496's first test, #2484's second test, and #2480's
    `docs/REFERENCE.md` paragraph on the scratch copying the checkout's shallow graft, which is documentation.

- **Operator documentation consolidated from the Cursor flood-4 round-2 docs drafts** (ml#2479, #2483, #2487,
  #2490 and #2494, with #2470's index pointers and one paragraph of #2484's diff, written in draft #2480's commit,
  which its branch is stacked on), every claim re-derived from `main` with the agent guard at 1.3.0:
  `docs/REFERENCE.md`, the developer cheatsheet, the documentation overview, the quick start and
  `.claude/agents/fleet-supervisor.md`.
  - **New sections.** Local Claude Code Launchers (#2479: entry points, effort, version flags, what still prints on
    stderr with the debug log off, prompt files); the symbol-loss screen's `WEAKENED` bounds (#2483); Lane A3
    `checks` and the Actions outage re-run (#2487); GnuPG long-option abbreviations (#2490); and `predict_merge`'s
    scratch repository (#2494, #2484).
  - **Rewritten where a draft predates juniper-ml#2554.** #2490 documented a four-character GnuPG prefix floor.
    The guard's floor is two, so its table is rebuilt from the guard itself: `--cl`, `--ls`, `--li` and `--ex` are
    denied, one character is not, and the exact `--export` stays allowed. #2470 documented a 65th brace
    alternative as passing. The guard now refuses such a word and `docs/REFERENCE.md` already says so, so only
    #2470's three index pointers are carried, rewritten to the refusal. The launcher section adds what #2554
    changed: `max` is the effort default, `auto` sends no `--effort`, an exported empty `CLAUDE_PROMPT_FILE` or
    `CLAUDE_PROMPT_PATH` is refused, and a later prompt-file flag that does not resolve drops the earlier file.
  - **Corrected in the drafts.** #2494 listed a missing filter binary and an inherited `GIT_DIR` among
    `predict_merge`'s errors; the script handles both. Its list of dropped variables gains `GIT_SHALLOW_FILE` and
    `GIT_GRAFT_FILE`. #2484 said a shallow source without the copied `shallow` file reads as `CONFLICT`; on `main`
    a history cut above the merge base is an error (`--pr` exit 2, an `ERROR` row in `--batch`). #2479's entry table
    listed what reaches `wake_the_claude.bash`; it now lists what Claude Code is handed, read from a stub `claude`.
  - **Corrected in `main`'s own pages**, stale since juniper-ml#1004 (2026-08-07), #1740 (2026-09-05) and #2474 (2026-11-06):
    `predict_merge`'s docs screen is `juniper-docs-additions-check` on every changed `.md`, with `main-verify`'s
    thresholds, not an inline counter that fails any removed line; heal-first ordering reads a `fix/` / `heal/` /
    `hotfix/` branch or a `fix(` / `fix:` / `heal` title, not `restore` / `repair` / `fix-first` anywhere in
    either; the hook battery includes `ruff` and `ruff-format`; and the scratch is a `git init` with alternates,
    not a detached clone. The sequence-safety gate paths name `juniper-ci-tools/tests/`, where juniper-ml#1024 moved those suites.
  - **Stated as it is.** The two loss screens and `pre-commit` run as separate processes with the caller's
    environment. Under an inherited `GIT_DIR` each screen with a file to read (the symbol
    screen or the docs screen) reads the repository that variable names, exits 2 and is recorded as `skip`, so the
    verdict is computed without it.
  - Not carried: every draft's version-stamp hunks and Version History row; the pre-squash code and test commits
    of juniper-ml#2468 and #2474 that #2479 and #2494 sit on, which `main` already holds; #2494's docstring hunk,
    which juniper-ml#2554 took; #2494's troubleshooting rows for symptoms `main` no longer produces; and #2470's
    own section, which described the behavior the "Fail closed" ruling replaced.

- **The paragraph above `docs/REFERENCE.md`'s compatibility matrix states the rule its tests enforce, and a test pins
  it** (the Overtoad's ruling of 2026-11-24, flood-4's ruling 48; R55 of
  `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`).
  - juniper-ml#2507's tests, carried by juniper-ml#2581, hold the current series' row and the `recurrence` clause to
    `pyproject.toml`, so between a PR that changes one of those pins and the release that publishes it, the row states
    pins no published release carries. The paragraph did not say so, and nothing checked it.
  - The paragraph gains that sentence, and `ReferenceCompatibilityMatrixTest` gains
    `test_paragraph_states_that_the_current_row_tracks_pyproject`: one assertion that the paragraph (from the section
    heading to the matrix header, whitespace collapsed) holds it.
  - Not vacuous: the test fails when the sentence is dropped, moved out of the paragraph or reworded (`track` ->
    `follow`), or when the heading is renamed, and it passes a re-wrapped paragraph
    (`util/ad-hoc/2026-11-24_flood4_s11_r55_mutation_check.py`). The suite's Test Suite Reference entry now names both
    checks.

- **ci.yml's `host-tooling-macos` job runs `tests/test_host_state_gate_boundaries.py` too** (ruling 52 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Add the suite to macOS"). The
  suite pins `util/host_state_check.py`'s two exact bounds (G-TOOLS kubectl at exactly `max_minor_skew`, G-NET at
  exactly `min_mbps`), and that script's own suite already ran on macOS; this one ran only in the Linux regression step.
  The flood-4 tests carrier that landed it (juniper-ml#2517, carrying draft #2459) asked in its manifest whether a
  follow-up should add it here (`open_questions[4]` of
  `reports/2026-11-08_flood4-disposition/manifest_juniper-ml_tests.json`), and no ruling answered until this one.
  `tests/test_ci_host_tooling_macos.py`'s `SUITES` gains it, so the gate still compares the two lists: with only one of
  them changed, it fails. `docs/REFERENCE.md` (0.6.95) says so.

### Changed

- **`[recurrence]` now floors `juniper-recurrence>=0.9.0,<0.10.0` and `juniper-recurrence-model>=0.8.0,<0.9.0`**
  (the Overtoad's ruling of 2026-12-09: "0.11.6, raise floors"). 0.11.4 and 0.11.5 pinned
  `juniper-recurrence>=0.8.1,<0.9.0` and `juniper-recurrence-model>=0.6.0,<0.7.0`. `[all]` names `[recurrence]`, so it
  takes the same pins. The client pin, `juniper-recurrence-client>=0.3.0,<0.4.0`, stays.
  - **Why.** 0.11.5's caps keep out juniper-recurrence 0.9.0 (PyPI 2026-12-08) and juniper-recurrence-model 0.7.0
    and 0.8.0 (PyPI 2026-12-04 and 2026-12-07). Under them, `pip install -U "juniper-ml[recurrence]"` (or `[all]`)
    moves an environment that holds app 0.9.0 back to 0.8.1, with model 0.6.0. 0.9.0 requires
    `juniper-recurrence-model>=0.8.0,<0.9.0`, so the two pins move together.
  - **What the move brings** is in the three releases' notes
    (`notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`,
    `notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.8.0.md` and
    `notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.7.0.md`). Among them: an opt-in `alignment` input on
    `POST /v1/train`, `POST /v1/crossval` and the `train` CLI, reported in every `diagnostics` block
    (juniper-recurrence#247); the intercept-only fit a readout returns when GCV selects the null model
    (juniper-recurrence#246); and the guard that holds a memory column that is constant over the training rows (its
    spread at most 1e-8 of its feature's scale) at its train mean, in every readout rung that standardizes
    (juniper-recurrence#245). A request that omits `alignment` keeps the drive every earlier release used, but its
    fit can still differ from 0.8.1's through those two. The client, 0.3.1, cannot send `alignment` yet
    (juniper-recurrence#267).
  - **Who it reaches.** A fresh install of the extra resolves app 0.9.0 with model 0.8.0, and
    `pip install -U "juniper-ml[recurrence]"` (or `[all]`) moves an environment that holds older releases to them. A
    floor under an extra reaches only an install that names the extra: pip does not record which extras were
    installed, so `pip install -U juniper-ml` alone leaves the recurrence packages where they are, and `pip check`
    does not check a requirement under an extra (measured with pip 26.2.1 and 26.3). App 0.9.0 also floors
    `juniper-service-core>=0.7.2,<0.8.0` where 0.8.1 floored `>=0.7.1`: `[tools]`, and so `[all]`, has floored 0.7.2
    since 0.11.5, and a `[recurrence]`-only environment that holds service-core 0.7.1 now moves to 0.7.2 as well.
  - **Rolling back** to 0.11.5's range: a model snapshot saved with `alignment="current"` restores under app 0.8.1
    without an error, as a `"previous"` model whose predictions differ (model 0.6.0's loader ignores the key). Do not
    restore such a snapshot after rolling back (juniper-deploy#290's entry records the same caveat for its image pin).
  - **Pre-flighted against real PyPI** on 2026-12-11 with `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`:
    `[recurrence]` resolves in 32 packages and `[all]` in 96 on Python 3.12, 3.13 and 3.14, with recurrence 0.9.0,
    model 0.8.0 and client 0.3.1.
  - Applied on `release/juniper-ml-v0.11.6` by `util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py`, which
    asserts each site's exact text: `pyproject.toml`, the exact-string contract in `tests/test_pyproject_extras.py`,
    the four extras tables (`AGENTS.md`, `README.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md`), README's
    Ecosystem Compatibility table (re-rendered: the wider pin widens its column), and two passages of
    `docs/REFERENCE.md`: the compatibility paragraph and the note on the 0.8.0 crossval fault. In `CHANGELOG.md` it
    also adds this entry and rewords 17 passages of other entries of this release to what holds on the release day.

- **`conf/python_versions.yaml`'s juniper-ml recipe runs `util/run_tests.py regression`.**
  - It ran `util/ad-hoc/2026-11-15_run_ci_regression_list_locally.py`, which ran the `python3 -m unittest` commands of
    ci.yml's `Run Python regression tests` step one at a time.
  - `util/python_version_check.py --repo juniper-ml` now runs all of ci.yml's `tests` job, as a CI matrix leg does:
    every command of that step (its non-unittest checks too) and `Run bash regression tests`. They run at `-j auto`,
    each step in its own process group with a timeout, a failed job is re-run alone, and the run is recorded under the
    primary checkout's `tmp/run-tests/`.
  - `--python "$VIRTUAL_ENV/bin/python"` keeps every command on the venv's interpreter. docs/REFERENCE.md 0.6.83
    follows.

- **Backup Phase D: the acceptance probe judges AC-3's count as the Overtoad ruled Q1 (probe 1.5.0).** Files and bytes
  examined are each judged against the previous run within 10 % (the rulings of 2026-11-23 and 2026-11-24), and the
  bytes also against a floor 5 % under the 2026-11-08 baseline, 286 GB. The ±5 % against the baseline that AC-3
  carried would fail every run: the newest run's bytes were 13.2 % over it on 2026-11-23 and 15.8 % on 11-24.
  - `util/ad-hoc/yamaguchi_acceptance_probe.py` 1.5.0: `RUN` reads `FAIL` outside either run-to-run bound or under the
    floor, where a drift read `ATTN` with "question Q1 is unruled"; an exact edge is inside each. A count the newest
    result does not carry reads `ERROR`. With no earlier backup among the entries examined, `RUN` says the run-to-run
    counts are not compared. `OFFSCHED` is now the only criterion that reads `ATTN`.
  - `tests/test_yamaguchi_acceptance_probe.py` (118 tests): every edge of the three bounds. The phase-D mutation
    harness replaces "drift is a failure", which 1.5.0 made true, with twelve mutants; all 111 probe mutants are
    killed.
  - The host runs 1.3.0 until the Overtoad's redeploy (`util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash`).

- **Backup Phase D: the watchdog accepts the Firefox-profile warning class for AC-5 (Q6's classes, the Overtoad's
  ruling of 2026-11-24).** `ACCEPTED_WARNING_CLASSES` in `util/ad-hoc/yamaguchi_watchdog.py` now holds AC-3's class of
  2026-11-08: `FileBlockProcessor.FileEntry-PathNotFound`, `FilePreFilterProcess.FileEntry-PathNotFound` and
  `MetadataGenerator.Metadata-MetadataProcessFailed`, scoped to `~/.mozilla/firefox/`. These were exactly the 11-16
  run's three warnings. A `Warning` run of that class reads `OK WARNINGS_ACCEPTED`, which the probe's AC-5 counts; any
  other warning still alerts.
  - `tests/test_yamaguchi_watchdog.py` (37 tests): the list is pinned to the ruling and to the probe's
    `ALLOWED_WARNING_TAGS` under its `ALLOWED_WARNING_SCOPE`, the 11-16 run's warnings read `OK` with the list as
    deployed, and with no class accepted every `Warning` run still alerts.
  - `util/ad-hoc/2026-10-03_b2_mutation_check.py`: four mutations widen or narrow the list; all 52 are killed.
  - The recovery plan's §6.6 records the day's three rulings (Q4, Q6's classes, Q1's size bound), and "Still open"
    follows. The watchdog runs the primary checkout's copy (finding 44), so this reaches it when that checkout holds
    it.

- **Backup Phase D: the watchdog can accept the warning classes the Overtoad names (Q6's other half, ruled
  2026-11-23).** A `Warning` run whose every warning is of an accepted class reads `OK WARNINGS_ACCEPTED`, which the
  acceptance probe's AC-5 counts as it counts `OK OK`; any other warning still alerts and ends the streak. The list,
  `ACCEPTED_WARNING_CLASSES` in `util/ad-hoc/yamaguchi_watchdog.py`, was empty until the Overtoad read the warnings and
  named a class (the Firefox-profile class, accepted on 2026-11-24, above); until then every `Warning` run alerted.
  - A warning is classified by its `[Warning-<tag>]` tag with the acceptance probe's own rule, never by its text (the
    recovery plan's finding 35), and a class may carry a path scope under the backup Source's home. A run with an
    untagged warning, a warning the result counts but does not list, or an error is never accepted.
  - `NOT_SUCCESS` now counts a run's warnings by tag (`warnings by tag: FilePreFilterProcess.FileEntry-PathNotFound
    x2, …`), never their text, so an alert says which classes the Overtoad would be accepting.
  - `tests/test_yamaguchi_watchdog.py`: 7 new tests, among them the tag rule pinned to the probe's and the accepted
    record counted by the probe's AC-5. `util/ad-hoc/2026-10-03_b2_mutation_check.py` seeds 11 new defects; all 49
    are killed.
  - The watchdog runs the primary checkout's copy (the recovery plan's finding 44), so this reaches it only when the
    primary checkout holds it.

- **Backup Phase D: the acceptance probe follows two Overtoad rulings of 2026-11-15.** AC-2 expects the job's 5
  sources and 76 filters: the Overtoad changed them on purpose, and the design fixed 2 and 45 before. AC-5 no longer
  counts a day whose watchdog check found the job still running (`OK RUNNING`). Such a day ends the three-day
  streak and reads `PENDING`, not `FAIL`.
  - `util/ad-hoc/yamaguchi_acceptance_probe.py` 1.3.0; `tests/test_yamaguchi_acceptance_probe.py` (97 tests);
    the mutation harness seeds 223 defects, eleven of them new, and the suites kill all 223.
  - The integrated design's §9 rows for AC-2 and AC-5 and its note 10.1i record both rulings. The note also
    records that D-14 stands, with the host's `UMask=0017` an interim measure of the Overtoad's.
- **Backup Phase D: the job starts at 13:00 UTC (07:00 CST) and the watchdog checks at 20:00 local (Overtoad, 2026-11-15).**
  At 12:00 local the watchdog found most runs still going, and a RUNNING day no longer counts toward AC-5.
  `util/systemd/yamaguchi-watchdog.timer` fires at 20:00 local; `util/systemd/yamaguchi-server-db-snapshot.timer`
  at 12:45 UTC, 15 minutes before the backup as before. The probe judges each run against the slot in force on its
  own UTC date, so the runs before the move stay on schedule; its AC-6a follows the snapshot's fire time. The
  design's note 10.1j records the move, and why the snapshot timer is installed as one file, not by the installer.
- **Backup Phase D, step 14: the retention policy to restore keeps every fileset of the last two
  weeks (Overtoad ruling, 2026-11-14).** The 2026-10-08 ruling `2W:1D,6M:1W,2Y:1M,5Y:2M` becomes
  `2W:U,6M:1W,2Y:1M,5Y:2M`. Duplicati keeps a fileset in a frame only if it lies at least the interval
  after the last kept one. Under a one-day interval, the job's off-schedule runs displaced the scheduled
  filesets beside them (on 2026-11-13 the first pass was predicted to delete 9 of 18 dlists), and a daily
  fileset stamped one second early was deleted. `U` is Duplicati's keep-all interval.
  - `util/ad-hoc/yamaguchi_acceptance_probe.py` 1.2.0 judges the amended string in its read-back, so a
    restore of the 2026-10-08 string reads `FAIL`. `util/ad-hoc/2026-11-11_phase_d_finish.py` 1.2.0
    predicts with it: 5 of the 16 dlists of 2026-11-11, all pre-recovery, where the old string gave 8.
  - `util/ad-hoc/2026-10-08_backup-phase-b-fold-in/retention_table.py` reads an interval of `U` as
    Duplicati 2.4.0.0 does (zero, keep-all) and refuses a `U` timeframe. For the nine pre-recovery
    filesets its table is the same under both strings.
  - Tests: `tests/test_phase_d_finish.py` (132; the mechanics tests keep the 2026-10-08 string, on which
    their fixtures were built) and `tests/test_yamaguchi_acceptance_probe.py` (93). The mutation harness
    seeds 212 defects, the retention port's among them.
  - The integrated design's note 10.1h records the ruling. The recovery plan's §6.0 item 5 and §6.4
    step 14 point to it.

- **`juniper-service-core`: `/ws/training` answers a resume frame as juniper-cascor does, and one shared table of
  frames and answers pins both** (juniper-cascor#754's four cursor rules; the Overtoad's rulings of 2026-11-12 and
  2026-11-13). A `data` that is not an object, and a `last_seq` that is not a plain integer, are `resume_failed`
  `malformed_resume`, checked before `server_instance_id`; a negative `last_seq` is read as `0`; and
  `WebSocketManager.replay_since` raises `ReplayOutOfRange` for a `last_seq` above the last seq numbered, where, with
  seqs buffered, it returned `[]`, so such a resume is `out_of_range` instead of `resume_ok`. Driven over a real WebSocket, the two
  services answered 131 of 240 (frame, state) cases differently; now none do.
  - Unreleased: no published juniper-service-core carries it (0.7.2 is the latest). Details are in
    `juniper-service-core/CHANGELOG.md`.
  - The table, `juniper-service-core/tests/fixtures/ws_resume_answers.json`, is byte-identical to juniper-cascor's
    `src/tests/fixtures/ws_resume_answers.json`. Each repository's own test drives its own app against every row,
    and `tests/test_ws_resume_answer_table_drift.py` (new; ci.yml, main-verify.yml, and a `docs-full-check.yml`
    step) compares the two copies. The comparison runs where juniper-cascor is cloned: weekly in
    `docs-full-check`, or locally with `JUNIPER_DRIFT_TEST_FORCE_LOCAL=1`.
  - `docs/REFERENCE.md` (0.6.79) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.72) describe the new answers.
    REFERENCE's sentence that a future seq "is trusted, not checked against `current_seq`" no longer holds and is
    replaced.

- **The Cursor flood-4 disposition record runs to 2026-12-03: rulings 50–54 and what each produced.**
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` stopped at ruling 49 (juniper-ml#2690), so
  the merged texts that cite rulings 50 to 54 "in section 8" pointed ahead of it.
  - §8 adds rulings 50–54 (2026-11-30), each dated from its session's transcript, with its option labels verbatim and
    its pull requests and merge commits: ruling 50's round-boundary port to juniper-service-core's coordinator
    (juniper-ml#2723, the re-cut of #2715); ruling 51's four links (juniper-ml#2709, juniper-canopy#849 and
    juniper-data-client#276) and its cross-file anchor check (juniper-ml#2735); ruling 52's three small items (#2723,
    juniper-ml#2770, and juniper-ml#2733 with its lens's corrections in #2769) and its sub-item R52-Q1; ruling 53's
    busy-worker refusal and `cancel_round()` release (juniper-ml#2773); and ruling 54's demo-backend race in
    juniper-canopy (juniper-canopy#856), with its sub-items R54-Q2 and R54-Q3. Sessions 19 to 21's merge approvals are
    recorded unnumbered.
  - "Still open" on 2026-12-03 adds R54-Q3, the juniper-doc-tools release, the heading rules the cross-file check
    inherits and ruling 53's two follow-ups; the next juniper-service-core release also carries rulings 50, 52 and 53's
    fixes, and ruling 7's run has still not happened. §6 adds the traps sessions 19 to 21 met, §7 their helpers and §9
    their pull requests and this update's; §5's tables are unchanged.
- **The Cursor flood-4 disposition record closes the carriers' last follow-up.**
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` still listed one docs-carrier link as
  open (juniper-ml#2681).
  - §8: "Still open", re-checked on 2026-11-27, drops it: the follow-up was two links, #2424's and #2432's, and both
    are back (below, under Fixed). The other five items stand. Session 18's merge approval is recorded unnumbered.
  - §9 names juniper-ml#2681 with its merge commit, and this update's PR; §7's handoffs run to session 17's, and the
    header and §0 follow.
- **The Cursor flood-4 disposition record lands ruling 49: juniper-canopy#846, its helpers and the gap the Overtoad
  accepted.** `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` had ruling 49's fix still in
  validation, with no pull request open (juniper-ml#2677).
  - §8: ruling 49 names juniper-canopy#846, which makes canopy's X7 health test check where the slow upstream call
    runs instead of timing the answers, and juniper-ml#2680, which keeps its 23 helpers. Its sub-item R49-Q1
    (2026-11-26, "Land as ruled") accepts the gap the code lens measured: the new test kills 8 of 12 mutants where the
    old one killed all 12, and a short `time.sleep` in the health route, in `/api/status` before its offload or in the
    middleware passes it. Session 17's merge approval is recorded unnumbered.
  - "Still open": the accepted gap takes the place of ruling 49's follow-up. §7 names juniper-ml#2680 and runs the
    handoffs to session 16's, §9 names juniper-ml#2677 and this update's PR, and §5's tables are unchanged.
- **The Cursor flood-4 disposition record runs to 2026-11-26: ruling 49, ruling 7's answers and cleanup script, and
  what rulings 23 and 26–28 produced.** `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`
  stopped at 2026-11-24 (juniper-ml#2635).
  - §8: ruling 7 gains its four answers of 2026-11-25 and K1's as sub-items, and the cleanup script's juniper-ml#2659;
    ruling 6 records `JuniperCanopy1`'s upgrade by another arc; rulings 23, 26, 27 and 28 name their pull requests
    (juniper-ml#2664 and #2671; juniper-data#552, juniper-cascor#781, juniper-data-client#272,
    juniper-cascor-client#205, juniper-cascor-worker#237 and juniper-canopy#842; juniper-canopy#843;
    juniper-canopy#845),
    and ruling 23's open question is answered as a stated cost of the ruled fix. Ruling 49 (2026-11-26) gives canopy's
    X7 health test ruling 28's kind of fix in a PR of its own. Session 16's merge approvals are recorded unnumbered.
  - "Still open" on 2026-11-26: ruling 49's follow-up, juniper-data#536, the agent guard's open spellings, the
    service-core release, ruling 7's run and one docs-carrier link. §6 corrects the rename's reach (only the worktrees
    under `juniper-ml/.claude/worktrees/`), §7 names the pull requests that carried sessions 12–16's helpers, and §5's
    tables are unchanged.
  - Provenance helper (new): `util/ad-hoc/2026-11-26_flood4_s16_rec_build_fixes.py`.
- **The Cursor flood-4 disposition record runs to 2026-11-24: the Overtoad's rulings 15–48 and what each produced.**
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` §8 stopped at ruling 14 (2026-11-09).
  - §8 adds rulings 15–48 (2026-11-09 to 2026-11-24), each dated from its session's transcript, with its option labels
    verbatim and its pull requests and merge commits. Ruling 17 is one ruling over its four fixes (juniper-data#529,
    juniper-cascor#756, juniper-canopy#814 and #815), as R54 of
    `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md` asks.
  - Rulings 1–14's later outcomes: §4's four open rows now read fixed (juniper-ml#2531, #2534 and #2554, juniper-data#530),
    ruling 10's seven Gitleaks ports and ruling 11's four fixes are named, rounds 2 and 3 are closed (all 50 drafts),
    and, as of 2026-11-24, no Cursor pull request had been opened in any of the nine repositories since
    2026-11-08 00:51Z.
  - Ruling 48's paragraph check landed as juniper-ml#2631, and the first Dependabot pull request after each of ruling
    10's ports was read from its scan log. "Still open" lists what is left on 2026-11-24: the 2026-11-12 rulings'
    follow-ups (two service-core PRs; five lockfile-print ports and a canopy docs line, built and in validation; two
    canopy test PRs), juniper-data#536, the agent guard's open spellings, a docs-carrier link, `JuniperCanopy1`'s
    upgrade and ruling 7's worktree cleanup.
  - Every merged citation of a ruling number or date agrees with §8's numbering: juniper-cascor's and juniper-canopy's CHANGELOGs
    (also at `v0.14.0` and `v0.10.0`), juniper-ml's `docs/REFERENCE.md` and the consolidated plan. §6 and §7 gain the
    traps and tools a later reader needs; §5's tables are unchanged.
  - Provenance helpers (new): session 10's sixteen, `util/ad-hoc/2026-11-23_flood4_s10_*.py` and
    `util/ad-hoc/2026-11-23_flood4r2_val_s10-guard-claims_*.py` (three edited only to clear CodeQL alerts), and
    session 11's `util/ad-hoc/2026-11-24_flood4_s11_record_{dialogs,census,prs,rulings_json,apply,pathcheck}.py`,
    `util/ad-hoc/2026-11-24_flood4_s11_{dependabot_scan_read,apply_fixes}.py`,
    `util/ad-hoc/2026-11-24_flood4_s11_val_claims_{dialogs,prs,timecheck,fixcheck}.py` and
    `util/ad-hoc/2026-11-24_flood4_s11_val_doc_{checks,fixcheck}.py`.
- **`juniper-doc-tools`: an anchor into another markdown file is checked** (ruling 51 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Links, then the checker"). `juniper-check-doc-links`
  checked a link such as `other.md#some-heading` for the file only, so 4 of the 1,061 such links in the nine
  Juniper repositories named no heading (fixed by juniper-ml#2709, juniper-canopy#849 and juniper-data-client#276;
  the census printed 1,146, reading each AGENTS.md a second time through its CLAUDE.md symlink).
  The target's headings now come from the function that checks same-file anchors; a sibling repository's file is
  checked under `--cross-repo check` only, and an anchor into a non-markdown or ecosystem-root file is not checked.
  Pinned by `juniper-doc-tools/tests/test_cross_file_anchors.py` (21 cases, 10 failing without this change).
  Unreleased: the doc-links lanes install `juniper-doc-tools>=0.1.0,<0.2.0` from PyPI, so the change reaches a lane
  only through a release, which, with each repository's move to it, is the Overtoad's (ruling 51).

### Fixed

- **`util/experiment_stack.bash` no longer hands one port to concurrent launchers, or tears a neighbor run down**
  (juniper-ml#2752; R5 of the LMU x equities study). Four same-second suite cells were all given data port 8110 on
  2026-12-02. The cause was the lock, not the allocator: the host's `/usr/bin/mkdir` is uutils coreutils 0.10.0, which
  exits 0 when a concurrent creator wins between its `statx` pre-check and its `mkdir(2)` (proven by injecting ENOENT
  into the pre-check with `strace`). `record_listener_pid` recorded the first listener `ss` named, without asking
  whose it was: run `20261202T013550Z-6ce6`'s pidfile names `...-bbce`'s server, with a byte-identical cmdline. The
  kill-by-port fallback killed the first listener `ss` named, checked only by uid.
  - **The lock.** `create_lockdir` publishes each port lock whole, and never runs the `mkdir` binary. A private
    staging dir gets the `owner` file (the run id) first, then one `renameat2(RENAME_NOREPLACE)` (`python3 -I -S`,
    ctypes) moves it into place. So a lock never exists without its owner, and an empty lockdir left by a launcher
    from before this fix is never replaced, as `os.rename` would replace it. Exit 3 means held; any other failure
    says so (`cannot take the <svc> port lock`) instead of reading as an exhausted range, and `--up` requires
    `python3`.
  - **Releasing it.** Teardown deletes an `owner` file only when it names the run being torn down; a lock with none
    (only a launcher from before this fix makes one) gets a bare `rmdir`. A lock another run holds, or one that is
    not a lock it may remove (a symlink, an `owner` that is not a regular file or names no run, any other entry),
    is left in place, logged, and listed under `ports_kept` in `teardown.json` instead of `ports_released`. A
    repeated `--down`, or `--all-mine` over old runs, used to free every port its `ports.json` named, including
    ports live runs held. In this fix's first version, a lock made by `os.mkdir` had no owner for under 1 ms, in
    which a stale teardown took it for ownerless and deleted it under its new holder (review round 2).
  - **Run identity.** `pid_is_this_runs` proves a process belongs to the run. Its cwd must be `RUN_DIR` (data,
    recurrence and now the socat relays launch from it), or a run-scoped launch variable must name a path under it:
    `JUNIPER_DATA_STORAGE_PATH`, `JUNIPER_CASCOR_SNAPSHOTS_DIR`, `JUNIPER_CASCOR_LOG_DIR` or
    `JUNIPER_RECURRENCE_SNAPSHOTS_DIR`. No other variable counts (bash exports `OLDPWD`), and a value counts only
    when it is absolute with no `.` or `..` segment. Paths compare as spelled and physically. `--down` and
    `--status` drop a trailing `/` from the run id and refuse anything that is not a plain name, or that is a
    symlink in the run root; `--all-mine` skips symlinked entries.
  - **Recording and teardown.**
    - `record_listener_pid` records only a listener of this run, and fails the leg when no listener on the port is
      this run's.
    - `kill_verified_pid` kills only such a process, so neither the pidfile path, the port fallback (now every
      listener on the port, not the first) nor `bridge_down` can stop another run's process.
    - Relays are verified by that identity rather than by the cmdline `relay_up` reads right after `$!`. That read
      races the exec chain: it often records nohup's cmdline, or an empty one read mid-exec. `relay_up` records the
      relay's start time instead (`relays/<svc>.start`), which exec keeps, so a relay pid since reused by another
      process is left alone.
    - When the process a pidfile names outlives teardown (a refused kill, or a survivor of SIGKILL), the pidfile is
      kept, `teardown.json` lists it under `not_stopped`, and `--down` exits 1 (`run_suite` records
      `teardown_ok: false`). A service pid that now runs another cmdline and carries no identity of the run was
      reused, and counts as stopped.
  - **Evidence.** `util/experiments/run_suite.py` keeps the launcher's whole `--up` and `--down` output, on success
    too. It goes to `RUN_DIR/logs/stack_{up,down}.log`, or to the cell's suite dir when `--up` failed before a run dir
    existed. The registry row names the files (`stack_up_log`, and `stack_down_log` when `--down` ran). Nothing is
    written through a symlink, and a character UTF-8 cannot encode is escaped rather than raised.
  - **Pruning.** `util/experiments/list_runs.py` classifies a run whose `teardown.json` lists a survivor under
    `not_stopped` as `not_stopped`, which `--prune` never removes. It used to count any teardown record as `down`.
  - **Not fixed here.** A run that loses its port to a launcher outside the lock protocol (another lock root, or a
    launcher from before this fix) can keep a server with no socket, which teardown cannot find and lists under
    `services_stopped` (juniper-ml#2763).
  - **Tests.**
    - `tests/test_experiment_stack_script.py` puts a maximally non-exclusive `mkdir` shim first on PATH. Whatever
      `mkdir` a runner has, a real collision needs two processes at the right instant; the shim makes it the only
      case. Under that shim the pre-fix primitive hands each of three sequential launchers port 8110, while the fix
      gives 8 concurrent launchers 8 ports.
    - `TestLockPrimitive` pins the primitive's Python body by AST, because the concurrent arm catches a
      check-then-create body only some of the time. Behavioral arms cover every release status, a lock from before
      the fix, staging dirs, and a stale releaser looping against 25 real takes.
    - `TestListenerOwnership` covers two runs on one port, the shape of `...-6ce6`'s pidfile, relays and their
      start times, the identity keys, relative and `..` values, a trailing slash, a symlinked run root and run id,
      run-id validation, lock owners and `ports_kept`. Its run ids are synthetic.
    - `tests/test_run_suite.py` `StackLogTest` covers every transcript path, symlinks and an unencodable
      transcript included.
    - `tests/test_list_runs_classify_guards.py` covers the `not_stopped` state and `--prune`.
    - `util/ad-hoc/2026-12-03_r5_port_race_mutation_check.py` kills 69 of 69 mutants.
  - `GrafanaBridgeToggleTest` no longer writes into the operator's real run root
    (`~/.local/state/juniper-experiments/STUBRUN/`).

- **The local-main guard's refusals name a tool that exists in every repository.** The two hooks that
  `util/local_main_sync.py guard` installs told the reader to run `python3 util/local_main_sync.py status` (and
  `repair --apply`), a path only juniper-ml has. Installed in juniper-harcot, or any other Juniper repository, the
  advice failed exactly when it was needed. Each hook now names the tool in place when the checkout has
  `util/local_main_sync.py`, and otherwise juniper-ml's copy aimed back with `--repo .`. They also no longer claim
  that GitHub refuses every direct push to `main`: juniper-harcot, private on the free plan, has no such rule. A
  `guard --apply` updates an installed older copy in place. `tests/test_local_main_sync.py` pins both forms for
  both hooks.

- **Two `notes/` links into another file's heading reach a heading again** (the Overtoad's ruling 51 of 2026-11-30,
  "Links, then the checker", in the Cursor flood-4 arc; its record is
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` §8). `juniper-check-doc-links` checks a link into
  another file for the file's existence only, so neither was caught.
  - `notes/JUNIPER_2026-05-01_JUNIPER-ECOSYSTEM_PHASE-6E-SPRINT-B-DESIGN.md` linked the Phase 6E design's
    `#sprint-b--snapshot-replay-loop`, a heading that design no longer has: its Sprint B grew from one replay-loop PR
    into a snapshot-operations table under `## PR plan`. The link now reaches `#pr-plan`, which holds the B-1 row it
    names.
  - `notes/JUNIPER_2026-05-11_JUNIPER-ECOSYSTEM_REQUIREMENTS-IDENTIFICATION-PLAN.md` linked a truncated
    `#5-author-side-jr-id-tagging-in-notes`; the heading's anchor is `#5-author-side-jr-id-tagging-in-notes-source-docs`.
  - `util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py` found them. It counts links into another
    file's heading with the checker's own heading-to-anchor function and checks each anchor. On 2026-11-29 it found
    1,061 such links across the nine Juniper repositories (it printed 1,146, reading each AGENTS.md a second
    time through its CLAUDE.md symlink), 4 of them broken: these two, and one each in juniper-canopy
    (juniper-canopy#849) and juniper-data-client (juniper-data-client#276). The ruling's juniper-doc-tools change, which
    makes the checker test such anchors, followed these (juniper-ml#2735, under Changed).

- **Two Test Suite Reference sentences in `docs/REFERENCE.md` (0.6.88) regain the links juniper-ml#2517 dropped**,
  the last follow-up of the Cursor flood-4 carriers. #2517 (in 0.11.5) carried #2424's and #2432's sentences
  "each without its link to a section only the docs carrier adds", and no later change restored them.
  - `tests/test_run_suite.py`'s, from #2432, on when `aggregate` falls back to the recorded `metrics`, links
    `#an-empty-statsjson-is-not-a-missing-file` again: the docs carrier, juniper-ml#2519, carried that section.
  - `tests/test_host_state_check.py`'s, from #2424, on the state-2 `--getglobalstate` line, links
    `#the-firewall-gate-reads-getblockall`, the section #2426 added: #2424's own section was never carried.

- **`util/safe_merge.py`'s local merge lands the commit message an armed auto-merge net stores** (finding 37 of the
  backup recovery plan). juniper-ml#2548's operator re-armed the net with a curated message after the last commit. The
  local merge won the race and passed no text, so GitHub's default concatenation of the branch's commits landed.
  - `stored_commit_text()` copies the net's non-empty `commitHeadline` and `commitBody` into the local `gh pr merge`
    as `--subject` and `--body`, read after the wait. A `null` field (the state this tool's own net stores), an empty
    string and a value that is not a string are never copied, so the repository's default still decides an uncurated
    message. Arming is unchanged.
  - gh 2.46.0, this host's, sends both on `mergePullRequest` (`pkg/cmd/pr/merge/http.go` at `v2.46.0`).
  - `tests/test_safe_merge.py` (84 tests, 78 before): `LocalMergeCommitTextTest`.
    `util/ad-hoc/2026-11-25_safe_merge_commit_text_mutation_check.py` kills all nine of its mutants.

- **Backup Phase D: the AC-4 restore driver's four gaps are closed (recovery plan finding 29; driver 1.1.0).** Both
  drills of 2026-11-15 exited 2 and passed. The finish tool already failed a negative exit code; the driver now agrees
  with it.
  - A restore killed by a signal passed: `subprocess` reports one as a negative code, and the driver required only
    `< 3`. `restore_ok()` admits 0, 1 and 2, and both of `main()`'s judgments of the code go through it.
  - `eligible()` admitted a path with a control character, and the candidate and result lines print each sampled
    path to root's terminal. A path any of whose characters does not print is never sampled now.
  - `stratum_of(-1)`, the driver's reading of a missing size, was `small`, and the entry's absent `size` then raised
    `KeyError`: an exit 1, which reads as FAIL. A size that is not a non-negative integer has no stratum now.
  - The file-list parser's separators held a literal U+FEFF. The BOM is built with `chr` now.
  - `tests/test_ac4_restore_drill.py` (28 tests, 23 before) pins each, and reads `main()`'s source for its two
    judgments of the code. `util/ad-hoc/2026-11-11_phase_d_tools_mutation_check.py` now runs the driver's suite and
    seeds 14 defects into the driver; all 14 are killed, and all 261 in the harness.

- **Backup: three tools named the job's old times after the Overtoad moved it on 2026-11-15** (14:00Z to 13:00Z, and
  the watchdog's check from 12:00 to 20:00 local). Text only; nothing any of them does has changed.
  - `util/ad-hoc/yamaguchi_server_db_snapshot.py` 1.2.1 closes with "13:00Z daily". The installed copy under
    `/usr/local/lib/duplicati/` keeps saying 14:00Z until the Overtoad copies the new file there.
  - `util/ad-hoc/yamaguchi_reboot_verify.bash`: the closing message says 13:00Z, and the false-negative note and step 3
    name the 20:00 watchdog.
  - `util/systemd/yamaguchi-acceptance-probe.timer`'s comment: the job starts at 13:00 UTC, ten and a half hours before
    the probe. The probe's next deploy installs it.

- **`tests/test_a0_restore_scripts.py` passes on a host whose `TMPDIR` is under `/home`.** Its PATH `install` stub, a
  safety net against a regressed refusal, refused every argument under `/home/`. The 2026-10-26 rule puts `TMPDIR` in
  the repo's `tmp/`, under `/home` on the Linux workstation, so 10 of its 17 tests failed there.
  - The stub canonicalizes each absolute argument (`realpath -m`), then refuses one under `/home` or the real home
    unless it is inside the test's own scratch directory.
  - The production-default test's "path elsewhere" was a scratch path. On such a host every scratch directory is inside
    the default backup Source, `/home/pcalnon`, so the restore script rightly refused it. It is now
    `/nonexistent/juniper-a0-r7-elsewhere/out`, which the stub records instead of creating.
  - `InstallStubSafetyNet` (4 tests) pins the net itself; the suite has 21 tests.
  - `util/ad-hoc/2026-11-24_a0_install_stub_mutation_check.py` kills six mutants. With the restore script's own
    refusal removed, the net refuses the real-home path and nothing is created.
  - docs/REFERENCE.md 0.6.83: "Known local-only failures" marks it fixed, and its Test Suite Reference entry describes
    the net.

- **Backup Phase D: the acceptance probe judges a day on which a backup is still running.** While a run of the job is
  in progress the server refuses the job log with HTTP 400. On 11-19, 11-21 and 11-22 that made all six server
  criteria read `ERROR` (AC-2, AC-13, `OPTIONS`, `RUN`, `OFFSCHED`, `CENSUS`): the recovery plan's finding 42.
  - `util/ad-hoc/yamaguchi_acceptance_probe.py` 1.4.0 still judges AC-2, AC-13, `OPTIONS` and `CENSUS`, which need no
    log, and `OFFSCHED` reads `SKIP`. `RUN` names the run and reads `SKIP`, or `FAIL` when the newest finished backup
    began more than 50 h earlier; it reads that start from the job's metadata (`LastBackupStarted`). Any other refusal
    of the log still reads `ERROR`, and the active task is named by its ids alone.
  - `tests/test_yamaguchi_acceptance_probe.py` (115 tests). The mutation harness seeds 13 new defects in the probe,
    and the probe's suite kills them and all of the probe's other mutants.
  - The recovery plan's finding 42 records the change and the census values the metadata stamp is pinned against.

- **"owner" is back wherever juniper-ml#2606 renamed a technical owner to "Overtoad": 340 tokens in 112 files.**
  #2606 kept the rename only where "owner" means the person, judged one word on each side of the token, and it
  missed technical owners named by a possessive, a list, a verb, a field label or a code argument.
  - **`util/safe_merge.py` could not see unresolved review threads.** Its probe's GraphQL query read
    `repository(Overtoad: ...)`. The probe is best-effort and returns no threads on an error, so the check failed open.
    The same argument is restored in 17 queries in 10 ad-hoc scripts, and in 5 queries quoted by 3 notes.
  - **Other code (40 tokens in all, with the queries)**:
    - an `owner-email` key that a round-42 probe matches against LOWERCASED text, which `Overtoad-email` could never
      match, and the label it matches;
    - the needle a yamaguchi test asserts (`owner root`);
    - four subtest labels for the `--owner` flag;
    - a JavaScript variable and object key;
    - a code snippet a patch script matches;
    - a regex alternative for the requirements `**Owner**:` field;
    - two `find_open_pr(owner, ...)` signatures quoted in notes;
    - a shell variable in a design's code block.
  - **Unix ownership (84)**: "mode and owner", "owner:group", owner-only bits, a process's owner, in:
    - the backup design and records, and their tests;
    - the Duplicati and yamaguchi scripts, including five printed or raised messages;
    - the Phase D mutation labels.
  - **GitHub owners (21)**: the account a repository belongs to and the trusted-publisher fields.
  - **Fields and roles (189)**: "Owner: juniper-ml" and "Owner repo" naming the owning repository, the requirements
    owner shortcodes, and generic roles ("each phase owner", a code owner, the April proposals' owner classes, a pin's
    owning package).
  - **Six others**: GPG's owner trust, the per-repo `latest` badge's owner, and the owner of a race.
  - The sweep's tools and its reviewed list are `util/ad-hoc/2026-11-24_technical_owner_*`: the candidate list of
    all 7,741 tokens #2606 renamed, the decisions with a reason for each, the restore tool (it refuses records,
    pinned files, symlinks and the requirements domain) and an independent check of the diff.

- **The release-train monitor reads the PyPI publisher's run, files an issue for a failed build, and sees a
  republish dispatch.** Three gaps in the publish monitor of `util/release_train/ceremony.py`: the two the
  2026-11-15 handoff named, and one its reviews found.
  - **It could read the wrong workflow.** juniper-cascor, juniper-canopy, juniper-data, juniper-cascor-worker and
    juniper-recurrence also run `Publish Container Image` on each Release, on the same tag. In 11 of the 20
    Releases sampled on 2026-11-15 that run had the larger run id, so once both finished it was the run read,
    and a failed PyPI build would have read as `RELEASED`. `select_publish_run` now drops any run whose workflow
    is not named `... to PyPI`. Among finished runs, the one whose latest attempt started last wins, since a
    re-run keeps its run id.
  - **A failed build filed no issue.** 13 of the 18 publishers had a separate `Build and Validate` job: canopy's,
    juniper-ml's 7, recurrence's 3, and cascor's protocol and model publishers. juniper-cascor#763 gave cascor's
    main publisher one too, and its ports gave the last 4 one. A failed build skips the TestPyPI job, so the run
    read as `HALT_PUBLISH`, a note with no issue. `classify_publish_run` now returns `HALT_BUILD`, and
    `execute_ceremony` files a `build-failed` dedup issue for it. The `testpypi-verify-failed` issue keeps its
    reason key. Its text, and the `HALT_PUBLISH` note, now claim only what the classifier knows.
  - **A dispatch from the tag was invisible.** `publish_run_status` listed a repo-wide window of 20 release-event
    runs, which is fewer than three Releases in juniper-ml, and no dispatch runs. It now lists the Release's own
    runs with `--branch <tag>`, then that publisher's `workflow_dispatch` runs on the tag, filtered by its workflow
    id. So the republish job (rung 1 of the Overtoad's recovery ladder of 2026-11-15) is seen.
  - **Tests.** `tests/test_release_train_ceremony.py` gains `OneArtifactPublisherClassifyTest`,
    `SelectPublishRunPublisherTest` and `PublishRunStatusDispatchTest`, and `LiveSeamSurfaceTest` drives the new
    listing through the R7 guard (182 tests). Each of the thirteen mutations of the fix in
    `util/ad-hoc/2026-11-15_ceremony_gap_fixes_mutation_check.py` fails the suite.
    `util/ad-hoc/2026-11-15_precommit_in_clean_copy.py` runs pre-commit in a copy of a worktree that has no
    `.git`.
  - **Docs.** The operator runbook (§3.3, §4, §4.1), `docs/REFERENCE.md` and the cheatsheet describe the changes.

- **h5py installs on the informational Python 3.15 leg.** Phase 2 of the ecosystem's Python 3.15 migration (approved
  by the Overtoad on 2026-11-15) works through what the 3.15 legs found, and this is the first item: h5py publishes no
  CPython 3.15 wheel (3.16.0, 2026-03-06, the newest release on PyPI when re-probed on 2026-11-15, ships
  cp310-cp314), so pip builds it from the sdist there, and the runner image lacks the libhdf5 headers and
  pkg-config that build needs. On `main`'s 3.15 leg (run 43681267307) h5py's wheel build stopped at `Unable to load dependency
  HDF5`. That ended `Install test dependencies` at `pip install "h5py>=3.11"`, before it installed
  setuptools, wheel and cryptography, so `Run Python regression tests` then failed 6 tests on `No module named
  'setuptools'`. The step's comment, which said h5py never builds from source, now names the 3.15 exception.
  - `ci.yml`'s `tests` gains `Install the HDF5 headers h5py builds against (Python 3.15 only)`, which installs
    `libhdf5-dev` and `pkg-config` before `Install test dependencies`, on the 3.15 leg alone
    (`if: matrix.experimental == true && runner.os == 'Linux'`). Like the job's other steps it carries an `id` and
    the leg's `continue-on-error` expression, so the 3.15 report step lists it.
  - The blocking legs skip the step and still install h5py's wheel. The 3.15 leg stays informational.
  - Drop the step once h5py ships a cp315 wheel. Applied by juniper-ml's
    `util/ad-hoc/2026-11-15_py315_h5py_hdf5_headers.py`.

- **The informational Python 3.15 legs no longer show as failed checks** (the Overtoad's report of 2026-11-15: they
  "are supposed to produce an informational message without affecting the ability of code to commit, push, PR,
  or merge"). juniper-ml#2567's job-level `continue-on-error` kept the Quality Gate green, but the leg's own check
  still concluded `failure`: every pull request showed a red X and "Some checks were not successful", its merge
  state read `UNSTABLE`, and `gh pr checks` and any tool that reads every check called it failing.
  - Every step of `ci.yml`'s `Regression Tests` and the six `ci-<pkg>.yml` `test` jobs now carries `id:` and
    `continue-on-error: ${{ matrix.experimental == true }}`, so on the 3.15 leg a failing step neither stops the job
    nor turns its check red. A last step, `Report the informational Python 3.15 result`, reports each failed step
    as a `::warning` annotation and as a table in the job summary. The blocking legs are unchanged: the expression
    is false on them.
  - `tests/test_python_version_matrix_drift.py` holds every informational job to that shape (each step carries the
    expression and an id, and the report step comes last and reads `toJSON(steps)`), with negative controls. On
    `main`'s previous `tests` job it reports 9 violations.
  - Applied by `util/ad-hoc/2026-11-15_py315_informational_green_legs.py`, a textual edit checked by re-parsing
    the workflow (same steps in the same order, plus the report step; no other job changed).

- **A test sent a real desktop alert, `Backup FAILED: duplicati-backup.service`, on every local run
  (2026-11-13, juniper-ml#2559).** `tests/test_duplicati_scheduled_backup.py` gave its children
  `PATH=<stubs>:/usr/bin:/bin` and wrote the `notify-send` stub in one test only, so another test ran
  `util/duplicati_backup_failure.bash` against the real `notify-send`. The alert named a `failures.log` in
  a temporary directory that was gone when the test ended; no backup was involved, and CI runners, which
  have no desktop, showed nothing. Every fixture now writes a recording stub, children get a session bus
  address that names no socket, and `TestFixtureReachesNoDesktop` pins both (35 tests, 32 before).

- **The release-train proposal rewrites the four `docs/REFERENCE.md` sites that name the meta-package's release
  (Overtoad ruling on juniper-ml#2507: "Carry + extend propose.py").** juniper-ml#2507's tests
  (`ReferenceCompatibilityMatrixTest`) pin the Package Overview Version cell, the "`juniper-ml` X.Y.Z declares the
  following pins" sentence, the Ecosystem Compatibility matrix's current-series row and the `[recurrence]` "sets
  them to" clause to `pyproject.toml`. `util/release_train/propose.py` edited none of them, and every cut from
  0.11.0 to 0.11.4 rewrote whichever of them moved with a one-off `util/ad-hoc/*_cut_cochanges.py` script. Under
  those tests every juniper-ml release proposal, and a sub-package proposal that moves a matrix column (today only
  a juniper-doc-tools bump past its `<0.2.0` ceiling), would fail CI until someone edited REFERENCE by hand. So
  this change lands first, and the tests land after it, in the flood-4 round-2 tests carrier.
  - New step 5b-v renders the four sites from the `pyproject.toml` the proposal leaves behind:
    `set_reference_version_cell`, `set_reference_declares_version`, `set_reference_matrix_row` and
    `set_reference_recurrence_clause`, composed by `apply_reference_compat_cochanges`. They share one REFERENCE edit
    with the extras-table true-up, and 5b-v renders from the final pyproject, so an escaping in-repo pin with a
    matrix column (today only doc-tools: ci-tools and observability carry no ceiling to escape) moves its cell
    as well.
  - **The series rule.** A new minor adds its `0.N.x` row and never touches the previous series' row, which
    should describe releases already on PyPI: #1991 added the 0.9.x row and kept the 0.8.x row, "ADDED TO rather
    than rewritten", and the 0.11.0 cut (#2306) did the same. A patch rewrites its own series' row in place, as
    the 0.11.1 and 0.11.2 cuts did. The previous row stays true only if no column pin moved since its series'
    last release: `ReferenceCompatibilityMatrixTest` makes such a move (an escaping in-repo pin, or a hand floor
    raise) rewrite the then-current row in place, so on a minor the checklist's REVIEW line asks the reviewer to
    restore the pins that series' last release published. Those are the pins a row holds, because each patch
    rewrites it: in the file tagged `v0.11.4` the 0.11.x row is what 0.11.2 to 0.11.4 published, not 0.11.0's or
    0.11.1's floors (`util/ad-hoc/2026-11-12_flood4r2_ml-propose-r3_series_row_history.py`).
  - Each helper keeps `set_agents_version`'s contract: an absent or doubled site is left untouched, and the
    co-change checklist marks it REQUIRED on the meta's own bump. A sub-package's proposal owes one such line
    only: the series row, when its own escaping pin could not be rendered into it. The paragraph's history (which
    release raised which floor) is prose that no gate reads. The train never writes it, and the checklist asks the
    reviewer to. Renaming the clause's release also hands any explanation after it to the new release: the 0.11.4
    cut left "0.11.4 sets them to ...: it raises `juniper-recurrence` to `>=0.8.1`", and a proposal puts its own
    version in front of those words. So the generated paragraph is not correct until that review. The REVIEW line
    names the clause whenever it moves.
  - The REVIEW line also names a cell this proposal moved in place (an escaping in-repo pin) and any
    `[recurrence]` pins it replaced. A hand floor raise must rewrite those sites itself to pass
    `ReferenceCompatibilityMatrixTest`, so the meta's own proposal then finds them current and names neither:
    the history, the renamed clause and, on a minor, the previous series' row are what its REVIEW line asks about.
    Words such a raise wrote into the paragraph (which cell runs ahead of the published release, which release
    will publish it) are prose too: the proposal leaves them as they are, and the REVIEW line does not name them.
  - **Measured with #2507's tests installed** (`util/ad-hoc/2026-11-12_flood4r2_ml-propose-r3_simulate.py`, over
    `main`'s files and over a copy with a hand `[tools]` floor raise applied first). The unextended script's patch
    proposal fails 3 of #2507's 8 tests and its minor proposal 4. After a hand floor raise that also rewrites its
    row or its clause (the raise those tests let merge), its patch proposal still fails 3. All pass with this
    change. `tests/test_release_train_propose.py` gains 32 tests (156 to 188).
    `util/ad-hoc/2026-11-12_flood4r2_ml-propose-r3_mutation_check.py` kills 56 of its 59 mutants of the new code
    and records why the other three survive (two are equivalent, one is a disclosed edge). `docs/REFERENCE.md` and
    the release-train runbook (§3.2) describe the step.
- **The `Security Scan` job's Gitleaks step scans a pull request's whole `base..head`, merge commits included** (the
  port of juniper-data#530; ruling 10 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  gitleaks-action v3.0.0 lists a pull request's commits in one unpaginated page of 30 and scans
  `--no-merges --first-parent <first>^..<last>` across it, so it never reached commit 31 and dropped whatever a merge
  brought in. Here that is not latent: of the 1,487 pull requests numbered #1076 (which added the step) to #2583,
  read on 2026-11-15, seven hold non-merge commits of their own that the action's window, simulated from each
  listing, never reaches, and on #1797 (88 commits) it logged `12 commits scanned.`, one of them the pull request's own.
  - On `pull_request` the action is skipped. `Install Gitleaks (pull request)` fetches the same 8.24.3 release and
    checks it against its pinned SHA-256; `Run Gitleaks over the pull request` scans every commit in the event's
    `base..head` with `--remerge-diff`, so a merge commit's own changes are scanned too, refuses an octopus merge,
    and fails on a leak. The shell is juniper-data's, unchanged. `push` and `workflow_dispatch` keep the action,
    and `merge_group`, which the action rejects, fails as before.
  - A pull request's report is `reports/security/gitleaks.sarif` in the new `gitleaks-report` artifact, uploaded
    under `if: always()`; a pull request no longer uploads a `gitleaks-results.sarif` artifact. On a pull request
    the ruleset's real-engine self-test now finds the installed binary on `PATH`.
  - `tests/test_gitleaks_pr_scan.py` (25 cases, unittest) pins the wiring and what keeps a leak blocking the
    required check, and runs the scan step's own shell with stand-in engines and with the real one; the Security
    Scan job runs it with `GITLEAKS_PARITY_REQUIRED=1`. `util/ad-hoc/2026-11-14_verify_gitleaks_pr_scan_tests_are_not_vacuous.py`
    shows that each of its 72 mutations turns the cases it names red. `docs/REFERENCE.md` describes the job.

- **PyPI now receives the files TestPyPI took, checked by sha256, in all seven publishers** (`publish.yml` and the six
  `publish-<pkg>.yml`; the port of juniper-cascor#763 and #767). The Overtoad's directive of 2026-11-15: "deploy to pypi
  should send the same artifact that was already sent to testpypi. an identical hash check, of the artifacts after
  testpypi deploy and prior to pypi deploy, might also be helpful here to prevent this from slipping through the cracks
  again." Each publisher handed both publish jobs one artifact, but nothing checked it, and a re-run broke it:
  juniper-ci-tools 0.9.1's run 38045867684, attempt 1, failed at `Publish to PyPI`'s download on day 11, because the
  7-day artifact had expired before the `pypi` gate was approved; attempt 2 ("Re-run all jobs") built again, its
  TestPyPI upload passed under `skip-existing` while TestPyPI kept the first build, and PyPI took the second. PyPI
  serves that wheel as `1dc8e01e…`, TestPyPI as `ade363e8…`.
  - **juniper-cascor's template, copied verbatim.** The steps marked `One-artifact publish template` and the whole
    `republish` job were byte-identical to juniper-cascor's `publish.yml` at `675884888f5a` when this change landed;
    the sweep (the next entry) moved them to juniper-cascor#777's merge, `f5ed3017`. They read only the workflow `env`
    values `PUBLISH_PACKAGE` and `PUBLISH_DIST_DIR` (and, since the sweep, `PUBLISH_TAG_PREFIX`), a step's
    `INDEX_URL`, and the runner's own variables.
  - **Build once, and reuse it on a re-run.** `Build and Validate` keeps its build, check and tag-assertion steps,
    then records `SHA256SUMS` and uploads it with the dist directory as one artifact, `<package>-dist` (the
    meta-package's was `dist`, which nothing else reads), kept 90 days instead of 7: longer than the `pypi` gate's
    30-day cap and the 30-day re-run window. Its new first step, `Reuse an earlier attempt's artifact`, skips every
    later build step when the run already holds that artifact, so "Re-run all jobs" can no longer make a rebuild the
    file both publish jobs take.
  - **The checks.** Each publish job checks the files against `SHA256SUMS` before it uploads them. After the TestPyPI
    upload, TestPyPI's JSON for the version must list exactly those files with those sha256, before the install check
    runs; the PyPI job checks TestPyPI's JSON again before its own upload, and PyPI's after. No upload sets
    `skip-existing`: on TestPyPI it kept an earlier build silently, and the install check tested that file.
  - **Permissions.** Only the jobs that upload hold `id-token: write`. `publish.yml`'s workflow block is now `{}`; the
    sub-packages' stays `contents: read`. The build holds `contents: read` and `actions: read`, the TestPyPI job
    `contents: read` and `id-token: write` (`id-token: write` alone since the sweep, the next entry), every PyPI job `id-token: write` alone (none checks out; `publish.yml`'s
    no longer checks out or sets up Python), and the republish job `actions: read` and `id-token: write`.
  - **The Overtoad's recovery ladder (2026-11-15)** for a release that did not reach PyPI: (1) dispatch its workflow from
    the release tag with `-f republish_from_testpypi=true`, which runs only `Republish the tested files (dispatch
    only)`: behind the same `pypi` gate it copies TestPyPI's files for the version to PyPI, checked against TestPyPI's
    JSON and the release run's `SHA256SUMS`, and builds nothing (since the sweep, the next entry, only once the tag's
    newest release run passed its TestPyPI jobs); (2) if that fails, within 30 days of the release run,
    "Re-run failed jobs" on it, never "Re-run all jobs"; (3) otherwise, a new patch version. Rungs 1 and 2 apply only
    when the release run's TestPyPI upload and install check succeeded or failed only for a transient index lag; a
    real install-check failure means a broken package, which ships fixed as a new patch version and never through
    rung 1. A dispatch without the input still re-fires the whole publish from the tag; it builds again, so it works
    only while TestPyPI does not hold the version yet.
  - Unchanged: the `release: published` trigger and the tag guards, the workflow names (each ends in "to PyPI", which
    the ceremony's monitor requires since juniper-ml#2592), the job names `Publish to TestPyPI` and `Publish to PyPI`
    (`util/release_train/ceremony.py` tells the jobs apart by them; the republish job's name carries no "pypi", so a
    republish dispatch, which the monitor also reads since juniper-ml#2592, is classified by its run's status alone),
    the environments, `publish.yml`'s two-phase install check and `attestations: true`, and the sub-packages'
    concurrency groups, environment URLs, `verbose` uploads and install checks.
  - Pins: `tests/test_publish_one_artifact.py` (new, 60 cases, unittest; wired into `ci.yml` and the
    `main-verify.yml` battery) pins that wiring in all seven workflows, each job's exact steps and conditions (no
    `if:` beyond the template's, no `continue-on-error`), the 90-day artifact, the workflow and job names the release
    train reads, that `publish*.yml` holds no eighth publisher, what each workflow kept, and every template step
    byte-identical to the others and to juniper-cascor's. Its rehearsals run each template step's own Python against a
    stand-in index and GitHub API on 127.0.0.1. The old pins in `tests/test_publish_subpackage_workflows.py` and
    `tests/test_publish_testpypi_verify.py` now pin no `skip-existing` and the per-job permissions. The negative
    control, `util/ad-hoc/2026-11-15_verify_publish_one_artifact_tests_are_not_vacuous.py`, makes 65
    mutations of a copy of the workflows, each undoing one property (two add an eighth publisher), and the tests catch
    every one.
  - Docs: `docs/REFERENCE.md` (§ Meta-Package Publish Pipeline and § Independent Sibling Package Publish Pipelines, with
    each workflow's republish command), `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` (§10.3
    and the new §11.8: the contract and the ladder for every Juniper repository),
    `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md` (§5.5, and the responses in §4,
    §4.1 and §5.3, which said to fix and re-cut: a transient failure is "Re-run failed jobs", a broken package a new
    patch version), and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (the ladder replaces its plain re-fire row).

- **The one-artifact publish, swept: the install check runs in a job that cannot mint a credential, the republish
  job refuses unless the release run passed its TestPyPI jobs, and `PUBLISH_TAG_PREFIX`, in all seven publishers**
  (`publish.yml` and the six `publish-<pkg>.yml`; the port of juniper-cascor#777, rulings 1 and 2 of 2026-11-16).
  - **Ruling 2, the install check's own job.** `Verify the TestPyPI install` needs the TestPyPI job, holds
    `contents: read` alone (no environment, no `id-token`), sparse-checks out the one file the version is read from
    (`persist-credentials: false`), and installs from `$RUNNER_TEMP`, reading the version under `$GITHUB_WORKSPACE`;
    `publish.yml`'s keeps its setup-python 3.12. The PyPI job needs both TestPyPI jobs. `Publish to TestPyPI` keeps
    the template steps and the upload, checks out nothing, and holds `id-token: write` alone. Until now the check ran
    in the TestPyPI job, so pip and the check ran with that job's OIDC token-request variables in their environment.
  - **The install scripts.** Each stops with the template's lag error after its last try. `publish.yml`'s provenance
    fetch is `pip download … && { FETCHED=1; break; }` in place of its `set +e` block, its `ls -la` drops `|| true`,
    and its error after the tenth try is `juniper-ml <version> is not installable from TestPyPI after 10 tries (index
    lag?): Re-run failed jobs; a real failure repeats`, in place of "TestPyPI never served … within ~60s of upload".
    The six sub-packages' loops gain the same error after their fifth try. `publish-ci-tools.yml` and
    `publish-observability.yml`, whose checks read metadata alone, which a wheel without the package also passes,
    find the package with `importlib.util.find_spec` too (none of its code runs) and fail through `SystemExit`, which
    `PYTHONOPTIMIZE` keeps; `publish-config-tools.yml` and `publish-doc-tools.yml` run their `python -c` check last.
  - **Ruling 1, the republish gate.** `Find the release run's artifact` reads the tag's newest release run, refuses
    when there is none, and refuses unless each of its jobs whose name holds "testpypi" (the upload and the install
    check) concluded success in its latest attempt (`filter=all`, each name's record with the highest
    `(run_attempt, id)`); that run's artifact, while it exists, still checks TestPyPI's files.
  - **`PUBLISH_TAG_PREFIX`**, the template's third parameter: `v` in `publish.yml`, `<package>-v` in a sub-package's.
    The republish accepts only that prefix followed by the version, so a sub-package publisher dispatched from the
    meta `v` tag refuses before any request. Each build guard repeats the prefix (a job-level `if:` cannot read
    `env`), and its dispatch branch gains `startsWith(github.ref_name, '<prefix>')`: a plain dispatch builds only
    from the workflow's own tag.
  - **Comments.** The template's: the republish banner (the monitor reads dispatch runs since juniper-ml#2592), the
    witness comment, the `env` comment, and the rc*/hf* note on `publish.yml`'s guard. The sub-packages' permissions
    comment now says a job's own `permissions` replace the workflow block; `publish.yml`'s TestPyPI upload comment no
    longer says the republish dispatch finishes a re-cut release.
  - **Unchanged:** the triggers, the workflow and job names the release train reads (`util/release_train/ceremony.py`
    counts both TestPyPI jobs by "testpypi", so a failed install check still reads `HALT_TESTPYPI`, with no ceremony
    change), the environments, the build steps, and each install check's commands beyond those above.
  - Pins: `tests/test_publish_one_artifact.py` (92 cases, 60 before) ports #777's hardening: each job's keys, runner
    and exact steps; the install job's wiring, exact commands, and the shell that cannot switch it off; retention
    exactly 90; no `skip_existing` or `attestations: false`; the workflow names; `PUBLISH_TAG_PREFIX` against each
    guard; the template blocks pinned by sha256 NORMALIZED (each `uses:` line by its action's name, so a Dependabot
    bump moves no digest) and each action at one ref; and the rehearsals of the republish gate (no release run, a
    failed upload or install check, a carried-over job, a re-run that passed or failed, either listing order, two
    pages, an older run behind a newer failed one), of the tag prefix, and of each install check's shell under
    `bash -e`. `tests/test_publish_testpypi_verify.py` and `tests/test_publish_subpackage_workflows.py` read the install
    check from its job, and a step or workflow they cannot find fails them rather than skipping (R4-1 of the sweep's
    review); the TestPyPI job's pinned permissions are `id-token: write` alone. New
    `tests/test_publish_docs_bounds.py` pins the install checks' bounds the docs state (the tries, the wait, how many
    waits each makes and their total, read from each loop) and their lag errors, wired into
    `ci.yml` and the `main-verify.yml` battery. Each of 55 edits to a copy of the workflows and the docs, each
    undoing one property, fails the tests, and a bump of one action in all seven publishers at once passes them.
  - Docs: `docs/REFERENCE.md` (§ Meta-Package Publish Pipeline and § Independent Sibling Package Publish Pipelines:
    the install job, the republish gate, `PUBLISH_TAG_PREFIX`, and the ladder's new facts: an index-lag failure is
    "Re-run failed jobs", a failed install check a new patch version, never a re-cut, the two causes of a failed
    `Verify PyPI serves exactly these files`, rung 2 after a plain dispatch, and the tags the ladder covers),
    `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` and
    `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` (§11.8's amendment of 2026-11-26).

- **The agent guard also reads each Bash command as bash 5.3 builds its words, and quoted text no longer counts
  against the brace cap (`util/claude_agent_guard.py` 1.4.0)** (the Overtoad's rulings 16 and 18 (2026-11-09; in
  section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`), the Overtoad's ruling of
  2026-11-12 and the Overtoad's ruling of 2026-11-15).
  - **A second reading.** 1.3.0 brace-expanded each word after quote removal, so it could not tell `\}` from `}`,
    counted quoted lists against `MAX_BRACE_ALTERNATIVES`, read a substitution's body as brace syntax and never
    expanded an option word. Each command is now also read as bash 5.3 reads it: the parser's end for `${...}` (its
    first unquoted `}`) and for `$( )` (a `case` pattern's `)`, a here-document and a comment do not end it),
    extglob groups, then every word brace-expanded as written (`bash_brace_expand`, a port of bash's brace scan's
    quoting, with its `{}` rule) and quote-removed. Every rule runs on those words, and again on the words a computed
    part inside a word makes when it prints nothing or takes its `${x:-WORD}` default (`sud"$(:)"o id` is
    `sudo id`). A call is denied when either reading trips a rule, so nothing 1.3.0 denies passes.
  - **Path readings.** A substitution or parameter is one part that may hold any text or none (`.ss$(:)h`,
    `.ss$(printf h)`), wherever its path component also holds a literal character other than a leading dot, for the credential directories, Claude's settings, the MCP files and the
    signing paths alike. `~`, `$HOME`, `${HOME}`, `~+` and `~-` words are normalized (`~/X/../.ssh` is `~/.ssh`),
    and on those readings `~/.gitconfig`, `~/.config/git`, git's system gitconfig and a `.git/hooks` path count as
    the signing paths they are. When the command names `dotglob` or `GLOBIGNORE`, a glob directly under a home can
    match a dot-name, and an `alias` value is judged as the command it names.
  - **Closed** (each passed 1.3.0 and reaches the path, or runs the command, in bash 5.3.9, measured printf-only in a
    scratch home): the escape gap `cat ~/.ss{h,b\}c}/config` and `su{do,x\}y} id`; behind an `X/..` hop,
    `cat ~/X/../.ss{h,$(:{)}/config` and `cat ~/X/../.ss$(:)h/config` with their backtick, `<( )` and `${x}` forms;
    `: ${x:-{}; sudo id; : }`; hops before `.claude/settings.json`, `.gitconfig`, `.claude.json` and `.???`;
    `cat ~/.s@(s)h/config` after `shopt -s extglob`; `cat ~/X/../'$'{Y/../.ss,z}h/config`;
    `cat ~/.ss{h,$'\x7d'c}/config`; `cat ~+/.claude/settings.json` from home; a `case` or a here-document inside
    `$( )` in a brace list, and a `case` inside `$( )` in an expanded here-document, whose command runs; brace
    lists in option words (`gh api --{method=POST,paginate}`, `gh {api,-XPOST}`, `git commit --{gpg-sign,quiet}`);
    in a path word, the lists bash expands inside a quoted backtick body or `${x:-"..."}`; an empty substitution or a `${x:-WORD}`
    default inside a command or option word (`sud"$(:)"o id`, `gh api --meth$(:)od=POST repos/o/r`,
    `git commit --gpg-$(:)sign -m x`, `{pke${x:-x}ec,Q} id`, `claude mcp a$(:)dd x y`); a substitution, parameter
    or glob in a signing path (`cp hook .git/ho$(:)oks/post-commit`, `cp x ~/.gitc?nfig`,
    `cat ~/.config/gi?/config`); `shopt -s dotglob; cat ~/*/config` and `GLOBIGNORE=x; cat ~/*/config`; and
    `alias s=sudo`, then `s id` on a later line.
  - **Quoted text is text.** Of the 44,678 Bash commands in the newest 200 session transcripts on 2026-11-16
    (aggregates only), 1.3.0 refuses 33. 1.4.0 refuses 2 (a brace sequence with an operand past 2**61), passes 24
    of the 33, and denies 7 others (`CRED-PATH-BASH` or `GH-API-WRITE`). It denies one command 1.3.0 passed: a
    recursive command in a `for` loop, through the rule for a recursive tool rooted at home or above, on the second
    reading. A list bash itself expands past 64 alternatives is still refused,
    and so is a command whose expansions make more than `BRACE_SCAN_BUDGET` characters of words in all (the second
    reading quote-removes and judges each). `brace_expand`, which Glob, Grep and Serena patterns use, is unchanged.
  - **Bounded cost.** A command whose `cd` targets make more than `MAX_CD_BASES` (64) directories to resolve
    relative words against, or whose analysis takes more than `ANALYSIS_TIME_BUDGET` (3 s), is refused (exit 2),
    well inside the hook's 10 s timeout, and each reading's nested texts get that reading's own directories.
    Measured as the hook on 2026-11-16: each of 33 adversarial shapes finishes in under 4 s (1.3.0 runs past
    60 s on seven of them), and the census's slowest commands take 0.10-0.26 s (1.3.0: 0.08-0.13 s).
  - **Still open**, by spelling: a substitution that prints part of a command or option word
    (`d$(printf %s o)as id`, `gh api repos/o/r --$(printf %s i)nput f`); a parameter expansion whose operator is
    quoted (`s"${x$':'-"{u,Q}"}" id`); a glob with no literal character as a whole signing-path component
    (`cat ~/.config/*/config`); a substitution, or a parameter with no `:-` default, that makes up a whole path component or follows a lone dot, anywhere but the first component under a home or inside `~/.claude` (`cp hook .git/$(printf %s hoo ks)/post-commit`, `cp x ~/.config/$d/config`, `cat /x/$(printf %s .s sh)/config`, `cat /x/.$d/config`); aliases and functions from the shell's profile; a variable that
    holds `..` or `/`, even in the same command (gap 2: `d=~/.ss; cat ${d}h/config`);
    a program that hands its argument to a shell the guard does not model (gap 1: `script -c`, `flock -c`,
    `npx -c`, `tmux`, `ssh-agent`, a git `!` alias), in which a quoted brace list is no longer refused; and the rules
    of shells other than bash 5.3.
  - `tests/test_claude_agent_guard.py` gains a row for each closed spelling and allowed rows that must stay allowed;
    `tests/test_claude_agent_guard_brace_cap.py` gains `BashWordTest` (the words bash 5.3.9 printed for 29 words, and
    the quoted cases of the cap) and `AnalysisBoundTest` (the two bounds); the self-test runs 66 checks. The Overtoad
    re-runs `bash util/install_claude_agent_guard.bash --apply` from an up-to-date `main` to install it.

- **`juniper-service-core`: a snapshot load or an attach sent while a stopped run's `fit` is still running is
  refused, and a replay session ends with the `REPLAYING` state it belongs to** (the "Lifecycle races beside N-2";
  ruling 23 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`). Both keep
  the stop-then-start refusal's design (ruling 19, "Accept the 409"). After a stop, `load_snapshot`,
  `resume_from_snapshot`, `start_replay`, `restore_for_retrain` and `attach_model` were accepted while the stopped
  run's `fit` still ran, and its thread settled over what they loaded when it ended. They now refuse while that
  thread is alive with its stop pending (HTTP 409 on `POST /v1/snapshots/{id}/restore`, `/resume`, `/retrain` and
  `/replay`, `The stopped run's fit is still running (a stop takes effect at its next event)`), and are accepted once
  it has ended. A replay session survived a `restore`, `resume` or `retrain` load; after a `retrain` or `resume` its
  `stop` reset a run started meanwhile to `STOPPED` without stopping its `fit`, so the next start ran a second `fit`
  beside it. Every load now ends the session once the snapshot has loaded (a replay control after a `restore`,
  `resume` or `retrain` is a 409, `No replay session is active`), and `stop_replay()` resets and relabels only from `REPLAYING`. 0.7.2 has both.
  - The cost: a stopped `fit` that does not end at its next event now holds back every snapshot load and
    `attach_model` as well as every start; a reset does not unblock it.
  - Pinned by `juniper-service-core/tests/test_lifecycle_stop_then_load.py` (13 tests) and
    `test_lifecycle_leftover_replay_session.py` (14 tests): 23 fail without this change, 4 are controls. The three
    after-a-load tests of `test_lifecycle_stop_then_start.py` now assert the load's refusal and enter their state
    through the state machine. `util/ad-hoc/2026-11-25_flood4_s14_r23l_mutation_check.py` runs twenty mutants of
    `manager.py`, each killed by the tests it names, and `util/ad-hoc/2026-11-25_flood4_s14_r23l_probe.py`
    reproduces both races on a tree without the fix.
  - `docs/REFERENCE.md` (0.6.84) describes the refusal, the session's scope and their cost, and keeps both races for
    juniper-service-core 0.7.2 and earlier.
  - Details are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core release,
    0.8.0.

- **`juniper-service-core`: the three WebSocket gaps beside the broadcast drop-and-close are fixed** ("WebSocket gaps
  beside N-4"; ruling 23 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  A broadcast that no socket could be sent (a `datetime`, a lone surrogate, a circular reference) took a seq, closed
  every socket 1011 and broke every resume across it; it is now refused before it takes a seq, closes nothing, and is
  counted (`transport_stats()["unserializable_messages_total"]`) and logged at ERROR without its value, while an
  oversized message with the same value is still delivered as chunks. After its heartbeat's 1011 close, `/ws/control`
  ended with Starlette's `RuntimeError` on a late frame (under uvicorn's `websockets` implementation) or on a command
  still running at the close (under every implementation), and executed a late command it could not acknowledge; it now
  executes and sends nothing after the server's close and drains until the disconnect. A socket a broadcast dropped
  released its connection and per-IP slots at once, so a socket from the same address was admitted past
  `max_connections_per_ip` while it closed; it now keeps both until its handler returns
  (`transport_stats()["dropped_connections"]`), and meanwhile a socket from that address past
  `max_connections_per_ip` is refused 1013 (HTTP 403 under uvicorn).
  - The cost: a reconnect from the address of a dropped socket that would exceed a cap waits until that socket is gone
    (one under both caps is admitted at once); with a client that has stopped reading, as long as the ASGI server
    keeps the connection (29.5 s under uvicorn 0.54.0's `websockets`
    implementation; under its `websockets-sansio` and `wsproto`, still held 180 s after the drop, past uvicorn's own
    keepalive timeout, until the client's connection goes).
  - Pinned by `juniper-service-core/tests/test_websocket_unsendable_late_frame_and_slot.py` (28 tests): 23 fail without
    this change, 5 are controls. `util/ad-hoc/2026-11-25_flood4_s14_r23w_mutants.py` runs 27 mutants, each killed by
    the tests it names, and `util/ad-hoc/2026-11-25_flood4_s14_r23w_probe.py` reproduces all three on a tree without
    the fix in process, and the second and third under real uvicorn.
  - `docs/REFERENCE.md` (0.6.85) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.74) state what is now true.
  - Details are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core release,
    0.8.0.

- **`juniper-service-core`: a task of one round no longer counts toward the next** (ruling 50 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Port cascor's fix now"). `WorkerCoordinator`
  kept every task across rounds, finished, still running or undispatched, and `submit_result` checked neither
  `completed` nor `round_id`. Unless `cancel_round()` ran between two rounds, the result of a task still running when
  the next round began was accepted into that round and could complete it; a late copy of a finished task's result
  was accepted too, could complete the next round with the old value, and cleared its worker's in-flight task of the
  new round in the registry; an abandoned round's undispatched tasks went out first in the next round and counted
  toward it; and
  `pending_tasks_count()` grew by every round's tasks. A new round now drops the previous round's tasks and releases
  each worker that still held an unfinished one (`complete_task(..., success=False)`), and a stale-round task is refused,
  as juniper-cascor's own coordinator has done since its 0.8.0 (released 2026-08-10). Every service-core release from
  0.2.0 to 0.7.2 has the defect; no Juniper consumer imports `juniper_service_core.workers`.
  - Ported afterwards, by ruling 53 (its entry below): `cancel_round()`'s release of the workers that held its tasks
    (juniper-cascor 0.8.0 releases them there too), and `get_next_assignment`'s refusal of a busy worker, which
    juniper-cascor has honored since its 0.6.0 and without which a worker released at a round boundary while still
    computing was handed two tasks of the new round.
  - Pinned by `juniper-service-core/tests/test_coordinator_round_boundary.py` (10 tests): 7 fail without this change, 3
    are controls. `util/ad-hoc/2026-11-30_flood4_s19_r50_mutants.py` runs 6 mutants, one per fixed site, each killed;
    `util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py` reproduces the defect on a tree without the fix.
  - The same change corrects `control_stream._check_handshake_gates`'s docstring (ruling 52): below `--log-level trace`
    uvicorn logs a pre-accept close only as `"WebSocket <path>" 403` (its two `websockets` implementations add
    `connection rejected (403 Forbidden)`), so the close codes "survive in uvicorn's own logging" only at trace, where
    its `MessageLoggerMiddleware` logs the `websocket.close` message with its code and reason.
  - `docs/REFERENCE.md` (0.6.92) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.77) state what is now true. Details
    are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core release, 0.8.0.

- **`juniper-service-core`: a busy worker is refused a second task, and `cancel_round()` releases the workers that held
  its tasks** (ruling 53 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`: the
  two "only make sense together"). `WorkerCoordinator.get_next_assignment` ignored `WorkerRegistry.assign_task`'s
  `False`, so a worker the registry had busy could be handed a second task, which the registry never tracked; it now
  asks the registry first and, on a refusal, leaves the task at the head of the queue, as juniper-cascor has since its
  0.6.0. `cancel_round()` left each worker that still held one of its tasks busy for a task nothing tracked; it now
  releases them with `complete_task(..., success=False)`, as juniper-cascor has since its 0.8.0. Either alone falls
  short: the refusal alone leaves a worker that `cancel_round()` left busy without work, and the release alone lets a
  worker released while it still computes be handed two tasks of the next round. Every service-core release from
  0.2.0 to 0.7.2 lacks both; no Juniper consumer imports `juniper_service_core.workers`.
  - Pinned by `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` (9 tests): 6 fail without
    this change, 3 are controls. Two drive the real `/ws/workers` handler on a scripted socket, and the `cancel_round()`
    one fails with either fix alone. Eleven targeted mutants of the change are each killed by it.
  - `docs/REFERENCE.md` (0.6.96) states what is now true. Details are in `juniper-service-core/CHANGELOG.md`; unreleased,
    first in the next juniper-service-core release, 0.8.0.

- **`juniper-service-core`: `AnomalyDetector` refuses a `duplicate_window` of 1 or 2** (ruling 52 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Refuse window 1 or 2"). Such a
  window could never flag duplicate scores, since the check needs three scores in it; it was accepted silently. It now
  raises `ValueError`; a window of 0 or of 3 or more behaves as before, and so does a negative one, which never flags
  either and which the ruling does not cover. Pinned by
  `juniper-service-core/tests/test_anomaly_detector_window_refusal.py` (9 cases, 2 failing without this change).
  `docs/REFERENCE.md` (0.6.93) says so. Unreleased; first in the next juniper-service-core release, 0.8.0.

## [0.11.5] - 2026-11-13

### Security

- **`[tools]` floors `juniper-observability>=0.4.2` and `juniper-service-core>=0.7.2,<0.8.0` (Overtoad ruling
  2026-11-09).** They were `>=0.4.1` and `>=0.7.1,<0.8.0`. By default pip upgrades a dependency only when the
  installed one no longer satisfies its range, so `pip install -U juniper-ml[tools]` left an environment that held
  0.4.1 and 0.7.1 on them.
  - **juniper-observability 0.4.2** is the security patch in which `configure_sentry` scrubs Sentry transactions as
    well as error events, redacts the request's parsed cookies and filters four more credential headers
    (`notes/releases/RELEASE_NOTES_juniper-observability_v0.4.2.md`).
  - **juniper-service-core 0.7.2**'s one module change rounds `FailedAuthThrottle`'s `Retry-After` up instead of
    truncating it (`notes/releases/RELEASE_NOTES_juniper-service-core_v0.7.2.md`).
  - The extras tables in `README.md` (both), `AGENTS.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md` move with
    the floors, as do `docs/REFERENCE.md`'s two **Current Version** cells (which still read 0.4.1 and 0.7.1), its
    observability `sentry` extra row (0.4.2 requires `sentry-sdk[fastapi]>=2.35.0`, and the row said `>=2.0.0`), its
    service-core **Meta pin** row and `juniper-service-core/README.md`'s pin advice. The compatibility matrix's
    `0.11.x` row moves its `juniper-observability` cell with them, and the paragraph above it names 0.11.5 as the
    release that raises both floors.
    `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`'s "Current truth" for the service-core pin moves too: it still read
    `>=0.2.0,<0.8.0`, the floor before 0.11.1's.
  - The floors reach `pip` users with juniper-ml 0.11.5. The consumers' own floors (juniper-data, juniper-cascor,
    juniper-canopy and juniper-recurrence) move in each one's next release PR, by the same day's ruling; their
    `requirements.lock` files already pin both releases.

### Added

- **The repo `tmp/` convention: no file is written under `/tmp`** (Overtoad directive, 2026-10-26;
  `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`, new). On the Linux host `/tmp` is a
  tmpfs that `systemd-tmpfiles-clean` ages daily (`q /tmp 1777 root root 10d`). It emptied the isolated E2E stack's
  pid files and venv three times in a week, leaving seven live servers killable by the orphan reaper.
  - `util/tmp_path_literal_check.py` (new), gate G-TMP: a tracked script, test or config under `util/`, `scripts/`,
    `tests/`, `conf/`, `.claude/` or a sub-package may hold no more system temp-dir literal lines than
    `conf/tmp_path_literal_baseline.json` (new; 315 files, 453 lines) allows it. It mirrors G-PATH's CLI, exit codes
    and baseline schema; `# tmp-path-literal: allow` exempts a line; `.github/` is out of scope. It runs as the
    `tmp-path-literal` pre-commit hook and as a whole-scope step in ci.yml's Pre-commit job.
  - `util/juniper_repo_tmp.bash` (new) prints the PRIMARY checkout's gitignored `tmp/` for a directory, creating it,
    and exits 1 outside any checkout; sourced, it defines `juniper_repo_primary` and `juniper_repo_tmp`.
  - `tests/test_tmp_path_literal_check.py` and `tests/test_juniper_repo_tmp.py` (new), wired into ci.yml and
    `docs/REFERENCE.md` (234 suites).
  - `.gitignore` ignores the root-anchored `/tmp/`.
  - Records: `util/ad-hoc/2026-10-26_tmp_literal_sweep.py` (the inventory), `util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`
    (wrote the seven reaper guards) and `util/ad-hoc/2026-10-26_session_tmpdir_hook_probe.py` (the SessionStart hook,
    its known answers and its installer).

- **`HARCOT` joins the `notes/` repository tokens (2026-11-10).** juniper-harcot, the private
  equities-analysis repository built on juniper-recurrence, names its notes
  `JUNIPER_<date>_JUNIPER-HARCOT_<phrase>.md`. The token is added everywhere the list is stated:
  `notes/JUNIPER_2026-07-04_JUNIPER-ML_NOTES-FILE-NAMING-CONVENTION.md` (§2, with an assignment
  rule), `AGENTS.md`, `.claude/agents/{planner,auditor}.md`, and
  `prompts/agent_templates/{audit,plan,code-review}.md`.
  Documentation only; no script enforces the token list.

- **The yamaguchi securityfs incident: root cause, remedy, and a host check that would have caught
  it (2026-11-07).** juniper-deploy's `make up` failed on every container with *"Could not check if
  docker-default AppArmor profile was loaded: open /sys/kernel/security/apparmor/profiles: no such
  file or directory"*. The cause is a missing mount, not a missing profile. A root `umount -a`-like
  event on 2026-10-27 at 17:55:25 CDT unmounted everything not in use. The same-day repair restored
  what `systemctl` lists: the snaps and the six unit-file API mounts. PID 1's own securityfs, pstore
  and bpf mounts have no unit file, so nothing listed them and nothing remounted them. dockerd caches
  AppArmor support once, at start, so it kept checking the absent interface. snap-confine has been
  failing every snap since: the legacy k8s snaps, `helm`, and every snapd refresh.
  - `notes/JUNIPER_2026-11-07_JUNIPER-ECOSYSTEM_YAMAGUCHI-SECURITYFS-UNMOUNT-ROOT-CAUSE-ANALYSIS.md`
    holds the causal chain, each link pinned to evidence and to upstream source lines at the host's
    exact versions. It also has the timeline, the blast radius, the rejected hypotheses, the
    unconfirmed actor, and the vetting against the kubeadm install.
  - `notes/JUNIPER_2026-11-07_JUNIPER-ECOSYSTEM_YAMAGUCHI-API-FILESYSTEM-REMOUNT-RUNBOOK.md` is the
    Overtoad's root procedure: no reboot, legacy snap k8s services disabled first (decision D-1), three
    `mount` commands with systemd's options, then validation.
  - `util/host_api_filesystems_check.py` (new) judges `/proc/self/mountinfo` against systemd's
    API-filesystem table and AppArmor's interface. Tests: `tests/test_host_api_filesystems_check.py`,
    25 tests, CI-wired. Its mutation check kills 11 of 11, including "judge only unit-file mounts",
    the repair's own blind spot.
  - `reports/2026-11-07_yamaguchi-securityfs-unmount/` holds the evidence: probe, systemd timelines,
    source pins, the validator's negative control, the deploy suite's main-vs-branch comparison, and
    both mutation logs. The investigation scripts are kept in `util/ad-hoc/2026-11-07_*`.
  - Finding 17 of `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`
    carries an erratum: "repaired without a reboot" was incomplete.

- **Regression tests carried from 28 Cursor fleet drafts (the flood-4 consolidation, Overtoad ruling 2026-11-06), each
  mutation-checked against the code it pins.** In `juniper-service-core/tests/`: the failed-auth tracker drops the
  oldest of its 10,000 source IPs (#2419); an exhausted rate-limit window admits again at its boundary (#2427); a
  worker connection burst refills only up to its cap (#2430); a stuck worker's scores become a duplicate (#2436);
  `/ws/control` refill and handshake edges (#2439); replay continuity at the buffer edge (#2441); an anomaly warning
  still accepts the result (#2443); replay speed, range and paused terminal transitions (#2445); a measured zero
  heartbeat overwrites and the exact timeout is stale (#2447); a request body, a WebSocket frame and a result's
  attachments that exactly fill their caps are admitted (#2451, #2458, #2463); a task at the exact reassignment
  timeout (#2461). In `juniper-ci-tools`: a list-item fence indented three spaces is not a heading (#2425). At the top
  level: a zero score and a zero theta stay measured values (#2413); the `AGENTS.md` date check's three-dot diff,
  whitespace and unset `BASE_SHA` (#2414); which capture decides G-SEC block-all (#2416); a non-object `stats.json`
  (#2429); a failed snapshot save that does not re-fit (#2431); a schema-1 `eval_scalars` block (#2434); the Phase D
  trial drop-in merged onto the live unit (#2421); and four new suites, wired into `ci.yml` and `docs/REFERENCE.md`:
  `tests/test_claude_agent_guard_brace_cap.py` (#2466), `tests/test_per_run_timeout_boundary.py` (#2448),
  `tests/test_host_state_gate_boundaries.py` (#2459) and `tests/test_release_train_exact_caps.py` (#2455).
  - **Fixed before carrying.** #2455's six mypy errors (`list.append(...) or value` lambdas). #2410's wheel test keeps
    its positive half and drops its negative control, whose premise is false: setuptools 81.0.0 and 84.2.1 package a
    `py.typed` they find even undeclared; the same file's older text, which said an undeclared marker misses the
    wheel, is corrected too. The regression job installs `setuptools` and `wheel` for it. #2403's and #2407's launcher
    tests are rewritten against `main` after #2438 and #2468 (the `--` before the prompt, `-v` reporting Claude Code's
    version, remote control on by default), and #2407's mypy error is fixed. #2403's effort test keeps only its
    `--effort 1` half: its `--effort 0` half pinned `--effort auto`, which Claude Code rejects ("Unknown --effort
    value"), so that carrier left the script's default open; the launchers entry under Fixed, below, sets it to
    `max`.
  - **From two docs drafts**, the Test Suite Reference sentences this block owns: #2424's on the `--getglobalstate`
    line in `tests/test_host_state_check.py`'s entry, and #2432's on when `aggregate` falls back from `stats.json`
    in `tests/test_run_suite.py`'s, each without its link to a section only the docs carrier adds.

- **Operator documentation consolidated from the Cursor flood-4 docs drafts** (ml#2409, #2412, #2417, #2418,
  #2422, #2426, #2428, #2432, #2433, #2437, #2442, #2444, #2446, #2449, #2456, #2457, #2460, #2462, #2464 and
  #2465), every claim re-derived from `main`, the sub-package code, PyPI and the Claude Code settings docs:
  `docs/REFERENCE.md` 0.6.64, the developer cheatsheet, the documentation overview, the quick start, and the
  `juniper-config-tools` and `juniper-service-core` READMEs. #2424 makes #2426's claim; only #2426's
  wording is carried. Corrected where a draft had gone stale or was wrong: recurrence 0.8.1 has been on PyPI since
  2026-11-06, so the crossval-500 page gives the fix instead of a wait; an undeclared `py.typed` still reaches a
  wheel (setuptools adds it implicitly), and the 0.1.0 wheel is untyped because the file did not exist yet;
  `juniper-config-tools` joined `[tools]` in juniper-ml 0.6.0, not 0.5.0; juniper-ml#2271 closed unmerged; a fit
  that returns while paused is documented as the defect it is (after resume a start with data is a 409 until stop
  or reset); seven sections that sat in the footer, split a paragraph or had swallowed existing text were moved.
  Also corrected in `main`'s own pages: the first releases with the non-ASCII API-key and Sentry frame-locals
  fixes (`juniper-service-core` 0.7.1 and `juniper-observability` 0.4.1; juniper-data 0.17.0, juniper-cascor
  0.12.0 and juniper-canopy 0.9.0 for their own key compare); `accuracy` (juniper-cascor#731) first ships in
  juniper-cascor 0.13.0; the CR-024 413 for an under-declared `Content-Length` holds only at the ASGI layer; and
  juniper-data's HTTP body limit and the worker binary-frame cap are 10 MiB and 100 MiB.
  From #2452 only the cheatsheet's `--fork-session` example is carried: its forwarded argv now shows the `--` that
  `wake_the_claude.bash` puts before the prompt. Not carried: #2440, the same launcher claim; the rest of #2452's
  launcher page predates #2468, whose own cheatsheet text is current.
- **The Cursor flood-4 disposition record, with its render inputs and provenance scripts (round 1 complete).**
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` records how the 74-PR census was
  disposed of: six carriers (juniper-data#518 and #519, juniper-canopy#797 and #802, juniper-ml#2517 and #2519)
  merged, and all 68 census drafts assigned to them closed, 67 of them carried. It also records each carrier's 2 to
  6 independent validation rounds, the defects found on `main`, the per-PR disposition (§5), the process traps, and
  the Overtoad's rulings 1–7 of 2026-11-08: round 2 takes 48 drafts; the launcher's effort default becomes `max`, and
  an explicit `auto` will send no `--effort` flag; three of the four open defect rows in §4 get their own fixes
  now; and juniper-ml#2271's one setting moved to user settings, with its branch deleted. Later rulings decide that
  the agent guard's brace cap is to fail closed, that the gitleaks fix is to be ported to the seven other
  repositories that run the action, and that four more defects found while the first fixes were built are to be
  fixed, each in its own PR; none of these had landed when this record merged. Since then the brace-cap change and the
  two `juniper-service-core` fixes among those four (the broadcast-drop and stop-then-start entries under Fixed, below)
  have landed in this repository. §5's six manifests and render config are archived under
  `reports/2026-11-08_flood4-disposition/`, from which §5 re-rendered byte for byte (the renderer also reads each
  PR's live state). The arc's 160 `util/ad-hoc/2026-11-07_flood4_*` and `2026-11-08_flood4_*` scripts, from the
  nine of its worktrees that held them, are kept as provenance. Before upload they were made to pass gates G-TMP
  and G-PATH and the secret scan, 21 of 28 predicted CodeQL alerts were fixed (the other 7 are pydantic fields the
  prescreen misreads), and 29 probes gained provenance fields; nothing they compute changed. Round 1's closing
  handoff and its successor are archived under `prompts/thread-handoff_automated-prompts/`.

### Changed

- **Fixed temp paths instead of the system temp dir** (the 2026-10-26 repo `tmp/` rule).
  - `scripts/wake_the_claude.bash` exports `TMPDIR` / `TMP` / `TEMP` (the starting Juniper repo's primary `tmp/`, else
    juniper-ml's) and `CLAUDE_CODE_TMPDIR` (juniper-ml's, as `~/.claude/settings.json` sets it), and refuses to launch
    when no `tmp/` can be made. It also exports `GIT_CEILING_DIRECTORIES` at the `tmp/` dirs, so git run under a
    `TMPDIR` inside a checkout does not find the enclosing checkout; the SessionStart hook in
    `util/ad-hoc/2026-10-26_session_tmpdir_hook_probe.py` writes the same list (6 of 6 known answers pass).
  - Five tests that build a "not a git repository" fixture set `GIT_CEILING_DIRECTORIES` in their subprocess env
    (`tests/test_configure_commit_signing.py`, `tests/test_predict_merge.py`, `tests/test_prompt_discovery.py`); no
    assertion changed.
  - `juniper-check-doc-links` gets `--exclude tmp` in the pre-commit hook, `ci.yml`, `docs-full-check.yml` (both
    invocations), `AGENTS.md` and the cheatsheet: it walks the tree, so scratch markdown under `tmp/` failed it locally.
  - `util/isolated_stack.bash` defaults its run dir to the FIXED `tmp/juniper-e2e` of the juniper-ml primary checkout,
    never derived from `TMPDIR`; `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` follows it.
  - `util/experiment_stack.bash` falls back to juniper-ml's primary `tmp/juniper-experiments` for its lock root when
    `XDG_RUNTIME_DIR` is unset.
  - `util/host_state_probe.bash`, `util/headless_signing_preflight.bash` and `util/ad-hoc/watch_fable5_availability.bash`
    make their scratch dir under `TMPDIR`, else the checkout's `tmp/` (no `git`), and
    `tests/test_headless_signing_preflight.py`'s socket dir no longer uses `/tmp`.
  - `AGENTS.md` gains a resident hazard and § Temporary files, and drops § Script placement's "/tmp as a scratch
    workspace" exception. § Requirements (JR-ID) moved to `docs/REFERENCE.md` to pay for them (25930 -> 25991 chars).
  - The operative procedures that wrote under `/tmp` now use `tmp/`: the PyPI publish, worktree cleanup, YubiKey
    key-to-card and Docker Hub secret procedures, the SOPS guide (the new age key goes beside the old one), the
    isolated-stack checklist, the release-train runbook, `docs/REFERENCE.md`, the developer cheatsheet and the
    Template Agent's standing rule.

- **The Overtoad's 2026-10-26 rulings on `tmp/`**, quoted in section 1 of
  `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`: the doc-link checker and local Docker
  builds ignore `tmp/`; pytest does not; a counting script chooses its scope deliberately (the Overtoad's revision, later
  the same day); full-tree repo copies and log copies may live there; and a work arc's `tmp/` file is kept until four
  conjunctive conditions hold (that doc's section 6).
  - `--exclude tmp` reaches the remaining doc-link checker invocations: two more cheatsheet rows, `docs/REFERENCE.md`'s
    Docs Full Check summary and `juniper-doc-tools/README.md` (CLI and library examples). The `--version` smoke steps
    walk nothing. `--exclude` matches any path component, so a nested `juniper-*/tmp/` is covered too (measured).
  - pytest: no `norecursedirs`, `--ignore` or `collect_ignore` names `tmp` at the root, in the six sub-packages or in
    the three `conftest.py` files, so nothing changed; `testpaths` keeps a bare `pytest` in `tests/`.
  - Docker: juniper-ml has no build context (no Dockerfile, Containerfile, compose file or `.dockerignore`, the
    sub-packages included).
  - The Overtoad's revised search ruling: a script that counts matches with `grep` or `find` searches the repo with its
    `tmp/` excluded, or `tmp/` alone, and both only for a stated edge case; existing counting scripts are to be
    modified to make that choice explicit, not left to `.gitignore` or a tool's defaults. The convention doc's new
    section 11 documents the juniper-ml counting sites still owed that change (ten rows, twelve files), as the Overtoad
    asked; none of them is modified here. The ten sibling repos report theirs in their own PRs.
  - `util/ad-hoc/2026-10-26_tmp_literal_sweep.py` (0.3.0) makes the choice: by default the repo with `tmp/` excluded by
    the explicit root-anchored glob `!tmp/**` (not by ripgrep's `.gitignore` handling), and with `--tmp-only` the
    `tmp/` alone, its own ignore files disregarded, reported as a `scratch` class.
  - `AGENTS.md` § Temporary files gains the rulings and drops the "tree walkers must skip `tmp/`" bullet they
    supersede (26390 -> 27404 of 28000 chars). The convention doc gains them in sections 1, 4.7, 4.8 (new), 6, 9, 10
    and 11 (new), and the Template Agent's standing rules gain `repo_tmp_rulings`.

- **`-v` reports Claude Code's version in both launchers, `claudey` takes a prompt file, and the default interactive
  session turns on remote control (Overtoad rulings, 2026-11-06).** In `scripts/wake_the_claude.bash` (now 1.1.0), `-v`
  joins `-V`, `--version` and `--claude-version`, as `claude -v` does; it printed the script's own version, which
  `--script-version` alone now prints. `claudey` (`scripts/claude_interactive.bash`, now 0.2.0) runs `wake_the_claude.bash
  --version` for all four, so they print Claude Code's version too; `-v` and `--version` printed claudey's,
  which `--script-version` now prints. `claudey` forwards a prompt file, `--file` / `-f` / `--file-name` and `--path` /
  `-l` / `--file-path` (or `CLAUDE_PROMPT_FILE` / `CLAUDE_PROMPT_PATH`), and then sends no default prompt:
  `wake_the_claude.bash` prefers `--prompt` to a prompt file, so the default would have discarded the file. A prompt
  together with a prompt file exits 1 for the same reason. `scripts/default_interactive_session_claude_code.bash` sends
  a bare `--remote-control`, as `claudey` does. `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` describes all three, and no
  longer says `claude` is invoked with an unquoted parameter array: both the interactive and the `nohup` call quote it.
  Found in review:
  - `claudey` exits with `wake_the_claude.bash`'s status. It always exited 0, so a prompt file that
    `wake_the_claude.bash` refused ended in "Closed …" and success.
  - It refuses an empty `--file` / `--path` value and an empty word. An empty word ended its parsing, and the words
    after it were dropped, so `-f "${UNSET}"` or `-w '' --file f` launched with the default prompt. `-w ''` is now a
    bare `-w`.
  - `wake_the_claude.bash` prints its errors on stderr as well as in the debug log: a version flag with no `claude`
    on `PATH` or no version printed, a prompt file that never resolves, and any flag it refuses. With `WTC_DEBUG=1`
    each was a bare exit 1 or the usage text alone.
  - `claudey`'s usage text names its own script instead of `wake_the_claude.bash`, lists `-h`, and shows a prompt
    and a prompt file as alternatives. An empty word is reported as "(an empty word)". `claudey -v` prints no debug
    log unless `WTC_DEBUG` asks for one.

### Fixed

- **The pre-commit doc-link hook skips the repo's gitignored `tmp/`.** The hook runs
  `juniper-check-doc-links` with `pass_filenames: false`, so the checker walks the whole checkout, `tmp/`
  included, and scratch copies of notes kept there failed it. It reads `.txt` as well as markdown, so even
  captured logs there can fail it. On 2026-11-08 the primary checkout failed with 2,424 broken-link lines,
  every one under `tmp/`. With `--exclude tmp` it passes: 2,365 files scanned, every link valid. This
  implements the 2026-10-26 Overtoad ruling for the
  hook only. The hunk is byte-identical to juniper-ml#2360's, which has since merged (2026-11-12 UTC) and carries
  the CI and documented invocations. `--exclude` matches a whole path component, so only directories named
  exactly `tmp` are skipped; no tracked file lives in one.
  `util/ad-hoc/2026-11-08_doc_links_tmp_exclusion_check.py` reads the hook's arguments from
  `.pre-commit-config.yaml` and checks a fixture tree in four cases: a broken link under `tmp/` is skipped;
  without the flag it fails; a broken link in `notes/` or in `tmp-archive/` still fails.

- **`juniper-service-core`: a `resume_ok` on `/ws/training` now means the client missed nothing up to the moment
  its socket goes live.** The defect is the juniper-service-core `resume_ok` row of the defect table in
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, ruled "Fix now" by the Overtoad on
  2026-11-08. A broadcast made with no socket active is now sequenced and buffered. One that lands while the
  replay is being sent reaches the client before its socket goes live, through the new keyword-only
  `promote_to_active(..., replayed_through=...)`. A resume that cannot stay continuous after `resume_ok` is closed
  1011 `Resume replay incomplete` instead of being left with a hole.
  - Unreleased. The new API makes the next juniper-service-core release a minor (0.8.0), and `[tools]` caps
    `juniper-service-core<0.8.0`, so that cap has to rise when 0.8.0 ships. The current releases of
    juniper-canopy, juniper-cascor, juniper-data (`[api]`) and juniper-recurrence cap it below 0.8.0 too, so
    `[servers]`, `[recurrence]` and `[all]` stay on 0.7.x until they raise theirs.
  - `docs/REFERENCE.md` (0.6.66) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.66) describe the fixed
    behavior. `util/ad-hoc/2026-11-08_service_core_resume_continuity_mutation_check.py` is the mutation check
    (25/25 arms).
  - juniper-cascor's own copies of the manager and handler carry both defects and are not changed. Details are in
    `juniper-service-core/CHANGELOG.md`.

- **The yamaguchi securityfs incident: remediated, recorded, and two defects in its validator fixed.**
  The Overtoad ran the remount runbook on 2026-11-08, and the three filesystems have been mounted since
  08:28:29Z. The validator passes, all seven juniper containers run confined by `docker-default`, and
  juniper-deploy's suite has no failures (409 passed, where 17 had failed). The record is §14 of
  `notes/JUNIPER_2026-11-07_JUNIPER-ECOSYSTEM_YAMAGUCHI-SECURITYFS-UNMOUNT-ROOT-CAUSE-ANALYSIS.md`.
  - **The validator accepted an empty baseline.** Step 4 compared the host against an empty file and
    listed 22 `UNEXPECTED` differences where nothing unexpected had changed.
    `util/ad-hoc/2026-11-07_securityfs_remount_validate.bash` now refuses a baseline that is not a
    fingerprint (exit 2, before any check runs), fails closed, and has a `check` mode. Its first
    version passed the probe's report, because bash abandons a function on an empty
    associative-array key; the key check now runs in `awk`.
    `util/ad-hoc/2026-11-08_remount_validate_baseline_gate_check.py` runs 14 cases and 10 seeded
    defects: all cases pass, and every defect is caught.
  - **The analysis is corrected.** systemd never gives an API mount point a unit, mounted or not
    (`src/core/mount.c`, `mount_setup_unit()`). The analysis had said the units are garbage-collected
    once unmounted. `util/ad-hoc/2026-11-08_api_mount_units_check.bash` tests the correction live. The
    conclusion stands.
  - **Runbook step 1** sets `J`, stops when the scripts are missing, and runs the probe only after a
    good capture. Step 4 names a fallback baseline.
  - The evidence, from the Overtoad's terminal output to the after-probe, is in
    `reports/2026-11-07_yamaguchi-securityfs-unmount/`.

- **`util/fleet_triage/predict_merge.py` triages a PR whose head exists only as `origin/<branch>` from a shallow
  checkout, and refuses a history that a shallow checkout cannot show.**
  - **The cause.** The scratch was `git clone --shared <checkout>`, which writes the alternate only for a local
    clone, and git turns local mode off for a shallow source. juniper-ml's primary checkout has been shallow since
    at least 2026-09-10 (a stray `.git/shallow` entry from 09-07). The clone was therefore a pack transfer that
    carried only objects reachable from the checkout's local branches and tags. Every fleet PR's head failed
    `update-ref` ("nonexistent object"): 44 of 45 open PRs came back `ERROR` on 2026-11-04, and 56 of 57 on
    2026-11-06.
  - **The fix.** The scratch is now `git init`, matched to the checkout's object format, plus an
    `objects/info/alternates` entry naming the checkout's object store.
  - **Four more defects, found by review of the fix, also fixed:**
    - The scratch takes the source's `.git/shallow`. A merge or ancestor check that fails for any reason other than a
      conflict is now an error, and so is a behind branch whose merge did not take `main`. A history cut above the
      merge base had come back mergeable, unmerged.
    - No filter driver runs in the scratch (`* -filter`), so `filter.lfs.required` configured without git-lfs
      installed no longer breaks it.
    - A binary file in a PR no longer raises `UnicodeDecodeError` mid-batch.
    - An inherited `GIT_DIR` no longer re-initializes the source.
  - **Docs.** `docs/REFERENCE.md` describes the new scratch. `.claude/agents/fleet-supervisor.md` drops three wrong
    claims:
    - the rulesets' strict up-to-date policy is off: it is on in juniper-ml, juniper-data and juniper-canopy;
    - CI never runs on the merge result: a PR's CI runs on `refs/pull/N/merge`;
    - a BEHIND branch is fixed by a rebase: GitHub's update-branch is the fix.

- **The agent guard expands brace sequences as bash does, fails closed on a brace expansion past its cap, and denies
  the git and GnuPG prefixes that sign (`util/claude_agent_guard.py` 1.3.0).**
  - **Brace cap: "Fail closed"** (Overtoad ruling, 2026-11-08). The guard expands at most `MAX_BRACE_ALTERNATIVES` (64)
    alternatives. A word that needed more was judged on its first 64, so a `.ssh` or `.gnupg` spelled in alternative
    65 passed the credential check. Such a word now raises `MalformedInput` and the hook exits 2, for a Bash word, a
    range, a product of groups, a Glob or Grep pattern and a Serena include glob alike. A list is counted part by
    part, so at most one part past the cap is taken in (a nested part adds at most 64 words), and a range is sized
    arithmetically, so `{1..1000000}` is refused without being expanded. `for i in {1..100}` is refused too;
    `$(seq 1 100)` is not.
  - **Brace sequences** (Overtoad ruling "Carry in ml-code", 2026-11-09). bash 4 and later expand `{x..y..incr}`, which
    the guard left as written, so `cat ~/.{r..t..1}sh/config` read `~/.ssh/config` and passed the credential check;
    `{s..s..1}udo` and `gpg{2..2..1}` hid `sudo` and `gpg2` the same way. The guard now follows bash 5.3's brace code
    for sequences and the lists around them: a step of either sign, a step of 0, a step past the range, `+` signs, zero
    padding (`{01..03}`, which it had expanded as `1 2 3`), a `}` met before the first separator kept as text, and no
    rescan of the words one expansion made. It refuses (exit 2) what it does not model: a sequence group with a brace
    inside it, which bash 5.2 and 5.3 expand differently; a letter sequence that makes a backslash or a backtick, which
    bash 5.3 reads as an escape (it makes `.ssYh .ssh .ss_h` of `.ss{Y..a..3}h`) or a command substitution; and an
    operand past 2**61. Checked word by word against bash 5.3.9 (173 fixed words, 2,000 generated ones):
    `util/ad-hoc/2026-11-08_flood4r2_ml_code_brace_sequence_probe.py`.
  - **The brace scan is one pass, with a budget.** bash finds the `}` of each `{` by scanning to the end of the
    word, which costs the square of the word's length when most groups never close. Ported as written, that took
    the hook 7.7 s on a 25.8 KB `python3 -c` word of `{name}` placeholders (0.12 s on `main`, same run), and the
    hook's timeout is 10 s. `_brace_closes` now answers every `{` of a word in one pass from the right, and the same
    word takes 0.08 s. A list part is scanned again when it is expanded, so `BRACE_SCAN_BUDGET` (2,000,000
    characters per expansion) bounds the sum: a word that needs more is refused (exit 2), never passed unexamined.
    Of the 40,942 Bash commands in the newest 200 session transcripts, the longest is 35,859 characters, and no
    expansion among them scans more than 24,126, 1.2% of the budget.
    `util/ad-hoc/2026-11-11_flood4r2_ml-code-r3_equivalence.py` compares the new scan with the ported one on 3.8
    million words: the same words in the same order, or the same refusal, on every one.
  - **What the brace expansion still does not see.** It reads each word after quote removal, so it cannot tell a
    quoted or escaped brace from a bare one. That judges words bash does not make, and it can also leave a word
    that bash does make unjudged, in three ways:
    - an escaped `}` ends a brace list here that bash keeps open, and a quoted `$` hides a group that bash expands;
    - bash's `{}` rule is not modeled (a `{` followed at once by `}` at the start of a word, of a list part or of
      the text after a group opens nothing);
    - bash steps over the body of a `$(...)` and of backticks, which the scan reads as text.
  - **Known open bypasses.** Three spellings are known to reach `~/.ssh` or `~/.gnupg` and pass, on `main` as
    well, and they stay open: `cat ~/.ss{h,b\}c}/config` (the escape gap: the Overtoad has ruled that a quote- and
    escape-aware expansion follows in its own PR); and, behind an `X/..` hop, an unbalanced `{` inside a command
    substitution in a brace list (`~/X/../.ss{h,$(:{)}/config`) and an empty substitution or parameter spliced into
    the name (`~/X/../.ss$(:)h/config`). The Overtoad has ruled that the same PR fixes those two. The guard's docstring lists all
    three (gap 12), and `util/ad-hoc/2026-11-11_flood4r2_ml-code-r3_pins_vs_bash.py` shows that each still passes.
  - **GnuPG** (juniper-ml#2493): a long option counts from two letters, not four. GnuPG 2.4.8 runs `--cl` as
    clear-sign, `--ls` as lsign-key and `--det` as detach-sign, and rejects every one-letter prefix of a denied
    option as ambiguous, so one letter stays allowed. juniper-ml#2485's floor pins are rewritten into
    `tests/test_claude_agent_guard.py`: as submitted they asserted that `gpg --cle` is allowed.
  - **git** (juniper-ml#2502, juniper-ml#2508): a prefix git runs as a signing option is denied. `--g` is
    `--gpg-sign` on `commit`, `merge`, `rebase`, `am`, `pull` and `commit-tree`; `git tag --si` and `--lo` are
    `--sign` and `--local-user`; `git push --si`, `--sign=true` and `--si=if-asked` request a signed push.
    `--no-gpg-sign`, `--signoff` and the ambiguous `git tag --s`, `git tag --l` and `git push --s` stay allowed.
    One matcher, `_git_long_abbrev`, serves all three subcommand families.
  - Every git and GnuPG claim was re-derived on this host's git 2.53.0 and GnuPG 2.4.8, with a recording
    `gpg.program` stub for git and an empty GnuPG homedir with no agent for gpg, so no keyring, agent or smartcard
    was reachable: `util/ad-hoc/2026-11-08_flood4r2_ml_code_git_gpg_probe.py`.
  - The Overtoad re-runs `bash util/install_claude_agent_guard.bash --apply` from an up-to-date `main` to install it.

- **The launchers: `max` is the effort default again, `auto` sends no `--effort`, and two prompt-file holes are
  closed.**
  - **Effort** (Overtoad ruling, 2026-11-08). juniper-ml#2396 had made `scripts/wake_the_claude.bash`'s
    `EFFORT_DEFAULT` `auto`, which Claude Code answers with "Unknown --effort value 'auto'" and ignores.
    `--effort 0` now sends `--effort max`, and `--effort auto` (any alias, any case) sends no `--effort` flag, so
    Claude Code uses its own default. `scripts/claude_interactive.bash` already defaulted to `max` and forwards
    `-e auto` unchanged, so its effort handling needed no change.
  - **A later unresolved prompt file does not send the earlier one** (juniper-ml#2505). `--file good.md --file
    missing.md` and `--path good.md --path emptydir` exited 0 and sent `good.md`; they now exit 1 without launching.
  - **An exported empty `CLAUDE_PROMPT_FILE` or `CLAUDE_PROMPT_PATH` is refused** (juniper-ml#2504), as `--file ''`
    already was. It launched with the default prompt.

- **`util/fleet_triage/predict_merge.py` drops an inherited `GIT_SHALLOW_FILE` and `GIT_GRAFT_FILE`**
  (juniper-ml#2513). A shallow file naming the branch tip turned a merely-behind branch into an error ("refusing to
  merge unrelated histories"), and a graft reparenting the tip onto `main` reported `MERGE-CLEAN`. Its docstring now
  describes the scratch repository and its error rules (juniper-ml#2494's docstring hunk).

- **Tests.** Five new suites, 239 in CI's regression list: `tests/test_claude_agent_guard_git_sign_abbrev.py`,
  `tests/test_claude_agent_guard_push_signed_abbrev.py`, `tests/test_prompt_file_later_flag.py`,
  `tests/test_claudey_empty_prompt_file_env.py` and `tests/test_predict_merge_inherited_git_env.py`.
  `tests/test_claude_agent_guard_brace_cap.py` is inverted under the ruling and extended to `.gnupg`, 10,000 and
  100,000 alternatives, products, ranges and the hook's exit 2. Its `BraceSequenceTest` pins the words bash 5.3.9
  makes of 35 sequence words, the stepped-sequence denies and the refusals. Its `BraceScanTest` checks the one-pass
  scan against a scan from each brace on every word of up to 7 characters over `{ } , . a`, and pins the budget:
  the exact character at which a word is refused, a list part charged again, a word with no brace never charged,
  and the hook's exit 2. `tests/test_claude_agent_guard.py` gains stepped-sequence rows in its credential,
  privilege and GnuPG tables, and the self-test seven checks (50 to 57). `tests/test_wake_the_claude.py` pins both
  effort behaviors. `util/ad-hoc/2026-11-11_flood4r2_ml-code-r3_mutants.py` runs the carrier's tests against
  `main`'s four code files, where they fail, and applies 72 one-line mutants to a copy of the tree: 70 are killed,
  and the two that survive are equivalent (the list is round 2's 36, a validator's 22 and 14 on the scan and its
  budget).

- **`juniper-service-core`: a `fit` that returns while the run is paused settles `COMPLETED` instead
  of wedging the lifecycle, and the training thread settles only a run it still owns** (the
  "paused-fit wedge" in §4 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`;
  Overtoad ruling "Fix now", 2026-11-08). The training thread called `mark_completed()`, which refuses
  `PAUSED`, and ignored the refusal. The machine stayed `PAUSED` with no thread behind it; after a
  resume it read `STARTED`, and every start with data was a 409 until a stop or reset. The thread now
  releases the pause before it records the completion, and the state machine is unchanged. Every
  settle is also guarded by `self._thread is threading.current_thread()`, so a stopped run's `fit`
  that outlives a following start no longer completes or fails the newer run when it ends. The overlap
  itself remains: that `fit` still runs to its end, and its events still reach the shared sink. The
  pause release on a paused completion or failure also wakes such a `fit` if it is waiting at the
  shared pause gate, and a start is then accepted beside it. The Overtoad has ruled that this race gets
  its own fix, in its own PR (§8, ruling 11 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`); that fix is the
  stop-then-start entry below, with which such a start is refused while the stopped `fit` still runs.
  - Pinned by `juniper-service-core/tests/test_lifecycle_paused_fit_return.py` (11 tests).
    `util/ad-hoc/2026-11-08_paused_fit_wedge_mutation_check.py` runs nine mutants of `manager.py`;
    each is killed by that file and by no other test. `util/ad-hoc/2026-11-08_paused_fit_wedge_doc_stamps.py`
    re-derives the four doc stamps below from `main`'s values, for a rebase.
  - `docs/REFERENCE.md` 0.6.65, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` 1.0.65, `docs/QUICK_START.md`
    0.3.45 and `docs/DOCUMENTATION_OVERVIEW.md` 0.2.57 describe the fixed behavior and keep the old one
    for juniper-service-core 0.7.2 and earlier, which still have it.
  - Details are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the juniper-service-core
    release after 0.7.2.

- **`juniper-service-core`: a `/ws/training` socket whose broadcast send fails or times out is closed 1011
  instead of being left open on a stream nothing is sent to** (Overtoad ruling 11 in §8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`). `broadcast` dropped such a socket
  from the fan-out without closing it, so the client kept answering heartbeats, was never told it was missing
  frames, and held a socket that its released per-IP slot no longer counted. It is now closed **1011**
  `Broadcast send failed or timed out`, as juniper-cascor's copy closes it (F-CASCOR-004), and after any
  server-side close the receive loop drains until the disconnect instead of raising Starlette's `RuntimeError`
  on a late frame.
  - Known limit, not changed here. The drop still releases the socket's connection and per-IP slots at once,
    before the socket is gone, and `endpoint_counts()` counts the socket until its handler returns. So while
    the close is in progress, a new socket from the same address can be admitted past
    `max_connections_per_ip`. Under real uvicorn, for a client that had stopped reading, that lasted 29.5 to
    29.9 s with the default `websockets` implementation and more than the 45 s observed with `wsproto`.
  - It is also a change for a service's own handler on a socket it registered with `connect()`: the manager
    now closes that socket, and the handler must then drain with `receive()`.
  - Unreleased; first in the next juniper-service-core release, 0.8.0.
  - `docs/REFERENCE.md` (0.6.67) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.67) describe the fixed
    behavior and its limits. `util/ad-hoc/2026-11-11_flood4r2_n4-r2_mutation_check.py` is the mutation check
    (38 of 41 arms killed; it records the three survivors and why),
    `util/ad-hoc/2026-11-09_flood4r2_n4_probe_broadcast_drop.py` re-derives the defect on a given tree, and
    `util/ad-hoc/2026-11-11_flood4r2_n4-r2_uvicorn_probe.py` measures it under real uvicorn.
  - Details, and the other known limits, are in `juniper-service-core/CHANGELOG.md` (Changed and Fixed).

- **`juniper-service-core`: a start sent while a stopped run's `fit` is still running is refused, so that
  `fit` sees its stop** (the stop-then-start race; §8, ruling 11 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Fix all four now", which names
  the defect and no mechanism). The Overtoad's ruling of 2026-11-12 accepts the refusal (that record's next
  update adds it to its §8). A stop is seen at `fit`'s next event, and `start_training` cleared it, so a
  start sent before then canceled the stop: the stopped run's `fit` ran on beside the new run, on the same
  model, its events landed in the new run's monitor, and the pause releases juniper-ml#2531 added woke it if
  it was waiting at the shared pause gate, after which a start was accepted beside it. juniper-ml#2531 fenced
  only the settle. `start_training` now refuses (HTTP 409,
  `Training cannot be started: The stopped run's fit is still running (a stop takes effect at its next event)`)
  while the previous training thread is alive with the stop pending, before it touches anything (over HTTP the
  route has already merged the request's `params` and `epochs` into the parameter store); the stop stays set,
  that `fit` unwinds at its next event, and the start is accepted once its thread has ended. Every release that
  ships the manager, 0.2.0 through 0.7.2, accepts that start.
  - The cost: a `fit` that does not end at its next event (it emits none, it hangs, or its model catches the
    interrupt and carries on) holds every start back until it returns or raises; a reset does not unblock it,
    and the status reads `STOPPED` meanwhile. Not covered: a `fit` driven by a direct `run()`, and a run that
    a leftover replay session's `stop` reset. Known and not fixed: after a stop, a snapshot load is still
    accepted while the stopped `fit` runs, and that `fit`'s thread then settles over the loaded state.
  - Pinned by `juniper-service-core/tests/test_lifecycle_stop_then_start.py` (13 tests; 11 fail without the
    refusal, 2 are controls). Five tests of `test_lifecycle_paused_fit_return.py` now clear the stop before
    their start, rebuilding the interleaving the refusal prevents, and still pin the ownership guard.
    `util/ad-hoc/2026-11-09_flood4r2_n2_mutation_check.py` runs twelve mutants of `manager.py`, each killed;
    `util/ad-hoc/2026-11-09_flood4r2_n2_race_probe.py` reproduces the race on a tree without the fix,
    `util/ad-hoc/2026-11-09_flood4r2_n2_release_census.py` reads every release tag's `start_training`, and
    `util/ad-hoc/2026-11-11_flood4r2_n2-r2_inactive_while_fit_runs_probe.py` shows the cost and what the
    check does not cover.
  - `docs/REFERENCE.md` (0.6.69) and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.68) describe the refusal
    and its cost, and keep the overlap for juniper-service-core 0.7.2 and earlier, which still have it.
  - Details are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core
    release, 0.8.0.

- **The orphan reaper protected the isolated stack only when its own `TMPDIR` matched the stack's.**
  `util/reap_pytest_orphans.bash` derived the stack's protected run dir from `${TMPDIR:-/tmp}`, so a stack launched under
  one `TMPDIR` and reaped under another had no pid-file protection, and every session sets `TMPDIR` now. It protects the
  FIXED default (`util/juniper_repo_tmp.bash`), resolved after the arguments are parsed, plus, read-only, the legacy
  `/tmp/juniper-e2e` and `${TMPDIR}/juniper-e2e` that older checkouts' stacks may still use. It exits 1, reaping nothing,
  when it cannot resolve the default. `tests/test_reap_pytest_orphans.py` gains 8 tests and redirects the legacy roots.

## [0.11.4] - 2026-11-06

### Changed

- **`[recurrence]` now floors `juniper-recurrence>=0.8.1`** (`<0.9.0`), the release that floors
  `juniper-model-core[crossval]>=0.3.0,<0.4.0` (juniper-recurrence#229). The pin was
  `juniper-recurrence>=0.8.0,<0.9.0`. The Overtoad approved the raise on 2026-11-06, with a 0.11.4 cut to carry it.
  - **Why.** recurrence 0.8.0's `_folds.build_folds` passes `groups=` to `walk_forward_folds` on every
    `POST /v1/crossval`, and `groups=` first shipped in juniper-model-core 0.3.0. 0.8.0 declared
    `juniper-model-core>=0.2.0`, so an environment holding model-core 0.2.0 passed `pip check` while every
    crossval request answered 500 (W0.1's bench on 2026-11-04: 4 of 41 failed). 0.8.1 is 0.8.0 with that floor
    fixed, on PyPI since 2026-11-06.
  - **Who it reaches.** A fresh install already resolves 0.8.1, the newest release under `<0.9.0`. An environment
    that already holds 0.8.0 keeps it under `pip install -U juniper-ml[recurrence]`, which upgrades a dependency
    only when its requirement forces it; this floor forces it.
  - **Pre-flighted against real PyPI** on 2026-11-06 with
    `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`: `[recurrence]` resolves in 32 packages and
    `[all]` in 95 on Python 3.12, 3.13 and 3.14, each to juniper-recurrence 0.8.1, juniper-recurrence-model 0.6.0,
    juniper-recurrence-client 0.3.1 and juniper-model-core 0.3.2.
  - The model pin `juniper-recurrence-model>=0.6.0,<0.7.0` and the client pin `juniper-recurrence-client>=0.3.0,<0.4.0`
    stay: 0.8.1's `requires_dist` asks for the same model range, and no client contract changed. Applied by
    `util/ad-hoc/2026-11-06_raise_recurrence_floor_0_8_1.py`, which asserts each site's exact text and requires
    exactly one match apiece.

- **`claudey` starts with a worktree and remote control by default, `--remote-control` never takes a value, and in
  `scripts/wake_the_claude.bash` `--version` is Claude Code's version and `-u` fails (Overtoad rulings, 2026-11-04).**
  `claude_interactive.bash` sends a bare `--worktree`, so Claude Code names the worktree unless `-w <name>` names one,
  and a bare `--remote-control`. `--no-worktree` and `--no-remote-control` turn them off, as `CLAUDE_WORKTREE=1` and
  `CLAUDE_REMOTE_CONTROL=1` do. Both had been opt-in since juniper-ml#2396. `wake_the_claude.bash` now refuses a word
  after `--remote-control` instead of forwarding it as the session's name, which juniper-ml#2405 had restored; `0` and
  `1` still turn it on and off. `--version` matched both the Claude Code version pattern and the script's, and Claude
  Code's, checked first, won. It is now Claude Code's alone, with `-V` and `--claude-version`; the script's version is
  `-v` / `--script-version`. `-u` prints the usage text and exits 1, as its comment always said; after juniper-ml#2396
  it exited 0. `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`'s launcher table now describes claudey's own defaults: it
  described `default_interactive_session_claude_code.bash`'s.
- **`agents-md-touch-up.yml` pins `actions/checkout` to a commit SHA (Overtoad ruling 2026-11-03).** It checked out with
  the `v7.0.1` tag, the only tag-only `actions/checkout` in `.github/workflows/`. It now uses
  `3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1`, the commit that tag resolves to and the pin every other
  workflow here uses, so behavior is unchanged. A census of the nine Juniper repositories' `main` on 2026-11-01 found
  249 `actions/checkout` uses, 242 pinned to that SHA; the seven tag-only ones were this workflow's copies, one per
  repository. juniper-data#503 pinned juniper-data's, and this change is one of the seven that pin the rest.
- **The release-train ceremony's archive cap rises from 125,000 B to 1,000,000 B** (Overtoad ruling 2026-10-26, on the
  runner-side measurement that the 2026-10-18 ruling called for; a follow-up to juniper-ml#2227).
  `util/release_train/ceremony.py`'s `ARCHIVE_B64_MAX_DEFAULT` bounds a release-notes archive's base64, because the
  archive travels inside one `createCommitOnBranch` request. The old figure was measured from turing, and was that
  host's weak link.
  - **The measurement.** From a GitHub-hosted runner (Actions run 40410086979), GitHub accepted every GraphQL request
    body from 100,000 B to 16,777,216 B, padded in a comment or in a variable, the slowest in 3.29 s. From the Linux
    host it accepted every body up to 8,388,608 B. The instrument is `util/ad-hoc/2026-10-26_graphql_body_cap_probe.py`
    (new), and the evidence is in `reports/2026-10-26_graphql-body-cap-probe/` (new). The runner run came from a
    throwaway draft PR (juniper-ml#2361) against a throwaway base, closed unmerged, with both branches deleted.
  - **Why it matters.** juniper-ml 0.11.0's archive, at 122,032 B, came within 7 KB of the old cap, and
    juniper-canopy 0.9.0's 103 KB notes had to be condensed. `JUNIPER_RELEASE_TRAIN_ARCHIVE_B64_MAX` still
    overrides the default.
  - **Tests.** `tests/test_release_train_ceremony.py` now HALTs on an 800,000 B changelog, and a new test plans
    one that only the old cap halted. The env-override test now also proves that an override to 125,000 restores
    the old HALT. With the default patched back to 125,000, the new test alone fails.
  - `docs/REFERENCE.md`'s ceremony precondition, and the `archive-too-large` row of
    `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md` (1.2.4), name the new default
    and the measurement.

- **G-SEC's firewall condition reads the block-all sentence turing printed** (turing bring-up task C2; the §18.2
  C2 row and erratum E-C2-GATE of `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  The Overtoad applied C2's block-all form on 2026-10-26, so the on-state captures exist: `--getglobalstate` prints
  "Firewall is blocking all non-essential incoming connections. (State = 2)", `--getblockall` "Firewall is blocking
  all non-essential incoming connections." and `--getstealthmode` "Firewall stealth mode is on".
  - `util/host_state_check.py` accepts only the getter's sentence. "Firewall is set to block all non-essential
    incoming connections", which juniper-ml#2338 took for the getter's, sits beside "Block all DISABLED!" in the
    binary's strings, the shape of `--setblockall`'s confirmations. A capture holding it cannot be judged (exit 2
    under `--check`), unless the firewall is off, which fails anyway.
  - `tests/test_host_state_check.py` pins turing's on-state captures and the setter's sentence: `FirewallTest`
    gains 2 tests (61 across the two G1 suites). B7 of
    `util/ad-hoc/2026-10-25_turing_c2_gate_mutation_check.py` now re-accepts the setter's sentence, and B12
    re-introduces the #2338 premise; it kills 12 of 12 mutants, and the 57 of
    `util/ad-hoc/2026-10-20_turing_g1_mutation_check.py` still apply.
  - turing's firewall condition passes. G-SEC still fails, on SIP (task C1) and the key exports (task C3).

### Fixed

- **Cascor suites carry headline columns: `aggregate.csv` and `REPORT.md` gain `train_accuracy` and `val_accuracy`, a
  finished suite gains them without re-running, and a NaN or infinite value fails every acceptance band** (register row
  `APD-ML-002`; the Overtoad's four rulings of 2026-10-26; juniper-ml#2369). `util/experiments/run_suite.py`'s
  `_headline_metrics` read `final_accuracy` / `test_accuracy` / `val_accuracy` off the TOP of `stats["cascor"]`, where
  `stats_summary.build_stats` never wrote anything, so every cascor cell recorded `metrics: {}` (0 of 439 cascor
  registry rows on the run corpus) and a W5.4 band on those names (juniper-ml#2262) read `absent` on every cascor cell.
  The recurrence half was fixed by juniper-ml#2145 on 2026-10-04.
  - `CASCOR_HEADLINE_PATHS` reads both columns from `stats["cascor"]["final"]`. `val_accuracy` keeps its name and is
    selected-on: the VAL split drove early stopping. `eval_scalars` stay unmapped: live mid-training values, which 19
    corpus runs computed on the TRAINING split and juniper-ml#2064 will redefine.
  - `ACCEPTANCE_METRICS` is the union of the two path tables plus `test_accuracy`. That name stays accepted with no
    producer until cascor's final evaluation computes it (juniper-cascor#731) and juniper-ml#2064's labeled
    stats block carries it: a band on it reads `absent`, and `run_suite` warns once before any launch.
    `final_accuracy` existed nowhere and is refused (exit 2), with that reason.
  - `evaluate_acceptance` fails a NaN or infinite value against any band. Before, NaN passed every band, `+inf` a
    `min` band and `-inf` a `max` band.
  - New `run_suite.py --reaggregate SUITE_DIR` re-renders `aggregate.csv` + `REPORT.md` from `suite_manifest.json`,
    `registry.jsonl` and each run's `stats.json`. It launches nothing, and writes neither the registry, `index.jsonl`
    nor the manifest; `aggregate` now re-reads every headline column from the run dir (the recorded `metrics` only
    when the run dir is gone). The 110 cascor suites aggregated before this gain the columns. `--resume` was no
    substitute: it re-runs incomplete cells, and 29 of the corpus's 116 cascor suites have one.
  - 32 new tests in `tests/test_run_suite.py` (`CascorHeadlineMetricsTest`, `RowMetricsTest`, `ReaggregateTest`) and
    `tests/test_run_suite_acceptance.py` (`CascorBandMetricsTest`, `NonFiniteBandValueTest`,
    `CascorSuiteLoopAcceptanceTest`); `util/ad-hoc/2026-10-26_apd_ml_002_mutation_check.py` kills 25 of 25 mutants,
    each by its own pin test.
- **`scripts/wake_the_claude.bash`: `-v`, `--remote-control <name>` and two fatal errors, after the juniper-ml#2396
  parser rewrite.** `-v` read a `SCRIPT_VERSION` the script never set, so it exited 1, except where the environment
  carried the `SCRIPT_VERSION` that `claude_interactive.bash` exports as claudey's version (in any session claudey
  started, for one): there it printed claudey's version. The script now sets its own, `1.0.0` as its header states. `--remote-control` forwards an optional session name again, as Claude Code's
  `--remote-control [name]` and the usage text describe, and takes `0` / `1` as `--worktree` does. The nohup-log
  error, which juniper-ml#2396 moved to `debug_log`, and the "claude command not found" error, which had always used
  it, said nothing with debug output off (`WTC_DEBUG=1`); both print to stderr again. `PROMPT_FILE_DEFAULT` and
  `PROMPT_PATH_DEFAULT` are gone: nothing read them, and they were built from names nothing assigns, so they expanded
  to `./` and `/`.
  - 6 new tests in `tests/test_wake_the_claude.py`, among them `LauncherScriptVariableTests`, which checks that every
    name the four launcher scripts expand is assigned or expanded with a default. Shellcheck's SC2154 skips
    all-uppercase names, so it reported neither unassigned name. Against `main`, 5 of the 6 fail; the sixth is the
    scan's positive control.
- **`scripts/wake_the_claude.bash` sends the prompt last, after `--`, so no flag can take it as its value, and
  `claudey` no longer hangs on a flag missing its value.** Claude Code parses its command line with commander, where an
  option with an optional value takes the next word as that value: `--worktree [name]`, `--remote-control [name]` and
  `--resume [value]`. The script puts the prompt last, so `--worktree --prompt hello` became `claude --worktree
  hello`: a worktree named `hello`, and no prompt. A bare `--remote-control`, or `--resume 0` without an `--id`, did the
  same. A prompt starting with `-` failed outright. Measured on Claude Code 2.1.318, `claude '---name: x' --bogus-zzz`
  says `error: unknown option '---name: x'`, and a prompt file's YAML front matter starts `---`. The `--` ends Claude
  Code's options. The printed command line now quotes each argument, so the prompt shows as the one argument it is.
  - `-V` and `--claude-version` exited 1: the parser compared them with `--version` alone.
  - A `--prompt` value starting with `--` never reached the `--`. The parser left it in the input to be read as a flag,
    and sent the default prompt: `--prompt --dangerously-skip-permissions` skipped permissions, and `--prompt --print`
    launched headless. The word after a prompt flag is now the prompt, whatever it starts with. `0` or nothing after
    the flag still sends the default prompt and `1` none, and an empty value no longer ends parsing (found in
    juniper-ml#2438's review).
  - A `--file` / `--path` prompt file that was empty or unreadable launched Claude Code without a prompt. It now stops
    the launch with an error on stderr.
  - In `claude_interactive.bash`, `-m`, `-e`, `--id` or `--prompt` with nothing after it looped forever: `shift 2`
    on one remaining argument fails without shifting. It now exits 1 with the usage text. `-w --prompt hi` named the
    worktree `--prompt`; `-w`'s name is optional now.
  - 16 new tests and one rewritten, in `tests/test_wake_the_claude.py` and `tests/test_claude_interactive.py`, and 26
    expected argv lists in the former gain the `--`. `ClaudeInteractiveEndToEndTests` runs claudey and the real
    `wake_the_claude.bash` against a stub `claude`, where the other claudey tests stop at the argv a stub
    `wake_the_claude.bash` recorded. Against the scripts as juniper-ml#2405 left them, 45 of the 107 tests fail, all 17
    new or rewritten ones among them; the hangs end in the tests' 60-second timeout.
- **A cascor run's eval scalars are cascor's final evaluation, labeled with its split and n, and `aggregate.csv` /
  `REPORT.md` gain the held-out `test_*` columns from it** (juniper-ml#2064; it follows juniper-ml#2369 and is
  `APD-ML-002` ruling 1's "test later"). `stats.json`'s `cascor.eval_scalars`, `summary.md`'s "Eval scalars" and
  `eval_metrics.png` reported the `/v1/metrics` body's top-level `f1` / `precision` / `recall` / `roc_auc`. Those are
  the IN-LOOP values, on the split early stopping reads, and nothing labeled them. The held-out
  `eval_metrics.final` (juniper-cascor#614) was never surfaced. On run `20260916T002848Z-3959` the summary said f1
  0.9187 / roc_auc 0.9808 on 160 validation rows; the final evaluation of 120 test rows says 0.8997 / 0.9605.
  - `util/experiments/stats_summary.py`: new `cascor_eval_blocks` is the one derivation for `stats.json`,
    `summary.md`, `eval_metrics.png` and `run_suite`. `cascor.eval_scalars` is the final block, with its `split`,
    `n_samples` and `held_out` (true only on `test`: with no test split loaded cascor scores `validation`, the
    in-loop split), `accuracy` (juniper-cascor#731) and cascor's `undefined` reasons. The in-loop values move,
    labeled, to `cascor.eval_scalars_in_loop`. A run with no final evaluation (eval metrics disabled, a null final,
    a service before the switch, a failed collect) leaves every value `null` and says why in `absent`; it never falls
    back to the in-loop values. `summary.md` heads each block with its split, n and held-out status, or prints the
    reason and no number. `eval_scalars` changed meaning, so the schema is `juniper-experiment-stats/2`; `/1` files
    are not rewritten.
  - `util/experiments/plots_cascor.py`: `render_eval_metrics` takes the labeled blocks and draws the final
    evaluation's bars beside the hatched in-loop ones, each labeled, under a subtitle that names the eval scalars or
    says why there are none. `util/experiments/run_experiment.py` hands it `cascor_eval_blocks(metrics_final)`.
  - `util/experiments/run_suite.py`: `CASCOR_TEST_COLUMNS` adds `test_accuracy`, `test_f1`, `test_precision`,
    `test_recall` and `test_roc_auc`, read from that block only when its `split` is `test`. A `validation` block,
    the in-loop values and a run without a final evaluation fill none. A `/1` stats.json re-derives the block from
    the run's `metrics_final.json` with the same function, so `run_suite.py --reaggregate` backfills an older suite
    and rewrites no run file: on the run corpus, 84 cells in 16 of 116 cascor suites gain the columns. `test_accuracy`
    leaves `PENDING_ACCEPTANCE_METRICS`, now empty, so its pre-launch warning is gone. It needs a cascor service that
    carries juniper-cascor#731, which is in no release on 2026-10-27 (PyPI's latest is 0.12.0).
  - Tests: new `tests/test_stats_summary_eval_blocks.py` (23) over real `/v1/metrics` bodies from the run corpus
    (`tests/cascor_eval_fixtures.py`); `CascorHeldOutColumnsTest` (10) in `tests/test_run_suite.py`;
    `EvalScalarsEndToEndTest` (4) in `tests/test_run_experiment.py`; in `tests/test_run_suite_acceptance.py`, two new
    tests and three that pinned `test_accuracy` as pending, rewritten for its column. The pending-metric facility
    keeps its coverage through a stand-in name. `util/ad-hoc/2026-10-27_issue_2064_eval_blocks_mutation_check.py`
    kills 36 of 36 mutants, each by its own pin test; `util/ad-hoc/2026-10-27_issue_2064_corpus_eval_blocks_survey.py`
    measures the corpus figures, read-only.
- **G-TOOLS kubectl's fix names task D3, and G-MEM's memory message names the speculative pages its figure counts**
  (turing bring-up; erratum E-H3 of `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`,
  from task H3's `macos-host-sme` report). Neither changes a verdict.
  - `util/host_state_check.py`'s kubectl fix said only "task D4". Docker Desktop installs its own
    `/usr/local/bin/kubectl` (decision D7), and turing's v1.22.4 client is that link, so the fix now puts the
    Overtoad's Docker Desktop upgrade (task D3) first, then D4, which still needs re-planning under the D6 ruling
    (erratum E-D6).
  - The memory message said "free + inactive", but the figure also adds vm_stat's speculative pages, as
    `util/macvm_ctl.bash` does (88 MiB of turing's 6161 MiB on 2026-10-27). It now reads "free + speculative +
    inactive". `util/macvm_ctl.bash` keeps its label: its status block shows "free" as Pages free + Pages
    speculative.
  - `tests/test_host_state_check.py`: `FailureTest` gains 2 tests, which pin the kubectl fix exactly and the
    memory figure's label on a pass and on a failure, and the failure table's memory case reads the new label (63
    tests across the two G1 suites). `util/ad-hoc/2026-10-30_turing_check_wording_mutation_check.py` (new)
    kills 4 of 4 mutants through the G1 engine, and `util/ad-hoc/2026-10-20_turing_g1_mutation_check.py`
    still kills 57 of 57.

## [0.11.3] - 2026-10-26

### Fixed

- **`[servers]` installs what each server needs to run as a service** (juniper-ml#2062; option (a+), Overtoad ruling 2026-10-25).
  `[servers]` installed `juniper-canopy`, `juniper-cascor` and `juniper-data` bare, but canopy declares both clients and
  cascor its data client only as extras. So the three services started and failed at their first cross-service call:
  canopy's service mode on `ModuleNotFoundError: No module named 'juniper_cascor_client'`, and cascor's dataset fetch on
  `RuntimeError("juniper-data-client is not installed; cannot reload dataset")`. `[all]` was not affected, because it
  also installs `[clients]`.
  - `[servers]` now requests `juniper-canopy[juniper-cascor,juniper-data]>=0.9.0`,
    `juniper-cascor[api,juniper-data]>=0.12.0` and `juniper-data[api]>=0.17.1`. Each client comes from its server's own
    extra, inside that server's caps (canopy's `juniper-cascor-client<0.9.0` and `juniper-data-client<0.7.0`), not
    from `[clients]`'s floors.
  - `[api]` is cascor's and data's web runtime (fastapi, starlette, uvicorn, pydantic-settings). It used to arrive only
    through canopy's base dependencies, so cascor's and data's own lower bounds were never applied. data's `[api]` also
    carries its `juniper-observability>=0.4.1` and `juniper-service-core>=0.7.1` floors, which `[servers]` now applies
    for the first time. *(Clarified 2026-10-26: these are data's own floors. The same versions already reached
    `[servers]` through juniper-canopy 0.9.0 since 0.11.0, and through juniper-cascor 0.12.0 since 0.11.2, so no
    environment gains a patch from them.)*
  - torch stays out: cascor's `[ml]` and canopy's `[demo]` are not requested.
  - **Pre-flighted against real PyPI** with `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`. `[servers]`
    resolves in 63 packages on Python 3.12, 3.13 and 3.14, up from 61; the two added are juniper-cascor-client 0.8.0
    and juniper-data-client 0.6.0. `[all]` is unchanged at 95.
  - **Verified on the built wheel** by `util/ad-hoc/2026-10-25_verify_servers_extras_ml2062.bash`. It runs
    `util/ad-hoc/2026-09-21_decision11_wheel_contract_probe.py` in two clean Python 3.12 venvs with CPU torch, one
    with a published release's `[servers]` and one with this change's. The control was 0.11.1 on 2026-10-25, and
    0.11.2 on 2026-10-26, after this change was re-cut on top of the 0.11.2 cut.
    - With either control, JD-8, CC-2 and CC-3 SKIP on `No module named 'juniper_data_client'`, and CP-1 reports
      `backend.service_backend` not importable (`No module named 'juniper_cascor_client'`).
    - With this change, all four pass and `service_backend` imports. CP-1 is a defect probe that records PASS either
      way, so its text is the measurement.
  - **`docs/QUICK_START.md`'s install sizes were stale before this change.** Measured on disk on 2026-10-25 (Python 3.12,
    Linux x86_64, pip excluded), `[servers]` is about 410 MB both at 0.11.1 and with this change (+1 MB, the two
    clients), not "under 200 MB". `[clients]` is 85 MB and `[tools]` 91 MB, not "under 50 MB", and `[doc-tools]` is
    about 1 MB. The note now gives the measured sizes.
  - `tests/test_pyproject_extras.py` pins the contract (`test_servers_requests_what_each_server_needs_to_run`), and its
    three docs-table parsers now read a PEP 508 extras marker (`test_parsers_keep_an_extras_marker`).
    `util/ad-hoc/2026-09-21_sync_readme_compat_table.py` keeps the marker with the package in README's compatibility table.
  - Applied by `util/ad-hoc/2026-10-25_servers_own_extras_ml2062.py`, which asserts each site's exact text and requires exactly one match apiece.
- **`p4/e-c-cascor-noise-robustness` pins a wall budget above the driver default** (juniper-ml#2330). E-C sweeps
  cap 64, the R-6 gate's wide-cap threshold, but took its only budget from juniper-cascor's `spiral-baseline.yaml`,
  whose 3600 s equals the driver's `DEFAULT_MAX_WALL_SECONDS`. `WallBudgetContractTest` therefore failed it
  wherever the sibling base resolved, and CI, which never resolves it, filed the suite `undecidable`.
  - The suite sets `execution.max_wall_seconds: 5400` (Overtoad ruling 2026-10-26, the issue's option 1). `run_suite`
    forwards it as `--max-wall-seconds`, so the eight cells keep their ids and `config_sha256`. The worst-case
    driver budget goes from 4050 s to 5850 s, still under `per_run_timeout_seconds: 7200`, and
    `util/ad-hoc/2026-10-25_driver_budget_survey.py` reports every suite OK.
  - `tests/test_experiment_suite_yamls.py` gains `test_e_c_stays_above_its_surveyed_budget`, a CI pin on both
    bounds. Without it, deleting the line would make E-C `undecidable` in CI again rather than fail it, and CI
    cannot judge E-C's timeout ordering at all.
  - A comment in `util/experiments/run_experiment.py` that cited E-C's timeout rationale at `:22-26` now cites
    `:36-41`.

## [0.11.2] - 2026-10-25

### Added

- **Tier 3: the monthly full set to the offline drive, as a scheduled lane** (Overtoad ruling D-5, 2026-10-25, on §7.9
  and §8 P3 step 3 of `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md`).
  - **The units** (new): `util/systemd/juniper-backup-full.{timer,path,service}` and
    `util/systemd/juniper-backup-full-failure.service`. The service runs tier 2's scheduler and runner with the lane's
    own environment: state directory `~/.local/state/juniper-backup-full`, drive
    `dee46823-4119-4914-ac15-08194ee27d81` ("Ext WD Passport, Blackbox Part 1" in the Overtoad's `/etc/fstab`, mounted at
    `/run/media/<user>/<UUID>`), directory `Juniper/Backups`, a 30-day period and a 45-day staleness limit. Its
    `--label full --repos "…"` names the ten application repos, `juniper-legacy` and the parent-level
    `notes prompts util backups`, and the scheduler hands both to the runner unchanged. The timer fires monthly and
    the path unit on connection. The Overtoad's fstab deprecates `/mnt/JuniperArchive`, so the path that §7.9 of
    `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md` proposed
    is superseded, and that section gains a dated as-built note. Retention stays manual: nothing prunes.
  - **`JUNIPER_BACKUP_DIR` may be a path.** `util/juniper-backup.bash` 1.1.0 accepts a relative path of
    `[A-Za-z0-9._-]+` components (no empty, `.` or `..` component, no leading `/`) and judges every one-component
    value as before. `util/juniper-backup-scheduled.bash` 1.1.0, which checked nothing, runs the same function (its
    body byte-identical) and records a malformed value as `FAILED`, exit 2, before it probes a drive.
  - **The installer.** `util/install_juniper_backup_timer.bash` 1.1.0 gains `--lane full`: the three shared scripts
    and the four full units, copied rather than symlinked, with `--dry-run`, then the full timer and path unit
    enabled. No `--lane`, or `--lane usb`, is the tier-2 install unchanged. `util/duplicati_backup_failure.bash`'s
    header lists the third caller.
  - **The lanes are independent.** Separate state directories give each lane its own lock, status and stamps, so
    one lane's run never blocks or skips the other's, and one lane's success never hides the other's staleness. Both
    path units watch `/run/media/pcalnon`, so every mount starts both checks, and each judges only its own drive.
  - **The gate.** `tests/test_juniper_backup_tier3_lane.py` (new, 47 tests) is wired into `ci.yml` and
    `docs/REFERENCE.md`, which documents the lane in § Juniper Project-Tree Backup.
    `util/ad-hoc/2026-10-25_juniper_backup_tier3_mutation_check.py` (new) shows that it kills 46 of 46 mutants.
    The tier-2 suite passes unchanged, and `util/ad-hoc/2026-10-03_juniper_backup_tier2_mutation_check.py` still
    kills 30 of 30. `util/ad-hoc/2026-10-25_backup_tier2_install_parity.py` (new) shows that the installer's
    default lane installs exactly what the one it replaces did, and
    `util/ad-hoc/2026-10-25_backup_tier3_host_resolution_probe.bash` (new) shows, read-only, that both scripts
    resolve the drive's `Juniper/Backups` on the host from the unit's own settings.

- **Two gitleaks fleet instruments: the provenance of the zero-rule fix in three sibling repos** (the fleet follow-up
  to juniper-ml#2203, which found that a `.gitleaks.toml` with no `[extend]` table loads zero rules).
  - `util/ad-hoc/2026-10-25_gitleaks_fleet_survey.py` reads each of the nine repos' REMOTE default branch through
    the contents API: the `.gitleaks.toml` tables, the `.gitleaksignore` entry count, every workflow step that runs
    gitleaks (action SHA, `GITLEAKS_VERSION`, `GITLEAKS_CONFIG`, `--config`, `if:`), the events those workflows run
    on, any `GITLEAKS_*` variable at any level, and any gitleaks pre-commit hook. It saves each config for the probe.
  - `util/ad-hoc/2026-10-25_gitleaks_probe_for_repo.py` runs `util/ad-hoc/2026-10-10_gitleaks_probe.py` unchanged
    against another checkout (it re-points the probe's `REPO` global), so the `ci-dispatch` scope rules are the
    probe's own rather than a copy's.
  - Verdicts, by the probe's `vacuity` check with gitleaks 8.24.3 (all nine run gitleaks-action v3.0.0, `e0c47f4f`):
    juniper-data, juniper-canopy and juniper-deploy **VACUOUS** (PRs juniper-data#490, juniper-canopy#764,
    juniper-deploy#259); juniper-cascor, juniper-cascor-client and juniper-ml **ACTIVE**; juniper-data-client,
    juniper-cascor-worker and juniper-recurrence have no `.gitleaks.toml`, so gitleaks loads its built-in default.
    juniper-recurrence runs no secret scan in any workflow.

### Changed

- **G-SEC's firewall condition follows C2's block-all form** (turing bring-up task C2, the §18.2 C2 row of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`; Overtoad ruling 2026-10-25).
  The Overtoad chose to block all incoming connections while nothing inbound is needed, over per-app inbound
  denies (RR-11 of `notes/JUNIPER_2026-10-21_JUNIPER-ML_TURING-H5-RESTORED-MCP-SERVERS-RISK-ANALYSIS.md`).
  The condition passed at `State = 1`, and its fix still said "allowing signed software".
  - `util/host_state_probe.bash` also captures `socketfilterfw --getblockall` (`blockall` in the security section).
  - `util/host_state_check.py` passes the firewall only when it is on and `--getblockall` reports block all. It
    accepts both block-all sentences in the binary's strings, since turning block all on needs the Overtoad's sudo.
    An unknown or undefined state, or a probe without the capture, cannot be judged (exit 2 under `--check`),
    unless the firewall is off, which fails anyway. The fix names only the missing `socketfilterfw` steps.
    Stealth mode stays reported, not gated, as G1 designed it.
  - `tests/test_host_state_check.py` gains 3 failure cases and a `FirewallTest` class of 5 tests (59 tests across
    the two G1 suites), and `tests/test_host_state_probe.py` pins the capture.
    `util/ad-hoc/2026-10-25_turing_c2_gate_mutation_check.py` kills 11 of 11 mutants, and the 57 of `util/ad-hoc/2026-10-20_turing_g1_mutation_check.py` still apply.
  - `conf/hosts/turing/expected.yaml`'s G-SEC comment follows. turing still fails the condition: its firewall is
    off (`State = 0`), as it was on 2026-10-15.

- **H4's Serena entry turns Serena's usage report off** (turing bring-up, erratum E-H6 of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`; Overtoad ruling 2026-10-25).
  Serena v1.7.0 sends the OS, the dashboard flag, the version, the backend and the context name to
  `oraios-software.de` at every start unless `SERENA_USAGE_REPORTING` is exactly `false`
  (`src/serena/agent.py:724-737` at `949a27ef`; SER-E1 of `notes/JUNIPER_2026-10-25_JUNIPER-ML_TURING-H6-VSCODE-MCP-SERVERS-AUDIT.md`).
  `util/mcp_setup.bash` wrote `"env": {}`.
  - `util/mcp_setup.bash` now writes `"env": {"SERENA_USAGE_REPORTING": "false"}`. `False` or `0` would still
    report, so the value is the exact string. An entry written before this fails `--check`, and the next write
    replaces it, backing up the old file first. No checkout on turing had an entry yet: H4's live check still
    waits on E-H4-WHEEL.
  - `conf/hosts/turing/mcp.json`'s `verified` record adds the check made at the pin, so a pin bump re-reads it.
  - `tests/test_mcp_setup.py` gains 3 tests (38 in all) and pins the exact value.
    `util/ad-hoc/2026-10-25_turing_h4_usage_report_mutation_check.py` kills 7 of 7 mutants, and the 20 of `util/ad-hoc/2026-10-21_turing_h4_mutation_check.py` still apply.

### Fixed

- **`run_suite` refuses a `per_run_timeout_seconds` the driver's own budgets can outrun** (juniper-ml#2210).
  The subprocess ceiling was compared, in a test only, with the wall budget alone, but the driver's other
  budgets add to that one: two 90 s health waits, dataset creation, and on recurrence a fresh wall budget for
  predict and for crossval plus `save_model`. A suite could pass the test and still be killed from outside:
  `timed_out` with `exit_code: null`, no `manifest.json`, and a re-run on `--resume`.
  - `util/experiments/run_experiment.py` gains `worst_case_budget`, the sum of the bound the driver puts on each
    phase a config runs. `save_model` counts the larger of its two paths: the wall-bounded snapshot `POST`, or
    the 60 s version probe plus the 600 s CLI re-fit for a service that returns no `operation_id`. Those two
    timeouts and cascor's `snapshot_at_end` timeout become named constants.
  - `util/experiments/run_suite.py` sums it per cell after materialization and exits 2 before the first `--up`
    when `per_run_timeout_seconds` (default 3600) does not exceed it, naming the largest cell and its terms.
    `load_suite` stays structural, so CI's suite gate still needs no sibling repo (D5).
  - The nine recurrence suites sat under their 3900 s budget and now carry `per_run_timeout_seconds: 4500`;
    the 20 cascor suites already cleared theirs (`util/ad-hoc/2026-10-25_driver_budget_survey.py`).
  - The R-6 gate in `tests/test_experiment_suite_yamls.py` sums the same budget. New tests in
    `tests/test_run_experiment.py` and `tests/test_run_suite.py`, including the first to drive the subprocess
    kill. `docs/REFERENCE.md` gains § Suite timeout budget, and it and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`
    state the new rule.

### Security

- **`juniper-secret-assignment` fires on a QUOTED value that contains spaces** (Overtoad-approved 2026-10-25; a
  follow-up to the backup recovery B9 rule of juniper-ml#2203). A value opened by `"` or `'` right after the `=`
  stopped at its first space, so a quoted diceware phrase left only its first word, which is under the
  12-character minimum, and never fired.
  - `.gitleaks.toml`: the regex gains a double-quoted and a single-quoted branch. Each runs to its own close
    quote, spaces and tabs included, and still needs 12 characters. Unquoted values keep the no-whitespace rule.
    The reported value is whichever of the three groups matched, so the rule sets no `secretGroup`. A fourth
    allowlist holds quoted prose: a value containing an English function word as a whole word, such as
    `passphrase="the one you set"`. The comment's measurement and "Known boundary" are updated. Still silent:
    whitespace in a value not quoted right after the `=` (unquoted, unterminated, or systemd's
    `Environment="NAME=..."`), and a quoted passphrase that contains a function word.
  - Across every commit on every remote branch and tag (about 3,130 commits, `--no-ignore`), the rule reports 10
    historical lines, up from 8. The two new ones are one test fixture, two dictionary words in single quotes in
    `tests/test_yamaguchi_edit_target.py`, at two commits. `.gitleaksignore` adds them as commit-scoped entries
    under a new class comment, 34 entries in all.
  - `tests/test_gitleaks_secret_assignment_rule.py`: quoted phrases built at runtime, in both quote styles under
    every name, must report the WHOLE phrase, and the same phrases must stay silent in every unquoted form. It adds
    quoted-prose negatives and pins the boundary lines. Its model takes the first non-empty group, as gitleaks does.
  - `util/ad-hoc/2026-10-10_gitleaks_rule_mutation_check.py` runs 21 mutants, up from 16: dropping the quoted
    branches, an unquoted value running on through spaces, a double- or single-quoted value running past its close
    quote, and dropping the quoted-prose allowlist. A mutant may now state how many times its target text occurs.
    `…_secret_assignment_corpus_survey.py` reads the value group the same way, and `docs/REFERENCE.md`'s suite
    description follows.

- **`[servers]` floors `juniper-cascor>=0.12.0` and `juniper-data>=0.17.1`**, up from `>=0.11.0` and `>=0.17.0`: the two server releases that floor
  the shared security patches (R-ML-SERVERS in §5 of `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`). This is the `[servers]` half of juniper-ml#2314,
  which floored `juniper-observability>=0.4.1` and `juniper-service-core>=0.7.1,<0.8.0` under `[tools]` and left
  `[servers]` until both releases were on PyPI, because a floor on an unpublished release makes the extra
  unresolvable.
  - **juniper-cascor 0.12.0** (PyPI 2026-10-25) floors both patches unconditionally, so an upgrade of `[servers]`
    over an environment that holds observability 0.4.0 or service-core 0.7.0 now moves them too. It also carries
    cascor's own fixes: a non-ASCII `X-API-Key` is a 401, not a 500 whose Sentry event could carry the real key;
    `FailedAuthThrottle.check()` stays bounded; `APIKeyAuth` checks every configured key; and the CLI's own Sentry
    init stops sending frame-local variables.
  - **juniper-data 0.17.1** (PyPI 2026-10-23) differs from 0.17.0 only in its version string and those two floors,
    measured on the published wheels (the builder's setuptools version aside). Both floors sit under its `[api]`
    extra, and `[servers]` installs bare `juniper-data`, so in a `[servers]` environment the patches arrive through
    cascor 0.12.0. The data floor keeps `[servers]` level with the image juniper-deploy#258 pins.
  - **Correction (2026-10-26).** The two shared patches were not new to `[servers]`: juniper-canopy 0.9.0 floors
    both unconditionally, and `[servers]` has required it since 0.11.0. This release's security content is
    juniper-cascor 0.12.0's own fixes above, which no earlier `[servers]` or `[all]` floored, so any `[servers]` or
    `[all]` environment installed before 0.11.2, with or without `[tools]`, can still hold juniper-cascor 0.11.0 or
    older. The release notes told `[tools]` and `[all]` users they were covered; the Release v0.11.2 body and
    `notes/releases/RELEASE_NOTES_v0.11.2.md` now carry an erratum. Measured on PyPI's published metadata by
    `util/ad-hoc/2026-10-26_erratum_0_11_x_security_floor_probe.py`.
  - The extras tables in `README.md` (both), `AGENTS.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md` move with
    the pins. The `0.11.x` row of `docs/REFERENCE.md`'s compatibility matrix moves with the release that carries
    this, which is the Overtoad's cut. Applied by `util/ad-hoc/2026-10-25_raise_servers_floors_cascor_0_12_0_data_0_17_1.py`, which asserts each site's exact text and requires exactly
    one match apiece.
  - **Pre-flighted against real PyPI** on 2026-10-25 with `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`, which resolves Linux x86_64 wheels and
    installs nothing. `[servers]` resolves in 61 packages and `[all]` in 95, on Python 3.12, 3.13 and 3.14, with
    cascor 0.12.0, data 0.17.1, observability 0.4.1 and service-core 0.7.1 (and juniper-cascor-worker 0.6.1 under
    `[all]`). A control with `juniper-cascor>=0.13.0`, which is not on PyPI, fails it.

- **The agent guard covers Serena's edit tools and MCP registration (task C9)** (`notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md` §18.2, widened by RR-10 of
  `notes/JUNIPER_2026-10-21_JUNIPER-ML_TURING-H5-RESTORED-MCP-SERVERS-RISK-ANALYSIS.md`). An MCP tool call reached the C8 guard only through its settings matcher, which named Claude Code's own
  tools, so Serena's edit tools could write `.git/hooks` in a primary checkout unseen (E-SERENA-EDIT). No rule covered MCP
  registration either, and a registered server runs a command the guard never sees.
  - `util/claude_agent_guard.py` 1.2.0 adds three rules:
    - `MCP-EDIT-PATH` judges Serena v1.7.0's 19 edit tools. A path argument, resolved against the project roots literally
      and through `realpath`, may not reach `.git/`, `.ssh` or `.gnupg`, Claude's settings or hooks, the Overtoad's git
      configuration, `~/.claude.json` or a `.mcp.json`. `replace_in_files`' include glob and `repl` are judged too, and
      Serena's `execute_shell_command` gets the Bash rules.
    - `MCP-REGISTER-BASH` denies `mcp add`, `add-json` and `add-from-claude-desktop` after any command word, `--mcp-config`,
      and any mention of `~/.claude.json`, a `.mcp.json` file or the two approval keys. So `cat ~/.claude.json` is now
      denied; the Read tool still reads it.
    - `MCP-REGISTER-FILE` denies writer calls on `~/.claude.json` and any `.mcp.json`, and a `.claude/settings*.json` write
      that sets `enabledMcpjsonServers` or `enableAllProjectMcpServers`. `util/mcp_setup.bash` keeps working.
  - The settings matcher now names the eight built-in tools and Serena's tools (`--settings-matcher` prints it).
    `util/install_claude_agent_guard.bash` reads it from the guard, and `--apply` replaces a 1.1.0 entry in place.
  - `tests/test_claude_agent_guard.py` adds 10 tests: 46 registration Bash cases (30 denied), 15 registration file cases
    (8 denied), every Serena edit tool, 32 path cases, 20 `replace_in_files` cases and 7 shell cases. The self-test runs
    50 checks.
  - `util/ad-hoc/2026-10-25_turing_c9_guard_mutation_check.py` kills 26 of 26 mutants, each by its own pin test.
  - The Overtoad re-runs `bash util/install_claude_agent_guard.bash --apply` (task C8) from an up-to-date `main` to install it.

## [0.11.1] - 2026-10-25

### Security

- **`[tools]` floors the two shared security patches**: `juniper-observability>=0.4.1`
  (`configure_sentry` stops sending frame-local variables, which could hold the real API key, to
  Sentry) and `juniper-service-core>=0.7.1,<0.8.0` (a non-ASCII `X-API-Key` is a 401, not a 500;
  `FailedAuthThrottle.check()` is bounded). The extras tables in `README.md` (both),
  `AGENTS.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md` move with them, as do
  `docs/REFERENCE.md`'s two package rows (whose **Current Version** still read 0.4.0 / 0.7.0) and
  both sub-package READMEs' pin advice. `[servers]` follows once
  the juniper-data 0.17.1 and juniper-cascor 0.12.0 wheels clear their `pypi` gates. A floor on an
  unpublished release would make `[servers]` unresolvable. Item 3 of the Cursor flood-3
  follow-up (`notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §8).

### Fixed

- **`save_model` saves the recurrence model the run scored, instead of fitting a second one** (juniper-ml#2211).
  `util/experiments/run_experiment.py` used to re-run the `juniper-recurrence train` CLI in a second process, for
  up to 600 s, and nothing proved that fit saw the run's data: a `dataset_id` does not pin content, and two mints
  of one `equities_seq` id 85 s apart differed (F-P8).
  - When `POST /v1/train` returns an `operation_id` (juniper-recurrence 0.6.0 and later; juniper-ml pins 0.8.0),
    the driver calls `POST /v1/model/snapshots` with it as `expect_operation_id`, so the service saves its
    in-memory model only if that operation produced it. The driver then copies `<snapshots_dir>/<id>.npz`
    (`recurrence_launch.snapshots_dir`, else `$RUN_DIR/snapshots`) to `artifacts/results/model.npz` and checks
    its size against the response's `size_bytes`.
  - A 409 (another caller trained or restored after this run's train) fails the phase (`degraded`, exit 1), and
    nothing re-fits a substitute. An unusable snapshot id or a size mismatch fails it too, and a copy the run
    cannot vouch for is removed. A snapshot this run cannot read is recorded with a note, not faked.
  - Only a train response without an `operation_id` (a pre-W1.5 service) still re-fits through the
    launcher-recorded CLI. The new `manifest.save_model` block names the path that ran: `source` is `snapshot`
    or `refit`.
  - `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `docs/QUICK_START.md` and
    `docs/DOCUMENTATION_OVERVIEW.md` describe the snapshot path. Eight new tests in
    `tests/test_recurrence_operation_identity_and_dataset_budget.py`, all of which fail against `main`'s driver.

- **The release-train proposal now moves README's "Ecosystem Compatibility" table**, so a generated juniper-ml
  proposal is green as generated. `tests/test_pyproject_extras.py` `ReadmeCompatTableTest` holds that table to
  `pyproject.toml` in two ways, and `util/release_train/propose.py` satisfied neither.
  - **The lead-in.** "The pyproject pins matching `juniper-ml` X:" must name the pyproject version, and the
    generator never moved it. The 0.11.0 proposal (#2306) was the first generated since that guard landed (#1972).
    Its bare form fails Regression Tests with `'0.10.0' != '0.11.0'`, and #2306 carried a hand co-change commit. The
    meta's own bump now rewrites the line. A missing lead-in is never invented; the co-change checklist flags it
    REQUIRED instead.
  - **The rows.** Each pin also has a split-column Package / Pin row, and step 5b-ii moved only README's
    `### Extras` table, so an escaping in-repo bump shipped red. Simulated on `main`, the juniper-config-tools
    0.2.0 proposal (against the meta's `<0.2.0` ceiling) fails `test_compat_table_matches_pyproject`. The
    split-column editor `docs/REFERENCE.md` already used, re-anchored on `## Ecosystem Compatibility`, now moves the
    row in the same README edit as the extras table.
  - The proposal PR body no longer tells the reviewer of every escaping bump that the generator "has a known gap"
    and "will fail 3 arms". #1460 added that warning, and #1478 closed the gap a day later without removing it.
  - `docs/REFERENCE.md`'s compatibility sentence and matrix row remain a manual co-change for the meta's own bump,
    and the co-change checklist now says so.
  - New: `util/ad-hoc/2026-10-21_simulate_release_proposal.py` builds one proposal on a scratch copy and runs the 17
    suites that read the version, the pins, README or REFERENCE, against an untouched baseline. Both proposals
    above regress one suite on `main` and none with the fix. Ten new tests in
    `tests/test_release_train_propose.py`, eight of which fail against `main`'s module.

## [0.11.0] - 2026-10-21

### Added

- **The agent guard protects the Overtoad's signing configuration (K12)** (`notes/JUNIPER_2026-10-19_JUNIPER-ECOSYSTEM_COMMIT-SIGNING-TERMINAL-AND-IDE-PLAN.md`, S9). With the YubiKey stubs
  learned, an agent that could rewrite the Overtoad's signing configuration could obtain the Overtoad's signature. It could
  point `gpg.program` or `core.hooksPath` at its own program, plant a repository-local key that outranks the include,
  drop a `post-commit` hook inside a cached-touch window, or re-enable signing past D11 with `git -c include.path=` or
  `--config-env`.
  - `util/claude_agent_guard.py` 1.1.0 adds two rules:
    - `GIT-SIGNING-CONFIG` (Bash) denies those forms. It also denies signing-key `git config` writes at any scope,
      `git config --edit`, any mention of `~/.gitconfig`, `~/.config/git`, a system gitconfig or `.git/hooks`, and
      `util/configure_commit_signing.py --apply` / `--remove` without `--dry-run`.
    - `GIT-SIGNING-FILE` (the file writers) denies writes to the same files. Reads stay allowed.
  - `tests/test_claude_agent_guard.py` pins 63 Bash cases (42 denied, 21 allowed) and 18 file cases (10 denied, 8
    allowed), and the self-test runs 40 checks.
  - `util/ad-hoc/2026-10-20_k12_guard_mutation_check.py` kills 18 of 18 mutants, each by its own pin test.
  - The Overtoad re-runs `bash util/install_claude_agent_guard.bash --apply` (task C8) from an up-to-date `main` to install
    the new copy. No YubiKey goes into turing until then: the first `gpg --card-status` writes the card stubs (plan §1).

- **Commit signing for the terminal and the IDEs** (`notes/JUNIPER_2026-10-19_JUNIPER-ECOSYSTEM_COMMIT-SIGNING-TERMINAL-AND-IDE-PLAN.md`, VALIDATED after two consensus rounds; it extends arc B of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - **What the tool does.** `util/configure_commit_signing.py` installs and verifies the Overtoad's signing for every checkout under
    `~/Development/python/Juniper/` with one `includeIf "gitdir/i:~/Development/python/Juniper/"`, which points at
    `~/.config/git/juniper-signing.gitconfig`. That file holds yamaguchi's values: `user.signingkey` pinned to the full
    fingerprint with `!`, `commit.gpgsign` and `tag.gpgsign`, plus an absolute `gpg.program` in a known GnuPG install.
  - **Why the IDEs need no setting.** Cursor's and VS Code's git extension adds `-S` only on request and never disables
    signing. So both IDEs sign through git's config, without the shell's PATH or a TTY.
  - **What is unchanged.** Repositories outside the root, and Claude Code sessions, which D11 keeps unsigned by
    construction.
  - **What `--check` covers.** It verifies the setup without credentials:
    - planted repo-local signing keys and hooks;
    - the include's integrity;
    - IDE settings that would defeat the config;
    - whether an IDE agent can commit, or bypass signing, without a prompt.
  - **The other modes.** `--remove` undoes `--apply` exactly.
  - **Tests and evidence.** `tests/test_configure_commit_signing.py` pins R-S1..R-S19, and `util/ad-hoc/2026-10-19_commit_signing_mutation_check.py` kills 50 of 50 mutants.
  - **Doc changes.** `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md` gains §19 (v1.4.0). The AGENTS.md unsigned-commit hazard gains the IDE-agent rule.
  - **Applied on turing (2026-10-20).** An Overtoad commit in the tree now fails closed until the Overtoad imports the public
    key and learns the card stubs (bring-up B2/B3). The first `gpg --card-status` writes the stubs, so no card goes into
    turing until the agent guard (C8) is installed, the guard rules (K12) are merged and re-installed, and the IDE-agent
    approval rules (K13) are in place. The touch policy (S11) is set at that first insertion.

- **`stats.json` / `summary.md` carry a per-split regression target summary** (W5.5 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`; F-D8). The audited
  `stats.json` reported the sequence dimensions and a `class_distribution` of `null`, and nothing about the target the
  equities fit predicts.
  - `util/experiments/stats_summary.py` gains the stdlib `regression_target_summary`: per split, `n`, `n_finite`,
    `finite_fraction`, `mean`, `std` (population, ddof=0), `min`, `max`, plus a `basis` string; NaN and ±Inf count
    toward `n` and against the fraction and stay out of the moments; an empty split reports `finite_fraction: null`.
    `build_stats` writes it as `dataset.target_summary` (`null` when absent) and turns a reader error into a
    `provenance.degraded_notes` entry; `summary.md` prints one line per split.
  - `util/experiments/run_experiment.py` fetches the dataset artifact once after the dataset phase (the body the plot
    set already reads) and summarizes every `y_reg_<split>` array; numpy is imported lazily, and a host without it, a
    failed fetch or an unreadable body is a degraded note, never a run failure. Both kinds pass it to `build_stats`.
  - `tests/test_stats_summary_target_summary.py` (new, 22 tests) pins the arithmetic, the carriage, the rendering and
    the driver reader on the committed audited artifact (1346 / 176 / 176 windows, every one finite); wired into
    `ci.yml` and `docs/REFERENCE.md`.

- **`util/experiment_stack.bash --shared-equities-cache DIR`, the experimentation plan's H-9 opt-in** (W5.6 of the same
  plan; F-D6), with a `run_suite.py` passthrough. The data leg launched with
  `JUNIPER_DATA_EQUITIES_CACHE_DIR=$RUN_DIR/equities-cache` and nothing else, so every cell of an equities suite paid the
  cold Yahoo / SEC fetch again.
  - The flag (or `JUNIPER_EXP_SHARED_EQUITIES_CACHE=DIR`) launches the data leg with that directory instead -- one that
    outlives the run. Absolute paths only (exit 2 before any port is allocated: the leg launches from the run dir, so a
    relative path would be per-run again); created if absent; never removed by teardown; inert with `--shared-data`. The
    default stays per-run, storage stays `$RUN_DIR/data`, and `dataset_id`s are unchanged.
  - Evidence: the announce line, `env/launch.env`, and `ports.json`'s new `equities_cache_dir` / `equities_cache_shared`.
  - `util/experiments/run_suite.py --shared-equities-cache DIR` passes it to every cell's `--up` (the env knob is honored
    and passed explicitly) and records it on each registry row and in `suite_manifest.json`; cell ids and
    `config_sha256` are unchanged, as with the Grafana bridge.
  - `docs/REFERENCE.md` gains the runbook subsection (sharing is read-mostly, not race-free: juniper-data's cache writes
    are plain writes, so keep sharing to runs that do not overlap on cold symbols).
  - `tests/test_experiment_stack_shared_equities_cache.py` (new, 25 tests): the contract text, the misuse matrix, dry
    run, live `data_up` (PATH stubs), the `ports.json` record and the suite passthrough; wired into `ci.yml` and
    `docs/REFERENCE.md` (216 suites).

- **`util/home_path_literal_check.py`, the G-PATH gate** (turing bring-up task G5, decision D12 of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - A tracked `.bash`, `.sh`, `.py` or `.yml` file under `util/`, `scripts/` or `.github/` may hold no more
    lines carrying `/home/pcalnon` than `conf/home_path_literal_baseline.json` (new) allows it. The baseline
    holds the 436 files and 651 lines in scope when the gate landed; 427 of the files are under `util/ad-hoc/`.
    A line ending in `# home-path-literal: allow` is not counted.
  - It runs as the `home-path-literal` pre-commit hook on staged files, and as a whole-scope step in
    ci.yml's Pre-commit job. `--update-baseline` recounts, and `--dry-run` writes nothing.
  - `tests/test_home_path_literal_check.py` (new) is wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-20_turing_g5_mutation_check.py` (new) shows that the suite kills 22 of 22 mutants.

- **The `git-remote-alias` pre-push hook** (turing bring-up task G6, gate G-ALIAS of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - `.pre-commit-config.yaml` runs `util/git_remote_alias_check.py --check --if-configured` (task G2) at the
    pre-push stage. On a host with the `github_juniper-*` aliases, a push is blocked while any of the 10
    checkouts bypasses its alias, is missing, or has a key not at mode 600. A host without the aliases skips.
  - Each host opts in with `pre-commit install --hook-type pre-push`. `minimum_pre_commit_version` rises from
    3.0.0 to 3.2.0, the release that named the stage `pre-push`.
  - `default_stages: [pre-commit]` keeps every other hook at commit time. Without it, a hook with no `stages`
    runs at every stage: a push would re-run the whole commit suite, and the CI smoke step would lint the
    whole tree, undoing the Pre-commit job's changed-files split. `check-added-large-files` and `isort` set
    `stages: [pre-commit]` themselves, because their upstream manifests list pre-push and override
    `default_stages`.
  - ci.yml's Pre-commit job runs the pre-push stage as a smoke test, and `tests/test_git_remote_alias_check.py`
    pins the hook's configuration.

- **`util/experiments/run_suite.py` gains the `acceptance:` facility, and the E-H recurrence suite carries
  the R5 band** (W5.4 of `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  F-D3 / F-SCI4; rulings R5 and R6). Before this the audited E-H cell scored `cv_r2 = -18081` and the suite
  called it `succeeded` -- a number the suite produced correctly, which nothing judged.
  - **Schema.** `acceptance:` is a list of bands `{metric, min, max, mode}` on the suite (every cell) or on an
    `include` row (that row only). `metric` is one of the headline columns `aggregate.csv` carries (`train_r2`,
    `cv_r2`, `cv_r2_std`, `n_windows`, `final_accuracy`, `test_accuracy`, `val_accuracy`); `min` / `max` are
    inclusive finite numbers, at least one present, `min <= max`; `mode` is `gate` or `report` and is required.
    A malformed band refuses the suite at load (exit 2), before any cell launches. Bands do not enter the cell
    id -- they judge the result, they do not change the experiment.
  - **Outcomes (R6).** A `gate` miss makes a succeeded cell `failed`, with `error` naming the miss
    (`acceptance: cv_r2=-18081.0 outside [-1.0, 0.5] (gate)`), and the suite exits non-zero; a `report` miss
    makes it **`flagged`** (new outcome; `TERMINAL_OUTCOMES`) with the same note and the exit code unchanged.
    A metric the band names that the cell did not produce follows the mode (`cv_r2 absent (gate)`) and is
    distinct from `degraded`, which says an enabled phase did not run; a cell already `failed` / `degraded` /
    `stalled` / `timed_out` keeps that outcome with its bands recorded. `flagged` is complete: `--resume` skips
    it and the exit code counts it with `succeeded` (`COMPLETE_OUTCOMES`).
  - **Surface.** The registry row carries `acceptance` (per band: `value`, `result` in `pass` / `fail` /
    `absent`); `aggregate.csv` gains an `acceptance` column, placed **last** so no existing column moves; the
    REPORT table gains the same column when any cell has bands, plus a `## Acceptance bands` section, and the
    summary line counts `flagged` cells when there are any; `--dry-run` prints each banded cell's bands;
    `suite_manifest.json` records them.
  - **The R5 band**, on `util/experiments/suites/p4/e-h-recurrence-real-data.yaml`'s equities row only:
    `cv_r2 ∈ [-1.0, +0.5]` and `cv_r2_std ≤ 0.5`, both `gate` (the Overtoad accepted the W5.1 note's amended
    recommendation on 2026-10-18). Row-scoped because the irregular-sine control's `cv_r2 0.975` would fail
    `+0.5` under a suite-level band. Re-measured on W5.2's trainval population on 2026-10-19 before encoding
    (1,522 windows, five expanding folds, embargo = look-back 64): the bare 0.7.0 default scores `-0.298` /
    `0.281`, the recommended RFF / ridge 1.0 / 256 / median configuration `-0.111` / `0.041`; both inside.
    Round 3 of the CV-blowup note's consensus review (Lane A1-r3, 45 checks) was already recorded complete in
    `notes/JUNIPER_2026-10-05_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-CONSENSUS-VALIDATION.md`, so the plan's
    "round 3 first" precondition was met.
  - `tests/test_run_suite_acceptance.py` (20 tests, hermetic through the `JUNIPER_SUITE_*` seams) pins the
    schema, the comparator, the outcomes, the row scoping, the resume and exit behavior, the columns and the
    shipped band; wired into `ci.yml` and `docs/REFERENCE.md`'s run list (213 suites).

- **`util/juniper_repo_ssh_setup.bash`: one repo's deploy key and Host alias, idempotently** (turing bring-up
  task A5, `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - It creates `id_ed25519_github_juniper-<repo>` when absent and appends the canonical
    `Host github_juniper-<repo>` block (`AddKeysToAgent no`). It prints the web-UI deploy-key step and checks
    the alias with `ssh -G`. A second run writes nothing. Existing non-compliant state is reported, not fixed.
    `UseKeychain` is written on Darwin only, because upstream OpenSSH rejects it.
  - `tests/test_juniper_repo_ssh_setup.py` (new) is wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-17_turing_a5_mutation_check.py` (new) shows that the suite kills 16 of 16 mutants.

- **Turing bring-up B8: the superseded ed448 signing key leaves the executable tree**
  (`notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`, erratum X7).
  - `util/test_gpg_signing.bash` is deleted. It ran `gpg --clearsign -u 93E8591643C507FF`, the ed448 key, which has
    not been the signing key since 2026-08-07. `util/headless_signing_preflight.bash` replaces it with non-credential
    checks.
  - `tests/test_headless_signing_preflight.py` gains R-B8: no file under `util/` or `scripts/` may carry that key id,
    and the deleted validator stays deleted.
  - `notes/JUNIPER_2026-07-16_JUNIPER-ECOSYSTEM_CODE-SIGNING-KEY-MIGRATION-STATUS.md` is marked SUPERSEDED, with a banner
    naming the current key (`BA18D1A733B1831A`) and the audit that records it (audit findings A1-F1 and A1-F2).
- **`util/headless_signing_preflight.bash`: the turing bring-up B7 signing preflight**
  (`notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - It runs non-credential checks only: R-B7a's `!` pin, `commit.gpgsign`, R-B7b's GUI pinentry (turing named
    the curses build until B1), the agent socket and `no-allow-external-cache`. It lists every failure and
    exits 0 / 1 / 2. The D11 override fails as "signing disabled by construction". The card checks of the
    original design (`notes/JUNIPER_2026-08-09_JUNIPER-ECOSYSTEM_STANDING-ITEMS-CLOSEOUT-AND-HARNESS-REMEDIATION-PLAN.md`)
    stay Overtoad-run.
  - `tests/test_headless_signing_preflight.py` (new) is wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-17_turing_b7_mutation_check.py` (new) shows that the suite kills 18 of 18 mutants.

- **`util/git_remote_alias_check.py`, the G-ALIAS gate** (turing bring-up task G2,
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - It checks each checkout's persisted origin and `pushurl`, its alias's `ssh -G` view, and its key's mode.
    On turing it names juniper-k8s (R-G2a) and juniper-recurrence (R-G2b), the two remotes task A1 rewrites.
  - `--fix` rewrites only a same-repository origin. `--if-configured` passes hosts that have no aliases, for
    the G6 pre-push hook. Every git call drops the `GIT_DIR` that a hook inherits in a linked worktree.
  - `tests/test_git_remote_alias_check.py` (new) is wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-17_turing_g2_mutation_check.py` (new) shows that the suite kills 16 of 16 mutants.

- **ci.yml's `host-tooling-macos` job, advisory** (turing bring-up task G4 of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - It runs the eight turing host-tooling suites on `macos-latest`, under BSD userland and `/bin/bash` 3.2,
    which the Linux regression step cannot show. A step asserts both, and that `brew --prefix` is not
    turing's Intel `/usr/local`, so a green run also shows the scripts are prefix-independent.
  - No workflow path filter: a detection step sets `relevant` from the pull request or merge-group diff,
    and every later step is gated on it, so the job reports success when no host-tooling path changed.
  - Absent from the Quality Gate `needs:` until 10 consecutive green runs; it then joins them, never as a
    separate ruleset context.
  - `tests/test_ci_host_tooling_macos.py` (new) gates the job's shape and runs the detection shell under a
    stub `git`. It is wired into `ci.yml` and `docs/REFERENCE.md`.

- **`util/host_state_probe.bash` and `util/host_state_check.py`, the host gates** (turing bring-up task G1 of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`; the gates of §9.3).
  - The probe collects a macOS host's state, read-only, as raw command captures in one JSON object. Under
    `~/.ssh` and `~/.gnupg` it tests names and permission bits only, and it runs no credential probe. It
    graduates `util/ad-hoc/2026-10-15_turing_host_state_probe.bash`.
  - The check judges those captures against `conf/hosts/<host>/expected.yaml`, new for turing. It evaluates
    G-ALIAS, G-SIGN, G-SEC, G-TOOLS, G-ENV, G-NET and G-MEM condition by condition, and names the plan task
    behind each failure. `--check` exits 1 while a gate fails.
  - expected.yaml is validated before anything runs. A VM that cannot fit the machine is regression R-G1,
    the X2 class (the primer's 44 GB VM on a 16 GiB host), and exits 2.
  - Turing's readiness on 2026-10-20 was 0 of 7. Each failure is an open plan task: A1; C1, C2 and C3;
    D4; E4; A6 and F2; node mode (F3); and the I-SIGN record (signing plan K10).
  - `tests/test_host_state_probe.py` and `tests/test_host_state_check.py` (new) are wired into `ci.yml`,
    the advisory `host-tooling-macos` job and `docs/REFERENCE.md` (220 suites).
  - `util/ad-hoc/2026-10-20_turing_g1_mutation_check.py` (new) shows that they kill 57 of 57 mutants.

- **Turing bring-up H2: the three SME agents of plan §11** (`notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - `.claude/agents/macos-host-sme.md` (new) measures a macOS host against `conf/hosts/<host>/expected.yaml`
    with `util/host_state_check.py --json`, and explains each failing gate condition with its plan task, actor
    and remediation. It writes one `reports/` file and changes nothing on the host.
  - `.claude/agents/signing-auth-sme.md` (new) diagnoses git transport and commit signing from the repo's
    non-credential checkers and read-only `gh api` GETs. Its one `reports/` file ends with the OWNER command
    list: every check an agent may not run.
  - `.claude/agents/k8s-node-sme.md` (new) reviews the Mac worker VM (sizing, kubelet reservations, taints,
    join steps) against the juniper-k8s primer and decision D1, and reconciles errata X1-X5, in one `notes/`
    audit. It holds WebFetch and no Bash.
  - `tests/test_macos_host_sme_contract.py`, `tests/test_signing_auth_sme_contract.py` and
    `tests/test_k8s_node_sme_contract.py` (new) share `tests/agent_contract_support.py` (new). Each pins its
    agent's exact tool set and Must-never items, and runs `util/claude_agent_guard.py` to show that the guard
    denies each item under the rule the agent cites while passing the agent's own procedure. They are wired
    into `ci.yml` and `docs/REFERENCE.md` (223 suites).
  - `util/ad-hoc/2026-10-20_turing_h2_mutation_check.py` (new) shows that they kill 28 of 28 mutants, six of
    them in the guard.

- **`util/mcp_setup.bash`: each checkout's Serena entry, pinned and bound** (turing bring-up task H4 of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`; decision D10).
  - It writes `<checkout>/.mcp.json`'s `serena` entry: `uvx --from git+https://github.com/oraios/serena@<commit>
    serena start-mcp-server --context <context> --project <checkout> --open-web-dashboard False`. Other
    servers are kept, a changed file is backed up first, and a second run writes nothing. `--check` and
    `--remove` complete it.
  - `--project` fixes audit A2-F1 (Serena started with no active project), and running it per checkout fixes
    A2-F4 (no worktree had a `.mcp.json`), both from `notes/JUNIPER_2026-08-09_JUNIPER-ECOSYSTEM_HEADLESS-SIGNING-AND-SERENA-HARNESS-AUDIT.md`.
  - The pin comes from `conf/hosts/<host>/mcp.json` (new for turing): Serena v1.7.0 at its full commit, on the
    claude-code context, whose `excluded_tools` hold `execute_shell_command`. `.serena/project.yml` now
    excludes it too, and `.gitignore` covers the script's `.mcp.json.bak-*` backups.
  - On turing the pinned Serena does not start yet: its exact `cryptography==50.0.0` pin ships no Intel-macOS
    wheel, and building it needs Rust 1.83 (the host has 1.71). The live `claude mcp list` check waits on
    that.
  - `tests/test_mcp_setup.py` (new) is wired into `ci.yml`, the `host-tooling-macos` job and
    `docs/REFERENCE.md` (224 suites). `util/ad-hoc/2026-10-21_turing_h4_mutation_check.py` (new) shows that it
    kills 20 of 20 mutants.

- **The D11 item 4 agent guard for turing** (task C8, option (b) of
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`). Pattern rules alone cannot carry D11:
  `Read(~/.ssh/**)` does not bind Bash, and `gh api` takes its flags in any order. The macOS sandbox alternative,
  option (a), would break agent `git fetch` and push over ssh.
  - `util/claude_agent_guard.py` (new) is a PreToolUse hook with 15 rules. It only denies, never allows, and it
    fails closed.
  - `util/install_claude_agent_guard.bash` (new, Overtoad-run) installs a checksummed copy, self-tests it, and prints
    or merges the settings entry plus 8 `permissions.deny` rules.
  - `tests/test_claude_agent_guard.py` (new) is wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-17_turing_c8_guard_mutation_check.py` (new) shows that the suite kills 18 of 18 mutants.
    `util/ad-hoc/2026-10-17_turing_c8_guard_review_probe.py` (new) is an independent black-box review, 71 of 71.

- **`util/macvm_ctl.bash`: gated start / stop / status for turing's k8s worker VM** (bring-up task
  F5a, `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - `start` never calls `VBoxManage startvm` unless gate G-MEM passes: free + inactive memory
    covers the VM plus 4 GiB, at most 2 GiB of swap is in use, and Docker Desktop is not running.
    Otherwise it names each failing condition with its value and threshold and exits 1. A running
    VM exits 0 with no gate, so F7's LaunchDaemon can call `start` at every boot.
  - `tests/test_macvm_ctl.py` (new) pins R-F5 with every tool stubbed, so it runs on Linux CI. It is
    wired into `ci.yml` and `docs/REFERENCE.md`.
  - `util/ad-hoc/2026-10-17_turing_f5a_mutation_check.py` (new) shows that the suite kills 22 of 22
    mutants.
  - `util/ad-hoc/2026-10-17_turing_wire_suite.py` (new) applies the plan's CI wiring rule to `ci.yml`,
    `docs/REFERENCE.md`, `CHANGELOG.md` and `AGENTS.md` the same way for each Session 1 suite PR, and
    refuses when an anchor is missing or the suite is already wired.

- **The re-land of juniper-ml#2222 with GitHub-signed commits, carrying the turing bring-up plan's
  A4 and B9 corrections** (`notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  juniper-ml#2222's branch held three unsigned commits from turing, so `required_signatures`
  blocked it with every check green. That PR is closed in favor of this one.
  - `util/juniper_clone.bash` (new, A4) clones through the `github_juniper-<repo>` ssh alias. It
    then reads the persisted `remote.origin.url` back and exits 1 unless that value is in alias form.
    It replaces the branch's `util/git_clone_with_specified_id.bash`, which is not landed. That
    helper persisted `git@github.com:`, which bypasses the alias, and that is how juniper-k8s's
    origin broke on turing (plan §4.1).
  - `util/find_encryption_readme_notes.bash` (rewritten, B9) no longer runs `eval` on `find`
    output. A file named `$(:>x)encryption.bash` was executed, not listed. Paths are now
    NUL-delimited and absolute, the default root is `$HOME`-relative, and the exit codes are
    0 / 1 / 2.
  - `tests/test_juniper_clone.py` and `tests/test_find_encryption_readme_notes.py` (new) are wired
    into `ci.yml` and `docs/REFERENCE.md`. They pin R-A4 and R-B9. The B9 suite carries a
    negative control: the same file names do execute through the original eval loop.
  - `util/ad-hoc/2026-10-16_turing_a4_b9_mutation_check.py` (new) shows that the two suites
    kill 17 of 17 mutants.
  - `prompts/manual/prompt133_2026-10-15.md`, the turing bring-up session prompt, lands
    unchanged from the branch.

- **A gitleaks content rule for backup credentials, a gitleaks pre-commit hook, and a suite that
  pins both** (backup recovery B9, design P0.5a item 6).
  - `.gitleaks.toml` gains `juniper-secret-assignment`. It fires when `SETTINGS_ENCRYPTION_KEY[_OLD]`,
    `PASSPHRASE[_OLD]`, `DUPLICATI_WEB_CREDENTIAL` or Duplicati's `DUPLICATI__` option forms are
    assigned a literal of 12 or more characters, and also for the argv forms `--passphrase=`,
    `--webservice-password[-init]=` and `--settings-encryption-key=`. It matches quoted or unquoted
    values, after `export`, in a systemd `Environment=` line, or in a comment. It also fires on a
    diceware-style passphrase (lowercase words joined by `-` or `_`) and on a 12-15 character
    word-only value; review narrowed both exemptions, because generic-api-key covers neither under
    the PASSPHRASE names. It stays silent on expansions, templates, placeholder words, code and
    one-word fixtures.
  - Across every commit on every remote branch and tag, the rule reports 8 historical lines: the two
    commits that carried the 2026-09-20 settings-key literal, and six test fixtures and synthetic
    keys. `.gitleaksignore` (new) holds all of them as commit-scoped entries, each group under a
    comment naming its class.
  - `.pre-commit-config.yaml` adds the upstream `gitleaks` hook at `v8.24.3`. `ci.yml` now states
    the same version as `GITLEAKS_VERSION`, instead of inheriting the action's default.
  - `tests/test_gitleaks_secret_assignment_rule.py` (new) is wired into `ci.yml` and
    `docs/REFERENCE.md`. A new Security Scan step runs its RealEngine tests against the action's own
    binary.
  - New: `util/ad-hoc/2026-10-10_gitleaks_probe.py`, `…_gitleaks_finding_inspect.py`,
    `…_gitleaks_rule_mutation_check.py` and `…_secret_assignment_corpus_survey.py`. These are the
    measurements behind the change; none of them prints a value.
  - The Overtoad action, not done here: enable `secret_scanning_non_provider_patterns` on the repository.

- **`util/ad-hoc/2026-10-08_run_ci_regression_suites.py`, and the flood-3 record's follow-up
  statuses.**
  - The script runs exactly CI's hand-maintained regression list locally, one process per suite as
    CI does. A repo-wide lint suite judges files a change never touched, so "the suites I edited
    pass" is not the question CI asks.
  - `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` now records the
    Overtoad-requested follow-up:
    - three `ANTHROPIC_API_KEY` secrets added;
    - the five §4 defects fixed, across nine repos;
    - the data-client `t` / `dt` check accepted as written;
    - juniper-service-core 0.7.1, juniper-observability 0.4.1 and juniper-data 0.17.0 cut and parked
      at the `pypi` gate;
    - six new open findings.

- **Cursor flood-3 disposition record and its tooling**
  (`notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md`, new; 46
  `util/ad-hoc/2026-10-08_*` files and `util/ad-hoc/flood3_canopy_slowlog_plugin.py`, new). How the
  116 Cursor-fleet draft PRs opened 2026-10-04..06 across eight repositories were evaluated and
  disposed of on 2026-10-08: 25 merged as themselves, 78 carried into six consolidation PRs (ml#2182,
  ml#2184, data#475, canopy#729, cascor#709, data-client#230), 10 superseded and 3 closed as
  incorrect. The record holds a per-PR table rendered from the verdicts and each PR's live state, the
  defects the evaluation found on `main` (three are Overtoad decisions: an `ANTHROPIC_API_KEY` secret in
  three client repos, the data-client `t` / `dt` tolerance, and releases that would ship the
  non-ASCII-key and Sentry frame-locals fixes), and the process traps hit. The tooling: the census,
  the signed one-commit re-cut, the gated close, the renderer, post-merge blob verification, and the
  evaluators' mutation checks and repros.

- **Operator documentation consolidated from the Cursor flood-3 docs PRs** (ml#2125, #2132, #2135,
  #2142, #2148, #2152, #2155, #2158, #2160, #2162, #2165, #2167, #2170, #2172, #2175, #2177, with
  the verified unique content of the superseded #2119, #2122, #2128, #2137, #2141 and #2146), every
  claim re-derived from `main` and corrected where the branch had gone stale: `docs/REFERENCE.md`
  0.6.62, the developer cheatsheet, the documentation overview, the quick start, `util/ad-hoc/README.md`,
  and the `juniper-ci-tools`, `juniper-observability` and `juniper-service-core` READMEs. Fixes four
  places on `main` that said a pin-stable lockfile week opens no PR (all 12 scheduled runs opened
  one) and three false Equities Symbol Cap rows.

- **25 regression suites harvested from the Cursor flood-3 test PRs** (ml#2121, #2124, #2127, #2133,
  #2136, #2138, #2140, #2143, #2144, #2147, #2149, #2150, #2153, #2156, #2159, #2163, #2166, #2169,
  #2171, #2173, #2174, #2178, #2180), each re-run on `main`, mutation-checked against the code it
  pins, and wired into `ci.yml` and both `docs/REFERENCE.md` lists. They cover the Yamaguchi Duplicati
  API clients, watchdog and pre-backup guard; the recurrence env preflight, degraded outcome, launch
  record and crossval diagnostics; the CAN-015 replay re-drive; worktree cleanup's refusal to delete
  unmerged work; the consensus archiver's credential screen; the main-verify screen verdicts; and the
  Actions-outage rerun helper. Corrections over the PR heads include a sandboxed deploy-script run
  replaced by a static check (no test may execute it), a `requests` stand-in that crashed on
  Python < 3.14, CodeQL-flagged fixture modes, and an untested `--accept-degraded` flag now pinned.

- **Both launchers refuse a stale recurrence env before `serve` (W0.2)**
  (`util/recurrence_env_preflight.bash`, new; `util/experiment_stack.bash`;
  `util/isolated_stack.bash`; `tests/test_recurrence_env_preflight.py`, new, wired into `ci.yml`
  and `docs/REFERENCE.md`; `tests/recurrence_env_fakes.py`, new). W0.2 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`,
  closing F-E2 and the launcher half of F-E5. On 2026-10-03 the default env, `JuniperCascor1`,
  served `juniper-recurrence-model` 0.1.5 (no `derive_full_split`) and `juniper-service-core`
  0.5.0 under an app pinned `>=0.3.0,<0.4.0` / `>=0.6.0,<0.8.0`. Both launchers accepted it
  because the console script existed and `/v1/health/ready` answered, and every
  `POST /v1/crossval` then 422'd. `recurrence_up` now checks the interpreter the console script
  runs under, each probe as `python -s` from `/`: `pip check` scoped to the recurrence closure (a
  line counts when its requiring or its "but you have" distribution is in it, so the env's CUDA
  conflicts never refuse), the model / service-core pins the installed `juniper-recurrence`
  declares, and the `derive_full_split` import. A finding fails the leg, so the partial run is
  torn down, and the lines are printed verbatim to stdout and to the new
  `$RUN_DIR/logs/launch.log`. `--skip-env-preflight` (or `JUNIPER_EXP_SKIP_ENV_PREFLIGHT=1` /
  `JUNIPER_E2E_SKIP_ENV_PREFLIGHT=1`) keeps every check and prints each finding as
  `WARNING: ENV PREFLIGHT SKIPPED —` instead. **The as-served `JuniperCascor1` is refused until
  W0.1's env repair lands**, by design: it still carries `juniper-service-core` 0.5.0.
- **`ceremony.py --target-sha`: the tag, the CI gate and the notes describe one commit**
  (`util/release_train/ceremony.py`). By default the Release tags the owning repo's `main` as it is
  at cut time, while the notes come from the `--ecosystem-root` checkout. The two agree only if
  nothing merged in between, and on 2026-09-23/24 three juniper-data PRs did: #428, #431 and #434,
  between the Overtoad's approval of the 0.16.0 notes (pinned at `7125e161`) and the cut. #428 left a
  duplicate `## [0.16.0]` heading on `main`, and the section parser takes the first match, so a cut
  of `main` would have published only #428's bullets. With a full 40-character sha, the tag lands on
  that commit (`gh release create --target`). The S8 precondition then reads **every** completed CI
  run of that commit (`gh run list --commit`) instead of `main`'s newest run, and the dry run names
  the commit. `commit_ci_verdict` calls the commit green only if at least one run succeeded and none
  is red (`failure`, `timed_out`, `startup_failure`). A run superseded by a later merge is
  `cancelled` although nothing failed. `7125e161` itself has a green push run and a later
  `repository_dispatch` run canceled that way, so a newest-run probe would have halted a green
  commit. The flag needs exactly one `--package` and refuses an abbreviated sha before anything is
  written, because `gh` rejects one only after the archive PR has been armed. `TargetShaTest` (12
  tests) pins the seam's argv, the verdict, the gate, the plan, execute and the CLI. Five mutations
  each fail it: dropping `--target`; gating on `main`'s newest run; not passing the target through
  execute; letting green outvote red; and reading only the newest run. Recorded in §11.7 of
  `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md`.
- **The publish-environment drift gate covers the `dockerhub` environments**
  (`tests/test_publish_env_policy_drift.py`). Wave 4's Docker Hub credential will live in a
  tags-only `dockerhub` environment in the five image repos (Option B, Overtoad ruling 2026-09-22), and
  nothing watched those settings. The gate now checks each one against its own tag set, `v*` and
  `juniper-*-v*`, where `pypi` has six. It also checks that no `DOCKERHUB_*` secret or variable sits
  at repository scope, where every workflow on every ref could read it. That check reads names only:
  `gh` applies the `--jq` filter, so a variable's value never reaches the test. A third check
  confirms that no repo outside the five has the environment. A missing environment is reported as
  a failure, because a workflow run that names it makes GitHub recreate it with no protection rules.
  The repair hint points at §5.2B of
  `notes/JUNIPER_2026-09-22_JUNIPER-ECOSYSTEM_DOCKERHUB-SECRET-REGISTRATION-PROCEDURE.md`, because
  the `pypi` helper would add six patterns. Live, with `JUNIPER_DRIFT_TEST_FORCE_LOCAL=1`, 33 tests
  pass, up from 17, with every repo read. Three mutations fail as they should: one shared tag set, a
  prefix pointed at the real `CROSS_REPO_DISPATCH_TOKEN`, and an environment name that exists. Per-PR
  CI cannot read the image repos, so the `dockerhub` half is a local gate and skips there by name.
  §6 and §10 of the procedure are updated.
- **`util/thread_width.py`: the perf lane's shared thread-width helper, plus a CI gate that stops
  instruments bypassing it** (`tests/test_thread_width.py`, new, the 168th suite in `ci.yml`,
  `docs/REFERENCE.md` and `AGENTS.md`; `util/ad-hoc/2026-09-23_thread_width_mutation_check.py`,
  new, which kills 12 of 12 mutants).
  - Two ways of reading an OpenMP width had destroyed measurements, and both had been written down
    only as prose. `torch.get_num_threads()` re-pins a thread torch has not initialized (16 → 8).
    `CDLL("libgomp.so.1")` need not be torch's runtime: torch 2.11.0+cu130 maps its BUNDLED
    `torch/lib/libgomp.so.1`, and opening the soname before `import torch` makes torch bind the
    env's copy instead.
  - `OpenMPRuntime()` opens only an already-mapped runtime, with `RTLD_NOLOAD`, and refuses when
    none, two or an unmapped one is in play.
  - `install_torch_getter_guard()` makes the getter raise off the main thread. The guard is
    unconditional because under `OMP_NUM_THREADS=2`, cascor's default since cascor#683, the
    re-pin is 2 → 2 and invisible.
  - The gate AST-scans `util/ad-hoc/` and `util/experiments/`. Six pre-helper instruments are
    grandfathered by name and must each still offend. `--self-check` measures every claim above
    in an env with torch.
- **PF-2 axis 3, built and RUN** (`util/experiments/suites/perf/pf2-axis3-cascor-spiral-count.yaml`
  and `util/ad-hoc/2026-09-23_pf2_axis3_reduce.py`, both new; PF-2 re-spec §4.2).
  - The Overtoad decision D4 ruled this axis in, and it was dropped from two successive handoff work
    lists.
  - Test roc_auc is 0.961 / 0.834 / 0.672 / 0.746 for 2 / 3 / 4 / 5 spirals. The three passes are
    bit-identical, which shows the observable is load-insensitive. It is one seed, so 5 scoring
    above 4 is not yet a finding.
  - The reducer reads `eval_metrics.final` (`split == "test"`). A run's top-level f1 / roc_auc
    are the selected-on validation split, and the reducer's first draft read those.
- **Two instruments**: `util/ad-hoc/2026-09-23_d6_advisory_firing_count.py` counts D6 advisory
  firings per head SHA and per matrix leg, from workflow runs rather than PR commits. A
  force-pushed head survives there, and a `ci-probe/*` positive control is excluded.
  `util/ad-hoc/2026-09-23_data_additive_overflow_repro.py` is juniper-data#432's reproduction
  through the real route.

- **The backup design's STOP is cleared: its five procedure defects are fixed in the artifacts §8
  installs, and the validation rounds that checked them are folded in** (Phase B of
  `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`, rows B1,
  B3, B4, B5, B7, B8 and B10; note 8a of
  `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md`). The 2026-09-24
  STOP held §8 because its procedure could re-lock the recovered database, pass the pre-backup guard
  without its `TargetURL` check, or copy a cleartext database into the backup Source.
  - **The service lane.** `util/systemd/duplicati.default` carries D-1's `--require-db-encryption-key` and
    D-9's two web-service options. `util/systemd/duplicati.service` masks both escrow copies. The snapshot
    lane runs an installed copy under `ProtectSystem=strict` with `ReadWritePaths=`
    (`util/systemd/yamaguchi-server-db-snapshot.service` and `.timer`;
    `util/ad-hoc/yamaguchi_server_db_snapshot.py` 1.2.0, which now writes one DELETE-mode file with no
    `-wal`/`-shm`). `scripts/duplicati-wrapper.bash` 2.4.0 reads `/etc/duplicati/env` and accepts only an
    allow-list of eight tunables there. Its deny list, which `--parameters-file` had slipped past, is kept for
    its specific refusals. Both lists are pinned against a vendored copy of the product's option table
    (`tests/fixtures/duplicati_2.4.0.0_server_options.txt`). It refuses `DUPLICATI__*` exports (the server
    reads `DUPLICATI__<OPTION>` for every option, `disable-db-encryption` included) and a CR or NUL in the
    key. `util/install_duplicati_service.bash` 1.5.1 installs seven files under its blessed-checksum gate,
    gains `--dry-run`, and judges the contract by running the wrapper itself. It refuses an unblessed file
    that differs without `--update-backup-behavior`, and copies such a file aside before replacing it, saying
    where. An existing env file must be in either of O-12's two forms; the installer does not settle O-12.
    The contract's repository copy is `util/systemd/duplicati-env.contract`, because a `*.env` name is
    gitignored here.
  - **The recovery helpers.** `util/ad-hoc/2026-10-03_rekey_settings_key.bash` (1.3.0) and its gate
    `util/ad-hoc/2026-10-03_rekey_gate.py` (1.2.0) re-key Procedure A's database in two starts.
    - Before anything changes, the re-key refuses on an `enc-v1:` blob the product never rewrites: a
      `ConnectionString`, or an `Option`, `Source` or `BackupTargetUrl` row of no backup. It also refuses on a
      snapshot timer that is enabled in any form or is active.
    - Its EXIT trap reads the key layout by hash, stops the unit while a drop-in is present, reports the
      database UNKNOWN after an attempted start, and prints only the recovery that applies.
    - `util/ad-hoc/2026-10-03_password_init_hand_start.bash` (1.3.0) sets a known UI password on A2 and B,
      where `wipe-encryption` or an empty database leaves none.
  - **Round 2's BLOCKER, found by all three lanes by reading.** `systemctl revert duplicati.service` would have
    deleted the installed unit, because a dpkg vendor unit exists under `/usr/lib/systemd/system/`. The
    re-key now removes its drop-in with `rm` and `daemon-reload`, then asserts which unit systemd loads.
  - **Rounds 3 to 7, folded in.** The procedure changes:
    - **Retention (Overtoad ruling, 2026-10-08).** Retention is suspended through recovery, in the job and in the
      server's default options. It is restored as `2W:1D,6M:1W,2Y:1M,5Y:2M` only after AC-4's first drill
      passes, and the five dlists that first pass deletes are copied aside first.
    - **The start-up sequence.** Step 8 stores `paused-until=0` while no server runs. Step 10 ends with a
      restart, so the first backup runs the edited job and not a copy queued before the edits.
    - **Procedure B.** Its rebuild runs while paused. Verify runs in a resume/pause cycle. Repair runs
      `--dry-run` first and copies every file it would delete aside; it is now named as §8's third,
      conditional exception.
    - **The rest.** §7.3.6 deletes `pbkdf-config` too. The index's `-wal`/`-journal` are copied with it,
      including into the A0 scripts' throwaway copy.
  - **The design** is regenerated from `main`'s copy by
    `util/ad-hoc/2026-09-22_stage_design_artifacts.py --from-repo` and
    `util/ad-hoc/2026-10-03_clear_stop_and_sync_backup_design.py`. The second makes 79 edits: one declared
    change to a fenced block, so that step 10's guard dry-run refuses an empty or unsubstituted id or URL, and
    78 to prose. Its gates now also refuse a reworded deleted marker, a changed STOP block, and a
    `FIXFWD_PR` that is not `ml#<digits>`.
  - **Tests and record.** There are five new hermetic suites, wired into `ci.yml`; none runs a Duplicati
    binary or depends on `/mnt/Backups` being mounted:
    - `tests/test_duplicati_wrapper_contract.py` (53 tests);
    - `tests/test_duplicati_installer_real_path.py` (18);
    - `tests/test_backup_rekey_real_path.py` (25);
    - `tests/test_a0_restore_scripts.py` (17);
    - `tests/test_clear_stop_backup_design.py` (9).

    Every report from rounds 2 to 7, the fold-in lanes' reports and the handoff validations are archived
    verbatim in `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_BACKUP-PHASE-B-CONSENSUS-RECORD.md`.

### Changed

- **`[recurrence]` now floors `juniper-recurrence>=0.8.0`** (`<0.9.0`) **and `juniper-recurrence-model>=0.6.0` (`<0.7.0`)**, the
  W5.2 release pair (P5 of `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  approved 2026-10-20 with the session's merge approval, the ruling 0.7.0 reopened). The pins were
  `juniper-recurrence>=0.7.0,<0.8.0` and `juniper-recurrence-model>=0.5.0,<0.6.0`.
  - **Why both move.** recurrence 0.8.0's `requires_dist` is `juniper-recurrence-model>=0.6.0,<0.7.0`:
    its crossval pool is model 0.6.0's composed `trainval` view and its per-entity folds read the
    `ticker_code` / `window_end_date` keys that 0.6.0 writes. Lifting the recurrence ceiling alone would
    leave the extra unsatisfiable under the old model cap `<0.6.0`. The model range is the one 0.8.0
    requires, not a wider one.
  - **What 0.8.0 brings** to `pip install juniper-ml[recurrence]`: `POST /v1/crossval` selects over the
    `trainval` pool, so the reserved `test` partition is never in a fold; a multi-ticker artifact's folds
    are cut on the global date per entity with the embargo purged per entity; `embargo` defaults to the
    look-back (an explicit smaller value is honored and logged); the optional `embargo_days`; a `folding`
    block on the response and on `GET /v1/crossval/status`; `dataset.split` reads `trainval`. The
    `[torch]` extra resolves again (0.7.0's was disjoint from its base floor).
  - **Pre-flighted against real PyPI** on 2026-10-20 with
    `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`: `[recurrence]` resolves in 32 packages on Python 3.12, 3.13 and 3.14, with recurrence 0.8.0, model
    0.6.0, client 0.3.0, data-client 0.6.0, model-core 0.3.2 and service-core 0.7.1; `[all]` resolves in 76 on
    each, the same versions plus canopy 0.9.0, cascor 0.11.0, cascor-worker 0.6.1 and juniper-data 0.17.0.
  - The client floor `juniper-recurrence-client>=0.3.0,<0.4.0` stays (no client contract changed). The
    release train cuts the version that carries this (0.11.0 in the plan). `docs/QUICK_START.md`'s sample
    `pip list` block moves its two recurrence lines with the pins. Applied by
    `util/ad-hoc/2026-10-20_raise_recurrence_floor_0_8_0.py`, which asserts each site's exact text and
    requires exactly one match apiece.

- **`[recurrence]` now floors `juniper-recurrence>=0.7.0`** (`<0.8.0`) **and `juniper-recurrence-model>=0.5.0` (`<0.6.0`)**, the
  P5 release pair (W5.8 (B), W5.9, W5.10 of `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  approved 2026-10-19 with the session's merge approval, the ruling 0.7.0 reopened). The pins were
  `juniper-recurrence>=0.6.1,<0.7.0` and `juniper-recurrence-model>=0.3.0,<0.5.0`.
  - **Why both move.** recurrence 0.7.0's `requires_dist` is `juniper-recurrence-model>=0.5.0,<0.6.0`:
    its `default_ridge` is `"gcv"`, which is safe only on model 0.5.0's train-fold standardization of the
    linear readout's memory block. Lifting the recurrence ceiling alone would leave the extra
    unsatisfiable under the old model cap `<0.5.0`. The model range is the one 0.7.0 requires, not a
    wider one: 0.7.0 refuses model 0.6.0, which is recurrence 0.8.0's floor (W5.2, on an open PR); the
    next raise moves both again.
  - **What 0.7.0 brings** to `pip install juniper-ml[recurrence]`: `POST /v1/crossval` on the equities
    row no longer blows up under the default readout (the W5.1 note's −2.1e4 becomes −0.195 on the E-H
    artifact), and every fit carries a `diagnostics` block (`readout`, `theta`, `ridge_mode` /
    `ridge_selected`, `gamma`, `gcv_at_edge` / `null_model`).
  - **0.7.0's own `[torch]` extra is unresolvable** (`juniper-recurrence-model[torch]>=0.4.0,<0.5.0`
    against the base `>=0.5.0`); `[recurrence]` installs the base distribution and is unaffected. The
    fix rides on juniper-recurrence#215 for 0.8.0.
  - **Pre-flighted against real PyPI** on 2026-10-19 with
    `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`: `[recurrence]` resolves in 32 packages on Python 3.12, 3.13 and 3.14, with recurrence 0.7.0, model
    0.5.0, client 0.3.0, data-client 0.6.0, model-core 0.3.2 and service-core 0.7.1; `[all]` resolves in 76 on
    each, the same versions plus canopy 0.9.0, cascor 0.11.0, cascor-worker 0.6.1 and juniper-data 0.17.0.
  - The client floor `juniper-recurrence-client>=0.3.0,<0.4.0` stays (no client contract changed). The
    release train cuts the version that carries this (0.11.0 in the plan). Applied by
    `util/ad-hoc/2026-10-19_raise_recurrence_floor_0_7_0.py`, which asserts each site's exact text and
    requires exactly one match apiece.

- **`util/experiments/run_experiment.py` omits `embargo` from the crossval request when the config
  omits it** (W5.2 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`).
  It used to send `embargo: 0`, which overrode the service's default; from juniper-recurrence 0.8.0
  that default is one look-back per entity (the gap that keeps an eval window's history clear of
  every train window), so a suite row that names no embargo now gets it. A config that names a value
  -- the E-G scheme × embargo sweep -- still sends it, and on recurrence ≤ 0.7.0 an omitted value is
  still the service's 0. `tests/test_run_experiment.py` pins the omission.

- **`[recurrence]` now floors `juniper-recurrence>=0.6.1`**, the release that carries the recurrence floors ruling
  (M1 of `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`; Overtoad ruling 2026-10-18 UTC). The floor was `>=0.6.0`.
  - **Why 0.6.0 was not enough.** 0.6.0 shipped without the Overtoad's 2026-10-10 floors ruling: it still
    admitted `juniper-recurrence-model>=0.3.0` and `juniper-data-client>=0.4.2`. Over a 0.5.0
    environment, `pip install -U juniper-recurrence` kept model 0.3.0 and data-client 0.5.0,
    `pip check` was clean, and the service started without the W1.4 rules (`float32`, finite `dt`,
    `target_dt`, `seq_lengths`) and without the model 0.4.0 target checks. juniper-recurrence#206
    raised the floors to model `>=0.4.0` and data-client `>=0.6.0`, and 0.6.1 published them on
    2026-10-18. Its `requires_dist` on PyPI carries both.
  - **The meta-package's own model (`>=0.3.0`) and data-client (`>=0.5.0`) floors stay**, as the
    extras ruling of 2026-10-18 kept them. recurrence 0.6.1's floors do the forcing: with this floor,
    `pip install -U juniper-ml[recurrence]` cannot resolve the stale pair either.
  - **Pre-flighted against real PyPI** on 2026-10-18 with
    `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`: `[recurrence]` resolves in 32 packages
    on Python 3.12, 3.13 and 3.14, with recurrence 0.6.1, model 0.4.0, client 0.3.0, data-client 0.6.0
    and service-core 0.7.1.
  - The release train cuts the version that carries this (0.11.0 in the plan). Applied by
    `util/ad-hoc/2026-10-18_raise_recurrence_floor_0_6_1.py`, which asserts each site's exact text and
    requires exactly one match apiece.

- **`util/isolated_stack.bash` hands the `--with-recurrence` leg `JUNIPER_RECURRENCE_SNAPSHOTS_DIR=${RUN_DIR}/snapshots`
  and creates that directory before `serve`** (item 2c of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`, Overtoad
  ruling 2026-10-18: the name is W1.10's, which `util/experiment_stack.bash` already ships; canopy Lane B
  adopts it in juniper-canopy#751). Unexported, the service wrote a CWD-relative `recurrence-snapshots/`
  (F-D9). `tests/test_isolated_stack_script.py` pins the variable and the directory.

- **BREAKING (resolution): `[servers]` now floors `juniper-canopy>=0.9.0`, and `[recurrence]` admits the W1.13 releases, with
  `juniper-recurrence>=0.6.0,<0.7.0` and `juniper-recurrence-model>=0.3.0,<0.5.0`** (W1.13 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`). The meta-package could not install either new recurrence release. `[recurrence]`
  capped `juniper-recurrence<0.6.0` and `juniper-recurrence-model<0.4.0`, and both caps were
  escaped: model 0.4.0 was published on 2026-10-13, and recurrence 0.6.0 and canopy 0.9.0 on
  2026-10-17.
  - **The two ceilings rise to the next minor**: `<0.5.0` for the model, `<0.7.0` for the app.
  - **Two floors rise, each to a security release** (Overtoad ruling, 2026-10-18 UTC).
    - `juniper-canopy>=0.9.0`, up from `>=0.8.1`. 0.9.0 is rated High. It refuses an outbound key
      with padding, a line break or a non-ASCII character where the key is read. It keeps a
      padded `CANOPY_API_KEY` out of the logs and Sentry, compares every API key without
      short-circuiting, and picks up the juniper-observability 0.4.1 and juniper-service-core 0.7.1
      patches.
    - `juniper-recurrence>=0.6.0`, up from `>=0.5.0`. 0.6.0 is rated Medium. It carries W1.14: a
      5xx no longer relays the data client's text, which could quote a padded
      `JUNIPER_DATA_API_KEY`, and a padded key is refused at load. It also picks up the same two
      shared patches.

    The model and data-client floors do not move, because recurrence 0.6.0 itself admits model
    `>=0.3.0` and data-client `>=0.4.2`.
  - **Pre-flighted against real PyPI** on 2026-10-18, with
    `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py` (new). It runs pip's resolver over
    Linux x86_64 wheels (every `manylinux_2_39` to `manylinux_2_17` tag, plus the legacy aliases)
    and installs nothing.
    - **`[servers]`** resolves in 61 packages on Python 3.12, 3.13 and 3.14: canopy 0.9.0, cascor
      0.11.0, data 0.17.0, service-core 0.7.1, observability 0.4.1.
    - **`[recurrence]`** resolves in 32 packages on all three: recurrence 0.6.0, model 0.4.0, client
      0.3.0, data-client 0.6.0, service-core 0.7.1.
    - **`[all]`** resolves in 95 packages on all three, with juniper-cascor-worker 0.6.1 and torch
      through it. This was measured on a Linux host, because the run on this change's own host
      could not complete torch's download.
  - The release train cuts the version that carries this (0.11.0 in the plan), and the `0.11.x` row of
    `docs/REFERENCE.md`'s compatibility matrix lands with that bump. Applied by
    `util/ad-hoc/2026-10-18_raise_recurrence_canopy_pins_w1_13.py`, which asserts each site's exact
    text and requires exactly one match apiece.

- **BREAKING (resolution): `[servers]` now floors `juniper-data>=0.17.0`, so the meta-package stops admitting the
  juniper-data releases that serve `equities_seq` as `classification`** (W1.11 and F-P4 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`). Every published juniper-data up to 0.16.0 serves `equities_seq` with
  `task_type: classification` and `n_classes: 2`, and the two the old `>=0.15.0` floor admitted,
  0.15.0 and 0.16.0, serve it at generator `5.0.0` (0.14.0 was `3.0.0`). juniper-data#437 (Overtoad ruling X8)
  relabeled it `regression` at `6.0.0` after v0.16.0 was cut, and 0.17.0 is the release that
  carries it. The arrays did not change, and a recurrence fit reads `y_reg_*` under either
  version. What changed is the producer's stored metadata, and with it the `dataset_id`, which
  hashes the generator version. canopy already labels the pair `regression`, so a stack resolved
  under the old floor disagrees with its own producer about the dataset. The floor reaches `[all]`.
  The same release also carries juniper-data#451: under `fundamentals_fill="drop"`, an equities
  request whose `purchase_date` is a weekday or more after `start_date` is refused with a 400
  (W1.8). **Held for publication, then pre-flighted:** this was drafted on 2026-10-08, when
  PyPI's latest was 0.16.0 and the floor could not be satisfied; no CI job installs `[servers]`.
  PyPI has served 0.17.0 since 2026-10-10 09:02Z. Against real PyPI, `juniper-canopy>=0.8.1` +
  `juniper-cascor>=0.11.0` + `juniper-data>=0.17.0` then resolved in 61 packages on Python 3.12,
  3.13 and 3.14 alike, with `juniper-service-core` 0.7.1 and `juniper-model-core` 0.3.2, both
  inside the `[tools]` caps.
  Over an installed juniper-data 0.16.0, the published 0.10.0 `[servers]` leaves 0.16.0 in place,
  and this tree's `[servers]` upgrades it to 0.17.0. The published wheel serves `equities_seq` at
  `6.0.0` / `regression` (`util/ad-hoc/2026-10-10_verify_data_0_17_0_published_wheel.py`; the
  0.16.0 control fails on the label). The version that carries the floor (0.11.0 in the plan) is
  cut by the release train, and the `0.11.x` row of `docs/REFERENCE.md`'s compatibility matrix
  lands with that bump. Applied
  by `util/ad-hoc/2026-10-08_raise_data_floor_0_17_0.py`, which asserts each site's exact text
  and requires exactly one match apiece.

- **PF-2 axis 2 is RUN, with no knee, so the Overtoad's in-process follow-up does not fire**
  (`notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md` §3 RESULT; the
  `util/experiments/suites/perf/pf2-axis2-cascor-dataset-range.yaml` header;
  `util/experiments/suites/perf/README.md`; `util/ad-hoc/2026-09-23_pf2_axis2_reduce.py`, new).
  18 of 18 cells ran over 3 round-robin passes, at 1-minute load 5-8. Wall time is flat: 24.1 s
  at 250 points per spiral and 24.4 s at 5,800, x1.01, dominated by stack overhead. Training
  compute (`step_sum`) grows x1.31, with log-log slopes of -0.15 to 0.31 between neighboring
  sizes. The D4 ruling sends the top end in-process only on a knee, so it stays on the suite path.
  This holds at `spiral-smoke`'s budgets only. `step_count` is 8 in every cell because the
  budget fixes it, and it is never compared.
- **Perf lane, 2026-09-23/24: the D6 count, three Overtoad rulings, PF-2 axis 1 blocked, and the
  Python 3.14 micro reference**
  (`notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-SIX-OWNER-DECISIONS-RULED.md` §5.4 and
  new §6; `notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md` §1, §2,
  §4.2 and §5; `util/experiments/suites/perf/README.md`;
  `util/experiments/suites/perf/pf2-axis2-cascor-dataset-range.yaml`).
  - **D6 advisory, first count: 0 firings on 6 head SHAs / 28 legs.** That is too few to decide
    blocking. A throwaway `workflow_dispatch` branch with the reference drifted fired on 4 of 4
    legs, and all 4 still passed, so the zero is not vacuous. CI's CPU-only torch 2.14.0 observed
    the same 68 as the torch 2.11.0+cu130 reference.
  - **The Overtoad rulings (§6).** PF-3 waits for a quiet window. It opened at 02:39 and closed within
    minutes, so PF-3 was not launched. The micro cut went ahead LOADED:
    `Linux-CPython-3.14-64bit/0001`, cascor `0e016a7`, 1-minute load 5.5–6.6. PF-2 axis 1's
    count will be published from cascor.
  - **PF-2 axis 1 is BLOCKED on its instrument.** No structured suite artifact carries
    `epochs_completed`. The log carries it only for early-stopped candidates, and 6 of 8 ran the
    full 400 epochs.
  - **Corrections.** The re-spec §1 said a request past the bound is a 422; it is a 400 that
    carries the message. juniper-data#432 is filed. The axis-2 suite's description said 10,000;
    it now says 5,800.
- **PF-2 axis 3 seed probe: the 4/5 inversion was the seed, and one seed cannot order adjacent
  spiral counts**
  (`notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md` new §4.3;
  `util/ad-hoc/2026-09-24_pf2_axis3_seed_probe.yaml` and its reducer
  `util/ad-hoc/2026-09-24_pf2_axis3_seed_probe_reduce.py`, both new; the axis-3 suite header;
  `util/experiments/suites/perf/README.md`).
  - Over 5 dataset seeds, 4 spirals beats 5 on test roc_auc for 4 of 5 seeds (median +0.040), and
    on test f1 for 5 of 5 (median +0.108).
  - roc_auc at 4 spirals spans 0.611–0.830 across seeds, about 5× that gap. **Any accuracy gate
    on this axis needs several dataset seeds per cell.**
  - Only the dataset seed can vary: the service exposes no network `random_seed`.
  - The session handoff is
    `prompts/thread-handoff_automated-prompts/HANDOFF_2026-09-24_perf-lane-helper-binds-axis3-run-d6-control-micro-cut.md`.

- **ci.yml's `host-tooling-macos` job is required** (turing bring-up task G4's promotion step, per
  `notes/JUNIPER_2026-10-15_JUNIPER-ML_TURING-HOST-BRINGUP-DEVELOPMENT-PLAN.md`).
  - It joins the Quality Gate's `needs:` after 12 consecutive green push runs on main (3968ca04 to e3ba1936), each of which ran the suites;
    the last ran all eleven, G1's two included. It has its own `!= success` arm, because the gate tests each
    need's result itself.
  - It never reads skipped: it has no job-level `if` and no path filter, and on a pull request with no host-tooling
    change it reports success.
  - `tests/test_ci_quality_gate.py` pins the need and its success predicate, and rehearses its failure and skip;
    `tests/test_ci_host_tooling_macos.py` flips its advisory pin.

### Fixed

- **The release-train proposal keeps its PR body under GitHub's 65,536-character limit**, and refuses an
  over-long one before any write. `util/release_train/propose.py` inlined the whole drafted release notes in the
  proposal PR body, and `execute_proposal` opens the PR only after the release branch and its signed commit
  exist. juniper-ml 0.11.0's draft is 88,548 B, so its body came to 90,219 characters, which GitHub refuses
  ("Body is too long"), and `--execute` would have left `release/juniper-ml-v0.11.0` and its commit with no PR
  (the juniper-ml#2227 half-written class). A draft that would carry the body past the limit, counted in UTF-8
  bytes (never fewer than characters), is now replaced by a pointer to the `[<version>]` section that the PR's own
  CHANGELOG diff shows in full; the ceremony's archive PR still carries the final notes. `execute_proposal`
  raises before `create_branch` when a body is still over the limit. The 0.11.0 body is now 1,909 B. Four tests
  in `tests/test_release_train_propose.py`.

- **The release-train detector no longer discounts a `pyproject.toml` hunk whose table its context does not name**,
  so juniper-ml reads UNRELEASED_CHANGES (0.11.0) instead of UP_TO_DATE. `util/release_train/detect.py`'s
  `classify_pyproject_patch` took a hunk's TOML table only from a `[table]` line inside the hunk or from its `@@`
  trailer, and git's default trailer is the nearest line that starts with a letter
  (`@@ -81,9 +81,9 @@ doc-tools = [`), never a `[table]`. Every changed line of a hunk more than three lines below
  its header therefore fell to the NON-SHIP default, and a later hunk inherited the previous hunk's table. Since
  v0.10.0 the `[servers]` canopy and data floors and the `[recurrence]` recurrence and model ranges have moved
  (published 0.10.0 still pins `juniper-recurrence>=0.5.0,<0.6.0`), yet the meta-package, which ships nothing but
  `pyproject.toml` (`ship_paths: []`), read UP_TO_DATE with a CHANGELOG conflict, and `propose.py` had nothing to
  propose.
  - Each hunk now takes its table and extra from the HEAD file when the hunk's new-side lines sit at its stated
    position there (the cumulative tag..HEAD patch aligns with the checkout, as for the `.py` substantive check).
    A changed line whose table stays unknown (no aligned HEAD file, or a stale checkout) is UNCERTAIN, never
    NON-SHIP, and a `[[array.of.tables]]` header now ends the table before it.
  - Measured on the seven in-repo packages against `main`'s detector: juniper-ml moves UP_TO_DATE →
    UNRELEASED_CHANGES (0.11.0) and juniper-config-tools UP_TO_DATE → UNRELEASED_CHANGES (its `Typing :: Typed`
    classifier in `[project]`, unreleased since 0.1.0; its `[Unreleased]` is empty, so the manifest flags it
    under-documented); the other five are unchanged. The daily `release-train.yml` run is in report mode, so
    nothing is proposed by itself.
  - Nine new tests in `tests/test_release_train_detect.py`, one of them on real `git diff` output; all nine fail on
    `main`'s detector.

- **The release-train ceremony can archive notes larger than about 97 KB, and it HALTs before any write
  when an archive cannot travel in one signed commit** (juniper-ml#2227). `util/release_train/ceremony.py`'s
  `create_signed_commit` passed the base64 file as one `gh` argument, which a Linux runner caps at 128 KiB
  (`MAX_ARG_STRLEN`); the `E2BIG` escaped `_gh` after the archive branch existed, so an empty
  `release-notes/<pkg>-v<ver>` branch was left behind, and juniper-canopy 0.9.0's 103 KB notes had to be
  condensed (juniper-ml#2225). Now the base64 reaches gh as `-F contents=@<file>`, `_gh` turns an `OSError`
  into a `SourceError`, and `plan_ceremony` HALTs `archive-too-large` after the re-entry checks and before
  `create_branch` when the encoded archive exceeds 125,000 B. That default is the figure measured from turing
  for the GraphQL request body, which is not yet established as GitHub's own limit rather than that host's
  weak link (re-diagnosed 2026-10-18: GitHub's GraphQL frontend drops a request that runs past about 7-10 s);
  `JUNIPER_RELEASE_TRAIN_ARCHIVE_B64_MAX` overrides it after a runner-side measurement (Overtoad ruling
  2026-10-18). The HALT names the condenser as the remedy, never an invented body.
  `tests/test_release_train_ceremony.py` pins the file transport, the HALT, the env override, that re-entry
  is not blocked by the cap, and the `OSError` mapping; the release-train operator runbook §4 and
  `docs/REFERENCE.md` gain the reason key.

- **CI's gitleaks scan loaded zero rules, from 2026-08-13 until this change.** `.gitleaks.toml`
  had an `[allowlist]` and no `[extend]`. In that case gitleaks v8 loads only the file's own
  `[[rules]]`, and there were none.
  - Measured with 8.24.3: the old config passed a fabricated GitHub token that the built-in config
    flags (`util/ad-hoc/2026-10-10_gitleaks_probe.py vacuity`).
  - `[extend] useDefault = true` restores the default ruleset. It reports 17 findings over main's
    history and 24 over every remote branch and tag. All were classified as false positives:
    placeholder keys, fixtures, a WebSocket nonce, a commit SHA, a self-signed test CA and GPG user
    IDs.
  - Push and pull_request scans cover only the event's commits and never see them. A manual
    `workflow_dispatch` of `ci.yml` scans all history, so `.gitleaksignore` holds the 24 as
    commit-scoped entries grouped by class. The full-history scan of every branch and tag now
    reports nothing.

- **The R-S9 audit in `tests/test_configure_commit_signing.py` no longer charges the interpreter's bytecode-cache
  writes to the script.**
  - Post-merge main verification failed `test_r_s9_never_opens_credentials_never_runs_gpg_and_writes_only_its_files`
    on four of the five heads from `036e53e2` to `398c5f5d` (2026-10-21).
  - The cause: on a runner whose Python 3.12.15 toolcache had no cached `encodings/__pycache__/utf_8_sig` bytecode,
    the audited child wrote one while importing that codec for the VS Code settings read, and the audit hook counted
    it as the script's write.
  - The fix: the child runs with `-B`. Every write the script itself makes is still audited.
  - Forcing an empty bytecode cache (`-X pycache_prefix=`) reproduces the failure without `-B` and passes with it.

- **Four defects from the Cursor flood-3 evaluation**
  (`notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4):
  - **`juniper-service-core`: `FailedAuthThrottle.check()` no longer grows its table by one entry per
    client.** It ran on every request before authentication, and its `defaultdict` read inserted every
    unseen source IP, while pruning ran only from `record_failure()`. `_failures` is now a plain
    `dict` read with `.get()`. The juniper-data and juniper-cascor forks get the same fix in their
    own repos. Details are in `juniper-service-core/CHANGELOG.md`.
  - **`util/worktree_cleanup.bash` (1.1.1): the "These commits would be lost" list is no longer
    always empty.** It ran `git log <branch> --not --branches …`, and `--branches` excluded the
    refused branch itself. It now passes `--exclude=<branch>` before `--branches`.
    `tests/test_worktree_cleanup_destructive_refusal.py` pins that the unmerged commit is named.
  - **`juniper-ci-tools`: the docs deletion screen no longer reads a `#` comment inside a fenced
    code block as a heading.** Five of juniper-cascor#704's six findings were this. It now takes
    CommonMark fences into account. Details are in `juniper-ci-tools/CHANGELOG.md`; consumers pick
    it up only after a juniper-ci-tools release.
  - **`Sequence Safety` is documented as required.** `.github/workflows/ci.yml`'s file header and
    job banner said ADVISORY, although the check has been a required ruleset context since
    2026-08-18. Updated with them: `docs/REFERENCE.md` 0.6.63, `docs/QUICK_START.md` 0.3.42,
    `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` 1.0.63. The same wording is being corrected in the
    seven sibling repos that still carried it; juniper-data-client was already correct.

- **The Duplicati API client's `export` works against 2.4.0.0, and the watchdog records an absent
  job id instead of exiting silently** (the ml#2115 fix-forward, B2 of
  `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`;
  `util/ad-hoc/yamaguchi_server_api.py` 0.2.1; `util/ad-hoc/yamaguchi_watchdog.py`;
  `util/ad-hoc/yamaguchi_watchdog_deploy.bash`; `tests/duplicati_api_stub.py`). ml#2115's validation
  lane found both defects, and they merged unfixed.
  - **`export` obtains the single-operation token.** In 2.4.0.0, `GET /api/v1/backup/{id}/export` has
    no Bearer authorization. It requires a `token` query parameter holding a single-operation token
    for `export` (`BackupGet.cs`), which only the Bearer-authorized
    `POST /api/v1/auth/issuetoken/export` issues (`Auth.cs`). The client sent the Bearer header alone,
    so every export was HTTP 400. P0 step 10 of
    `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md` would then
    have started the pre-backup guard with `DUPLICATI__REMOTEURL=""`, which skips the guard's
    TargetURL comparison. The client now issues the token first, as the vendor CLI and the shipped
    UI do, and prints it nowhere. A 200 without a non-empty `Backup.TargetURL` now also fails with
    nothing on stdout. The export code follows Cursor PR #2129, which this supersedes.
  - **The stub enforces the product's rule.** `tests/duplicati_api_stub.py` answered a token-less
    export 200, so ml#2115's suite pinned a call the product refuses. Before any canned route, it now
    answers as 2.4.0.0 does: a token-less export 400, a token it never signed 500, a token issued for
    another operation 401, and an issuetoken without the Bearer token 401. A test pins each status.
  - **An absent `--backup-id` is recorded.** It was a usage error: exit 2 and no record. The primary
    checkout picked up ml#2115 on 2026-10-03, and the live timer then ran the new script through the
    pre-B2 unit, which passes no id: the 2026-10-04 12:00 check exited 2 and wrote nothing. An absent
    id is now judged like an empty one, as a durable `ALERT JOB_MISSING`. Usage errors exit 64,
    because the watchdog's 2 means UNDETERMINED. The deploy script now says to run it immediately
    after a sync, with `--backup-id 2` until the web credential exists to look the id up.
  - `util/ad-hoc/2026-10-03_b2_mutation_check.py` kills 38 of 38 mutations, up from 25. Two anchors
    moved with the code and thirteen mutations are new, five of them from the fix-forward's two
    validation lanes.
- **A recurrence run that loses an enabled phase is `degraded`, not `succeeded`, and the suite says
  so and exits non-zero** (W0.3, closes F-D1 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  `util/experiments/run_experiment.py`, `util/experiments/run_suite.py`). The driver set the outcome
  from the train phase alone, so the audited Scenario-A cell whose `/v1/crossval` 422'd on the
  missing `X_full` key was recorded `succeeded` with `exit_code: 1` and `acceptance.ok: false`, and
  `run_suite.py` copied it, printed `succeeded`, counted a success and exited 0.
  - **The phase record.** The recurrence manifest gains `phases`: `train` / `predict` / `crossval` /
    `save_model`, each `ok`, `failed` with its `error`, `skipped` (not enabled) or `not_reached`.
    `MANIFEST_SCHEMA` stays `juniper-experiment-manifest/1`, as it did for every earlier additive key.
  - **The outcome is derived from those records, never from `acceptance.ok`.** Acceptance also
    collects plot errors and, once W5.4 lands, metric-band failures, so a plot that cannot render
    still leaves the run `succeeded` (exit 1). A degraded run exits `EXIT_ACCEPTANCE` (1): the plan's
    recommended ruling R6, applied pending the Overtoad's. The cascor path is unchanged: it has no
    predict / crossval / save_model phases, and its optional `snapshot_at_end` is a non-essential
    collect step that does not fail acceptance.
  - **The suite.** `degraded` joins `TERMINAL_OUTCOMES`; the summary line reads
    `Cells: N total, X succeeded, Y degraded, Z failed/other, W not run.`; `REPORT.md` lists each
    degraded cell under `## Degraded cells` with the phase it lost; the console prints
    `degraded (crossval failed: HTTP 422: …)`; `--resume` re-runs it; the exit code stays 1.
  - **Four existing assertions changed from `succeeded` to `degraded`** in
    `tests/test_run_experiment.py` (predict, crossval, missing-CLI and failing-CLI `save_model`
    arms). They pinned the defect; each keeps its other assertions and gains the phase record.
- **The suite report carries the recurrence r2 again** (W0.4, closes F-D2 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  `util/experiments/run_suite.py`). `_headline_metrics` read `train_r2` / `cv_r2` / `r2` at the top
  of `stats["recurrence"]`, a shape `stats_summary.py` never wrote, so every recurrence cell got
  `metrics: {}` and neither `aggregate.csv` nor `REPORT.md` showed an r2. It now reads
  `final_metrics.r2` → `train_r2`, `crossval.eval_aggregate.r2` → `cv_r2`, `crossval.eval_std.r2` →
  `cv_r2_std` and `dataset_descriptor.n_windows` → `n_windows`. A null `crossval` yields no `cv_*`
  key, and the test is `isinstance`, not truthiness, so `0.0` and `-18081.0` both reach the report.
  The cascor keys are read as before.
- **The `save_model` re-run runs the CLI the launcher served from, and refuses a different
  interpreter or model version; the recurrence service gets the run's snapshots dir and the log
  knobs** (W1.9 and W1.10, closing F-D4, F-D9 and F-L11 of
  `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  `util/experiment_stack.bash`, `util/experiments/run_experiment.py`). `save_model` re-ran
  `juniper-recurrence train` through `shutil.which` on the DRIVER's PATH, which need not be the env
  the launcher served from (F-D4). The service fell back to its CWD-relative `recurrence-snapshots`
  although `create_run_dir` makes `$RUN_DIR/snapshots` for it (F-D9). And the launcher recorded no
  log settings, leaving the YAML `service:` block as the only visible route (F-L11).
  - **The record (W1.9).** After the env preflight passes, `recurrence_up` rewrites `ports.json`,
    which the driver already reads, with a `recurrence_launch` object: `conda_env`, `cli`, `python`
    (the interpreter the CLI's shebang names), `model_version` (probed without `-s` and from `/`, as
    `serve` imports; `null` when unreadable), `snapshots_dir`, `log_level`, `log_format` and
    `config_file`. It goes through the one `write_ports_json` writer, now rendered with `printf`
    (byte-identical output) into a temp file that is renamed into place, so no other key changes. A
    refused env records nothing, and a record that cannot be written fails the leg before `serve`.
  - **The re-run (W1.9).** `save_model` executes `recurrence_launch.cli`. `shutil.which` is the
    fallback only when none is recorded, and a recorded CLI that has gone missing fails the phase
    instead of falling back. Rerun parity runs first: the CLI's interpreter, resolved exactly as the
    launcher resolves it, must be the recorded one (compared as resolved paths), and its
    `juniper-recurrence-model` version must still be the recorded one. A mismatch fails the phase with
    both sides named, without running the CLI; missing evidence is reported as `unverified`, not
    guessed. A record for a service the run does not drive (`--recurrence-url` elsewhere) is set
    aside. `save_model_rerun` gains `cli_source`, `parity` and, when set aside, `launch_record`.
    W0.3's outcome derivation is untouched: a failed `save_model` phase is `degraded`, exit 1.
  - **The service env (W1.10).** `recurrence_up` exports
    `JUNIPER_RECURRENCE_SNAPSHOTS_DIR=$RUN_DIR/snapshots` (cascor lists only `*.h5` there, recurrence
    only `*.npz`) and passes `JUNIPER_RECURRENCE_LOG_LEVEL` / `JUNIPER_RECURRENCE_LOG_FORMAT` when they
    are set, never exported empty, naming all three in the announce line, `env/launch.env` and
    `ports.json`. A set log var already reached `serve` by inheritance; what is new is the record. The
    YAML `service:` block still outranks env (juniper-recurrence `settings.py`
    `settings_customise_sources`), and the launcher header now says so. `util/isolated_stack.bash` is
    unchanged: it has no `ports.json`, no per-run snapshots dir and no `--config` route.
  - **One existing assertion changed**, in `tests/test_experiment_stack_script.py`: the live
    `recurrence_up` happy path counted 3 calls to the fake interpreter and now counts 4, the
    preflight's three (each still pinned to pass `-s` first) and then the model-version probe
    (pinned to run without `-s`, from `/`). New tests: `TestRecurrenceUpLaunchRecord`,
    `TestRecurrenceLaunchRecordWiring`, `TestPortsJsonRender` and a `TestDryRunUp` arm in that
    suite; `SaveModelLaunchRecordTest` and `LauncherMirrorTest` in `tests/test_run_experiment.py`.
- **Dataset creation gets its own budget, and a recurrence predict proves which model it scores**
  (W1.5's driver half, against the service half in juniper-recurrence#192; F-D5, F-CON1, F-CON2 and
  F-CON3 of `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`;
  `util/experiments/run_experiment.py`, `util/experiments/run_suite.py`, `util/experiment_stack.bash`,
  `docs/REFERENCE.md`; `tests/test_recurrence_operation_identity_and_dataset_budget.py`, new, wired
  into `ci.yml` and both `docs/REFERENCE.md` lists; `tests/test_run_suite.py`,
  `tests/test_experiment_stack_script.py`). `POST /v1/datasets`, where a cold equities fetch spends
  its time, ran under a fixed 120 s literal that no config could raise, and a timeout there was
  reported as "service unreachable" (exit 3). The driver sent no run identity, so a predict on a
  listener another caller had trained on scored that caller's model without a sign.
  - **The dataset budget.** `outputs.dataset_create_timeout_seconds` / `--dataset-create-timeout-seconds`
    (default 120, the old literal; positive and finite, else exit 2) bounds `POST /v1/datasets` on
    both paths, apart from the wall budget, which still bounds train, predict and crossval. An expired
    dataset budget is `outcome: timed_out`, exit 1, with the knob named in `acceptance.reasons`, on the
    cascor path as well as the recurrence one. `manifest.driver` records it. Neither budget cancels
    anything, and the module docstring and the runbook now say so: the recurrence fit runs to its end
    and holds `train_lock`.
  - **Operation identity.** `POST /v1/train` sends `X-Request-ID: run_experiment:<run_id>:<12 hex>`,
    the fit's `requested_by`. The `operation_id` it returns goes back on predict as
    `expect_operation_id`, so a model replaced in between is refused with 409 and the run is
    `degraded`; crossval is never sent it (it never reads the model), and `save_model` needs none (its
    CLI re-run fits its own model; the driver never calls `POST /v1/model/snapshots`). A service that
    returns no usable id, such as the published juniper-recurrence 0.5.0, is never sent the key, since
    it would ignore it; the driver logs a warning. The new `manifest.operation` block records the
    request id, the operation id, whether predict carried it, and a note for a missing id, a timed-out
    train, a busy 409 or a refused predict.
  - **The service's inner budget.** `run_suite.py` gains `execution.dataset_create_timeout_seconds`
    (forwarded on the `max_wall_seconds` rule), and exports a recurrence cell's dataset budget (that
    key, else the cell's `outputs` key) to `--up` as `JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS`,
    recorded on the registry row as `service_env`. `recurrence_up` passes that variable to `serve` when
    set, names it like the log knobs, records it in `ports.json` as the JSON number
    `recurrence_launch.juniper_data_timeout_seconds`, and refuses the leg before the env preflight
    unless it is a plain positive decimal. On the driver's path the service only downloads an artifact
    the driver already created, so this aligns the two budgets rather than fixing a reproduced failure.
  - **The runbook.** `docs/REFERENCE.md` § "One caller per recurrence service" now says the driver
    half is built, that a service is owned by one caller at a time, and how the launcher's per-run
    ports (8260-8289, lockdirs, an `ss` probe) keep a suite off canopy's and Compose's listeners.
  - **The acceptance case**, time scaled 1:100 in the new suite: a juniper-data that sleeps 40 s fails
    inside a service modeled on #192 at the client's old 30 s default while the driver's budgets are
    untouched, and succeeds at the budget the suite exports.
  - **Three existing assertions changed**, in `tests/test_experiment_stack_script.py`: two exact
    `recurrence_launch` dicts gain `"juniper_data_timeout_seconds": None`, and the wiring pins on the
    serve announce and launch lines gain `${data_timeout_announce}` / `"${data_timeout_env[@]}"`. Each
    keeps its other assertions. The log-var arm now unsets the data timeout first, and the dry-run
    harness pins it empty, so an operator's export cannot reach an exact record.
- **Tier 2 finds its drives under `/run/media` again, and gains its installer, its failure unit and a
  gate** (B6 / I-20 of
  `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`;
  `util/juniper-backup.bash`; `util/duplicati_backup_failure.bash`; `util/install_juniper_backup_timer.bash`,
  new; `util/systemd/juniper-backup-failure.service`, new; `tests/test_juniper_backup_tier2_lane.py`, new).
  udisks2 2.10.91 moved removable-media automounts from `/media/<user>` to `/run/media/<user>` on
  2026-09-07, and the runner still forced `/media/pcalnon/<name>`, so every tier-2 run after that
  skipped both sticks and exited 1. Its scheduler, `util/juniper-backup-scheduled.bash`, already
  looked under `/run/media`, so every run it judged due would have ended the same way.
  - **The runner's settings.** It now reads the scheduler's three location settings under the same
    names and defaults: `JUNIPER_BACKUP_MEDIA_ROOT` (default `/run/media/$USER`),
    `JUNIPER_BACKUP_DEVICES` and `JUNIPER_BACKUP_DIR`. For the relative form the two therefore name
    the same path.
  - **The absolute form.** An entry beginning with `/` is its own mount root, for the fstab drive of
    §7.9 of `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md`. It
    is runner-only until the scheduler learns it.
  - **The drive bound.** The mount guard does not protect the system disk: `mountpoint -q` is true of
    `/`, `/home`, `/tmp` and `/run/user/<uid>`. So every device's mount root, in either form, must lie
    strictly under the literal `DRIVE_PARENTS` (`/mnt`, `/media`, `/run/media`), written plainly, or
    the run exits 2. A newline in the device list is refused the same way.
  - **The installer.** It copies the runner, the scheduler and the shared reporter into `~/.local/bin/`
    and the four units into `~/.config/systemd/user/`, then enables the timer and the path unit. Its
    `--dry-run` writes nothing, and it refuses root and a missing `Linger` before any write.
  - **The failure unit.** `juniper-backup-failure.service` points the reporter at this lane's state
    dir. The reporter (1.1.0) now titles its notification with the failed unit; it announced every
    failure as "Duplicati backup FAILED".
  - **The acceptance order.** It is printed in both installer modes and documented in
    `docs/REFERENCE.md`. Do the OK run first, with **both** configured sticks mounted: one stick is rc 4
    (PARTIAL), so `FAILED` with no stamp. Until that first success, a run with no stick mounted reads
    `FAILED`, not `SKIPPED`. Never run the scheduler with `--dry-run` by hand: it stamps the preview as
    a success.
  - **The gate.** The suite kills 30 of 30 mutants, the pre-change runner among them
    (`util/ad-hoc/2026-10-03_juniper_backup_tier2_mutation_check.py`, new). Seven of them come from the
    PR's review.
- **The launcher suites' kill helper killed nothing for a nohup'd stub, so the stub outlived its
  test and raced `TemporaryDirectory` cleanup** (juniper-ml#2046; `tests/process_cleanup.py`, new;
  `tests/test_isolated_stack_script.py`; `tests/test_experiment_stack_script.py`). That turned `main`
  red on run 35864791786 (`OSError: [Errno 39] Directory not empty: '…/markers'`) and HALTed the
  0.10.0 release ceremony. Ten hand-copied `_force_kill` helpers sent `os.killpg(pid)` first and read
  its `ProcessLookupError` as "already dead". `killpg` also raises that for a live pid that leads no
  process group, which describes every service the launchers start with a bare `nohup … &`. A census
  of every call site (`util/ad-hoc/2026-09-23_force_kill_survivor_census.py`, new) found two copies
  handed such a pid in passing runs: `TestDataUpLive`'s, which #2046 named, and the module-level copy
  in `test_experiment_stack_script.py`, which it did not. 8 stubs outlived their tests per run of the
  two suites. Two more copies back up a teardown under test and fail exactly when their test does.
  `TestStopPort`'s, the issue's other named copy, is only ever handed `setsid` leaders. All five now
  call one `force_kill`. It stops the process, then kills it along with every descendant and every
  member of a group it leads, and waits for all of them. It also kills a stub's in-flight `mv` child,
  which the issue's suggested fix orphaned alive in 20 of 100 runs of a constructed slow-writer
  shape (`util/ad-hoc/2026-09-23_force_kill_orphan_writer_race.py`, new). It never widens to
  `killpg(getpgid(pid))`, because these stubs share the test runner's own process group. Four new
  `TestForceKill` cases each assert their launch shape as a precondition, and
  `util/ad-hoc/2026-09-23_force_kill_mutation_check.py` (new) kills 5/5 mutants, including the old
  helper and the issue's fix. The five copies left are handed only `setsid` leaders, which `killpg`
  reaches. Also fixed: each suite had a mid-file `if __name__ == "__main__":` block, so
  `python3 tests/<file>` ran 52 of 74 and 82 of 92 tests. CI uses `-m unittest`, which always ran all
  of them.
- **The release-train ceremony cut every Release with `--latest=false`, so six repos' "Latest"
  badges fell behind** (`util/release_train/ceremony.py`, `util/release_train/detect.py`,
  `util/release_train/registry.yaml`). The flag was right for juniper-ml's sub-packages and wrong
  for everything else, the meta-package included, although §11.4 of
  `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` gives it `--latest`. On
  2026-09-23 the badges read juniper-ml v0.6.0 (newest v0.10.0), juniper-data v0.13.0 (v0.15.0),
  juniper-data-client v0.4.2 (v0.5.0), juniper-cascor v0.10.0 (v0.11.0), juniper-canopy v0.5.0
  (v0.8.1) and juniper-recurrence `juniper-recurrence-model-v0.1.4` (`juniper-recurrence-v0.5.0`).
  The registry now marks one package per repo `latest: true`. Seven are the `v*`-tagged packages,
  and the eighth is juniper-recurrence's app, since that repo has no `v*` tag. The ceremony cuts that
  package with `--latest` and every other with `--latest=false`. Only a YAML boolean `true` counts,
  so a quoted `"true"` reads false. Tests pin the whole chain, from the entry to the plan, the
  `cut_release` action, `create_release`'s kwarg and the gh argv, plus exactly one flagged package
  per repo. Five mutations, one per link and one on the registry data, each fail the new tests. The
  six badges were moved by hand the same day, on the Overtoad's approval. That fires nothing, because
  all 24 release-triggered workflows in the nine repos subscribe to `published` only
  (`util/ad-hoc/2026-09-23_release_trigger_types_census.py`, new). The procedure's §11.7 records it.
- **Release notes: "Breaking changes" missed three registered house styles, and both section
  parsers dropped every heading qualifier from the rendered body** (`util/release_train/notes_render.py`,
  `util/release_train/ceremony.py`). The rule honored only `### Removed` and an uppercase
  `BREAKING`. juniper-canopy's CHANGELOG has zero uppercase `BREAKING` and marks breaks with
  `**Breaking Change:**` / `Breaking change:` labels, often on sub-bullets, and with
  `### Breaking Changes in [...]` headings. A substring test also read `NON-BREAKING` as a break.
  Separately, `parse_unreleased` (drafts) and `changelog_version_section` (finals) keyed a `###`
  heading by its first word only. So `### Changed (potentially breaking)`, which appears five times
  across four registered CHANGELOGs, rendered as `### Changed` under "Breaking changes: NO", and
  `### Technical Notes` rendered as `### Technical`. A shared `heading_key()` now keys a qualified
  heading by its full text. An unqualified heading keeps its first-word key, so today's output is
  byte-identical. The verdict reads labels, headings, qualifiers and uppercase markers, and honors
  `non-` / `not` / `no` negation at a word boundary. Also fixed: `changelog_version_section("0.3.2")`
  returned 0.3.21's section, because the version pattern ended in an optional `\]`. That was
  harmless for a forward cut and wrong for any re-render. Measured over all 226 version sections of
  the 18 registry packages (`util/ad-hoc/2026-09-22_breaking_marker_corpus_diff.py`): 6 verdict
  flips, all NO -> YES and all genuine, and zero YES -> NO. 21 new tests;
  `util/ad-hoc/2026-09-22_breaking_marker_mutation_check.py` kills 10/10 mutants.
  `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` gains §11.7: the ceremony
  as actually run, and five failure shapes with their controls.

## [0.10.0] - 2026-09-23

### Added

- **The 2026-09-17 D6 instrument and note are committed.** For five days they existed only in a
  worktree that nothing protected
  (`util/ad-hoc/2026-09-17_epochs_completed_spread.py`,
  `notes/JUNIPER_2026-09-17_JUNIPER-ECOSYSTEM_PERF-LANE-EPOCHS-COMPLETED-SPREAD.md`, both new).
  0.9.0's entry said `.claude/worktrees/optimized-giggling-koala` was locked. **It was not**:
  its `.git/worktrees/` metadata has no `locked` file, so `git worktree remove` would have
  deleted the only copy of both files. The instrument is committed unchanged except for one
  unused `import statistics`, which CodeQL flagged and which blocked the merge. It is kept
  because it is the provenance of the retained
  `~/.local/state/juniper-experiments/suites/d6-epochs-spread-20260917/spread.json`. Under the
  ad-hoc retention policy (`util/ad-hoc/README.md`) retirement is Overtoad-directed only, so
  committing was the only move open to a session. The note is verbatim under a banner. The
  banner names `JUNIPER_2026-09-22_JUNIPER-ECOSYSTEM_PERF-LANE-D6-EPOCHS-COMPLETED-SPREAD.md` as
  the record, and says the older instrument reads `torch.get_num_threads()` and has no ICV
  reading or control arm, so it cannot separate an inert axis from a real invariance. That
  note's §1 now records the resolution.

- **`util/push_signed_commit.py` -- one GitHub-signed commit onto an EXISTING branch, pinned to the
  head you built on.** `util/open_signed_pr.py` covers "new branch + PR" and refuses an existing
  branch by design, and no existing-branch driver had ever been promoted, so copies multiplied under
  `util/ad-hoc/`: at `7b226ca0`, twelve files commit onto an existing branch -- six with their own
  `createCommitOnBranch` mutation (one of them a one-off probe), six reusing
  `open_signed_pr.create_signed_commit` -- and ten of the twelve read `expectedHeadOid` LIVE, which
  keeps GitHub's guard against a push in the next instant and discards the one that matters: a push
  that landed while you were editing, which the whole-file upload then silently reverts. The promoted
  tool requires `--expected-head` as a FULL 40-char sha (an abbreviation is refused before any API
  call; GitHub does not expand one, so it reads as a lost race), sends that pin as `expectedHeadOid`,
  refuses a missing branch (404 only) and the default branch, and reads the commit back (head moved,
  signature verified, parent == pin, blob shas, deletions gone). It reuses `open_signed_pr`'s helpers
  and carries no copy of the mutation. Hermetic suite `tests/test_push_signed_commit.py` (its `gh` stub enforces
  `expectedHeadOid` like GitHub), wired into `ci.yml`; `docs/REFERENCE.md` documents both. The
  ad-hoc drivers are **retained** as provenance (Overtoad policy 2026-08-25) with a "Superseded" header
  line each; retiring them is an Overtoad decision.

- **PF-2 axis 2 is built, and the suite path's real ceiling is 5,882 points per spiral, not the
  10,000 it was ruled on** (`util/experiments/suites/perf/pf2-axis2-cascor-dataset-range.yaml`,
  new). The Overtoad ruled D4's axis-2 range on 2026-09-22 as "10,000 now, in-process later". Running
  the top cell found the ceiling is lower: juniper-data's additive sizing treats
  `n_points_per_spiral` as the TRAIN count and adds val and test on top, 1.7x at the suite's split,
  and `MAX_POINTS` (10,000) bounds that inflated TOTAL. A request of 10,000 becomes an internal
  17,000 and is rejected. Bisected: 5,882 accepted, 5,883 rejected. The rejection is a 400 "Invalid
  request parameters" with the cause logged only at DEBUG (a juniper-data defect: the field check
  passes and generation then fails), so the cell reads `torn_down_early` after about 18 s. The
  suite therefore sweeps 250 → 5,800 (about 23x, not 40x). It runs three **round-robin** passes:
  the repeat key leads the matrix, so every size runs once per pass. That is the loaded-host
  ordering `run_suite` can express, since it has no shuffle. Calibrated: the 5,800 cell completed
  in 44.3 s at 1-minute load 22-28, about 45x inside the wall budget, so this axis reports the
  shape of wall time against size, not where viability ends. The PF-2 re-spec
  (`notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md`) carries a second
  §1 correction.

- **D1's epoch-count debt is paid: a BLAS cap of 2 leaves every count, and every bit, where the
  old default put it** (`notes/JUNIPER_2026-09-23_JUNIPER-ECOSYSTEM_PERF-LANE-D1-EPOCH-COUNT-DEBT.md`,
  `util/ad-hoc/2026-09-23_d1_epoch_count_sweep.py`, `util/ad-hoc/2026-09-23_d1_epoch_debt_reduce.py`,
  all new). The Overtoad ruled D1 on 2026-09-23 as "pay the debt, then flip": change cascor's
  `configure_blas_threads()` default from "do nothing" to 2 only if the cap does not move the epoch
  count. The 09-16 width sweep emitted stage counts rather than epoch counts. Every structural
  count it had was also pinned to its budget: 4 of 4 hidden units in all 39 arms, and an output
  loop with no early exit. So it could not have seen #531's count channel at all. The new
  instrument calibrates its budgets first, so that 94 of 100 candidates early-stop, and it adds a
  seed-change positive control. **Verdict CLEAR** (3 interleaved repeats, all five arms
  deterministic): a cap of 2 reproduces today's default bit-for-bit. Every per-candidate count,
  every phase's winning candidate and the final loss (0.0067392201) match. The seed control and a
  training thread held at 16 throughout both move the counts, so #531's count channel is real,
  and the new default steers away from it. The flip is juniper-cascor#683.

- **D2 implemented — the experiment `runtime:` block BINDS, where all three of its keys were
  previously accepted and discarded** (`util/experiments/run_suite.py` `runtime_block_env`,
  `util/experiment_stack.bash` `cascor_up`). `run_experiment` validated `blas_threads`,
  `num_processes` and `eval_metrics_enabled` and **nothing read any of them**, so a suite that
  capped threads ran 16-wide and a matrix that *varied* the key measured one configuration N
  times. `eval_metrics_enabled` was the worst of the three because the schema *herds* authors
  into it: `service:` rejects it with *"belongs in `runtime:` (process env)"*. Implemented via
  the environment route the Overtoad ruled for, resolved **before the first `--up`** so a bad
  value refuses the suite rather than one cell. A width the **suite names** beats the H-11
  parallel budget (this is what makes PF-3's axis expressible); a width merely **inherited**
  from a base config does not, so no parallel run can silently oversubscribe itself.
  **PF-3's inert-axis blocker is discharged** — it is still gated on D3's one-cell check, on
  cascor's `min(process_count, pool)` worker clamp making two of its twelve cells duplicates,
  and on a quiet host.
  > **Two consequences an operator must know.** (1) `spiral-smoke.yaml` carries
  > `runtime: {blas_threads: 2}`, so a new PF-1 run now records a non-null `thread_budget`
  > while baselines `pf1-2026-09-04` and `pf1-2026-09-04b` recorded all-null. `thread_budget`
  > is a `HOST_IDENTITY_FIELDS` member, so `compare_baseline` will **REFUSE** (exit 2) against
  > both. That refusal is *correct* — the condition genuinely changed — but **both baselines
  > need re-cutting** and until then a REFUSED verdict is expected, not a tooling fault.
  > (2) Eighteen committed cascor suites inherit a now-binding block; the nine built on
  > `util/ad-hoc/2026-08-16_h2h_wide_nrot3.yaml` set `eval_metrics_enabled: false`, which now
  > genuinely disables the service's F1/precision/recall/ROC-AUC pass. Re-runs of those are no
  > longer comparable to their archived evidence.

- **D6's gate discharged — `epochs_completed` has ZERO spread, and D6's premise is refuted**
  (`notes/JUNIPER_2026-09-22_JUNIPER-ECOSYSTEM_PERF-LANE-D6-EPOCHS-COMPLETED-SPREAD.md`, new;
  `util/ad-hoc/2026-09-22_d6_epochs_completed_spread.py`, new). 5 thread widths × 4 epoch budgets
  × 5 repeats = **100 observations, max within-cell spread `0`**, every budget resolving to a
  single value ({10, 50, 68, 68}) at **1-minute load 32.26** — the most loaded host any
  measurement in this lane has used. D6 was gated on the story that *ambient load moves the
  count*; load does not move it, and neither does thread width, which is the mechanism by which
  load would have had to act. The axis was verified live (`omp_get_max_threads()` tracks the
  request w1→1 … w16→16), so this is a real invariance and not an inert axis. **The historical
  `52` is therefore an observation of unknown provenance, not evidence of instability** — the
  leading suspect is a different tree, which this measurement cannot separate.
  Whether to *build* the exact-match gate remains the Overtoad's call: only 2 of the 4 cells would
  be real assertions (at budgets 10 and 50 the count equals the request), and the gate's
  reference is tree-sensitive by construction.

- **The measurement existed already, UNCOMMITTED, and three searches missed it.** A complete
  09-17 sweep sat at `~/.local/state/juniper-experiments/suites/d6-epochs-spread-20260917/`,
  and its instrument *and* a write-up reaching the same conclusion both exist — untracked in
  `.claude/worktrees/optimized-giggling-koala` (`util/ad-hoc/2026-09-17_epochs_completed_spread.py`,
  `notes/JUNIPER_2026-09-17_JUNIPER-ECOSYSTEM_PERF-LANE-EPOCHS-COMPLETED-SPREAD.md`). **The
  09-17 session obeyed every placement rule and simply never committed.** So the lesson is not
  the `/tmp` one: **`util/ad-hoc/` placement protects work from `/tmp` reaping, not from never
  being committed**, and to `git`, to CI and to the next session an uncommitted file in a
  sibling worktree is indistinguishable from one that does not exist. That worktree is locked;
  the lock is currently the only thing preserving it. **The Overtoad action**: commit those two files,
  or retire them in favor of this one. Also recorded, because the shape recurs: this session's
  searches used `d6-epochs-spread` / `epochs_spread`, patterns taken from the *evidence
  directory's* name, and the instrument is `epochs_completed_spread` — neither is a substring.
  A sweep whose pattern comes from the artifact you already hold will not find the one you do not.

### Changed

- **BREAKING (resolution): `[servers]` now floors `juniper-data>=0.15.0`, because 0.14.0 still serves the
  `equities` generators at the contract 0.15.0 replaced.** Read from the published wheels, not a
  checkout: 0.14.0 ships `equities` and `equities_seq` at `VERSION = "3.0.0"`, 0.15.0 at `"5.0.0"`.
  The two majors between them are the Overtoad rulings of juniper-data#395 -- `adj_close` leaves the
  default feature matrix because `close / adj_close` encodes dividends paid *after* each row, and
  the SEC share history becomes an as-of join on the FILED date, so a restated period no longer
  rewrites when a value became knowable -- and the regression fix of juniper-data#404. PyPI never
  served the intermediate 4.0.0, so an upgrade goes straight from 3.0.0 to 5.0.0. The old floor did
  not *deliver* 0.14.0 -- a fresh resolve already takes 0.15.0 -- but it *admitted* it: in a clean
  venv holding `juniper-data==0.14.0`, `pip install "juniper-ml[servers]==0.9.0"` installs canopy,
  cascor and their dependencies and leaves juniper-data at 0.14.0, so "5.0.0 is what `pip install`
  serves" was true only of an unconstrained install. The same shape as 0.9.0's `juniper-canopy`
  floor, ruled the same way. Pre-flighted against real PyPI before the change --
  `juniper-canopy>=0.8.1` + `juniper-cascor>=0.11.0` + `juniper-data>=0.15.0` resolves in 60 packages with
  `juniper-service-core` 0.7.0 and `juniper-model-core` 0.3.2, both inside the existing caps, and
  the two juniper-data wheels declare identical base dependencies, so the raise adds no requirement
  edge. **Version bumped 0.9.0 -> 0.10.0 with it**, for the reason 0.9.0 gave:
  `docs/REFERENCE.md`'s compatibility matrix labels each row by the juniper-ml version carrying
  that floor set, so the `0.9.x` row is kept and a `0.10.x` row added. Minor per the pre-1.0
  convention at `util/release_train/detect.py:827`, since forbidding a previously-admitted version
  is breaking. Applied by `util/ad-hoc/2026-09-22_raise_data_floor_0_15_0.py`, which asserts each
  site's exact text, requires exactly one match apiece, and refuses to open this section unless
  `[Unreleased]` is empty.

- **The Overtoad rulings recorded for the four `Not decided:` clauses of D1, D2, D4 and D6**
  (`notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-SIX-OWNER-DECISIONS-RULED.md`, new §5 plus
  a pointer under each clause). D2: `blas_threads` / `num_processes` / `eval_metrics_enabled`
  ratified as-is, with no second knob. D4 axis 2: 10,000 now, in-process later (the suite path's
  real ceiling then turned out to be 5,882). D6: build the gate advisory first. D1 was ruled
  twice, because the first menu described the process default as new work when cascor already
  had it, defaulting to "do nothing" for cascor#531's reason.

- **PF-3 re-shaped, and D3's one-cell check passed**
  (`util/experiments/suites/perf/pf3-cascor-pool-scaling.yaml`). The matrix is now a 14-cell
  triangle instead of the 4x3 = 12 rectangle:
  - np > pool is dropped, because cascor's `min(process_count, len(tasks))` clamp makes those
    cells duplicates;
  - np=1 is kept as an explicitly labeled SEQUENTIAL control, because it takes a different code
    path;
  - np is extended to 8 and 16, because the suite's second purpose, oversubscription onset,
    cannot appear at np <= 4 on 16 logical CPUs.

  D3's check, on c001 (pool 2, np 2), passed. `thread_env` records `CASCOR_NUM_PROCESSES` "2",
  and the service log shows `Training 2 candidates with 2 processes`, so delivery was proven, not
  just recording.

- **PF-1's successor baseline is `pf1-2026-09-23-blas2`** (state outside the repo; docs:
  `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`,
  `util/experiments/suites/perf/README.md`). It is capped at `blas_threads: 2`, which
  `spiral-smoke.yaml` now binds, and pinned to cascor `0d2d826`. `step_count` is 1770 in all 5
  cells, `early_stopped`, with speed sd 3.1%. It records the same 1770 as the unpinned
  `pf1-2026-09-04b`. Comparing against `-04b` now correctly REFUSES on `thread_budget`, and the
  troubleshooting rows say so. The old tags are retained, because supersession is by name.

### Fixed

- **`run_suite.py`'s docstring promised the wrong exit status.** It said "0 = every executed cell
  succeeded"; `aggregate()` returns 0 only when every cell in the FULL expansion has succeeded,
  as `docs/REFERENCE.md` § "Resume, --only, and exit codes" documents. A one-cell `--only` check
  therefore exits 1 on success, by design. Docstring only; no behavior change.

- **The thread-width sweep's "initial pass" column is NOT the initial pass** — correction added
  to `notes/JUNIPER_2026-09-16_JUNIPER-ECOSYSTEM_PERF-LANE-THREAD-WIDTH-SWEEP.md` §2.
  `util/ad-hoc/2026-09-16_thread_width_arm.py` sums **every** `train_output_layer` stage, and
  cascor emits that name once per output pass — five per run — so `initial_pass_seconds` is
  *first pass + all later passes*. Reconciles to four decimals (`thread w16`: 2.1772 first +
  9.7991 later = 11.9759 reported). **`later_passes_seconds` and `candidate_seconds` are clean**,
  so D1's width comparison and cascor#531's non-reproduction stand. What changes: the **−33%**
  capping figure is computed on totals and **understates** the true benefit — recomputed from
  first-pass figures it is **−49.2%** (2.2838 s → 1.1593 s, medians of 3) — and §2.1's "3.3×
  gap at identical OpenMP width" is an artifact — on true first passes `thread w16` and
  `env w16` are 2.1772 vs 2.0404, within noise. The mechanism claim survives; its attribution
  to the initial pass does not. Separately, both D1's and D2's gates demanded **epoch counts**
  and the arm emits **stage** counts — the string `epoch` appears in none of the 40 evidence
  files, though the arm's docstring claims otherwise — so "the penalty does not reproduce"
  rests on wall time alone and cannot separate *no effect* from *two effects canceling*.

## [0.9.0] - 2026-09-22

### Added

- **Thread-width sweep — D1 and D2's gating measurement**
  (`notes/JUNIPER_2026-09-16_JUNIPER-ECOSYSTEM_PERF-LANE-THREAD-WIDTH-SWEEP.md`, new;
  `util/ad-hoc/2026-09-16_thread_width_{arm,sweep}.py`, new). 6 widths × 2 mechanisms × 3 repeats
  plus a control, order reshuffled every repeat from a recorded seed so ambient drift spreads
  across arms instead of accumulating in one.
  **D1**: only width **16** is distinguishable (5–7× worse, both runs). The rank order of 2/4/6/8
  **completely reverses** between two valid runs and their spreads overlap, so the 8–19% gaps sit
  inside this host's 13–20.5% drift band and are not measurable. Keep 2 — because nothing beats it
  measurably, **not** because it is demonstrably optimal.
  **D2**: the gate **passes**. The environment route *does* set the initial pass's width (per-stage
  ICV equals the requested width in every arm); capping at 2 takes the initial pass from
  **4.060 s → 2.705 s (−33%)**; and **cascor#531's 1.52× candidate penalty does not reproduce** —
  across an 8× cap range the candidate phase spans 2.945–3.492 s with fully overlapping spreads.
  Likely because the candidate workers pin themselves from `worker_thread_count`
  (`cascade_correlation.py:4153`), so the inherited environment never governs them. Not a
  refutation of cascor#531, which measured a different tree.
  Also measured: `thread` w16 and `env` w16 run at the same OpenMP width yet differ **3.3×**
  (12.295 s vs 3.777 s), because only `thread` also moves torch's *global* — so two widths are in
  play and the mechanisms are not interchangeable.

### Changed

- **BREAKING (resolution): `[servers]` now floors `juniper-canopy>=0.8.1`, because every canopy wheel from 0.5.0
  through 0.8.0 cannot import its own dashboard.** Those wheels publish **zero** top-level
  modules -- `juniper_canopy/` contains only `__init__.py`, and the 19 modules canopy's own
  shipped code imports are absent, so `import backend.service_backend` dies at
  `No module named 'validation_gate'`. 0.8.1 ships all of them (juniper-canopy#631, closed
  2026-09-17). Read from the published wheels, not a checkout; 0.8.0 was checked too, so the
  boundary is exactly 0.8.0 -> 0.8.1. A default resolve already took 0.8.1 because pip prefers
  the newest, so the old floor *admitted* the broken wheels rather than delivering them -- the
  same shape as the `juniper-model-core>=0.1.0,<0.4.0` cap that
  `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_PARTITION-IMPLEMENTATION-PLAN.md` §10 left alone
  as "a consumer break for no behavioral gain". The reasoning inverts here: there the admitted
  version differed only in a docstring, here it does not load. Pre-flighted against real PyPI
  before the change -- `juniper-canopy>=0.8.1` + `juniper-cascor>=0.11.0` + `juniper-data>=0.14.0`
  resolves in 60 packages with `juniper-service-core` 0.7.0 and `juniper-model-core` 0.3.2, both
  inside the existing caps. **Version bumped 0.8.0 -> 0.9.0 with it**, and not cosmetically:
  `docs/REFERENCE.md`'s compatibility matrix labels each row by the juniper-ml version carrying
  that floor set, so a new floor set needs a version to label it and the `0.8.x` row is *added
  to* rather than rewritten -- rewriting it would make it a false statement about the published
  0.8.0. Minor per the pre-1.0 convention at `util/release_train/detect.py:827`, since forbidding
  a previously-admitted version is breaking. Applied by
  `util/ad-hoc/2026-09-21_raise_canopy_floor_0_8_1.py`, which asserts each of the ten sites'
  exact text and requires exactly one match apiece.

- **The pin-capping rule is now stated beside the pins** (#1987, APD-ML-001). `pyproject.toml`
  gained a comment block recording why some first-party pins carry a `<` ceiling and some do
  not: shared LIBRARIES a consumer imports are capped, so a breaking `0.(Y+1)` cannot be
  auto-adopted, while the rest are floored only. Comment-only — it reaches no wheel metadata
  and changes no resolution; it exists so the next reader cannot mistake the asymmetry for
  an oversight.

### Fixed

- **README.md's `Ecosystem Compatibility` pin table shipped to PyPI advertising the 0.6.0 floors.** The file carries TWO
  pin tables and only one was guarded. `tests/test_pyproject_extras.py` pinned the
  "Available Extras" table to `pyproject.toml`, so that one tracked the decision-11 bump
  correctly; the flat `| Package | Pin |` table forty lines above it was not covered by any
  test and was last touched at 0.6.0. It named that version in its own lead-in sentence
  ("The pyproject pins matching `juniper-ml` 0.6.0"), carried five stale floors
  (`juniper-canopy>=0.5.0` for `>=0.7.0`, `juniper-cascor>=0.5.0` for `>=0.11.0`,
  `juniper-data>=0.6.0` for `>=0.14.0`, `juniper-data-client>=0.4.1` for `>=0.5.0`,
  `juniper-cascor-client>=0.5.0` for `>=0.8.0`) and omitted five packages outright
  (`juniper-model-core`, `juniper-service-core`, and the whole `[recurrence]` trio).
  **`README.md` is the `long_description`**, so those rows are what
  pypi.org/project/juniper-ml served for 0.8.0 -- verified from the published wheel's
  `METADATA`, not the checkout, where line 82 reads "matching `juniper-ml` 0.6.0" while
  line 136 of the same document lists the correct `[servers]` floors. Two tables in one
  published page, disagreeing. Table regenerated from `pyproject.toml` by
  `util/ad-hoc/2026-09-21_sync_readme_compat_table.py` (15 packages, version 0.8.0), and
  `ReadmeCompatTableTest` added to the existing `tests/test_pyproject_extras.py` -- the
  existing suite, deliberately, because juniper-ml's CI regression list is hand-maintained
  and a new `tests/test_*.py` would never be invoked. Three mutations confirm the guard is
  not vacuous: a reverted pin, a stale lead-in version, and a deleted row each fail it.

- **The first thread-width sweep was INVALID and its conclusions are withdrawn.** Its arm called
  `torch.get_num_threads()` on the training thread before training — the getter this lane itself
  established is **not a passive read** (it runs torch's per-thread lazy init and re-pins the
  caller to the global, `JUNIPER_2026-09-11_..._ICV-INSTRUMENT.md` §1.1). It re-pinned every `env`
  and `none` arm to the constructor's 2 **before any training ran**, and the withdrawn conclusion
  ("the environment route binds nothing") was measuring the instrument. **It corrupted only SOME
  arms, which is why it survived review**: in the `thread` arms `set_num_threads(W)` had already
  made the global `W`, so the getter re-pinned to the wanted value and left no trace. Proof, one
  line apart: the `none` arm reads `icv_in` 2 / initial pass 2.67–2.83 s with the getter, and
  `icv_in` **16** / **4.31 s** without it.
- **Closed the 2026-09-16 residual, which was misattributed.** That draft blamed the disagreement
  between this sweep and the 2026-09-11 ICV work on the BLAS variables being set versus unset.
  Both halves were wrong: the `none` control has them *unset* and was corrupted identically, and
  re-running the 09-11 instrument unchanged on the current environment reproduces the burst
  exactly. Nothing about the 3.13 → 3.14 upgrade changed the burst.

- **The PF-2 capacity probe shipped in `juniper-ml#1927` was VACUOUS, and its base config could
  not resolve from a worktree.** Two defects in one file, both found by running it:
  `grow_network` is `for iteration in range(max_iterations)`
  (`cascade_correlation.py:4819`) and each iteration adds **at most one** hidden unit, so the smoke
  base's `max_iterations: 2` capped growth at 2 **regardless of `max_hidden_units`** — the
  `max_hidden_units: 16` arm was identical to the `2` arm, and a calibration probe reproduced the
  exact vacuity it was built to detect. Fixed with `training.params.max_iterations: [16]`.
  Separately, its `base_config` was relative, and `util/ad-hoc/` suites run from both the primary
  checkout and `.claude/worktrees/<name>/` — different depths, so no single relative path is
  correct in both; the first run died "cannot read base config" on all six cells. Now absolute,
  matching `util/ad-hoc/2026-09-02_headroom_sweep_suite.yaml`.
- **A `util/ad-hoc/` suite run from a worktree needs `JUNIPER_EXP_PROJECT_DIR`.**
  `experiment_stack.bash:98` derives the ecosystem root from the script's own location, which from
  `.claude/worktrees/<name>/util/` resolves to `.claude/worktrees/` — so every cell failed
  `cd: …/worktrees/juniper-cascor/src: No such file or directory`. Documented in the probe.

### Added

- **PF-2 axis 3 CALIBRATED — the spiral axis is viable, but not on the observable expected**
  (§4.1 of `notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md`). Six
  cells, all succeeded. **The structural observables cannot discriminate**: `hidden_units` grown
  equals `max_hidden_units` in all six cells and `epoch` equals `max_iterations + 1` in all six —
  the network saturates its capacity at every spiral count — while `step_count` is set purely by
  budget and is invariant across `n_spirals`, which is the *same* size-invariance PF-2 is being
  re-specified to escape. **Difficulty expresses in ACCURACY**: `test roc_auc` spread across the
  spiral axis is 0.179 at budget 2 and **0.405** at budget 16. **The evaluatable range is narrower
  than estimated and capacity does not widen it**: only `n_spirals: 2` is solved (roc_auc 0.9605);
  6 is 0.6130 and 10 is 0.5555, both near chance *at the larger budget*, and raising capacity
  2 → 16 rescues only the 2-spiral case. So sample **2, 3, 4, 5** rather than 2, 6, 10, gate on
  accuracy, and note that something other than hidden-unit capacity binds at ≥ 6 spirals — until
  that is identified, "6 spirals is intractable" is not supported, only "unsolved at this budget".
  New: `util/ad-hoc/2026-09-15_pf2_capacity_reduce.py`.
- **Environment: `JuniperCascor1` repaired after a 3.13 → 3.14 upgrade left it not
  self-contained.** A conda minor-version upgrade creates a new `lib/pythonX.Y/site-packages` and
  does **not** migrate the old one, deleting the old interpreter and stranding everything in it.
  Three pytest dependencies (`pluggy`, `iniconfig`, `colorama`) were resolving from `~/.local`
  rather than the env, so everything imported normally while
  `python -s -c "import pytest"` failed with `ModuleNotFoundError: No module named 'pluggy'` —
  any isolated or subprocess invocation would have hit it. Installed into the env; verified pytest,
  torch 2.11.0+cu130, numpy 2.5.3 and a real `CascadeCorrelationNetwork` construction all work
  under isolation. The orphaned `lib/python3.13` tree was **deliberately not deleted**: a 7-day-old
  cascor listener is still executing the *deleted* `python3.13` binary and maps 752 regions from
  that tree. New: `util/ad-hoc/2026-09-15_conda_env_tree_diff.py`, which separates *absent* from
  *user-site-only* — a distinction its own first run got wrong by reporting three importable
  packages as missing. `Juniper/AGENTS.md` records the version drift and all three traps.
- **Perf lane — the six open Overtoad decisions are RULED, and the two that needed no host time are
  executed** (`notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-SIX-OWNER-DECISIONS-RULED.md`).
  Decisions that had accumulated across the P2 plan and four handoffs, put to the Overtoad and ruled
  in one sitting; the note records each ruling, the gate before it lands, and what it does **not**
  decide. One correction reframed two of them: cascor#531's candidate-phase penalty is **1.52×**
  (a 52% slowdown), not 1.52%, and **both of its channels shrink as the budget rises**
  (throughput 1.26× → 1.14×, epoch count 1.21× → 1.03×) — so it is the worst case at a *tight*
  cap, not a flat tax.
- **D5 executed — the cascor parallel-version floor moved out of `load_suite` onto the execution
  path** (`util/experiments/run_suite.py`). `tests/test_experiment_suite_yamls.py::test_every_suite_loads`
  calls `load_suite` on every checked-in suite; CI clones only juniper-ml, so the floor check found
  no cascor sibling, failed closed, and turned the R-6 drift gate **red on every CI run** for a
  valid parallel cascor suite that passed locally. Structural validation ("is this YAML
  well-formed?") no longer needs a sibling repo; "may this launch here and now?" still does. The
  guard is unchanged in strength — `main` calls the new `check_cascor_parallel_floor` before any
  cell is materialized **and before `--dry-run` prints its plan**, still fail-closed. Proven
  end-to-end on one identical file in one identical environment: structural validation passes
  (25 tests OK) while launch refuses with the Q-6 message and exit 2. Five new tests in
  `tests/test_run_suite.py` (10 in the class); mutation-checked — deleting the call fails two of
  them, and strengthening was required because one initially passed **vacuously** (exit 2 was
  arriving from an unrelated `cannot read base config`, not from the guard).
- **D4 specified — PF-2 is re-scoped onto three axes**
  (`notes/JUNIPER_2026-09-12_JUNIPER-ECOSYSTEM_PERF-LANE-PF2-RESPECIFICATION.md`), replacing a
  dataset axis measured to be **inert** (`step_count` identical at 250 and 2000 points per spiral
  at every epoch budget). New: the candidate phase (where the epoch count is genuinely emergent),
  a wide wall-time characterization, and spiral count. The spec records a constraint found while
  checking the axes against the real bounds: **the two spiral generators have different limits** —
  cascor's in-process `_generate_spiral_data` (`api/routes/training.py:363`) is **unbounded**,
  while juniper-data enforces `n_points_per_spiral ≤ 10000` and `n_spirals` 2–10 as Pydantic field
  constraints. The requested 250 → 500,000 range is therefore reachable only on the in-process
  path. It also flags a **blocking** calibration: a spiral-count axis on the smoke base's
  `max_hidden_units: 2` would measure the cap rather than the difficulty — the same failure class
  the re-spec exists to escape. `util/ad-hoc/2026-09-12_pf2_spiral_capacity_calibration.yaml` is
  the probe that settles it, and it reads **structural** outcomes, so it does not need a quiet host.
- **Perf lane — nothing "stops" the first-pass burst; the training thread is re-pinned during
  candidate result collection, and `torch.get_num_threads()` is not a passive read**
  (`notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-BURST-TERMINATOR-AND-ICV-INSTRUMENT.md`).
  Both residuals left open by §7 of
  `notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-BURST-LIBRARY-ATTRIBUTION.md` are
  closed, and **that note's named suspect is refuted**. libgomp's per-thread `nthreads-var` ICV is
  readable through `ctypes` (`omp_get_max_threads()` returns the *calling thread's* width), which
  is the quantity the whole arc had been inferring. Results: (1) §5's one **inferred** link — that
  `omp_set_num_threads` binds the calling thread — is now **measured** (constructor thread 2,
  training thread created afterwards **16**; importing torch pins the importing thread to 8, so
  the 16 is libgomp's default, not torch's). (2) The question "what ends the burst" had a false
  premise: **nothing does** — the burst ends when the initial output pass ends, ICV still 16. The
  growth loop instead **re-pins the thread 16 → 2**, which is why *later* passes are quiet. Scored
  separately and oppositely in both runs: "the drop ends the burst" **REFUTED** (the burst was over
  2.90 s / 3.49 s earlier), "the drop is why later passes do not burst" **SUPPORTED** (peak 2
  threads after). (3) **Candidate-pool creation is excluded** — `_ensure_worker_pool` returns with
  the ICV still 16; the re-pin is localized to the `result_queue.get()` that unpickles the first
  worker's `CandidateTrainingResult`, inside `_collect_training_results`. (4) §5.1 is **inverted**:
  the sustained matmul is not immune to its thread, it **re-pins its own thread** and then runs at
  that width, while `loss.backward()` (9.59 cores) and cascor's real output pass (10.14) do not
  re-pin and burst — so the burst is the *absence* of a re-pin, not a special wide path. (5) New
  hazard: **`torch.get_num_threads()` re-pins the calling thread** (16 → 16 without the call, 16 →
  8 with it), so the occupancy note's §4.2 proposed discriminator would have destroyed the
  measurement it was meant to take; that section now carries the warning. Consequence for the open
  cascor thread-pin decision: the defect's **extent** is bounded to the initial output pass only,
  not a whole-run 16-wide regime. No Overtoad decision is taken or re-opened. New under `util/ad-hoc/`:
  `2026-09-11_omp_icv_checkpoint_probe.py` (the instrument) and `2026-09-11_icv_trace_align.py`
  (the reducer, which scores the two claims separately); new
  `tests/test_pf8_icv_checkpoint_probe.py` (18 tests) wired into `.github/workflows/ci.yml`,
  `AGENTS.md` (test count 164 → 165) and `docs/REFERENCE.md`. Corrections applied at source to
  `notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-BURST-LIBRARY-ATTRIBUTION.md` (§5,
  §5.1, §5.3, §7, status line) and
  `notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-OCCUPANCY-PROBE.md` (§4.2).

## [0.8.0] - 2026-09-11

### Added

- **Perf lane — the initial output pass's ~11-core burst is libgomp under torch, not NumPy's
  OpenBLAS, and cascor's parent thread pin binds only the thread that ran the constructor**
  (`notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-BURST-LIBRARY-ATTRIBUTION.md`). The
  discriminating test left open by §4.2 of
  `notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-OCCUPANCY-PROBE.md` was run, and it
  **refutes that section's leading candidate**. Pinning `OPENBLAS_NUM_THREADS=2` alone leaves the
  burst intact (16 threads, 13.7 cores) while the OpenBLAS pool demonstrably shrinks (alive threads
  43 → 29); pinning `OMP_NUM_THREADS=2` alone removes it entirely (2 threads, 2.0 cores); and
  `libopenblas` appears in **0.0%** of 614 native-profile samples against `libgomp`'s 47.6% and
  `torch::autograd::Engine`'s 44.0%. All three listener arms ran the identical complete 4000-epoch
  pass, so this is not a vacuous comparison. Root cause: cascor pins the parent with
  `torch.set_num_threads(2)` in the network **constructor**
  (`juniper-cascor/src/cascade_correlation/cascade_correlation.py:617` → `:1179-1180`), while the
  service constructs in `_create_network_locked` (`api/lifecycle/manager.py:1538`) on the request
  thread and trains in `_run_training` (`:2476`) on the `cascor-train` executor (`:2431`) — so the
  thread doing the work keeps OpenMP's default width of 16. In one process, unchanged otherwise,
  moving the pass off the constructor's thread takes it from 1.53 cores / 2 threads to 9.45 / 16,
  and constructing on that same worker thread restores 1.48 / 2. `torch.get_num_threads()` reads 2
  throughout — it reports the library global, not the width in force on the working thread.
  Consequence: exporting `JUNIPER_CASCOR_BLAS_THREADS` from `runtime.blas_threads` would **mask**
  this defect rather than repair it, so "implement the `runtime:` block" is not the whole fix; the
  narrower repair is a cascor change and remains an Overtoad decision. Two residuals are named rather
  than papered over: what ends the burst after the initial pass (measured in both the listener and
  one process — 16 `_retrain_output_layer` calls produce exactly one ≥10-thread block — and *not*
  explained by the mechanism above, which predicted the opposite), and the exact PyTorch path that
  re-widens off the constructor thread while a plain matmul does not. New under `util/ad-hoc/`:
  `2026-09-10_first_pass_library_attribution.py`, `2026-09-10_listener_thread_census.py`,
  `2026-09-10_listener_burst_probe.bash`, `2026-09-10_pyspy_stack_attribute.py`; new
  `tests/test_pf8_burst_attribution.py` (14 tests) wired into `.github/workflows/ci.yml`, the
  `AGENTS.md` test list and `docs/REFERENCE.md`. Also corrects a reading carried by the occupancy
  note through six consensus rounds: its "four hundred `train_output_layer … Epoch N` lines" are
  400 INFO lines at `epoch_display_frequency` = 10, i.e. **4000 epochs**, matching the cell's
  `output_epochs: 4000` — the pass has no early exit.
- **Perf lane — PF-8 located and its pair run; the experiment YAML's `runtime:` block binds nothing**
  (`notes/JUNIPER_2026-09-10_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-OCCUPANCY-PROBE.md`). Step 1 of §1.3
  of `notes/JUNIPER_2026-09-08_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-RESCOPE-AND-MICRO-TIMING-REFERENCE.md`
  ran: one PF-1-shape run consumes **4.52 cores** under cascor's default thread budget (3 cells,
  1.1% spread) as one ~11-core block in the listener for the *initial* output pass (160 of 1770
  steps, before the candidate pool exists) then ~1.8 for the rest, and **2.15** under the
  four-variable budget `run_suite` pins for a parallel arm — 34% faster per step overall, 8× on
  that initial pass and +9.3 to +10.4% on the other 91% of steps, at an identical `step_count` 1770. Step 2
  ran because 4.52 is inside the ~4–8 band: three aligned parallel pairs against six sequential
  controls, same budget, all twelve cells at 1770 — **a second concurrent pinned run costs +11.3%
  per step, +8.5 to +12.7% leaving one pair out**, inside the sweep's 20.5% quiet band and outside the
  day's within-arm spread; advisory, as item 4.3 said. The burst is removed by the three BLAS
  variables, which `torch.set_num_threads` does not reach and which the YAML's
  `runtime.blas_threads` never sets: the block is validated by the driver, accepted by the service,
  and read by nothing on either path — an Overtoad decision (implement or retire), not a fix — and
  **PF-3's `runtime.num_processes` matrix axis is therefore inert** (P2 item 2.2 blocked). Which
  library carries the burst is narrowed (NumPy's OpenBLAS pool the leading candidate), not
  identified. *(Superseded the same day by the entry above: it is libgomp under `libtorch_cpu`,
  and OpenBLAS carries none of it.)* Micro timing reference `0003` re-cut at 1-minute load 5.3 → 7.1 (the prior cuts were
  at 9–10); the micro tier does not see that difference (median ratio 0.99). New under
  `util/ad-hoc/`: `2026-09-10_pf8_occupancy_sampler.py` (per-role `/proc` deltas at 1 s),
  `2026-09-10_pf8_occupancy_analyse.py` (drive-window reduction, sweep-curve readout, two-arm
  comparison with identity checks), `2026-09-10_pf8_occupancy_probe_suite.yaml`,
  `2026-09-10_pf8_two_run_parallel_suite.yaml`, `2026-09-10_pf8_pair_driver.bash`,
  `2026-09-10_micro_reference_compare.py`, `2026-09-10_torch_thread_pin_probe.py`;
  `tests/test_pf8_occupancy_probe.py` (26 tests, wired into `.github/workflows/ci.yml`). Changed:
  `notes/JUNIPER_2026-09-02_JUNIPER-ECOSYSTEM_PERF-LANE-P2-PLAN.md` (rows 2.2, 4.1, 4.2, the §3
  graph and a §4 hazard), `notes/JUNIPER_2026-09-08_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-RESCOPE-AND-MICRO-TIMING-REFERENCE.md`
  (a dated blockquote in §1.3), `docs/REFERENCE.md` (PF-8 row, test reference),
  `util/experiments/suites/perf/README.md` (PF-3 and PF-8 rows), `util/experiments/suites/perf/pf3-cascor-pool-scaling.yaml`
  (header only: the `runtime.num_processes` axis is inert; do not launch as written), `AGENTS.md`
  (test list, Last Updated).

- **Perf lane — Wave 4 re-scoped, the micro timing reference established, PF-2 probed**
  (`notes/JUNIPER_2026-09-08_JUNIPER-ECOSYSTEM_PERF-LANE-PF8-RESCOPE-AND-MICRO-TIMING-REFERENCE.md`).
  Item 4.3 answered before any harness was built: PF-8 has no gate content (`step_count` was
  invariant across a 3× load span in every sweep cell) and the concurrent-launch harness Wave 4
  planned to build already exists — `run_suite` parallel mode accepts a two-cell cascor suite
  (the 2026-08-30 version floor lifted the one-checkout refusal; dry-run verified), allocating
  disjoint ports and pinning equal thread budgets. 4.1 withdrawn, 4.2 re-specified as a suite
  pair and **blocked on a CI hazard**: `tests/test_experiment_suite_yamls.py` loads every suite in
  CI, where no cascor sibling exists and the floor check fails closed. Item 2.4 shipped as
  `juniper-cascor#638` (a report-only pytest-benchmark reference, host identity compared, load
  condition recorded; a census of all 22 `baseline_*.json` files that ever existed — 312
  entries — found zero timing keys, `util/ad-hoc/2026-09-08_cascor_baseline_history_census.py`).
  Item 2.1's calibration probe ran (`util/ad-hoc/2026-09-08_pf2_epoch_calibration_suite.yaml`,
  with `util/ad-hoc/2026-09-08_loadavg_sampler.py` recording the host condition the driver does
  not). Three inherited phrases corrected at source: "no timing tolerance of any kind" (P1 design
  §1 — two fixed absolute ceilings exist; none is baseline-relative), "10× dataset range" (P2 item
  2.1 — it is 8×), and the Wave 4 "no harness exists" premise. `docs/REFERENCE.md` and
  `util/experiments/suites/perf/README.md` PF-4 / PF-8 rows updated.

- `tests/test_duplicati_scheduled_backup.py` — hermetic gate for the #1292 systemd
  `--user` scheduled-backup lane (`util/duplicati_scheduled_backup.bash`,
  `util/duplicati_backup_failure.bash`, `util/install_duplicati_timer.bash`, and the
  three unit files). Pins the fail-closed class the 2026-07-13 silent-stop incident
  encoded: empty/short passphrase, unmounted or wrong-filesystem destination, tmpfs
  volume staging, skip-or-fail stale escalation, OnFailure reporter (durable log
  first; `notify-send` cannot change the exit), installer copies-not-symlinks and
  never `enable --now`. Wired into `ci.yml` / `main-verify.yml`.

- **`util/open_signed_pr.py`** — promoted from `util/ad-hoc/` to a permanent utility after it landed
  the #1099 signing fan-out across 8 repos. Opens a PR on any Juniper repo whose commit is
  **GitHub-signed**, by creating branch + commit + PR through the API (`createCommitOnBranch`) rather
  than a local checkout. That matters because `required_signatures` rejects unsigned commits
  fleet-wide, GPG/YubiKey signing is unavailable to a runner, and an unsigned commit *anywhere* in a
  branch's history blocks the merge; GitHub signs API-authored commits. It also needs no working
  tree, making it the path of choice when a session is confined to one worktree and cannot commit in
  sibling checkouts.
  - Gains `--delete` (repeatable) alongside `--add`, so the two together express a file move in one
    signed commit; at least one is now required. `fileChanges.deletions` is omitted entirely when
    unused rather than sent as an empty list.
  - Safety contract unchanged and now pinned by tests: refuses on an existing open PR for the branch
    and on an existing branch (never force-updates another ref), pins `expectedHeadOid` to the
    resolved base sha so a concurrent push fails loudly instead of clobbering, and `--dry-run`
    resolves read-only and writes nothing.
- `tests/test_open_signed_pr.py` — hermetic suite for the above (`gh` is a PATH stub recording argv
  and replaying canned stdout; no network, repo, or `git`). `util/` sits outside every pre-commit
  Python hook's scope, so this is the gate. Wired into `ci.yml`.

- **Editable-install drift check now detects stale metadata**, a second axis orthogonal to
  `FRESH` / `WORKTREE_PINNED` / `ORPHANED` (`util/editable_install_drift_check.py`). An editable
  install never re-derives its version when the source tree moves on: `import` follows the live
  tree, but `*.dist-info/METADATA` stays frozen at whatever was declared when pip last ran. The
  path axis cannot see that, and neither can `juniper-env-drift-check`, which asks a different
  question — whether an installed version satisfies a consumer's declared *floor*. A stale
  editable sits comfortably above every floor and is still wrong.
  - Found on this host on 2026-08-14: **7 of 8** editable installs were `FRESH` **and** stale at
    once, `juniper-data` five minors behind (`0.6.0` recorded vs `0.11.0` declared). Both existing
    checkers reported completely clean. The consequence is not a broken `import` — it is anything
    reading the *installed* version: juniper-cascor's own `test_version_matches_pyproject` failed
    locally on exactly this (`0.6.0` vs pyproject `0.9.0`), and a host-launched service exports the
    stale number as its build-info/provenance metric.
  - New per-finding fields `installed_version` / `source_version` / `version_status`
    (`MATCH` | `STALE` | `UNKNOWN`) in the table, the summary, and `--json`. `STALE` is **soft**
    (exit `0` — `import` still resolves); `--strict-version` makes it exit `1`, and `--strict` is
    unchanged, still about the path axis alone.
  - `--fix-stale` refreshes stale installs against the path they **already point at**
    (`drift: "stale-metadata"`), not a canonical-discovery result — reinstalling from the recorded
    path is what re-stamps the metadata, while routing it through discovery could re-point a
    deliberate checkout. `ORPHANED` repair is untouched (`drift: "path"`).
  - Dynamic versions resolve only from an **explicit** declaration
    (`[tool.setuptools.dynamic] version.attr`, including `src/` layouts, or `[tool.hatch.version] path`).
    An unrecognized backend reports `UNKNOWN` rather than guessing at a plausible `_version.py`,
    so the tool cannot manufacture a `STALE` finding from the wrong file.
  - Coverage: `tests/test_editable_install_drift_check.py::VersionDriftTest` (18 arms, hermetic —
    synthetic conda dir + ecosystem root, no real pip).

### Added

- **`util/ad-hoc/2026-08-24_bot_pr_census.py`**, **`_bot_pr_merge_sweep.py`**, **`_bot_pr_converge.py`** —
  the three-stage tooling used for the 2026-08-24 fleet dependabot sweep (24 bot PRs merged across
  all 9 repos, zero left open). Census enumerates, sweep arms GitHub-native auto-merge, converge
  drives the survivors. Each carries a guard earned by a defect found during that sweep:
  - **Census retries `gh`.** juniper-cascor-client returned a graphql i/o timeout and would have
    been recorded as *zero* bot PRs; it had two. A network failure is not an answer — the
    silently-skipped-repo class of ml#1305.
  - **Sweep gates on REQUIRED contexts, not the rollup.** ml#1304 showed five checks, all
    `Cursor Automation … skipping`, and read as clean while **0 of its 17 required contexts had
    ever run** — it is authored by `app/github-actions`, and GitHub does not let `GITHUB_TOKEN`
    PRs trigger workflows. A vacuous green on a *write* path is how untested code merges.
  - **Sweep refuses any repo whose `allow_auto_merge` is false**, where `--auto` silently degrades
    to an immediate merge that, under the Overtoad's ruleset bypass, can land unfinished checks.
  - **Converge exists only because `strict_required_status_checks_policy: true` is paired with
    `allow_update_branch: false`** on all 9 repos. GitHub's auto-merge cannot clear `BEHIND`, and
    every sibling merge causes it, so 10 of 17 armed PRs stalled indefinitely. Converge issues the
    `update-branch` GitHub will not, then lets the already-armed auto-merge fire. **Setting
    `allow_update_branch: true` retires this script**; its header says so.
- `util/ad-hoc/retired/2026-08-24_{await_pr_merge,await_main_verify,bot_pr_sweep_watch,ml_pr_converge}_RETIRED-2026-08-25.*` —
  four one-off drivers from the same day, retired per the #928 precedent rather than deleted; their
  headers now record what each produced, including the `Allow-Symbol-Loss` waiver surviving ml#1316's
  squash and the armed-but-`BEHIND` split that exposed the config deadlock above.

### Changed

- **All eight decision-11 floors raised — the meta-package now resolves the released contract, not the
  retired one.** `[clients]` `juniper-data-client>=0.5.0` and `juniper-cascor-client>=0.8.0`; `[servers]`
  `juniper-canopy>=0.7.0`, `juniper-cascor>=0.11.0`, `juniper-data>=0.14.0`; `[recurrence]`
  `juniper-recurrence-model>=0.3.0,<0.4.0`, `juniper-recurrence>=0.5.0,<0.6.0`,
  `juniper-recurrence-client>=0.3.0,<0.4.0`. Decision 11 (§9.5 of
  `notes/JUNIPER_2026-08-29_JUNIPER-ECOSYSTEM_TRAIN-EVAL-TEST-PARTITION-DESIGN.md`, producer-side
  juniper-data#369) retired the `*_full` family, and every package above shipped its half of that
  change. Until now `pip install juniper-ml[recurrence]` could not resolve the new versions **at all**:
  the old caps were `juniper-recurrence-model<0.3.0` and `juniper-recurrence-client<0.3.0`, which
  actively forbid the releases that carry `derive_full_split` — the reconstruction `POST /v1/crossval`
  depends on for a post-#369 artifact.

  These are **floors on a meta-package**, so nothing here is a behavior change in this repo; the
  behavior is in the pinned packages, each documented in its own changelog. The lockstep artifacts
  move with them: `tests/test_pyproject_extras.py` (which asserts the exact strings), the four extras
  tables in `AGENTS.md`, `README.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md`, and a new `0.8.x`
  row in the compatibility matrix — whose prose still said "juniper-ml 0.6.0 declares" while the
  package was at 0.7.1.

- **`juniper-cascor-client` floored at `>=0.8.0`, which is where the base-URL host guard actually
  starts.** `docs/REFERENCE.md`'s HTTP-client note said the latest released data-client was `0.4.2` and
  "still lacks the host guard", so `pip install juniper-ml[clients]` could resolve a wheel that
  "silently accepts `HTTPS://host` (TLS downgrade)". Checked against the *published* wheels in a clean
  venv: `juniper-data-client` 0.5.0 and `juniper-cascor-client` 0.8.0 both refuse a hostless `https://`
  and both **normalize** `HTTPS://host` to `https://host`, so the TLS-downgrade reading is withdrawn.
  What survived was narrower and was a live gap — the data-client floor guaranteed the guard, the
  cascor-client floor did not. Each published cascor-client wheel was then probed in a throwaway venv
  (`util/ad-hoc/2026-09-11_cascor_client_guard_boundary.py`): **0.5.0, 0.6.0 and 0.7.0 all fail both
  halves**, and **0.8.0 is the first release carrying either**. The floor is set from that measurement
  rather than from the changelog that introduced the fix, and the gap is closed rather than documented.

- Widened the `recurrence` extra's `juniper-recurrence` ceiling to admit the released next minor:
  `juniper-recurrence>=0.2.0,<0.5.0` (0.4.0 on PyPI). Supersedes dependabot #1323, which cannot
  co-update the `tests/test_pyproject_extras.py` lint contract; the contract and the extras tables in
  `AGENTS.md`, `README.md`, `docs/QUICK_START.md`, and `docs/REFERENCE.md` move in lockstep — the same
  handling the v0.7.1 widening gave dependabot #900/#901. No other ceiling moves: recurrence 0.4.0's
  own pins (`juniper-recurrence-model<0.3.0,>=0.1.5`, `juniper-service-core<0.6.0,>=0.5.0`,
  `juniper-model-core[crossval]<0.4.0,>=0.2.0`, `juniper-data-client<0.5.0,>=0.4.2`) all resolve inside
  what this package already declares, so `pip install juniper-ml[recurrence]` stays satisfiable.
  `juniper-recurrence-client` stays at `<0.3.0` (no newer release).
- `util/ad-hoc/2026-08-14_touchup_lane_probe.py` and `util/ad-hoc/2026-08-14_signing_arc_status.py`
  moved to `util/ad-hoc/retired/` with the `_RETIRED-2026-08-14` suffix (the #928 precedent), their
  purposes being complete: the touch-up fan-out landed in all 8 repos with the lane, and
  `juniper-cascor` 0.9.0 published to PyPI. Their headers now record the answers they produced rather
  than a "retire when" condition already met.

### Fixed

- **Runner-commit automations no longer produce unsigned, unmergeable branches** (juniper-ml#1099).
  The 2026-08-12 branch-protection normalization added `required_signatures` to every repo, and a
  local `git commit` on a runner is unsigned — an unsigned commit *anywhere* in a branch's history
  blocks the merge, and squash does not rescue it. juniper-ml#1096 fixed this for `propose.py`; the
  remaining lanes are fixed here. Live repro: [juniper-cascor#518](https://github.com/pcalnon/juniper-cascor/pull/518),
  the `juniper-cascor v0.9.0` proposal — 20/20 checks green, zero review threads, `mergeable: MERGEABLE`,
  and still `BLOCKED` on one unsigned lockfile commit.
  - `.github/workflows/agents-md-touch-up.yml` — **verifies** `**Last Updated**:` instead of rewriting
    the branch. The value must be a well-formed `YYYY-MM-DD`, not in the future, and either already
    equal to today's UTC date or changed in the PR; a missing field warns and passes. This kills two
    failure classes at once: the unsigned commit above, and the `[skip ci]` orphan — the old bump
    commit became the PR head and, because it carried `[skip ci]`, **no required context ever reported
    on it**, leaving the PR permanently BLOCKED with every check stuck at "expected"
    ([cascor#515](https://github.com/pcalnon/juniper-cascor/pull/515)). It also stops the lane racing
    `Update Lockfile (Dependabot)` for the push slot. Permissions drop from `contents: write` to
    `contents: read`, the fork guard is gone (verification needs no token), and the job is renamed
    `Verify AGENTS.md Last Updated` (it is not a required context on any repo). The predicate is
    "changed *or* already today" rather than "equals today" so a PR spanning several days keeps
    passing on re-run.
  - `.github/workflows/lockfile-update.yml` — `peter-evans/create-pull-request` now runs with
    `sign-commits: true`, so the weekly `chore/lockfile-update` PR is mergeable.
  - `tests/test_agents_md_touch_up.py` rewritten for the verify contract (12 arms), including an
    **anti-resurrection** assertion that the extracted shell can never `git commit` / `git push` /
    `sed -i` / `git add` again, and a rehearsal arm pinning the already-today case.

### Added

- `util/ad-hoc/2026-08-14_signed_workflow_pr.py` — opens a PR on any Juniper repo whose commit is
  created through `createCommitOnBranch` and is therefore GitHub-signed. Used to land the #1099
  fan-out, and it dogfoods the mechanism it ships.
- `util/ad-hoc/2026-08-14_touchup_lane_probe.py` — reports, per repo, whether the touch-up lane
  exists, its job name, whether that name is a **required** context (renaming a required context
  would hang every PR), and whether it still mutates. Distinguishes a 404 from a transient fetch
  failure so a flaky network can never be read as "this repo has no lane".
- `util/ad-hoc/2026-08-14_signing_arc_status.py` — cross-repo merge-readiness board used to land the
  #1099 fan-out. Its `MERGE-OK` column is the reusable part: a green check rollup is **not** grounds
  to merge, so it additionally requires contexts that actually **ran** (a PR whose checks never
  reported also shows no failures — the `[skip ci]` orphan class), zero unresolved review threads
  (`gh pr checks` does not surface them; ml#1096 sat BLOCKED on one with 18/18 green), every commit
  signed, and `mergeStateStatus == CLEAN` (`BEHIND`/`BLOCKED` are invisible in the rollup). Counts
  come from the GraphQL rollup because the installed `gh pr checks` has no `--json`.

## [0.7.1] - 2026-08-09

### Fixed

- **Meta-package TestPyPI publish verification switched to the two-phase form** (#1038):
  phase 1 downloads the exact version from TestPyPI with `--no-deps` (artifact
  provenance); phase 2 installs the downloaded wheel's `bare`/`[clients]`/`[tools]`
  extras with dependencies resolved from PyPI **only** — a single index, so a
  TestPyPI squatter can no longer shadow a real dependency (the `fastapi 1.0`
  dependency-confusion failure that blocked the v0.7.0 publish). The TestPyPI
  upload step now passes `skip-existing`.

### Note

- `v0.7.0` was tagged and uploaded to TestPyPI, but its publish failed at the
  verification gate and the tag name was permanently retired by release
  immutability — 0.7.1 is the first published release of the 0.7.0 content.

### Changed

- `util/experiments/run_experiment.py`: the G-6 staging alias map gains `gaussian` and `checkerboard` (W-3 landed in juniper-cascor#490, including the server-side `n_samples`→`n_samples_per_class` gaussian translation), retiring the driver's W-3 refusal hint; generators outside the map (arc_agi, csv_import, the 3-D sequence family) now refuse with a §10.3 scope message. Tests updated (gaussian stages; arc_agi refusal arm).


### Fixed

- `util/release_train/propose.py` — the AGENTS.md co-change now also bumps a repo's **per-package version TABLE row** (juniper-ml#851, issue option 2 — the generic table heuristic). juniper-recurrence's `AGENTS.md:22-24` sub-package table is pinned against each package's `_version.py` by a repo-local `version-drift` pre-commit hook (`scripts/check_version_drift.py`), and the train knew only about the `**Version**:` header (the ml#706 / worker#140 precedent), so every recurrence proposal shipped red in that repo and was healed by hand ([recurrence#92](https://github.com/pcalnon/juniper-recurrence/pull/92) / [#93](https://github.com/pcalnon/juniper-recurrence/pull/93)). New `set_agents_table_version` rewrites the version cell of any `|`-row that names the released `pypi_name` as a backtick-delimited token and carries exactly one standalone version cell — name-anchored and structured like `apply_pin_edits_agents_table`, with the same honesty rules as the header path: already-at-target is silent success, no such table is no phantom edit and no checklist noise, and an unexpected/ambiguous cell is left byte-untouched and surfaced `REQUIRED` on the co-change checklist rather than guessed at. Because the table is per-PACKAGE where the header is per-REPO, a sub-package (`juniper-recurrence-model`) bumps its own row without ever touching the host repo's primary-tracking header. `build_proposal` now reads `AGENTS.md` **once** and composes the header, table-row, and extras-pin true-ups into a **single** `FileEdit` (the executor writes each edit's full text in order, so two edits on one path would have silently dropped the first). Prose version mentions (`AGENTS.md:118`) are deliberately untouched — the target repo's hook does not gate prose. `tests/test_release_train_propose.py` grows a table-bearing sibling fixture mirroring the real recurrence shape plus 18 tests (113 → 131); operator triage in the release-train runbook (Gate 1 review § version TABLE row).

### Added

- `tests/test_experiment_config_schemas.py` (plan §10.6 row 3, Wave 3.5): the drift gate over the sibling repos' shipped `conf/experiments/*.yaml` (cascor Wave 3.2 / recurrence Wave 3.4) — each file must load through the driver's §5.6 `load_config` and every `service:` key must name a real app `Settings` field, AST-extracted from the sibling's `settings.py` (+ the in-repo service-core `SettingsBase`) so no app import is needed. Gated like the other cross-repo drift tests; the extractor self-check always runs.

### Changed

- `util/experiment_stack.bash`: the `--config` staging is no longer app-side-inert — with Waves 3.1/3.3 merged, the launcher now also exports `JUNIPER_RECURRENCE_CONFIG_FILE` at the staged copy for `--recurrence` runs (cascor's export already existed), and the "no `--config` flag yet" note is retired. Neither launch passes an app `--config` flag: the env var is the threading mechanism, so the launcher CLI keeps owning the bind (§5.2). Test pin updated (`test_recurrence_config_threads_env_var_not_flag`).


### Added

- `util/experiments/stats_summary.py` + driver wiring (plan §8.3, Wave 2.6): every run now writes `artifacts/results/stats.json` and a human-readable `summary.md` (stdlib-only; rendered for every outcome, including stalled/failed runs) — identity/dataset-shape/outcome-timing blocks from the manifest, cascor candidate-correlation-per-round and `training_step_duration` p50/p95 derived from the driver's own `metrics_series.csv` (honestly labeled as per-poll means — true per-step quantiles are not recoverable from a sum/count exposition), the recurrence train/CV/θ/readout block, and §8.3 provenance/health degraded-mode notes (G-3 sampling, collect errors, plot skips, eval-disabled, G-6). A stats failure is recorded as `stats_error` on the manifest rather than killing it. Tests grow to 92.

- `util/experiments/plots_recurrence.py` + driver wiring (plan §8.2, Wave 2.5 — closes G-5): the recurrence plot set rendered client-side — `dataset_overview.png` (sampled 3-D windows with the target starred), `dt_histogram.png` (per-step Δt + `target_dt`, the irregularity signature), `forecast_vs_truth.png` / `residuals.png` (predict response vs the predict split's target with the `y_reg_{split}`-preferred key rule and an optional residual-vs-`target_dt` panel), `crossval_folds.png` (per-fold eval bars + aggregate line), `metrics_table.png` (train + CV ± std). Disabled/failed predict or crossval phases and non-Δt artifacts are recorded per-plot skips; the recurrence manifest `driver.plots` stub is replaced with the real requested/rendered/skipped record. No training-history plot by design (`TrainResponse` carries no per-epoch series). Tests grow to 86 with a 3-D sequence stub artifact.

- `util/experiments/plots_cascor.py` + driver wiring (plan §8.1, Wave 2.4): the cascor plot set rendered client-side from collected payloads — `dataset.png` (fetched NPZ artifact; 2-feature generators), `decision_boundary.png` (real `grid_x`/`grid_y`/`predictions` payload contract + sample overlay), `training_history.png` (hidden-unit-insertion markers), `candidate_correlation.png` (from the driver's own `metrics_series.csv`, the sole correlation source), `eval_metrics.png` (scalar bars). `outputs.plots` is now validated per app kind (§8.1 vs §8.2 name sets); structurally-unavailable data is a recorded per-plot skip while render errors / missing matplotlib on requested plots fail acceptance; the manifest gains a `driver.plots` requested/rendered/skipped record. Never imports cascor (its plotter imports torch); matplotlib loads lazily on the Agg backend. Tests grow to 78 (plot e2e + renderer units); `ci.yml` installs matplotlib.

- `util/experiments/run_experiment.py` recurrence path (plan §6.3 step 4 *recurrence* + §5.5, Wave 2.3): §5.5 block validation (`dataset.split`, `train:` LMU hyperparameters, `crossval:`, `predict:`), the synchronous `POST /v1/train` drive with the Q-2 budget enforced as the request's socket timeout (`timed_out` distinct from unreachable), optional `POST /v1/predict` / `POST /v1/crossval` by content-addressed `dataset_id` ref (crossval reuses the train hyperparameters for bench comparability; failures are recorded and the run continues to the manifest), and the G-18 `outputs.save_model` re-run of the `juniper-recurrence train` CLI (`--dataset <dataset_id>` + identical flags + `--out`, manifest-recorded). `tests/test_run_experiment.py` grows the recurrence arms (66 tests total).

- `util/experiments/run_experiment.py` — single-run experiment driver for the CLI experimentation program (plan §6.3, Wave 2.2: the cascor service path). Validates the experiment YAML (§5.6 driver-owned subset incl. the mandatory `experiment.seed` and rule-6 infra-key rejection), preflights the generator, creates the dataset on the run's juniper-data (content-addressed `dataset_id`), drives `POST /v1/training/start` → polls to `COMPLETED`/`FAILED` under the Q-2 wall-clock budget + stall detector, samples the loopback `/metrics` allowlist into `metrics_series.csv` each poll (F-1 redirect-following; candidate correlation exists only there), stages non-spiral generators with a post-run G-6 shape assert, collects results (`metrics_final.json`, `metrics_history.json`, `topology.json`, `decision_boundary.npz`, optional snapshot), always writes the §13.4 `manifest.json`, and honors the documented 0–4 exit-code contract. The recurrence path lands in Wave 2.3; plot rendering in Wave 2.4.
- `tests/test_run_experiment.py` — hermetic gate for the driver (a scripted stub HTTP server stands in for juniper-data + cascor; 50 tests across YAML validation, drive-loop outcomes, staging, manifest schema, and the exit matrix), wired into `ci.yml`, which now also installs `numpy` for the `.npz` round-trip.

### Changed

- Widened the `recurrence` extra's ceilings to admit the released next minors: `juniper-recurrence-model>=0.1.5,<0.3.0` (0.2.0 on PyPI) and `juniper-recurrence>=0.2.0,<0.4.0` (0.3.0 on PyPI, whose own pin admits recurrence-model 0.2.x). Supersedes dependabot #900/#901, which cannot co-update the `tests/test_pyproject_extras.py` lint contract; the contract and the extras tables in `AGENTS.md`, `README.md`, `docs/QUICK_START.md`, and `docs/REFERENCE.md` move in lockstep. `juniper-recurrence-client` stays at `<0.3.0` (no newer release).

## [0.7.0] - 2026-07-28

### Changed

- **Release-train ceremony (`util/release_train/ceremony.py`) — the exempt notes-archive PR's commit is now GitHub-signed (created through the GitHub API), so the exempt PR auto-merges hands-free.** The archive lane no longer branches/commits/pushes with runner-side git; instead `open_archive_pr` creates `refs/heads/release-notes/<pkg>-v<ver>` via a REST `POST /repos/pcalnon/juniper-ml/git/refs` (`create_branch`) and adds the single archive file via the GraphQL `createCommitOnBranch` mutation (`create_signed_commit`; single-file addition, `expectedHeadOid` for optimistic concurrency, base64 content). A commit made through GitHub's API under the App / `GITHUB_TOKEN` identity is **GitHub-signed and Verified**, so the exempt archive PR satisfies the juniper-ml ruleset's `required_signatures` rule and **auto-merges with zero clicks** — a plain unsigned runner-side commit previously left an all-green archive PR BLOCKED behind that rule (2026-07-23 run 30051952226 / ml#707, resolved only by the Overtoad's admin one-click); Overtoad one-click is now only the degraded/manual fallback, with **no security-posture change** (the PyPI deploy still waits at the Overtoad-gated `pypi` environment, Gate 2). The R7 seam keeps `api` forbidden for the general surface and sanctions **exactly** those two calls, each bound to the 8 publishing repos: `_assert_gh_allowed` dispatches an `api` argv to the new `_assert_api_allowed`, which accepts only a `repos/<owner>/<repo>/git/refs` POST creating a `refs/heads/*` ref, or an `api graphql` body containing `createCommitOnBranch` with `repoWithOwner` bound, and rejects any other path/mutation/repo (a stray `gh api environments/…` still raises `SeamViolation`). The archive is always in juniper-ml (plan §10.2), where both token modes hold `contents: write`, so the API path is unconditional (no local-git fallback). Because the API path never switches the operator's checkout, the (unreleased) 2026-07-19 branch capture/restore rough-edge fix is removed as moot — git is now used only for READS in the archive lane (freshen `origin/main`, resolve the base sha, inspect an existing branch for idempotent re-entry: reuse at base, reuse the single archive commit, or HALT on divergence). Hermetic coverage in `tests/test_release_train_ceremony.py` replaces the branch-restore tests with the signed-commit lane (the two api-call argv shapes, base64 content round-trip, `expectedHeadOid` threading, branch-exists re-entry reuse/re-commit/HALT, and the `_assert_api_allowed` positive/negative carve-out); `--dry-run` stays byte-identical (`git status` clean). `.github/workflows/release-train.yml` is unchanged (the ceremony job already holds `contents: write` on juniper-ml); `propose.py` proposal PRs are Overtoad-merged and unaffected (a possible future consistency follow-up). **No ceremony runs live in this change** — hermetic tests + `--dry-run` only; the live proof (an archive PR auto-merging with zero clicks) rides the next real ceremony dispatch.
- **Notes-migration ad-hoc scripts retired.** The four one-off migration scripts (`2026-07-04_notes_rename_{convention,refupdate,context_revert,sibling_links}.py`) moved to `util/ad-hoc/retired/` with a `_RETIRED-2026-07-06` suffix per the `util/ad-hoc/` lifecycle, now that every migration PR (juniper-ml#620/#626 + the 7 sibling link-fix PRs) is merged and verified. The old→new mapping TSV stays in place as the durable record; the convention doc's migration-record section points at the retired paths.
- **Notes loose-ends cleanup (follow-up to the naming migration).** The 13 pre-existing stale citations in `notes/requirements/id_assignments.yaml` (and their echoes in the by-area/by-repo/by-status views) are repointed to the files' current homes — three juniper-ml docs long since archived to `notes/legacy/` (`CONVERGENCE_UI_FIX_PLAN`, `REMAINING_ISSUES_REMEDIATION_PLAN`, `DOCUMENTATION_AUDIT_AND_UPGRADE_PLAN`) and one juniper-cascor doc that moved from `notes/history/` to `notes/pull_requests/` — taking the requirements drift checker to zero findings. The obsolete scratch file `notes/JUNIPER_2026-05-02_JUNIPER-CANOPY_TEMP.md` (ex-`temp.md`, flagged by the 2026-06-21 docs-reality audit) is deleted.
- **`notes/` file naming convention adopted + 251 files renamed.** Every document in `notes/` (except the exempt `templates/`, `releases/`, `requirements/`, `legacy/` subdirectories and README files) now follows `JUNIPER_<YYYY-MM-DD>_JUNIPER-<REPO>_<CONTENTS-DESCRIPTION-PHRASE>.md`, where REPO is one of ML / CANOPY / RECURRENCE / CASCOR / CASCOR-CLIENT / CASCOR-WORKER / DATA / DATA-CLIENT / DEPLOY / ECOSYSTEM (ECOSYSTEM = cross-repo/platform-wide). Dates were taken from the old filename when present, else the file's last git-commit date. All ~7,000 in-repo references (markdown links, workflow comments, `id_assignments.yaml` citations, test/util docstrings) were rewritten in the same branch; the planner/auditor agents and the plan/audit/code-review prompt templates now emit the new name shape. Convention source of truth: `notes/JUNIPER_2026-07-04_JUNIPER-ML_NOTES-FILE-NAMING-CONVENTION.md`; full old→new mapping: `util/ad-hoc/2026-07-04_notes_rename_map.tsv`.
- **DP-3 follow-up: `[recurrence]` extra app + client pins bumped to `>=0.2.0,<0.3.0`; model floor tightened to `>=0.1.5,<0.2.0`.** Now that `juniper-recurrence` 0.2.0 and `juniper-recurrence-client` 0.2.0 are published to PyPI — the releases that expose the full DP-3 readout spectrum (`linear` / `rff` / `mlp`) plus `ridge="gcv"` over the HTTP / CLI / client edge — the `[recurrence]` extra (and thus `[all]`) bumps both pins from `>=0.1.0,<0.2.0` to `>=0.2.0,<0.3.0`, so `pip install juniper-ml[recurrence]` resolves the new edge features. The `juniper-recurrence-model` pin is **also bumped from `>=0.1.0,<0.2.0` to `>=0.1.5,<0.2.0`** to match the real floor: `juniper-recurrence` 0.2.0 itself requires `juniper-recurrence-model>=0.1.5` (the 0.1.5 `MLPReadoutSpec` the `readout="mlp"` edge needs), so the meta-package's declared floor now reflects the effective floor instead of understating it. Publish-first follow-up to the 0.2.0 releases; the matching lint contract in `tests/test_pyproject_extras.py` updates in lockstep (RK-11).
- **R5: new `[recurrence]` extra — the Δt-native recurrence stack.** Adds a dedicated `recurrence` optional-dependency group pinning `juniper-recurrence-model>=0.1.0,<0.2.0` (the closed-form variable-Δt LMU regressor on the `juniper-model-core` `TrainableModel` seam) `juniper-recurrence>=0.1.0,<0.2.0` (the FastAPI/CLI application that wraps it), and `juniper-recurrence-client>=0.1.0,<0.2.0` (the HTTP client for that service, DEP-8), now that all three are published to PyPI (WS-4 / WS-4b). `[all]` aggregates it, so `pip install juniper-ml[recurrence]` / `[all]` resolves the recurrence model + app + client. The matching lint contract in `tests/test_pyproject_extras.py` updates in lockstep (RK-11); the `AGENTS.md` / `README.md` / `docs/QUICK_START.md` / `docs/REFERENCE.md` extras tables pick up the new row.
- **WS-3 follow-up: `juniper-model-core` added to the `[tools]` extra (and thus `[all]`).** Now that `juniper-model-core` 0.1.0 is published to PyPI, `[tools]` pins `juniper-model-core>=0.1.0,<0.2.0` (capped per the pre-1.0 convention), so `pip install juniper-ml[tools]` / `[all]` resolves the shared model-contract package. This is the deferred, publish-first follow-up to juniper-ml#416 (the package scaffold), which intentionally withheld extras wiring until the package was on PyPI. The matching lint contract in `tests/test_pyproject_extras.py` updates in lockstep (RK-11), and a new `tests/test_model_core_drift.py` guards the pin against future version drift.
- **WS-2 follow-up: `juniper-service-core` added to the `[tools]` extra (and thus `[all]`).** Now that `juniper-service-core` 0.1.0 is published to PyPI, `[tools]` pins `juniper-service-core>=0.1.0,<0.2.0` (capped per the pre-1.0 convention), so `pip install juniper-ml[tools]` / `[all]` resolves the shared service-tier framework package (FastAPI app factory, settings base, security/middleware, `TrainingLifecycle`). This is the deferred, publish-first follow-up to the WS-2 merges (juniper-ml#417/#419/#420/#422), which withheld extras wiring until the package was on PyPI. The matching lint contract in `tests/test_pyproject_extras.py` updates in lockstep (RK-11), and a new `tests/test_service_core_drift.py` guards the pin against future version drift; both it and the pre-existing `tests/test_model_core_drift.py` (added in #418 but never wired into `ci.yml`) now run in CI. The `README.md` / `docs/QUICK_START.md` `[tools]` tables also pick up the `juniper-model-core` entry that #418 had omitted.
- **E.3 (juniper-ml STACK_REGRESSION_CORRECTIONS_2026-05-27 §E.3)**: `[clients]` extra now pins `juniper-cascor-client>=0.5.0` (was `>=0.4.0`). The 0.5.0 release adds the `origin=` keyword argument to `CascorTrainingStream` and `CascorControlStream`, forwarded to `websockets.connect(..., origin=…)` — required by juniper-canopy to connect to cascor's fail-closed `/ws/control` allowlist (juniper-cascor#129) from inside docker compose. Without bumping this pin, downstream `pip install juniper-ml[clients]` (or `[all]`) installations would still resolve to `juniper-cascor-client 0.4.x`, which lacks the `origin=` kwarg, and any consumer threading an Origin through `CascorControlStream(origin=…)` would `TypeError` at runtime. Companion PRs in this cascade: juniper-deploy#101 (✅ merged 2026-05-29), juniper-canopy#327 (✅ merged 2026-05-29), juniper-cascor-client#69, juniper-cascor#312, juniper-canopy#328, juniper-deploy#102. The matching lint contract in `tests/test_pyproject_extras.py` updates in lockstep.

### Added

- **Release-train Phase 4.3: full `off|report|propose|ceremony` mode switch + operator runbook + rollback (`release-train.yml`, `util/release_train/ceremony.py`).** Implements step 4.3 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§8 / §9.3-9.4 / §11 / §12 step 4.3). `ceremony` mode is now **wired** (it no longer degrades to `report`): a second write-scoped `ceremony` job — `needs: detect`, `if: needs.detect.outputs.mode == 'ceremony'`, identical `permissions: {contents: write, pull-requests: write}` + its own App-token mint step + sibling clones — runs `util/release_train/ceremony.py --execute --monitor-timeout 900` and renders a ceremony step summary (ceremonies / resume-monitors / HALTs / `PENDING_PYPI_APPROVAL`). Mode resolution accepts all four values (precedence: dispatch input > repo variable `RELEASE_TRAIN_MODE` > `report`); an unknown value warns and degrades to `report`; **`off` fully quiesces** (nothing runs beyond mode resolution). `ceremony.py` gains **graceful HALT-issue degradation** (`_file_halt_issue`): a failed `gh issue create/edit` during a HALT upsert — most plausibly the cross-repo App token lacking the Issues permission — degrades to a loud log line + a step-summary `halt_issue_failed` flag instead of crashing the run (a `SeamViolation` code bug still propagates; the R7 gh surface is unchanged), and `--execute` now emits one stable machine-parseable `ceremony-result:` line per package for the step summary. New operator runbook [`notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`](notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md): the four modes + what each writes, mode-resolution precedence, the daily-cron / propose / ceremony cheat-sheet, the two Overtoad gates, the §8 HALT catalog with responses, rollback procedures (`RELEASE_TRAIN_MODE=off`, deleting a bad Release/tag, closing a bad proposal, the immutable-index stance), and the App identity + R7 in operator terms (every claim cited to `file:line` / `§section`). `tests/test_release_train_workflow_guard.py` extends to pin both write jobs (perms, mode gates, mint-only App secret referenced exactly once per write job, off-quiescence) and **rehearses the actual workflow snippets** — the mode-resolution shell over the full matrix and the ceremony summary Python over a synthetic output — via the YAML-extraction pattern; `tests/test_release_train_ceremony.py` adds the HALT-issue-degradation unit + end-to-end coverage and the `ceremony-result:` output-format tests. **No cross-repo ceremony runs live in this change** — hermetic tests + `--dry-run` only; the Overtoad triggers the pilot post-merge.
- **Release-train Phase 4.2: dependency-ordered scheduling + consumer ceiling-bump follow-on PRs (`util/release_train/propose.py`).** Implements step 4.2 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§13 / §5.4 / §6 / §12 step 4.2). (1) **Dependency-aware ordering.** When multiple packages are eligible in one run, `propose.py` now processes them **upstream-first** via a deterministic topological sort of the registry `depends_on` DAG (`topological_order`, Kahn's algorithm with a lexicographic `pypi_name` tie-break — derived from the registry, NOT hardcoded tiers; shared libs → sub-libs → apps → meta, with `juniper-ml` last); a cyclic `depends_on` graph is a hard invocation error (exit 2) naming the cycle (`CycleError`). (2) **Ceiling-bump follow-on PRs (D6).** Each propagation edge is annotated with a `consumer_pin_state` (`within_range` / `floor_only` / `escaped -> follow-on` / `escaped -> skipped(<reason>)`) read from the consumer's REAL pyproject on disk (both floor-only and `<ceiling` forms; the PEP 508 `[extras]` marker, e.g. `juniper-model-core[crossval]>=…`, is tolerated); for each escaped cross-repo consumer it builds a **standard-gated** ceiling-bump follow-on PR in that consumer's repo — the pin edit (ceiling raised to the upstream's next-minor, floors preserved byte-for-byte), branch `deps/<upstream>-ceiling-<new-ceiling>`, and a body citing §13 + the triggering proposal — **never** folded into the upstream proposal or the exempt notes-archive path (the 2026-07-06 ci-tools incident class; rec#85 is the hand-made shape). Cross-repo capability (Phase 4.1) gates the open (`escaped -> follow-on` when `--cross-repo` with the sibling checked out, else `escaped -> skipped`), and a per-consumer-repo dup-guard suppresses a duplicate. The meta (`juniper-ml`) never gets a follow-on: its pin rides #661's folded co-change when the upstream is in-repo and stays MANUAL (Q-META) otherwise. (3) The proposal JSON/report + PR body surface the per-run propagation picture (`follow_on_prs`, `consumer_pin_state`). Hermetic coverage in `tests/test_release_train_propose.py` (topological order over the real registry + a synthetic cycle → exit 2; the §12-4.2 verify — a simulated upstream MINOR bump produces the expected edges + follow-on content; escaped / within-range / floor-only / extras-form pins; degraded-mode skip; per-repo dup-guard; dry-run writes nothing). **No cross-repo write runs live in this change** — hermetic tests + `--dry-run` only.
- **Release-train Phase 4.1: cross-repo write identity + cross-repo `propose`/`ceremony` (`release-train.yml`, `util/release_train/propose.py`, `util/release_train/ceremony.py`).** Implements step 4.1 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§9.2–9.4 / §10.2 / §12 step 4.1). The `propose` job now mints a **GitHub App installation token** (`actions/create-github-app-token`, SHA-pinned `bcd2ba4` / v3.2.0) scoped to the 8 publishing repos and passes `propose.py --cross-repo`; `propose.py` replaces its hard `WRITABLE_REPO` guard with **capability-based** logic — given that cross-repo token and an on-disk sibling checkout (`--ecosystem-root`), a sibling package's proposal branches from that repo's `origin/main`, edits that checkout (the write/git seam is now **repo-aware**), pushes with the App token, and opens the PR **in the sibling repo** (the dup-guard runs per-repo); without the capability it skips siblings with the same clear reason as before (the degraded single-repo `GITHUB_TOKEN` path). The in-repo meta consumer-pin co-changes (#661 RK-11 lockstep) stay juniper-ml-only — a sibling proposal emits the §13 propagation edge instead of editing the meta from a sibling checkout. `ceremony.py` gains the same capability gate and a **repo split** (plan §10.2): the exempt notes-archive PR is **always** opened centrally in juniper-ml (`plan.archive_repo`) while the Release is cut on the **owning** repo (`gh release create --repo pcalnon/<repo>`) and that repo's publish run monitored; its R7 seam (`_assert_gh_allowed`) now bounds every `--repo` to the 8 publishing repos (registry-derived via `publishing_repo_slugs`) **without widening the verb allowlist**, and `create_release` renders the `--notes-file` to a scratch temp path instead of the checkout (the 07-19 stray-untracked-file fix). **Graceful degradation is mandatory**: the mint step is gated on the repo variable `RELEASE_TRAIN_APP_ID` (Overtoad-provisioned with the `RELEASE_TRAIN_APP_PRIVATE_KEY` secret); when unset the job falls back to `GITHUB_TOKEN` and skips siblings. The App private-key secret is referenced **only** in the mint step and the minted token **only** in the propose job — pinned by `tests/test_release_train_workflow_guard.py`, whose `ALLOWED_SECRETS` allowlist is deliberately extended for `RELEASE_TRAIN_APP_PRIVATE_KEY`. Because App-created PRs trigger CI normally, the `GITHUB_TOKEN` no-checks caveat now applies **only** to the degraded no-App path (AGENTS.md + the workflow header updated accordingly). Hermetic coverage extends `tests/test_release_train_propose.py` (cross-repo opens in the sibling with the correct branch/base, no meta edits from a sibling context, degraded-path skip preserved) and `tests/test_release_train_ceremony.py` (cross-repo archive-in-juniper-ml while `release create` carries `--repo <owning>`; seam `--repo` accept/reject; temp-path notes render). **No cross-repo write runs live in this change** — hermetic tests + `--dry-run` only; the Overtoad triggers the pilot post-merge.
- **Release-train Phase 3.2: exempt-archive + Release ceremony engine (`util/release_train/ceremony.py`).** Implements step 3.2 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§5.3 / §7 / §8 / §9.3 / §10). For each `BUMPED_NOT_RELEASED` package the detector reports (in-repo / juniper-ml only this phase — the `WRITABLE_REPO` guard reused from `propose.py`; sibling repos are skipped with a clear reason, deferred to Phase 4's GitHub App identity), the engine: (1) runs the §8 preconditions — target `main` CI green, the `declared >= released` re-check against live PyPI truth, a non-empty `CHANGELOG [<version>]` section, and (in the monitor) TestPyPI install-verify success — each failure **HALTs that package** with a deduplicated GitHub-issue payload (title keyed on `pypi_name` + reason), never blocking the others; (2) builds the FINAL central notes file via `notes_render` from the released package's `CHANGELOG [<version>]` section (`archive_name` from `registry.yaml`); (3) opens the exempt add-only, single-file archive PR (the diff the Phase 3.1 guard proves); (4) enables `gh pr merge --auto --squash` on it, **degrading gracefully** to the Overtoad one-click merge when `allow_auto_merge` is off (step 3.3 has not landed — that is *not* a HALT); (5) cuts `gh release create <tag> --latest=false --notes-file <archive>` — the Release **creates** the sub-package tag (procedure §11.4), so there is deliberately **no** `--verify-tag`; (6) monitors the triggered publish run and reports the terminal state `PENDING_PYPI_APPROVAL` — the run legitimately parks at the Overtoad-gated `pypi` environment, which **is success for the train**. The **R7 write-identity invariant (§9.3) is enforced in code**: every `gh` call is routed through `_assert_gh_allowed`, which permits exactly `{pr create, pr merge --auto, release create, run list/view, issue create/edit}` and rejects any `api` / environment / deployment / reviewer mutation, a bare `pr merge` without `--auto`, or a `release create --verify-tag`; `tests/test_release_train_ceremony.py` asserts the live seam's actual surface matches. **Idempotent re-entry** (§8): a re-run re-computes state from PyPI/Release truth — already-released is a no-op, an existing Release resumes at the monitor, and an open archive PR / already-archived file is reused, never duplicated. **`--dry-run` is the default and prints the full ceremony script of actions while writing nothing**; `--execute` exists but is not run against the real repo in this change. `util/` is not pre-commit-lint-gated, so the new hermetic unittest is the gate, wired into `ci.yml`. The live end-to-end (a real low-risk sub-package bump — `juniper-service-core` 0.5.0 is queued as exactly that payload) is Overtoad-triggered **after** the step-3.3 auto-merge preconditions land.
- **Release-train Phase 3.1: structural archive-guard for the exempt notes-archive PR (`util/release_train/archive_guard.py` + `ci.yml` guard lane).** Implements step 3.1 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§7.2 / R5): the required-CI-job CHECK that proves the release-train's ONE gate-exempt PR — the one that archives the generated release notes and contains *no other change* — really is exactly that, so it can (later, step 3.3) auto-merge behind a required status check without leaking any code/config change past the Overtoad gate. The path-invokable module computes a PR's changed-file set (`git diff --name-status <base>...<head>`, injected so the tests are hermetic) and passes ONLY if all four rules hold: **add-only** (every change status `A`), **path-confined** (each added path `^notes/releases/RELEASE_NOTES_.*\.md$`), **name-valid** (each filename `RELEASE_NOTES_v<semver>.md` meta / `RELEASE_NOTES_<pkg>_v<semver>.md` else, `<pkg>` a registry `pypi_name`, per procedure §11.3), and **single-purpose** (nothing else in the diff). A PR that does not touch `notes/releases/` is `SKIP` (passes), so the guard never blocks a normal PR; a violation merely fails the check (exit 1) and the PR falls back to the standard Overtoad gate — the guard opens/merges nothing and mutates no environment (R7). A new PR-only `release-train-archive-guard` job in `ci.yml` runs it (standalone, so the Overtoad can later mark it a required status check in the branch ruleset). New hermetic gate `tests/test_release_train_archive_guard.py` proves a pure notes-add passes and modify / delete / out-of-path / bad-name / mixed diffs each fail; `util/` is not pre-commit-lint-gated, so that unittest is the gate. No ceremony/auto-merge behavior ships here (that is step 3.2); this is the guard alone.
- **Release-train Phase 2.2: `propose` mode wired into `release-train.yml` (opt-in, in-repo pilot).** Implements step 2.2 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§9.3 / §12 step 2.2). A **two-job privilege split** preserves the R7 write-identity invariant: the `detect` job keeps the workflow-level `contents: read` and now runs for both `report` and `propose` (detection is common) while exposing the resolved mode as a job output; a new **write-scoped `propose` job** — `permissions: {contents: write, pull-requests: write}`, `if: needs.detect.outputs.mode == 'propose'` (so the write scope is unreachable off the propose path) — downloads the release-manifest artifact and runs `util/release_train/propose.py --execute` to open **standard-gated** release-proposal PRs, never touching environments, deployments, Releases, or (Test)PyPI. `off`/`report`/`propose` are all valid modes now; only `ceremony` still degrades to `report`. A new `packages` dispatch input (whitespace/comma-separated pypi_names, validated against the pypi-name charset; empty = all eligible) restricts which packages are proposed. `propose.py` gains a **cross-repo guard**: under `--execute` a package whose registry `repo` is not `juniper-ml` is skipped with a clear reason (the single-repo `GITHUB_TOKEN` cannot open cross-repo PRs; cross-repo is Phase 4), and its commit passes `-c commit.gpgsign=false` (the job also runs `git config commit.gpgsign false`) so the headless runner never trips the Overtoad's YubiKey signing config. New guards: `tests/test_release_train_workflow_guard.py` pins the R7 boundary (workflow-level `contents: read`; propose-job perms exactly `{contents: write, pull-requests: write}`; the mode-gated `if`; only `SLACK_WEBHOOK_URL` referenced), and `tests/test_release_train_propose.py` covers the cross-repo skip + the gpgsign fix; both are wired into `ci.yml`. **Known limitation** (accepted for the pilot): PRs opened with `GITHUB_TOKEN` do not trigger CI (GitHub's recursion guard), so a proposal PR shows no checks until the Overtoad re-triggers (close/reopen, or push an empty commit); Phase 4's GitHub App resolves this. The real pilot dispatch (`gh workflow run release-train.yml -f mode=propose -f packages=<one>`) is Overtoad-run post-merge.
- **Release-train Phase 2.1: proposal-PR generator (`util/release_train/propose.py` + `notes_render.py`).** Implements step 2.1 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md) (§5.4 / §6 / §10.1): consumes the Phase 1.2 detector's release-manifest JSON (`detect.py --json`) and, for each `UNRELEASED_CHANGES` package, generates the complete **standard-gated** release-proposal PR content — the version bump (`[project].version` for static packages, `_version.py` `__version__` for the four dynamic ones), the CHANGELOG `[Unreleased]` → `[<version>] - <date>` move (a fresh empty `[Unreleased]` left behind), a template-driven release-notes draft (`notes_render.py`, sourced from `TEMPLATE_RELEASE_NOTES.md` or the security template when a `Security` category is present; **not** archived to `notes/releases/` — archival is the later exempt ceremony step), the meta-package `AGENTS.md` `**Version**` co-change, the §5.4 co-change checklist, and the `propagation_edges` (a pre-1.0 MINOR bump escapes a consumer's `<next-minor` ceiling pin → standard-gated follow-on PRs, the 2026-07-06 ci-tools incident class), plus the branch name, commit message, and PR title/body. The `gh pr list` dup-guard and the `changelog_conflict` refusal run behind an injectable seam so `tests/test_release_train_propose.py` is fully hermetic (no network / gh / repo writes). **`--dry-run` is the default and the only mode this step exercises**: it prints the well-formed proposal and writes nothing / opens nothing. The `--execute` code path and wiring the `propose` mode into `release-train.yml` are deferred to step 2.2. `util/` is not pre-commit-lint-gated, so the new unittest is the gate, wired into `ci.yml` alongside the detector tests.
- **Release-train Phase 1.4: non-blocking Slack notification lane in `release-train.yml`.** Each report run now posts a compact summary (classification counts, packages needing release action, run URL — no secrets, no diff content) to the Juniper Slack channel via the Overtoad-provisioned `SLACK_WEBHOOK_URL` incoming-webhook repo secret (Q-CHANNEL decision, plan §11). Strictly non-blocking by construction: with the secret absent the step logs a skip and the run stays green, and a Slack post failure never fails the train (`continue-on-error: true`). The step-summary table + manifest artifact remain the canonical auditable record; Slack is additive signal only.
- **Release-train Phase 1.3: daily report-only orchestrator (`.github/workflows/release-train.yml`).** Implements step 1.3 of the [PyPI release-train plan](notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md): a scheduled workflow (daily `0 13 * * *` UTC per the ratified Q-CADENCE decision, plus `workflow_dispatch`) that full-history-clones the 7 sibling package repos — including `juniper-recurrence`, which the `docs-full-check.yml` clone list omits — runs the Phase 1.1/1.2 detection engine (`util/release_train/detect.py`, juniper-ml#641) over the 18-package registry, uploads the release-manifest JSON as a run artifact, and renders a per-package classification table into the step summary. Report-only by construction: no PRs, no Releases, no (Test)PyPI writes; detector exit 1 ("action needed") is a normal green outcome and only a hard source error (exit >= 2) fails the run. The repo variable `RELEASE_TRAIN_MODE` (`off`|`report`, default `report`) with a dispatch-input override is the instant rollback switch; the future `propose`/`ceremony` modes degrade to `report` with a warning until those phases land.
- Host orchestration reference docs now distinguish the startup scripts' `JUNIPER_CASCOR_*` overrides from the `get_cascor_*.bash` query helpers' legacy `CASCOR_*` overrides, and document the host-facing `8201` / worker-health `8210` port map in `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, and `AGENTS.md`.
- Host-stack operations docs now include source-verified prerequisites, all `util/get_cascor_*.bash` endpoints, PID-file versus systemd lifecycle behavior, common startup/shutdown troubleshooting, and navigation links from `README.md`, `docs/QUICK_START.md`, and `docs/DOCUMENTATION_OVERVIEW.md`.
- **CFG-08** (v7 roadmap §13846): new "Rate Limiting Defaults" subsection under "Ecosystem Compatibility" in `docs/REFERENCE.md`. Documents the intentional split-default — `juniper-data` ships `rate_limit_enabled=True`, while `juniper-cascor` and `juniper-canopy` ship `False` — alongside the per-service env-var override names (`JUNIPER_<SERVICE>_RATE_LIMIT_ENABLED` / `JUNIPER_<SERVICE>_RATE_LIMIT_REQUESTS_PER_MINUTE`). Closes the documentation gap the roadmap CFG-08 entry called out (defaults differ across services but the rationale wasn't surfaced anywhere central). The per-minute threshold is uniform at 60 req/min across all three; only the enable flag varies. Source-of-truth file:line refs included so a future reader can re-verify against the live Settings classes. Per-service AGENTS.md cross-references are a deferred follow-up if the central reference proves insufficient.

### Fixed

- **Release-train ceremony R7 archive-lane guard (`util/release_train/ceremony.py`) — a `git/refs` POST with no `ref=` field is now a `SeamViolation`.** `_assert_api_allowed` previously only rejected a *present* non-`refs/heads/*` value, so omitting `ref=` entirely passed the allowlist and deferred failure to the live GitHub API — weakening the documented archive-branch "heads only" invariant. Missing and empty `ref=` now fail closed; hermetic coverage in `tests/test_release_train_ceremony.py`.
- **Release-train propose (`util/release_train/propose.py`) — a static-version package's `_version.py` dunder is now bumped in lockstep with `pyproject.toml` (the ml#701 stale-dunder class).** All five in-repo static packages also ship a `_version.py` `__version__`, which the pyproject-only bump silently falsified: the shipped wheel's metadata was right while its `__version__` lied (juniper-ci-tools 0.7.0, caught only by its own consumer gates and healed in ml#684; juniper-service-core 0.5.0, silent for five days, healed in ml#702). `build_proposal` now auto-detects a static package's `_version.py` by file presence (no new registry field that could itself drift) and appends the lockstep edit, naming the co-change in the proposal body + the S5.4 checklist; a present-but-unparseable dunder is left alone and flagged REQUIRED-manual (the AGENTS.md header precedent). A new always-on gate (`VersionDunderLockstepTest` in `tests/test_release_train_registry.py`) asserts `[project].version == __version__` for every in-repo static-with-dunder package (dynamic packages exempt — their dunder IS the source), closing the "service-core had no gate" hole; the hermetic propose tests cover the four shapes (both-bumped / no-phantom-edit / dynamic-unchanged / unparseable-REQUIRED-manual). Design of record: `notes/JUNIPER_2026-07-23_JUNIPER-ML_RELEASE-TRAIN-VERSION-DUNDER-LOCKSTEP-FOLLOWUP.md`.
- **Release-train ceremony (`util/release_train/ceremony.py`) — the publish-run monitor now reaches the designed terminal state instead of a premature `IN_PROGRESS`.** It polls the triggered run on a bounded wall clock (new `--monitor-timeout`, default ~15 min, at a short fixed interval) until the run is terminal (success/failure — existing handling) or parked at the Overtoad-gated `pypi` deployment environment — GitHub reports that as run status `waiting` (a documented workflow-run status that `gh run view --json status` passes through verbatim), which the train reports as `PENDING_PYPI_APPROVAL` (plan §12-3.2, terminal-healthy) and exits 0. Only a genuine still-building timeout now yields `IN_PROGRESS` (honest, and the ceremony is idempotent so a re-run resumes at the monitor). No new `gh` surface: the fix stays within the R7 §9.3 read-only allowlist (`run list` / `run view`). Hermetic coverage in `tests/test_release_train_ceremony.py` (monitor → `PENDING_PYPI_APPROVAL` on a `waiting` fixture; honest `IN_PROGRESS` on timeout). (The same 2026-07-19 run's *other* rough edge — capturing/restoring the operator's checkout branch across the archive-PR git ops — is **superseded before release** by the signed-archive-commit change under `### Changed`: the archive lane no longer switches the checkout, so there is nothing to restore.)

## [0.6.0] - 2026-05-23

### Changed

- **Extras floor-bump to today's ecosystem release wave.**
  `[clients]`, `[worker]`, and `[servers]` now require the versions that
  shipped to PyPI on 2026-05-23 alongside the broader
  `juniper-cascor` 0.5.0 / `juniper-canopy` 0.5.0 /
  `juniper-cascor-worker` 0.4.0 / `juniper-cascor-client` 0.4.0 /
  `juniper-data-client` 0.4.1 release wave. Specifically:
  - `[clients]`: `juniper-data-client>=0.4.0` → `>=0.4.1`;
    `juniper-cascor-client>=0.3.0` → `>=0.4.0`.
  - `[worker]`: `juniper-cascor-worker>=0.3.0` → `>=0.4.0`.
  - `[servers]`: `juniper-canopy>=0.3.0` → `>=0.5.0`;
    `juniper-cascor>=0.3.17` → `>=0.5.0`; `juniper-data>=0.6.0` (unchanged).
  - `[tools]` and `[doc-tools]` unchanged at this release. The matching
    lint contract in `tests/test_pyproject_extras.py` updates in lockstep.
  Resolved doc surfaces brought into agreement: `README.md`,
  `AGENTS.md`, `docs/REFERENCE.md`, `docs/DOCUMENTATION_OVERVIEW.md`,
  and `docs/QUICK_START.md` all now declare the same pin set.
  Drive-by fix: the `juniper-config-tools` member of `[tools]` (added
  via CFG-06 / juniper-ml#320) is now visible in the README, AGENTS.md,
  REFERENCE.md, and QUICK_START.md tables, closing pre-existing doc
  drift between pyproject and human-readable extras references.
  Version bumped 0.5.0 → 0.6.0 (semver minor: existing callers pinning
  to `juniper-ml>=0.5.0` will be transparently upgraded to the new
  floor minimums).

- **TestPyPI extras-resolution verification extended to `[tools]`.**
  `.github/workflows/publish.yml` now runs a third `pip install` step
  after the bare-package install and the `[clients]` install: it also
  installs `juniper-ml[tools]==${VERSION}` from TestPyPI and imports
  the three `[tools]` packages (`juniper-ci-tools`,
  `juniper-doc-tools`, `juniper-observability`). Both light extras
  (`[clients]` + `[tools]`) are now exercised at publish time, closing
  the gap documented in the v0.5.0 release runbook §7 (which
  previously called out `[tools]` as caught only by the schema lint,
  not at publish time). `[servers]` and `[worker]` remain
  schema-lint-only because their dependency trees are too heavy to
  resolve in every release run. Matching runbook §7 update so the
  documented behavior matches reality.

- **`juniper-ml[all]` install-size advisory corrected** in
  `docs/QUICK_START.md`, `notes/releases/RELEASE_WALKTHROUGH_juniper-ml-v0.5.0_2026-05-21.md`,
  and `notes/JUNIPER_2026-05-21_JUNIPER-ML_META-PACKAGE-EXTRAS-REQUIREMENTS.md`. The
  original v0.5.0 estimate of "roughly 2 GB" understated the resolved
  on-disk footprint by ~2.5x: the actual figure measured against PyPI
  on 2026-05-21 (Python 3.13, Linux x86_64) was **5 GB on disk after
  install**. The advisory also now gives concrete per-extra footprints
  (`[clients]`, `[tools]`, `[doc-tools]` < 50 MB each; `[servers]`
  < 200 MB). Pure documentation correction; no code or pin changes.

## [0.5.0] - 2026-05-21

### Added

- **TestPyPI extras-resolution verification step** in
  `.github/workflows/publish.yml`. After the bare-package install
  verification, the workflow now also installs `juniper-ml[clients]`
  from TestPyPI and imports both client modules. This exercises the
  full `[project.optional-dependencies]` resolution path against the
  published metadata, so a broken extras declaration (mistyped name,
  missing roll-up into `[all]`, dangling self-reference) fails the
  publish rather than landing on PyPI silently. `[clients]` is chosen
  because it is the lightest extra (no torch) and still walks the full
  resolver path.

- **`notes/releases/RELEASE_WALKTHROUGH_juniper-ml-v0.5.0_2026-05-21.md`**
  -- runbook for the v0.5.0 release. Documents preconditions, the
  TestPyPI / PyPI flow, the new extras-resolution verification step,
  and the rollback options (yank vs. patch release) for a meta-package
  whose extras surface has expanded.

- **`tests/test_agents_md_version_drift.py`** -- new lint test pinning
  `AGENTS.md`'s `**Version**:` header to `pyproject.toml`'s
  `[project].version`. juniper-ml#295 bumped `pyproject.toml` from
  0.4.1 to 0.5.0 but left `AGENTS.md` at 0.4.0 for ~6 days (drift
  caught by ad-hoc grep + fixed in juniper-ml#304); this lint makes
  the failure class impossible to ship. Wired into the main CI tests
  job; intentionally portable (auto-locates the repo root) so the
  same module can be dropped into any Juniper repo's `tests/` to
  catch the same drift class there.

- **`notes/JUNIPER_2026-05-21_JUNIPER-ML_META-PACKAGE-EXTRAS-REQUIREMENTS.md`** -- source
  requirements doc for the meta-package extras surface. Specifies the
  declared groups, `[all]` aggregate semantics, version-bump policy,
  documentation-consistency surfaces, regression-coverage expectations,
  and the install-size advisory. Written in the source-doc format that
  the next snapshot consolidation pass can ingest; `JR-ML-*` IDs will
  be assigned at that pass and referenced retroactively in PRs #293,
  #295, #299.

- **Install-size advisory for `juniper-ml[all]`** in `docs/QUICK_START.md`.
  Calls out that `[all]` transitively pulls a multi-GB dependency tree
  (notably `torch` via `juniper-cascor-worker` and `juniper-cascor`,
  approx. 2 GB on a fresh env) and recommends narrower extras
  (`[clients]`, `[tools]`, `[doc-tools]`) when the worker / server
  distributions are not needed.

- **`tests/test_pyproject_extras.py`** -- new lint test pinning the
  `[project.optional-dependencies]` surface so accidental edits (drop,
  mistype, fail to roll up into `[all]`) fail loudly in CI. Schema-strict:
  any future change to extras must update the lint contract in the same
  PR. Wired into the main CI tests job; runs alongside
  `test_doc_tools_drift.py` and `test_workflow_script_paths.py`.

- **`[servers]` optional dependency group** for the three Juniper service
  packages on PyPI. `pip install juniper-ml[servers]` now installs
  `juniper-canopy>=0.3.0`, `juniper-cascor>=0.3.17`, and
  `juniper-data>=0.6.0` in a single step. Previously the meta-package
  only aggregated the client/worker libraries; the server distributions
  had to be installed by name.

- **`[tools]` optional dependency group** that aggregates the three
  PyPI-published Juniper tool packages: `juniper-ci-tools>=0.1.0`
  (dependency-documentation generator, Wave 1 of the dep-docs migration
  plan), `juniper-doc-tools>=0.1.0,<0.2.0` (markdown link validator),
  and `juniper-observability>=0.2.0` (shared Prometheus collector
  helpers + structured logging + Starlette middleware). The
  pre-existing `[doc-tools]` extra is retained for back-compat with
  callers that already installed via that name.

- **`[all]` extra expanded** to cover the new `[servers]` and `[tools]`
  groups in addition to `[clients]` and `[worker]`. A single
  `pip install juniper-ml[all]` now pulls in every published Juniper
  package: 3 servers, 2 clients, 1 worker, and 3 tools.

- **§5 drift-detection guard rails** for the `juniper-doc-tools` PyPI
  migration (plan
  [`notes/JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md`](notes/JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md)
  §5.1 + §5.2). Closes the open follow-ups from Wave 4.
  - `tests/test_doc_tools_drift.py` — consumer-version-pin lint. Reads
    the current `juniper-doc-tools` version from
    `juniper-doc-tools/pyproject.toml`, then walks each cloned consumer
    repo's `ci.yml` and asserts the `juniper-doc-tools>=X,<Y` pin still
    admits current. Soft-warns when a pin lags by more than 2 minors;
    hard-fails when the upper bound excludes current. Also lints
    juniper-ml's own `ci.yml` + `docs-full-check.yml` for the same pin
    rule (this case runs even per-PR; the cross-repo assertion auto-
    skips when siblings aren't on disk). Local runs skip the cross-repo
    assertion by default to avoid stale-working-tree false positives;
    set `JUNIPER_DRIFT_TEST_FORCE_LOCAL=1` to override.
  - `.github/workflows/docs-full-check.yml` — two new steps in the
    weekly cross-repo workflow:
    - "Lint doc-tools pins across consumer repos" invokes the new test.
    - "Downstream-consumer integration check" installs `juniper-doc-tools`,
      runs `juniper-check-doc-links` against each cloned consumer repo's
      docs with the canonical Juniper exclude set, and aggregates per-
      repo results. Per-repo failures are warned; the step fails only
      when `>=DOWNSTREAM_FAIL_THRESHOLD` consumers regress in the same
      week (default 5 of 6 = catastrophic juniper-doc-tools regression).

### Changed

- **Pre-tag docs polish for the 0.5.0 release.** Refreshes the three
  Ecosystem Compatibility tables (`README.md`, `docs/REFERENCE.md`,
  `docs/DOCUMENTATION_OVERVIEW.md`) to enumerate every package the
  meta-package now pins -- canopy / cascor / data / data-client /
  cascor-client / cascor-worker / ci-tools / doc-tools / observability
  -- with their actual pyproject pins (the previous tables only listed
  3-5 packages and used stale `0.4.x` headers). Adds `[servers]`,
  `[tools]`, and `[doc-tools]` editable-install commands to `AGENTS.md`
  and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, plus an explicit
  multi-GB callout on `[all]`.

- **Version bumped to 0.5.0** (semver minor) to mark the new optional
  dependency surface. No removals or breaking changes -- existing
  `[clients]`, `[worker]`, `[doc-tools]`, and `[all]` install commands
  continue to work; `[all]` is now a strict superset.
- **`juniper-observability` is now aggregated under `juniper-ml[tools]`
  and `juniper-ml[all]`.** Until 0.4.1 it was published from this
  repository as a sibling package that had to be installed directly.
  Documentation in `README.md`, `docs/QUICK_START.md`,
  `docs/REFERENCE.md`, and `docs/DOCUMENTATION_OVERVIEW.md` updated to
  reflect this. Independent versioning and the
  `juniper-observability-v*` tag pipeline are unchanged.

### Removed

- **`util/check_doc_links.py`** (the inline v0.7.0 validator) — Wave 2 + Wave 4 of the doc-link migration plan. Replaced by the PyPI-published `juniper-doc-tools` package; install with `pip install juniper-doc-tools` and invoke via `juniper-check-doc-links`. The CI docs jobs (`ci.yml`, `docs-full-check.yml`) now install the package and run the console script. Inline copies in all 7 sibling repos (canopy / cascor / data / cascor-client / cascor-worker / data-client / ml) are deleted in the same wave.
- `scripts/check_doc_links.py` (symlink to the old `util/` copy), `util/check_doc_links.bash` (local-path-only convenience wrapper), and `tests/test_check_doc_links.py` (now covered by `juniper-doc-tools/tests/`).

### Added

- `util/check_doc_links.py` bumped to **v0.7.0**: classifies ecosystem-root paths (`../../CLAUDE.md`, `../../AGENTS.md`, `../../notes/`, `../../prompts/`, `../../resources/`, `../../backups/`, `../../logs/`, `../../worktrees/`, `../../juniper-legacy/`, `../../Juniper{,1}.code-workspace`) the same way as cross-repo `../juniper-X/` links: subject to the `--cross-repo` policy (skip/warn/check). Restores parity with the more permissive behavior repo docs were already relying on without silently accepting truly broken outside-repo links. 5 new regression tests in `tests/test_check_doc_links.py` cover the ecosystem-root paths and a guard against misclassifying intra-repo links that happen to traverse a `notes/`-named directory.
- `tests/test_workflow_script_paths.py` — new lint test that walks `.github/workflows/*.yml`, extracts every script path referenced via `python|bash <path>` / `python3 -m unittest ... <path.py>` / `$VAR <path>` patterns, and asserts each path exists in the repo. Cross-repo paths (`juniper-X/...`) are skipped as runtime-resolved. Catches the failure class that broke 3 juniper-X CIs on 2026-05-18 when a script was renamed without updating the workflow. Designed to be copy-and-paste portable into the other Juniper repos' `tests/` directories.
- **`juniper-doc-tools` subpackage scaffold** — Wave 0 of the doc-link
  validator PyPI migration ([plan](notes/JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md)).
  New `juniper-doc-tools/` subdirectory packages the v0.7.0 markdown link
  validator as a PyPI distribution with a stable CLI surface
  (`juniper-check-doc-links` + `python -m juniper_doc_tools`), a small
  library API (`validate_directory`, `validate_file`, `ValidationResult`),
  and the new `--strict-repo-boundary` opt-out flag from §3.4.1 / §8.4.
  Tests use pytest (§8.1); 30 tests cover the v0.7.0 behavior, the new
  flag, and CLI argparse end-to-end. `.github/workflows/ci-doc-tools.yml`
  runs the test matrix (3.12/3.13/3.14) + build + wheel smoke-test on
  PRs touching `juniper-doc-tools/**`. `.github/workflows/publish-doc-tools.yml`
  publishes to TestPyPI → PyPI on tags matching `juniper-doc-tools-v*`,
  mirroring the existing `publish-observability.yml`.
- **`juniper-doc-tools` 0.1.0 published to PyPI** — Wave 1 of the
  migration plan. Tag `juniper-doc-tools-v0.1.0` cut from `main` on
  2026-05-19; OIDC trusted publish went through TestPyPI → PyPI without
  intervention (TestPyPI verified install + console-script + module-form
  on a fresh runner). `pip install juniper-doc-tools` now works from
  any environment. New `[doc-tools]` extra in this `pyproject.toml`
  pins the consumer to `>=0.1.0,<0.2.0` so a future breaking minor
  bump does not auto-adopt before Wave 2 swaps each repo's CI over.
  Next: Wave 2 (per-repo CI swap) starts in juniper-ml itself, then
  fans out to the 7 other ecosystem repos.

## [0.4.1] - 2026-04-28

### Added

- **`juniper-observability` package (alpha `0.1.1a`)** — new sibling package living under `juniper-observability/` (METRICS-MON R2.1.1, PR #155). Provides cross-cutting observability primitives shared by every Juniper server: health models (`DependencyStatus`, `ReadinessResponse`), the synchronous `probe_dependency` helper, structured-JSON logging (`JuniperJsonFormatter`, `configure_logging`) with `request_id` propagation, Starlette middlewares (`RequestIdMiddleware`, `PrometheusMiddleware` with bounded label cardinality per R1.1), pinned cross-service constants (`UNMATCHED_ENDPOINT_LABEL`, `READINESS_HEADER`, `LIVENESS_TICK_BUDGET_MS`, `LIVENESS_STALENESS_SECONDS`), Prometheus utilities (`get_prometheus_app`, `set_build_info`), and Sentry init (`configure_sentry`) with the SEC-10 `before_send` hook always installed. Optional extras: `[prometheus]`, `[sentry]`, `[all]`. Per-service metric definitions intentionally stay in their owning repos; this package only exposes cross-cutting infrastructure.
- `.github/workflows/ci-observability.yml` — dedicated CI pipeline for the observability package.
- `.github/workflows/publish-observability.yml` — OIDC trusted-publishing workflow for `juniper-observability` (TestPyPI → install verification → PyPI), triggered by tags matching `juniper-observability-v*` so it stays decoupled from the meta-package's own `v*` release tags. `workflow_dispatch` is enabled so operators can re-fire a publish against any tag.
- Hardcoded-values refactor (Wave 3 + Wave 4): all 6 `util/get_cascor_*.bash` REST query utilities now read `CASCOR_HOST` and `CASCOR_PORT` from the environment (defaulting to `localhost` / `8201`) so a single environment override targets every utility instead of editing each script individually.
- `util/juniper_plant_all.bash` `JUNIPER_CASCOR_HOST` is now an env-var override (`JUNIPER_CASCOR_HOST=${JUNIPER_CASCOR_HOST:-localhost}`) — useful for orchestrating remote services from a control host.
- New regression test suite `tests/test_worktree_cleanup.py` covering argument parsing, dry-run output, error handling, and the critical safety property that the new worktree is created before the old one is removed (CWD-trap prevention).
- Metrics-monitoring roadmap and design notes under `notes/code-review/` covering R1.1–R1.3 contracts and the R2.1 shared-observability migration sequence; ongoing Track 1–6 status sweeps marking shipped/blocked/open work across the ecosystem.

### Changed

- `.github/workflows/publish-observability.yml` — `verbose: true` enabled on both the TestPyPI and PyPI `pypa/gh-action-pypi-publish` steps so upload failures surface the underlying response body instead of twine's bare `Bad Request` line.
- Hardcoded-values refactor (Wave 3): `util/worktree_cleanup.bash` `MAIN_REPO` is now derived from `${BASH_SOURCE[0]}` (one directory up from the script) instead of being hardcoded to `/home/pcalnon/Development/python/Juniper/juniper-ml`. An optional `JUNIPER_ML_MAIN_REPO` environment variable overrides the derived path for test fixtures and unusual layouts. This makes the script portable across machines and CI runners.
- Test timeout constants extracted in `tests/test_wake_the_claude.py` and `tests/test_worktree_cleanup.py` (`SCRIPT_TIMEOUT_SECONDS`) instead of inline `subprocess.run(..., timeout=30)` calls.
- AGENTS.md "Utilities" section updated to document the new env-var overrides for `worktree_cleanup.bash`, `juniper_plant_all.bash`, and the `get_cascor_*.bash` utilities.

### Notes

- All 88 unittest tests pass plus the bash `test_resume_file_safety.bash` regression script; pre-commit (17 hooks: flake8, bandit, shellcheck, markdownlint, yamllint, sops-check) is clean.
- This branch is on `feature/hardcoded-values-wave3` rather than `wave1` because juniper-ml had no Wave 1 task in the master roadmap (the meta-package owns no application code that needed a constants module).
- `juniper-observability` is not yet wired into the `juniper-ml[all]` extras. It will be added once the alpha graduates and downstream services start importing from it as part of the R2.1 migration.

## [0.4.0] - 2026-04-09

**Summary**: Microservices orchestration layer (`juniper_plant_all.bash` / `juniper_chop_all.bash`), full systemd integration, V2 worktree cleanup orchestrator with CWD-safe session continuity, CasCor REST API query utilities, the `claudey` interactive launcher, and ecosystem version convergence — extras bumped to track the latest released `juniper-data-client`, `juniper-cascor-client`, and `juniper-cascor-worker`. Also incorporates the cross-project release-prep code review and remediation plan.

See [`notes/releases/RELEASE_NOTES_v0.4.0.md`](notes/releases/RELEASE_NOTES_v0.4.0.md) for the full release notes.

### Changed

- Bumped minimum versions of optional dependency extras to track latest releases:
  - `juniper-data-client` from `>=0.3.0` to `>=0.4.0` (adds batch operations and dataset versioning)
  - `juniper-cascor-client` from `>=0.1.0` to `>=0.3.0` (adds worker/snapshot/dataset methods, testing module)
  - `juniper-cascor-worker` from `>=0.1.0` to `>=0.3.0` (WebSocket-based agent, TLS support, deprecates legacy mode)

### Added

- `util/juniper_plant_all.bash` -- Microservices startup script with health checks, conda environment activation, and PID file management
- `util/juniper_chop_all.bash` -- Microservices shutdown script with graceful SIGTERM/SIGKILL escalation, PID file parsing, and orphaned worker cleanup
- Systemd integration (`--systemd` mode) for both startup and shutdown scripts, including `juniper-all-ctl` management script and `juniper-all.target` unit
- Cascor-worker integration into systemd target and startup/shutdown scripts (Phase 3)
- `util/worktree_cleanup.bash` -- V2 automated worktree cleanup orchestrator with CWD-safe session continuity
- `tests/test_worktree_cleanup.py` -- Regression tests for worktree cleanup argument parsing, dry-run, and error handling
- `util/worktree_new.bash`, `util/worktree_activate.bash`, `util/worktree_close.bash`, `util/worktree_wipeout.bash` -- Worktree management utilities
- `util/get_cascor_status.bash`, `util/get_cascor_metrics.bash`, `util/get_cascor_history.bash`, `util/get_cascor_network.bash`, `util/get_cascor_topology.bash` -- CasCor REST API query utilities
- `scripts/claude_interactive.bash` -- Interactive Claude Code agent launcher (`claudey` symlink at repo root)
- Cross-project regression analysis, remediation plans, and development roadmaps in `notes/`

### Changed

- `AGENTS.md` updated to v0.4.0 with comprehensive structure documentation, CI/CD pipeline details, and worktree/handoff procedures
- Dependabot CI action version bumps: `anthropics/claude-code-action` (1.0.62 -> 1.0.89), `actions/cache` (4.2.3 -> 5.0.4), `actions/upload-artifact` (6.0.0 -> 7.0.0), `actions/download-artifact` (8.0.0 -> 8.0.1)
- Moved worktree management and documentation utilities from `scripts/` to `util/`
- `notes/JUNIPER_2026-03-15_JUNIPER-ML_CONDA-DEPENDENCY-FILE-HEADER.md` — Renamed back from `.yaml` to `.md` (matching all other repos' naming convention)

### Fixed

- CI `dependency-docs` job path corrected from `scripts/generate_dep_docs.sh` to `util/generate_dep_docs.sh`
- PID file parsing in `juniper_chop_all.bash` replaced `read -d ''` (whitespace splitting) with `mapfile -t` (line-oriented) to handle multi-word PID file lines correctly
- Removed contradictory `done < PID_FILE` redirect from for-loop that iterated over an already-populated array
- `juniper_chop_all.bash` `KILL_WORKERS` default changed from hardcoded `"1"` to `"0"` to match documented behavior
- `juniper_chop_all.bash` `SIGTERM_TIMEOUT` default changed from hardcoded `"10"` to environment-variable-driven `"15"` to match documented behavior
- Worker search term narrowed from `"cascor"` to `"juniper-cascor-worker"` to prevent false-positive matches against the cascor backend
- Added `test_worktree_cleanup.py` to CI pipeline test execution
- PID reference fixes in startup scripts (`juniper_plant_all.bash`)
- Test script paths updated after `scripts/` to `util/` migration

## [0.3.0] - 2026-03-12

### Added

- `scripts/activate_conda_env.bash` — Bash helper for conda environment activation/deactivation with structured sections for compilation workflows
- `scripts/cleanup_open_worktrees.bash` — Automates git worktree cleanup by iterating through worktrees and performing status/add/pull/push operations
- `scripts/prune_git_branches_without_working_dirs.bash` — Prunes local git branches that lack corresponding working directories; supports standard and forced deletion modes
- `scripts/remove_stale_worktrees.bash` — Iterates through and removes stale git worktrees
- `scripts/test_resume_file_safety.bash` — Focused regression script that verifies invalid `--resume <file.txt>` input returns non-zero and preserves the source file
- `notes/stack_overflow_answer.txt` — Reference material on managing conda environments programmatically in bash scripts
- `notes/pull_requests/JUNIPER_2026-03-15_JUNIPER-ML_PR-TOOLING-MORE-CLAUDE-UTILS.md` — PR description archive
- `notes/DEVELOPER_CHEATSHEET.md` — Added session ID workflow documentation, `wake_the_claude.bash` quick runbook, regression-test commands, `--resume` alias handling, interactive-vs-headless launch behavior, and troubleshooting sections
- `docs/DOCUMENTATION_OVERVIEW.md` — Added navigation links for Claude session tooling runbooks
- New test coverage in `tests/test_wake_the_claude.py` for default launcher argument forwarding, permissions handling, and prompt token validation

### Changed

- `scripts/wake_the_claude.bash` — Uncommented `EFFORT_VALUE` and `MODEL_VALUE` assignments; refactored nohup logging to handle missing log files; changed debug output to standard echo; consolidated exit status checks
- `.github/workflows/ci.yml` — Standardized comment spacing for action version tags (dependabot version bumps)
- `notes/CONDA_DEPENDENCY_FILE_HEADER.yaml` — Renamed from `.md` to `.yaml` (correct file extension for YAML content)
- `CHANGELOG.md` — Added version identifiers to section headers for released versions
- Documentation formatting pass across `notes/` planning documents — standardized Markdown table alignment, added `bash` language tags to code blocks, converted URLs to Markdown link syntax

### Fixed

- `scripts/wake_the_claude.bash` — Replaced `eval`-based flag matching in `matches_pattern()` with split-and-compare logic
- `scripts/wake_the_claude.bash` — Moved `debug_log` and `redact_uuid` definitions before top-level calls to prevent `command not found` stderr noise
- `scripts/wake_the_claude.bash` — Hardened `--id` (without value) session generation to validate UUIDs across multiple fallback sources when `uuidgen` is unavailable

### Security

- `scripts/wake_the_claude.bash` — Removed a latent command-injection vector by eliminating `eval` from pattern matching

## [0.2.1] - 2026-03-06

### Added, 0.2.1

- `scripts/wake_the_claude.bash` — Shell script to launch Claude Code sessions with configurable flags, session persistence, and resume support
- `notes/SESSION_ID_VALIDATION_BUGFIX_PLAN.md` — Root cause analysis and fix plan
- `notes/SECURITY_REMEDIATION_PLAN.md` — Security vulnerability analysis and remediation plan
- `notes/pull_requests/JUNIPER_2026-03-06_JUNIPER-ML_PR-SESSION-ID-VALIDATION-BUGFIX.md` — PR description archive
- `notes/templates/TEMPLATE_PULL_REQUEST_DESCRIPTION.md` — PR description template (adopted from sibling repos)

### Fixed, 0.2.1

- **Session ID validation**: Redirected diagnostic `echo` statements to stderr (`>&2`) in `is_valid_uuid`, `retrieve_session_id`, and `validate_session_id`, reserving stdout exclusively for return values captured via `$(...)`
- **Subshell exit status**: Moved `RETURN_VALUE=$?` to a separate line after command substitution so the exit status propagates to the parent scope
- **Double usage print**: Replaced `usage`/`exit` calls with `return` inside `validate_session_id`, since `exit` inside `$(...)` only terminates the subshell
- **Ambiguous log message**: Added `session_id_filename` local variable to preserve the original filename for the "from file" log message

### Security, 0.2.1

- **Path traversal in `--resume`** (High): Reject filenames containing path separators (`/`) or lacking `.txt` extension; removed destructive `rm -f` from `retrieve_session_id`; suppressed raw file content in error logs
- **Arbitrary file write in `save_session_id`** (High): Added UUID format validation before any filesystem write; applied `basename` defense-in-depth; scoped `session_id` as `local`
- **Argument injection via `CLAUDE_CODE_PARAMS`** (Medium): Converted from flat string to bash array; execute with `"${CLAUDE_CODE_PARAMS[@]}"` to prevent word-splitting injection

## [0.2.0] - 2026-02-27

### Added, 0.2.0

- CLAUDE.md for Claude Code onboarding
- PyPI publishing procedure documentation (`notes/pypi-publish-procedure.md`)

### Changed, 0.2.0

- Renamed package from `juniper` to `juniper-ml`
- Raised minimum Python version to `>=3.12`
- Expanded keywords in package metadata

### Fixed, 0.2.0

- Added `attestations: false` to publish.yml for both TestPyPI and PyPI steps

## [0.1.0] - 2026-02-22

### Added, 0.1.0

- Initial `juniper` meta-package with `pyproject.toml`
- Optional dependency extras: `clients`, `worker`, `all`
- GitHub Actions CI/CD publish workflow (TestPyPI + PyPI with trusted publishing)
- README with installation instructions and ecosystem overview
- MIT License

[Unreleased]: https://github.com/pcalnon/juniper-ml/compare/v0.4.1...HEAD
[0.4.1]: https://github.com/pcalnon/juniper-ml/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/pcalnon/juniper-ml/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/pcalnon/juniper-ml/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/pcalnon/juniper-ml/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/pcalnon/juniper-ml/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/pcalnon/juniper-ml/releases/tag/v0.1.0
