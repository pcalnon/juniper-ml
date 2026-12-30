# HANDOFF 2026-12-30 — Juniper logging, phase 3: the default mode is ruled; PRs 3.4, 3.2, 3.3 and 3.1 remain

- **From**: thread T-01a2c372-a6f5-75e6-9108-792c692e08d3, which carried out `HANDOFF_2026-12-29_juniper-logging-phase-3-services-and-libraries.md` (below: WORK ORDER 1) as far as its §4 decision. This file continues it; WORK ORDER 1's §1 (what phases 1 and 2 left) and §3 (traps) still hold and are not repeated here.
- **Plan**: `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` (below: PLAN). v0.1.2 once juniper-ml#3204 merges: it adds §1.2 (the ruling) and two rows to §3.
- **Requirements**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` v0.3.1 (below: REQ). PR bodies cite its `LR-` IDs.
- **Approvals (the Overtoad)**: merge approval for this arc (restated 2026-12-29). **No release is approved**, juniper-logging 0.2.0 included. **The `pypi` gate is his alone.**

---

## Goal statement (paste as the new thread's first prompt)

> Finish phase 3 of the Juniper logging plan: PRs 3.4 (juniper-cascor-worker), 3.2 (juniper-data), 3.3 (juniper-recurrence) and 3.1 (juniper-canopy), then ask the Overtoad for the releases.
> Work order: `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-30_juniper-logging-phase-3-default-mode-ruled-four-prs-remain.md`. Read its §2 (the ruling and what it does to dependencies) and §4 (traps) before touching a repo, and §3 of `HANDOFF_2026-12-29_juniper-logging-phase-3-services-and-libraries.md`.
>
> Each PR is signed and merges on green CI; merge approval is granted for this arc. No release is approved: finish the PRs, then ask for the releases in one message.
>
> Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. Done

| PR of PLAN §2 | Where | State |
|---|---|---|
| 3.5 `NullHandler` (LR-85) | juniper-data-client#296, juniper-cascor-client#221, juniper-recurrence#285 (client and model) | merged 2026-12-29 |
| 3.6 subprocess log directory (LR-40) | juniper-ml#3200 (`da46e474`) | merged 2026-12-29; an uncreatable log directory now falls back to discarded output |
| WORK ORDER 1 §4, the default mode | juniper-ml#3204 | **open, auto-merge on**, head `2d6dd998` when this was written. Verify (§5) |

3.5's cascor-model part shipped in juniper-cascor-model 0.3.0. None of the above is released.

## 2. The ruling, and what it does to dependencies

**The Overtoad chose option C on 2026-12-30** (PLAN §1.2 has the measurements): `juniper_logging.default_mode()` returns `12factor` for systemd only when `JOURNAL_STREAM` names the process's own stdout or stderr. `INVOCATION_ID` no longer counts. Kubernetes and `/.dockerenv` are unchanged. So an IDE terminal, an agent session and a `nohup … > file` launch default to `custom`; a journal-connected unit defaults to `12factor`; a unit with `StandardOutput=append:<file>` for both streams defaults to `custom` and must set `JUNIPER_<APP>_LOG_MODE=12factor` (PR 4.3).

**He also ruled the version**: it follows the documented procedure, §6 of `notes/JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md` (before 1.0, a breaking change or a feature is a minor; fix-only is a patch). The change is a `### Changed` entry, so it is **juniper-logging 0.2.0**. juniper-ml#3204 does not bump the version; the release train's proposal does.

**Every published consumer caps `juniper-logging<0.2.0`** (PyPI, 2026-12-30): juniper-observability 0.5.0, juniper-service-core 0.9.0, juniper-cascor-model 0.3.0, juniper-cascor 0.17.0 (all `>=0.1.1,<0.2.0`). The same caps are in juniper-ml's `juniper-observability/pyproject.toml` and `juniper-service-core/pyproject.toml`. pip cannot put 0.2.0 beside any of them until each releases with a wider cap. juniper-data and juniper-recurrence reach juniper-logging only through juniper-observability; the worker reaches it through juniper-cascor-model.

How this thread planned to proceed, which the Overtoad has not ruled on (tell him if you change it):

