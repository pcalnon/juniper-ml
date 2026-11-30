# Handoff: R-OBS-SC-2 follow-ups. cascor's R15 port is merged; the Quality Gate job and the handoff-name PR are next

**Written**: 2026-11-30 at about 18:21Z (`date -u`) by session `05f87264`. The session ran from 09:47Z in worktree
`.claude/worktrees/agile-cooking-thompson`, on branch `worktree-agile-cooking-thompson`.

**Predecessor**:
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_r-obs-sc-2-observability-0-4-4-cut-at-pypi-gate-cascor-r15-port-next.md`
(juniper-ml#2728). Its state was checked against GitHub and PyPI at 09:47Z, not against its own table.

**The task list** is `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`, the
inventory. Its section "Checked and changed, 2026-11-30 (session 05f87264, from 09:47Z)" holds this session's facts in
full; that section lands in the same PR as this file. Below is only what the next session needs to act.

**This file's name** keeps one underscore. The `__` rule (item 2 below) is not on `main` yet, and
`tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` refuses `__`.

**Merge approval** is per session. This session held it for the whole arc: the Overtoad's "Yes, whole arc", answered
at about 15:40Z. It does not carry over, so ask again. The release gates are always the Overtoad's. An
AskUserQuestion blocks the session until answered (this one waited five hours), so open PRs and tell peers first.

## Done (check each state first)

| Item | Where | State at handoff |
| --- | --- | --- |
| PyPI serves juniper-observability 0.4.4 | publish run 46364255737 | `Publish to PyPI` 09:46:01Z–09:46:17Z; both files carry TestPyPI's sha256 (`a2ea8a16…`, `00e53c73…`) |
| cascor's R15 port | juniper-cascor#784 | MERGED 2026-11-30 18:19:48Z (`7884f2fa`) |
| cascor's locks on observability 0.4.4 and sentry-sdk 3.0.2 | juniper-cascor#785 (Dependabot) | MERGED 15:31:06Z; its lockfile regeneration made the bytes #784's own regeneration made |
| The inventory section and this file | this session's docs PR | see `git log origin/main` |

## Remaining work (goal)

1. **The Quality Gate job (ruling 3 of 2026-11-29: "Observability via Quality Gate (Recommended)").** In
   `.github/workflows/ci.yml`, add a job that always runs. It runs juniper-observability's suite on both sentry-sdk
   majors when `juniper-observability/**` changed, and passes otherwise. Add it to `required-checks`' `needs:`. The
   other five sub-package workflows may follow later.
   - **The pattern** is `host-tooling-macos` (`ci.yml:2891`). A detection step diffs the PR or merge-group base
     against `HEAD` and sets `relevant`; every later step is gated on it; one step echoes the pass when nothing changed.
     Push and dispatch always run it. Keep `ci.yml` itself among the watched paths.
   - **The two lanes** are `ci-observability.yml`'s `test` job (3.x: `pip install -e ".[test]"`, then a step that
     asserts the installed major is 3) and `test-sentry-sdk-2` (`".[test]" "sentry-sdk[fastapi]>=2.35.0,<3"`, asserting
     2). Mirror their install, major check and test commands; read that file with `tmp/r15c/wf.bash . cat
     ci-observability.yml` (the isolation guard refuses `.github` in compound commands).
   - **The Quality Gate** (`ci.yml:3006`): add the job to `needs:`, to the status echo block and to the failure arms.
     `tests/test_ci_quality_gate.py` holds the required-needs list and the "every need has an `if` arm" check;
     `tests/test_ci_host_tooling_macos.py` is the model for the new job's gate test, including running the detection
     shell under a stub git.
   - Document it in `docs/REFERENCE.md` (§ CI/CD Workflow Inventory and § CI/CD Pipeline Reference) and in
     `CHANGELOG.md`. Run `util/ad-hoc/2026-10-05_codeql_python_prescreen.py` on new Python before the push.
2. **The handoff-name PR (ruling 4 of 2026-11-29: "Adopt it on main").**
   - Widen `tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` and `_CANONICAL_REFERENCE` (`:28-29`) to admit
     `HANDOFF_<date>__<description>.md`.
   - State the rule in `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`. An arc's newest handoff
     takes the double underscore, and landing the next one renames its predecessor back to one. The rule comes from
     the Overtoad's `c8f4d884`.
   - Rename each arc's current newest handoff, this file included.
   - Announce it to peers first, by ListAgents name: they read handoffs by name.
3. R53 still waits for the session that prepares service-core 0.8.0. Leave it.

## Key context

- **This session's tools are in this worktree's `tmp/r15c/`.** Keep them under the retention rule.
  - `apply_r15_cascor.py`: the asserted edits to a cascor snapshot.
  - `regen_locks.bash`: `lockfile-update.yml`'s commands, with no write under `/tmp`. `--custom-compile-command`
    reproduces the header.
  - `make_overlay_venvs.bash`: nine venvs on `JuniperCascor1`, each shadowing observability and sentry-sdk.
  - `run_tests.bash`, `lint.bash`, `seq_probe.bash`, `readback.bash`, `update_inventory.py` and `runs/`.
  - `fetch_tarball.bash` and `wf.bash`.
- **CodeQL, `py/unused-import`.** A `try: import x / except ImportError` probe whose name nothing reads is an alert on
  a changed line, and its thread blocks the merge. An underscore alias does not avoid it: CodeQL flags `_`-prefixed
  imports in cascor (the `_PROJECT_API_*` alerts). The prescreen's note that CodeQL skips them is wrong for this rule.
  #784 binds `None` in the handler and reads the name.
- **cascor's two locks are shared ground.** Peer session `twinkly-bubbling-gem` plans cascor's torch 2.15.0 PR, which
  regenerates both locks. Whichever merges second regenerates on top of the first. A Dependabot python-minor merge
  also regenerates them fresh (#785 did, resolving observability 0.4.4 under `main`'s old floors). Re-read `main`'s
  locks before claiming that a PR moves them.
- **`main` is contended.** cascor's ruleset is strict (up to date before merge). When BEHIND and MERGEABLE, use the
  server-side `PUT …/pulls/N/update-branch` with the FULL head sha as `expected_head_sha`. Arm GitHub's auto-merge
  with a curated `--subject` and `--body-file`, keeping the trailers in the last paragraph. Then run
  `REPO=pcalnon/<repo> bash util/ad-hoc/2026-09-22_shepherd_automerge.bash N 60 150` in the background.
- **Signed commits only**: `util/open_signed_pr.py` (a new branch) and `util/push_signed_commit.py --expected-head`
  (an existing one). Re-fetch, and check the base, before any whole-file upload.
- sentry-sdk 3.0.2 (PyPI 08:53Z) changes nothing `configure_sentry` passes or sends. Set `SENTRY_AGENT_HINTS=0` in any
  probe that sets a DSN.

## Verification commands (one per call)

```bash
gh pr view 784 --repo pcalnon/juniper-cascor --json state,mergedAt,mergeCommit
gh api "repos/pcalnon/juniper-cascor/contents/requirements.lock?ref=main" -H 'Accept: application/vnd.github.raw' | grep -E '^(sentry-sdk|juniper-observability)=='
gh api "repos/pcalnon/juniper-cascor/contents/pyproject.toml?ref=main" -H 'Accept: application/vnd.github.raw' | grep -E 'juniper-observability>=|sentry-sdk>='
curl -s https://pypi.org/pypi/sentry-sdk/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'
```

## Git status (at handoff)

- This worktree was fast-forwarded to `origin/main` (`ad7548c4`). The inventory update and this file land together in
  one docs PR. Nothing else is uncommitted, apart from the ignored `tmp/`.

## Documents referenced / changed

- **Referenced**:
  - the predecessor;
  - `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  - `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`.
- **Changed, through PRs**:
  - juniper-cascor#784: `pyproject.toml`, `AGENTS.md`, `CHANGELOG.md`, `src/main.py`, `src/api/observability.py`,
    `src/tests/unit/test_sentry_real_init.py` (new), `src/tests/unit/test_main_sentry_no_local_variables.py`,
    `src/tests/unit/test_api_observability.py` and `src/tests/unit/test_cfg_02_sentry_sdk_optional.py`;
  - this session's docs PR: the inventory above and this file.
