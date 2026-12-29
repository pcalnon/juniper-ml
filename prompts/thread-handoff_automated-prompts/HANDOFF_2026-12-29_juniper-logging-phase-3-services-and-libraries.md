# HANDOFF 2026-12-29 — Juniper logging, phase 3: the other services and libraries adopt juniper-logging

- **From**: thread T-01a2bf50-a262-76db-bca8-a32660580bc2 (logging phase 2 closeout and releases), which continued T-01a2b96f-d4c1-71d5-acd6-f81e231b35ae (phase 2 PRs).
- **Plan**: `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` v0.1.1 (below: PLAN). Phase 3 is PLAN §2, "Phase 3: the other services and libraries", PRs 3.1 to 3.6; its releases are PLAN §3's three phase 3 rows.
- **Requirements**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` v0.3.1 (below: REQ). PR bodies cite REQ's `LR-` IDs (`Closes LR-…`), not catalogue `JR-` IDs.
- **Approvals (the Overtoad)**: merge approval for the logging arc (2026-12-26; restated for phase 2 on 2026-12-29). **The phase 3 releases are NOT approved**: finish the PRs, then ask him for the releases in one message, listing each package, version and why. **The `pypi` environment gate is his alone**: never approve it, even though your `gh` login can.

---

## Goal statement (paste as the new thread's first prompt)

> Carry out phase 3 of the Juniper logging plan: juniper-canopy, juniper-data, juniper-recurrence, juniper-cascor-worker, the client and model libraries and juniper-service-core adopt juniper-logging.
> Work order: `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-29_juniper-logging-phase-3-services-and-libraries.md`. Read its §3 (traps) and §4 (open decision) before touching a repo.
>
> 1. PRs 3.1 to 3.6 of `juniper-ml/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` §2, in the order §2 of the work order gives. Each is a signed PR that merges on green CI; merge approval is granted for this arc.
> 2. Then ask the Overtoad to approve the phase 3 releases (PLAN §3); they are not approved yet.
>
> Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. What phases 1 and 2 left you

- **On PyPI** (checked 2026-12-29):
  - juniper-logging **0.1.1** (stdlib-only; floor `>=0.1.1,<0.2.0`, never `>=0.1.0`).
  - juniper-observability **0.5.0** (`configure_logging` on juniper-logging; an unknown level raises; 12-factor writes stdout; `JuniperJsonFormatter` has `level_no`).
  - juniper-service-core **0.9.0** (`AUDIT_LEVEL` is juniper-logging's; depends on juniper-logging, not observability).
  - juniper-cascor-model **0.3.0**, juniper-cascor **0.17.0**, juniper-cascor-worker **0.9.0**: phase 2. The plan named model 0.2.0 and worker 0.8.0; both numbers went to the candidate-weight-selection releases of 2026-12-27. Notes: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.3.0.md`, `…_juniper-cascor_v0.17.0.md`, `…_juniper-cascor-worker_v0.9.0.md`.
  - juniper-deploy pins the cascor 0.17.0 image (juniper-deploy#310) and the worker 0.9.0 image (#311).
- **cascor's adoption is the reference implementation.** Read it before designing 3.1: `juniper-cascor/src/log_config/logger/logger.py` (class setters and getters, `Logger.bind`, `_setting_specs` mapping each parameter to the eight layers, `_parse_mode`), the PR 2.3 sink code (one per-PID file, one rotation owner) and `tests/test_logging_precedence.py` (PR 2.7: juniper-logging's `precedence_cases` against `src/`, the package and the built wheel, asserting the directory is outside `sys.prefix`). cascor#846 to #851.
- **The caps that hold phase 3 back** (PyPI `requires_dist`, 2026-12-29). Every consumer of observability still caps `<0.5.0`, and every service caps service-core `<0.9.0`:

  | Package (PyPI) | observability | service-core |
  |---|---|---|
  | juniper-canopy 0.11.0 | `>=0.4.3,<0.5.0` | `>=0.7.2,<0.9.0` |
  | juniper-data 0.18.1 (`[api]`) | `>=0.4.3` (no cap) | `>=0.7.2,<0.9.0` |
  | juniper-recurrence 0.10.0 | `[observability]` `>=0.4.2,<0.5.0` | `>=0.7.2,<0.9.0` |
  | juniper-recurrence-client 0.4.0 | `[observability]` `>=0.3.1,<0.5.0` | — |
  | juniper-ml 0.12.0 `[tools]` | `>=0.4.2` | `>=0.7.2,<0.9.0` (`main`: `<0.10.0`) |

  So each service PR raises its floors to observability `>=0.5.0,<0.6.0` and admits service-core 0.9.0. juniper-cascor already floors juniper-logging but not observability 0.5.0 or service-core 0.9.0; leave cascor alone unless a phase 3 PR needs it.