- **The four PRs do not wait for 0.2.0.** Their code is the same under 0.1.x and 0.2.0; only the default differs. A repo that depends on juniper-logging directly declares `>=0.1.1,<0.3.0`. Every test and probe sets `JUNIPER_<APP>_LOG_MODE` explicitly, so none depends on which default the installed version gives.
- **The release request leads with juniper-logging 0.2.0**, then the four cap releases (observability, service-core 0.9.1 which also carries 3.6, cascor-model, cascor), then the services. Each service's floor rises to `juniper-logging>=0.2.0` (or to the observability release that floors it) in a small PR once that version is on PyPI, before its own release. If he approves 0.2.0 earlier, the floors can go straight into the four PRs.

## 3. Remaining work, in order

As WORK ORDER 1 §2, items 3 to 6: **3.4** worker, **3.2** data, **3.3** recurrence, **3.1** canopy; each runs LR-33's kit (`juniper_logging.testing.precedence_cases`) against its built wheel. Then the release request (PLAN §3; recheck PyPI first).

Facts gathered for them:

- **3.4**: `VALID_LOG_LEVELS` is `("DEBUG", "INFO", "WARNING", "ERROR")` at `juniper_cascor_worker/constants.py:166`; `cli.py:87` uses it as `--log-level`'s choices and `cli.py:92` calls `logging.basicConfig`. `task_executor.py:107` reads the candidate level from the worker logger's effective level and falls back to `CANDIDATE_UNIT_LOG_LEVEL` for a name outside `CANDIDATE_UNIT_LOG_LEVELS`, which lacks `STATUS` and `AUDIT`.
- **3.1, the census of juniper-ml readers of canopy's logs** (taken 2026-12-29 at `9fb6647f6`; working copy `juniper-ml/tmp/logging-phase3/canopy_reader_census_2026-12-29.md`, unversioned). **No reader needs fixing before canopy's timestamp changes**: nothing live parses its timestamp or its ` | ` fields, and no launcher gates readiness on a canopy log line (all use `/v1/health`). What 3.1 must respect:
  - Five E2E drivers find records by substring in the captured stdout file `juniper-canopy.log`: `util/ad-hoc/e2e_w3_params_driver.py` (`log_since`, L157-175) and its importers `e2e_p1wave_redrive.py`, `e2e_seg13_modals_driver.py`, `e2e_seg14_snapshots_driver.py`, `e2e_w6_dataset_driver.py`. Needles include `Parameters applied`, `Failed to apply`, `not confirmed`, `Rate limited`, `set_params`, `ws_csrf_rejected`, `Per-IP limit reached`, `stage_dataset`, `Staged dataset`, `pending_dataset`, `Fetching snapshots from API`. **A record demoted below the run's level makes them count zero silently**; `e2e_p1wave_redrive.py` turns that into a false FAIL. Keep those records' levels, or change the drivers first.
  - `util/ad-hoc/e2e_f039_rebuild_instrument.py` L200 defaults to `juniper-canopy/logs/system.log`. Per-PID names or a moved directory make it report "no REBUILDPROBE lines" as a result. Change its default in a juniper-ml PR before 3.1 merges.
  - `util/ad-hoc/2026-08-28_p5_worktree_cleanup.py` (tested by `tests/test_p5_worktree_cleanup.py`) matches `*.log`, so `system.<pid>.log` still matches.
  - No reader of `training.log`, `ui.log` or canopy's `audit.log`. `util/juniper_plant_all.bash` L149-151 defines unexported shell variables named `JUNIPER_CANOPY_LOG_DIR`, `JUNIPER_CANOPY_LOGNAME` and `JUNIPER_CANOPY_LOG`; harmless while unexported, but the first is the name juniper-logging reads.
  - Not settled: three flood-4 scripts (`util/ad-hoc/2026-11-25_flood4_s14_r28-val-claims_stall_timeline.py`, `2026-11-26_flood4_s16_r49_ci_stall_shape.py`, `2026-11-26_flood4_s16_r49-val-claims_census_report.py`) parse `%Y-%m-%d %H:%M:%S,%f [LEVEL]` from canopy CI job logs. That is not `CascorLogger`'s shape; find what emits it before deciding they are out of scope. They are dated one-offs either way.
