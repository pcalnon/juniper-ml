# HANDOFF 2026-12-30 — Juniper logging: phase 3 is merged; juniper-logging 0.2.0 waits at its gate; nine releases await a request

- **From**: thread T-01a2c4e4-a182-7210-9825-ffc1bc0ae1de, which carried out `HANDOFF_2026-12-30_juniper-logging-phase-3-default-mode-ruled-four-prs-remain.md` (below: WORK ORDER 2) to its end. WORK ORDER 2's §4 (traps) and §3 of `HANDOFF_2026-12-29_juniper-logging-phase-3-services-and-libraries.md` still hold and are not repeated here.
- **Plan**: `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` (below: PLAN), v0.1.3: §2.1 (what phase 3 landed as) and §3.1 (the releases not yet requested) are new.
- **Requirements**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` v0.3.1 (below: REQ).
- **Approvals (the Overtoad)**: merge approval covered WORK ORDER 2's arc. He approved the release of juniper-logging 0.2.0 on 2026-12-30, and that Release is cut. **No other release is approved. The `pypi` gate is his alone.**

---

## Goal statement (paste as the new thread's first prompt)

> Carry out the releases the Overtoad approves from PLAN §3.1 (`juniper-ml/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), in its order, then start phase 4.
> Work order: `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-30_juniper-logging-phase-3-merged-releases-await-request.md`. Read its §2 (order and why) and §3 (traps) first.
>
> Release only what he names. Every release is a GitHub Release with notes archived under `notes/releases/`, and stops at the `pypi` gate for him.
>
> Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. Done

- **Phase 3 is merged**: juniper-cascor-worker#268 (3.4), juniper-data#588 (3.2), juniper-recurrence#289 (3.3), juniper-canopy#891 (3.1); 3.5 and 3.6 were merged before this thread. PLAN §2.1 says what each left.
- **The caps admit juniper-logging 0.2.x on `main`**: juniper-ml#3210 (juniper-observability, juniper-service-core) and juniper-cascor#860 (juniper-cascor, juniper-cascor-model). None is released.
- **juniper-logging 0.2.0**: proposal juniper-ml#3212, Release `juniper-logging-v0.2.0` at `0a7713365`, notes `notes/releases/RELEASE_NOTES_juniper-logging_v0.2.0.md` (archive PR juniper-ml#3214). Publish run 52677255459 published to TestPyPI, verified the install, and waits at the `pypi` gate.
- **juniper-ml#3215**: `util/ad-hoc/e2e_f039_rebuild_instrument.py report` requires `--log`; it was the one reader of `juniper-canopy/logs/system.log`.

## 2. Remaining work, in order

PLAN §3.1's table, top to bottom. The order is forced:

1. **juniper-logging 0.2.0 reaches PyPI** (his gate). Until then nothing below can pin it.
2. **The four capped packages** (juniper-observability 0.5.1, juniper-service-core 0.9.1, juniper-cascor-model 0.3.1, juniper-cascor 0.17.1). The two juniper-ml ones go through the release train (`release-train.yml`, `mode=propose`, then `mode=ceremony`); the two cascor ones through cascor's own bump PR and Release.
3. **The services** (juniper-cascor-worker 0.10.0, juniper-data 0.19.0, juniper-recurrence 0.11.0, juniper-canopy 0.12.0). Each can release before step 2 finishes: its floor admits juniper-logging 0.1.2. Its image then runs 0.1.2 until a lock refresh after step 2.
4. **juniper-ml 0.13.0**: `[recurrence]` caps `juniper-recurrence<0.11.0` and must admit 0.11.0; recheck every extra's cap against what steps 2 and 3 published, by `pip install --dry-run --ignore-installed` as the earlier releases did.
5. **juniper-deploy** pins each new image. Then phase 4 (PLAN §2).

Recheck PyPI before each (`WORK ORDER 2` §5 has the loop): another session may have released one.

## 3. Traps met in this thread