- **Already done, so drop it from 3.5**: juniper-cascor-model's `log_config/__init__.py` adds a `NullHandler` to the `juniper` logger (shipped in 0.3.0). PR 3.5 still covers juniper-data-client, juniper-cascor-client, juniper-recurrence-client and juniper-recurrence-model.
- **juniper-recurrence#282** (env outranks the YAML for every setting) shipped in juniper-recurrence 0.10.0, so PR 3.3 needs no precedence flip (PLAN §1.1).

## 2. Order

The PRs are independent once phase 1 shipped (PLAN §2). Suggested order, smallest blast radius first:

1. **3.5** `NullHandler` on each library's top-level logger, no handlers configured (data-client, cascor-client, recurrence-client, recurrence-model). One PR per repo; recurrence-client and recurrence-model live in the juniper-recurrence repo.
2. **3.6** juniper-ml: juniper-service-core's subprocess logs default to the context directory, not `$PWD/logs` (LR-40). A service-core patch; its release is in the phase 3 ask.
3. **3.4** juniper-cascor-worker: `JUNIPER_CASCOR_WORKER_LOG_LEVEL` and `--log-level` accept the full table. Today `VALID_LOG_LEVELS` is `("DEBUG", "INFO", "WARNING", "ERROR")` (`juniper_cascor_worker/constants.py:166`). Mode and directory go through the resolver, and candidates follow every route, not only `--log-level`.
4. **3.2** juniper-data: logging through observability 0.5's `configure_logging`; remove the unread `conf/logging*`. juniper-data uses ruff, not black/isort/flake8.
5. **3.3** juniper-recurrence: logging through observability 0.5 and juniper-logging. It has no conda environment; install into the active one.
6. **3.1** juniper-canopy, the largest: the `CascorLogger` family moves onto juniper-logging. One table, modes, the shared timestamp and JSON formatter (its own `JsonFormatter` goes), the real call site, no file opened at import, per-PID files with one rotation owner, the two per-handler variables applied or removed, its YAML readable or deleted, and `configure_audit_logger` wired so `log_ws_*` events land. **First take the census of juniper-ml scripts that read canopy's log lines** (timestamps, file names, INFO anchors), the way PR 2.4 and 2.6 did for cascor, and fix any reader in juniper-ml first.

Each repo's PR runs LR-33's kit (`juniper_logging.testing.precedence_cases`) against its built wheel (PLAN §2, phase 3 note). Copy PR 2.7's test shape; do not re-derive the table.

Then **ask for the releases** (PLAN §3; versions as of 2026-12-29, recheck PyPI first): juniper-canopy 0.12.0, juniper-data 0.19.0, juniper-recurrence 0.11.0, the four libraries' next patches (they may wait for each package's next release), juniper-service-core 0.9.1 for 3.6, juniper-cascor-worker 0.10.0 for 3.4, and juniper-ml's next minor so the extras admit the new floors. Every release is a GitHub Release with notes from `juniper-ml/notes/templates/TEMPLATE_RELEASE_NOTES.md`, archived under `juniper-ml/notes/releases/` (`notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` §11). After each: verify from PyPI in a clean venv, move juniper-deploy's image pin, and update `Juniper/AGENTS.md` § Data Contract where that file tracks the package.

## 3. Traps