- **canopy today**: `src/logger/logger.py` (`CascorLogger`, `TrainingLogger`, `UILogger`, `SystemLogger`) writes `logs/{system,training,ui}.log` under the working directory through `RotatingFileHandler`, file shape `%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s`; the audit file defaults to `logs/audit.log` (`src/audit_log.py`, `JUNIPER_CANOPY_AUDIT_LOG_PATH`); `conf/logging_config.yaml` and three bash `conf/logging*.conf` files exist.

## 4. Traps met in this thread (beyond WORK ORDER 1 §3)

- **An agent session here has no `TMPDIR`.** pytest then writes under `/tmp`. Export `TMPDIR` and `GIT_CEILING_DIRECTORIES` as `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp` before any test run.
- **pip takes PyPI's wheel over a local one of the same version.** `pip install --find-links dist "pkg[test]"` installed PyPI's juniper-logging 0.1.2, not the wheel just built, and every probe then measured the old code. Install as CI does: `pip install --no-index --no-deps --find-links dist <pkg>` first, then the extras. Confirm with `cmp` against the checkout, and have each probe print the `__file__` it imported.
- **`JuniperCascor1` holds an editable juniper-logging whose metadata says 0.1.0** (source: 0.1.2). `tests/test_package.py::test_version_matches_distribution_metadata` and `::test_module_cli_prints_version_from_outside_the_source_tree` fail there with or without a change. Test the wheel in a venv under `tmp/`.
- **juniper-ml PRs go BEHIND during the 15-minute regression lanes.** juniper-ml#3200 needed two refreshes. `update-branch` makes a GitHub-signed merge commit (verified); resubscribe to CI for the new head.
- **Bandit runs on the client repos' test files** (data-client, cascor-client): a `subprocess` import and call need `# nosec B404` / `# nosec B603` with a reason, as their other tests have.
- **Reading a pytest result**: do not grep its log for `error` or `failed`; test names contain both. Read the exit code and count lines that start with `FAILED` or `ERROR`.

## 5. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
gh pr view -R pcalnon/juniper-ml 3204 --json state,mergeStateStatus,mergedAt --jq '"\(.state) \(.mergeStateStatus) \(.mergedAt)"'
git -C juniper-ml fetch -q && git -C juniper-ml show origin/main:juniper-logging/juniper_logging/configure.py | grep -c '_journal_connected'   # 2 once #3204 is merged
for p in juniper-logging juniper-observability juniper-service-core juniper-cascor-model juniper-cascor juniper-cascor-worker juniper-canopy juniper-data juniper-recurrence; do curl -s https://pypi.org/pypi/$p/json | python3 -c 'import json,sys; i=json.load(sys.stdin)["info"]; print(i["name"], i["version"], [r for r in (i["requires_dist"] or []) if r.startswith("juniper-logging")])'; done
for r in juniper-cascor-worker juniper-data juniper-recurrence juniper-canopy; do gh pr list -R pcalnon/$r --search "logging in:title" --state open; done
```

Expected on 2026-12-30: juniper-logging 0.1.2 on PyPI (0.2.0 not released); the four `<0.2.0` caps of §2; no open phase 3 PR in the four repos. If juniper-ml#3204 is still open and BEHIND, refresh it: `gh api -X PUT repos/pcalnon/juniper-ml/pulls/3204/update-branch -f update_method=merge`.

## 6. Git state at handoff (2026-12-30)

- juniper-ml: primary on `main`, nothing uncommitted from this arc. Worktree `worktrees/juniper-ml--feature--logging-default-mode-journal-stream--20261229-1941--578f884d` (juniper-ml#3204); remove it after the merge.
- The 3.5 and 3.6 worktrees are removed. No worktree exists yet for 3.4, 3.2, 3.3 or 3.1.
- `juniper-ml/tmp/logging-phase3/` (unversioned): keep `canopy_reader_census_2026-12-29.md` until 3.1's notes carry it. The rest is this thread's evidence, already recorded in PLAN §1.2 and in `util/ad-hoc/2026-12-30_logging_default_mode_context_probe.py`: `venv-c/` (33 MB), `dist-c/`, the probe outputs and logs can go once juniper-ml#3204 is merged.