- **canopy's lockfile workflow regenerates `requirements.lock` with `--upgrade` and pushes onto the PR branch** within a minute of a `pyproject.toml` change. Fetch before the next push, and list every pin it moved in `CHANGELOG.md`: on juniper-canopy#891 it moved six pins the change did not ask for (juniper-service-core 0.8.1 to 0.8.2, fastapi, numpy, anyio, annotated-types, python-dotenv).
- **canopy's `AGENTS.md` has 81 characters of memory budget left.** Put logging detail in `docs/ENVIRONMENT_SETUP.md`.
- **A rewrite makes old CodeQL alerts "new".** juniper-canopy#891's CodeQL check failed on alert 205 (open on `main` since April) because the lines moved. Fix it; the check does not pass otherwise.
- **Sequence Safety reads a shorter test body as `WEAKENED`**, whatever it asserts. Compare base and head bodies one by one, say in the PR body what each still asserts, and waive with `Allow-Symbol-Loss` trailers in a commit on the branch. That trailer does not waive a `LOST` test, which is a stop.
- **canopy's suite must not log to the console.** Background threads write between tests, into pytest's own output. `src/tests/conftest.py` runs the suite in custom mode, console off, into a session directory under the repo's `tmp/`; a test that needs a sink uses the `canopy_log_dir` fixture.
- **canopy's CI installs pytest 9.2.0; `JuniperCanopy1` holds 8.4.2.** pytest 9 attaches its capture handlers to a logger that does not propagate (`canopy.audit`), so a test that counts that logger's handlers passes locally and fails in four CI lanes. Run a logging test under both before pushing: a venv with the built wheel and `pip install pytest pytest-asyncio pytest-cov pytest-timeout pytest-mock` gets 9.2.0.
- **canopy's per-file coverage gate runs after the unit tests on the 3.14 lane and counts only in-process coverage**: 90% of statements per file, 95% pooled per sub-module. A child-process test (the precedence table) adds nothing to it. `src/logger` needed seven in-process tests (`TestClassSettings`) to pass.
- **juniper-ml PRs still go BEHIND during the regression lanes**: juniper-ml#3214 needed two refreshes (`gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f update_method=merge`).

## 4. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
gh run view -R pcalnon/juniper-ml 52677255459 --json status,conclusion --jq '"\(.status) \(.conclusion)"'
for p in juniper-logging juniper-observability juniper-service-core juniper-cascor-model juniper-cascor juniper-cascor-worker juniper-canopy juniper-data juniper-recurrence juniper-ml; do curl -s https://pypi.org/pypi/$p/json | python3 -c 'import json,sys; i=json.load(sys.stdin)["info"]; print(i["name"], i["version"], [r for r in (i["requires_dist"] or []) if r.startswith("juniper-logging")])'; done
for r in juniper-ml:3214 juniper-canopy:891; do gh pr view -R pcalnon/${r%%:*} ${r##*:} --json state,mergedAt --jq '"\(.state) \(.mergedAt)"'; done
```

Expected on 2026-12-30: the publish run `waiting`; juniper-logging 0.1.2 on PyPI; the versions in PLAN §3.1's "PyPI" column; both PRs `MERGED`.

## 5. Git state at handoff (2026-12-30)

- juniper-ml: primary on `main`, nothing uncommitted from this arc. Worktree `worktrees/juniper-ml--release--juniper-logging-v0.2.0--20261229-2104--6207094d` holds the ceremony's log and manifests in its `tmp/`; keep it until 0.2.0 is on PyPI, then remove it.
- No other worktree of this arc remains.
- `juniper-ml/tmp/logging-phase3/` (unversioned): `canopy_reader_census_2026-12-29.md` is now carried by PLAN §2.1 and juniper-ml#3215 and can go; the PR bodies (`pr31.md`, `pr32.md`, `pr33.md`, `pr_cascor_caps.md`, `pr_ml_reader.md`) are on GitHub.