- **Signing**: every commit signed; yamaguchi signs locally. Never `--no-gpg-sign` or `-c commit.gpgsign=false`; on a signing failure, stop and ask the Overtoad.
- **No `/tmp`**: scratch goes in `<repo>/tmp/`; worktrees in `/home/pcalnon/Development/python/Juniper/worktrees/<repo>--<branch-with-->--<YYYYMMDD-HHMM>--<hash8>`. Every probe prints the `__file__` it imported and logs under the repo's `tmp/` (LR-81).
- **This session's own environment changes logging.** Agent sessions set `INVOCATION_ID` and `JOURNAL_STREAM`, so juniper-logging's `default_mode()` picks `12factor` (stdout only, no file) for anything you launch. Set `JUNIPER_<APP>_LOG_MODE` explicitly in probes and tests, or unset both variables, or your file-sink assertions pass or fail for the wrong reason. See §4.
- **`LD_LIBRARY_PATH` breaks torch** on this host (it points at a foreign libtorch: `undefined symbol: _PyObject_NextNotImplemented`). Unset it for any venv that imports torch (the worker, cascor-model).
- **A test is never deleted or replaced under a waiver** (`Juniper/AGENTS.md`). A `LOST` Sequence Safety finding on a test is a stop: report it and wait for the Overtoad. Change a superseded test in place, under its name.
- **Environments**: canopy is `JuniperCanopy1`, data is `JuniperData` (note the trailing `1` on canopy; unsuffixed names are deprecated). `pre-commit` on `PATH` may be a broken shim: use `/opt/miniforge3/bin/pre-commit`.
- **`main` moves every 15 to 20 minutes** in juniper-ml. Auto-merge PRs go BEHIND, even after green CI; refresh with `gh api -X PUT repos/pcalnon/<repo>/pulls/N/update-branch -f update_method=merge` and resubscribe to CI for the new head. Phase 2's notes PR needed three refreshes. Never put a CI-skip marker on a PR head.
- **juniper-cascor's "Security Scans" job can hang in pip-audit** (20 minutes against a usual 2). Cancel the run, wait for `completed cancelled`, then `gh run rerun <id> --failed`.
- **juniper-ml checks that bite**: `AGENTS.md` edits bump `**Last Updated**:` to today's UTC date; `docs/REFERENCE.md` version rows collide between concurrent PRs; the extras tables in `pyproject.toml`, `AGENTS.md`, `README.md`, `docs/QUICK_START.md`, `docs/REFERENCE.md` and the cheatsheet move in lockstep (`tests/test_pyproject_extras.py`). `gh pr edit` fails (Projects classic): patch bodies with `gh api -X PATCH repos/pcalnon/<repo>/pulls/N -F body=@file`.
- **canopy wheels**: every canopy wheel from 0.5.0 to 0.8.0 could not import its own dashboard (canopy#631). Run the built wheel's import, not only the checkout's tests.
- **Summaries name every document** they reference or change, by filename (`Juniper/AGENTS.md` § Cross-Project Conventions).

## 4. Open decision for the Overtoad: the default mode under agent sessions

PLAN's ruling C3 made juniper-logging's default `12factor` under Kubernetes, systemd or a container (`default_mode()`: `KUBERNETES_SERVICE_HOST`, `INVOCATION_ID`, `JOURNAL_STREAM` or `/.dockerenv`). juniper-cascor 0.17.0 uses that heuristic. **The phase 2 thread reported that cascor defaults to `custom` instead; it does not.** Measured 2026-12-29 against PyPI's 0.17.0: `Logger.get_mode()` is `custom` with both variables unset and `12factor` with `INVOCATION_ID=x`. This agent session has both set.

What that changes today:
- `util/experiment_stack.bash` still captures the cascor service's records, because it redirects stdout to `${LOG_DIR}/juniper-cascor.log`. But no `juniper_cascor.<pid>.log` appears, and the `JUNIPER_CASCOR_LOG_DIR` it sets is ignored.
- A direct-CLI run started from an agent session writes no file at all. Ad-hoc readers of `logs/juniper_cascor.log` (for example `util/ad-hoc/2026-08-16_h2h_collect.py`, `2026-08-20_determinism_nrun.py`) find nothing. They were already blind to the renamed per-PID file.
- `util/experiments/run_suite.py`'s Q-6 / H-7 guard (lines 405 to 460) still describes the shared `logs/juniper_cascor.log` race, which per-PID files removed.

The choices: keep C3 as ruled, and make the launchers set `JUNIPER_CASCOR_LOG_MODE=custom` where a file is wanted (a juniper-ml PR); or narrow `default_mode()` so `INVOCATION_ID` / `JOURNAL_STREAM` alone do not trigger it (a juniper-logging minor, and it affects every phase 3 service). **Ask him before phase 3 adopts the heuristic in four more services.**

## 5. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
for p in juniper-logging juniper-observability juniper-service-core juniper-cascor juniper-cascor-model juniper-cascor-worker juniper-canopy juniper-data juniper-recurrence juniper-ml; do curl -s https://pypi.org/pypi/$p/json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["info"]["name"], d["info"]["version"])'; done
for r in juniper-canopy juniper-data juniper-recurrence juniper-cascor-worker juniper-data-client juniper-cascor-client; do git -C $r fetch -q && echo "$r $(git -C $r log -1 --oneline origin/main)"; done
gh pr list -R pcalnon/juniper-canopy --search "logging in:title" --state open
```

Expected on 2026-12-29: juniper-logging 0.1.1, observability 0.5.0, service-core 0.9.0, cascor 0.17.0, cascor-model 0.3.0, worker 0.9.0, canopy 0.11.0, data 0.18.1, recurrence 0.10.0, juniper-ml 0.12.0 on PyPI; no open phase 3 PRs.

## 6. Git state at handoff (2026-12-29)

- juniper-ml: primary on `main`; nothing uncommitted from this arc. juniper-ml#3187 (cascor 0.17.0 notes) and #3190 (worker 0.9.0 notes) merged.
- juniper-cascor, juniper-cascor-worker, juniper-deploy: phase 2 branches merged; the arc's worktrees under `worktrees/` can go once their `tmp/` holds nothing still needed (the retention rule in `Juniper/AGENTS.md`).
- `Juniper/AGENTS.md` (unversioned) carries the juniper-cascor 0.17.0 entry in § Data Contract.
