# HANDOFF 2026-12-27 — Juniper logging, phase 2: juniper-cascor adopts juniper-logging

- **From**: thread T-01a2b195-ba56-775a-9e9f-6229beba6507 (the Juniper logging implementation arc, phases 0 and 1)
- **Plan**: `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` v0.1.1 (below: PLAN). Phase 2 is PLAN §2, "Phase 2: juniper-cascor adopts it", PRs 2.1 to 2.7; its releases are PLAN §3's three phase 2 rows.
- **Requirements**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` v0.3.1 (below: REQ). PR bodies cite REQ's `LR-` IDs (`Closes LR-…`), not catalogue `JR-` IDs.
- **Approvals (the Overtoad)**: merge approval for this whole work arc (2026-12-26); **the phase 2 releases, approved 2026-12-27**: juniper-cascor-model 0.2.0, juniper-cascor 0.17.0 and juniper-cascor-worker 0.8.0 (PLAN §3). **The `pypi` environment gate is the Overtoad's alone**: never approve it, even though your `gh` login can; tell him when a publish run is waiting there. Phase 3 and 4 releases are not approved.

---

## Goal statement (paste as the new thread's first prompt)

> Carry out phase 2 of the Juniper logging plan: juniper-cascor adopts juniper-logging.
> Work order: `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-27_juniper-logging-phase-2-cascor-adoption.md`. Read its §3 (traps) before touching a repo.
>
> 1. PRs 2.1 to 2.7 of `juniper-ml/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` §2, in the order §2 of the work order gives. Each is a signed PR that merges on green CI; merge approval is granted for this arc.
> 2. Tell the juniper-cambium session about juniper-cascor-model 0.2.0's changes before it ships (LR-23), and record that you did.
> 3. Then the three phase 2 releases, which the Overtoad approved on 2026-12-27. Each publish stops at the `pypi` gate for him.
>
> Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. What phase 1 left you

- **juniper-logging 0.1.1 is on PyPI** (stdlib-only; depends on juniper-config-tools 0.1.1). 0.1.0 reached TestPyPI only: floor `juniper-logging>=0.1.1,<0.2.0`, never `>=0.1.0`. Source: `juniper-ml/juniper-logging/`.
  - `juniper_logging.levels`: the one table (TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, STATUS 22, AUDIT 25, WARNING 30, ERROR 40, CRITICAL 50, FATAL 60), registered on import; `level_number(name)` raises `ValueError` on an unknown name; OpenTelemetry and syslog maps.
  - `juniper_logging.resolve`: LR-31's eight layers, resolved when read; `JUNIPER_<APP>_LOG_<PARAM>` then `JUNIPER_LOG_<PARAM>`; legacy names through juniper-config-tools' `env_with_legacy_alias`.
  - `juniper_logging.configure`, the formatters (text line `[file: function:line] (2026-09-01T10:35:59.045Z) [LEVEL] message`, and JSON with `level_no`), the sinks (custom mode: `<app>.<pid>.log` under the context directory plus console; 12-factor: stdout only), and the audit channel. It returns a `LoggingSetup`.
  - `juniper_logging.testing.precedence_cases`: the LR-33 table every implementation runs (PR 2.7).
  - Read the package's README and tests before designing 2.1; do not re-derive the table or the resolver in cascor.
- **juniper-observability 0.5.0** (`configure_logging` on juniper-logging; unknown level raises) and **juniper-service-core 0.9.0** (`AUDIT_LEVEL` is juniper-logging's `AUDIT`; no observability dependency) are on PyPI since 2026-12-27 21:21Z. juniper-cascor floors `juniper-service-core>=0.8.1,<0.9.0` today: admitting 0.9.0 is in scope only if a phase 2 PR needs it; otherwise leave it for phase 3.
- **Phase 0 shipped to cascor `main`** (cascor#833 fixed cascor#679, #834 removed the session-wide test logging stubs, #831 made the drift gate two-way, #832 fixed the docs; worker#260). They release with phase 2 (PLAN §2, phase 0 note). **Do not restore cascor's test stubs.**

## 2. Order

The four byte-gated trees in juniper-cascor take **one PR at a time**: change `src/`, re-extract into `juniper-cascor-model/` in the same PR, and let the two-way drift gate (`juniper-cascor-model/tests/test_drift.py`) pass.

1. **2.1** cascor `Logger` on juniper-logging's table, resolved when used, class setters and getters; the three class attributes and `set_level` keep working (LR-23).
2. **2.2** per-instance loggers for `CandidateUnit` (the probe row "unit A at WARNING after unit B at INFO" goes from 15 INFO lines to 0).
3. **2.3** modes, one rotation owner, `conf/logging_config.yaml` stops outranking `JUNIPER_CASCOR_LOG_LEVEL`.
4. **2.4 in juniper-ml, merged before 2.5** (decision D2): rerun `util/ad-hoc/2026-09-22_p04_log_marker_census.py` for timestamp readers, then make every reader it finds (the six PLAN D2 names and the three PLAN 2.4 adds) read both `(YYYY-MM-DD HH:MM:SS)` and `(YYYY-MM-DDTHH:MM:SS.mmmZ)`, one test per parser. 2.4 can be written in parallel with 2.1 to 2.3, since it touches only juniper-ml.
5. **2.5** cascor writes the ISO 8601 UTC timestamp on Paths A, B and C, and `src/tests/helpers/log_envelope.py` asserts it, in one PR.
6. **2.6** (D4) per-epoch candidate records drop to DEBUG; `train_detailed(display_frequency=)` governs that call's progress records. **First take the census of juniper-ml scripts that anchor on those INFO message texts** (RECON N-4) and put it in the PR body; a script that would go blind is fixed in juniper-ml first.
7. **2.7** LR-33's table against `src/`, the package tree and the built wheel in CI; the wheel test asserts the resolved directory is outside `sys.prefix`; docs per mode and context.

Then the releases, in dependency order: **juniper-cascor-model 0.2.0** (after the juniper-cambium session is told), **juniper-cascor 0.17.0**, **juniper-cascor-worker 0.8.0** (floors model 0.2.0; it carries PLAN's PR 3.4 only if that is ready, which is not required). Before each, check PyPI's current version and each repo's release procedure (`notes/` and `AGENTS.md` in that repo; juniper-ml's `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` §11): every release is a GitHub Release with notes from `juniper-ml/notes/templates/TEMPLATE_RELEASE_NOTES.md`, archived under `juniper-ml/notes/releases/`. If a version in PLAN §3 no longer follows PyPI's latest (another arc may have released), use the next one and say why.

After each release: verify from PyPI in a clean venv (install, `pip check`, import, one behavior the release changed), update juniper-deploy's image pin for cascor if the repo's convention asks for it, and update the ecosystem record in `Juniper/AGENTS.md` § Data Contract only where that file already tracks the package.

## 3. Traps

- **Signing**: every commit signed; yamaguchi signs locally. Never `--no-gpg-sign` or `-c commit.gpgsign=false`; stop and ask the Overtoad on a signing failure.
- **No `/tmp`**: scratch goes in `<repo>/tmp/`; worktrees in `/home/pcalnon/Development/python/Juniper/worktrees/<repo>--<branch-with-->--<YYYYMMDD-HHMM>--<hash8>`. Every probe prints the `__file__` it imported and logs under the repo's `tmp/` (LR-81).
- **A test is never deleted or replaced under a waiver** (`Juniper/AGENTS.md`). A `LOST` Sequence Safety finding on a test is a stop: report it and wait for the Overtoad. Change a superseded test in place, under its name.
- **cascor's environment** is `JuniperCascor1` (Python 3.14). Its `pre-commit` on `PATH` may be a broken shim: use `/opt/miniforge3/bin/pre-commit`.
- **`main` moves every 15 to 20 minutes** in juniper-ml. Auto-merge PRs go BEHIND; refresh with `gh api -X PUT repos/pcalnon/<repo>/pulls/N/update-branch -f update_method=merge` and resubscribe to CI for the new head. Never put a CI-skip marker on a PR head.
- **juniper-ml checks that bite**: `AGENTS.md` edits must bump its `**Last Updated**:` to today's UTC date; `docs/REFERENCE.md` version rows collide between concurrent PRs (renumber on update); the extras tables in `pyproject.toml`, `AGENTS.md`, `README.md`, `docs/QUICK_START.md`, `docs/REFERENCE.md` and the cheatsheet move in lockstep (`tests/test_pyproject_extras.py`). CodeQL flags a bare `except: pass` and a module imported both as `import x` and `from x import`. `gh pr edit` fails (Projects classic): patch bodies with `gh api -X PATCH repos/pcalnon/<repo>/pulls/N -F body=@file`.
- **Release-train ceremony** (juniper-ml packages only) skips a package with no PyPI release; cascor, the worker and cascor-model release from their own repos, so follow each repo's procedure.
- **juniper-cambium is private** and is the consumer LR-23 protects: it imports juniper-cascor-model. Tell its session (find its thread, or ask the Overtoad which one) what 0.2.0 changes, before the release, and quote the message in the release notes.
- **Summaries name every document** they reference or change, by filename (`Juniper/AGENTS.md` § Cross-Project Conventions).

## 4. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
for p in juniper-logging juniper-observability juniper-service-core juniper-cascor juniper-cascor-model juniper-cascor-worker; do curl -s https://pypi.org/pypi/$p/json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["info"]["name"], d["info"]["version"])'; done
git -C juniper-cascor fetch -q && git -C juniper-cascor log -1 --oneline origin/main
git -C juniper-cascor show origin/main:juniper-cascor-model/pyproject.toml | grep -n '^version'
git -C juniper-cascor-worker fetch -q && git -C juniper-cascor-worker show origin/main:pyproject.toml | grep -n '^version'
```

Expected on 2026-12-27: juniper-logging 0.1.1, juniper-observability 0.5.0, juniper-service-core 0.9.0 on PyPI; cascor `origin/main` at or after `817d0c0` with juniper-cascor-model at 0.1.1 in its tree.

## 5. Git state at handoff (2026-12-27)

- juniper-ml: primary on `main`; nothing uncommitted from this arc. The two phase 1 release-notes PRs, juniper-ml#3169 (observability v0.5.0) and #3172 (service-core v0.9.0), are owned by the source thread, which merges them.
- juniper-cascor and juniper-cascor-worker: no open branches or worktrees from this arc.
