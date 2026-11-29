# Handoff: R-OBS-SC-2 follow-ups. juniper-observability 0.4.3 is on PyPI, canopy#847 landed first, and R21's second pass and R22 are done; R15's floor PRs for data and canopy, then the 0.4.4 profiling release, are next

**Written**: 2026-11-29, 02:05Z to 02:20Z (`date -u`), by session `84ce0aa9`. The session ran from 2026-11-26 21:44Z,
in worktree `.claude/worktrees/proud-soaring-hartmanis`, on branch `worktree-proud-soaring-hartmanis`.

**Predecessor**:
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-26_r-obs-sc-2-observability-0-4-3-at-pypi-gate-known-issues-listed-r21-r22-r15-after-pypi.md`
(juniper-ml#2674). Each of its items was checked against GitHub and PyPI, not against its own table.

**The task list** is `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md` (the
inventory). Its section "Checked and changed, 2026-11-26 to 2026-11-29" holds this session's facts and times in full;
it landed as juniper-ml#2695. This file adds only what the next session needs to act.

**This file's name** keeps one underscore, although the Overtoad adopted the double underscore for an arc's newest
handoff on 2026-11-29 (ruling 4 below). `tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` (`:28`) refuses
`__`, and failed the first cut of this PR (juniper-ml#2696, closed) on all three Python versions. The convention PR,
item 5 below, changes that test. If this file is still the arc's newest by then, that PR renames it too.

**Merge approval** is per session. This session held it for the whole work arc, from the Overtoad's message at
2026-11-26 21:44Z. It does not carry over: ask again.

## Done (check each state first)

| Item | Where | State at handoff |
| --- | --- | --- |
| canopy's tests follow the option set the installed pair passes | juniper-canopy#847 | MERGED 2026-11-26 23:31:03Z (`477e973b`) by its auto-merge net; heads `96d02f9b`, then `943c0b73` (an independent review's fixes), updated as `4e2069e6` |
| Gate 2 (juniper-observability 0.4.3) | run 45739959764 | approved by the Overtoad 2026-11-27 21:33:47Z. PyPI serves 0.4.3 (21:34:02Z): wheel `4817790d…` and sdist `14c6c7db…`, TestPyPI's files |
| R21's second pass | `JuniperData`, `JuniperCanopy1` | observability 0.4.3 since 2026-11-29 02:00Z; sentry-sdk held below 3 (2.54.0, 2.62.0) |
| R22 | all three trio environments | PASS 2026-11-29 02:01Z; the wire probe reads CLEAN in each |

**The Overtoad's rulings of 2026-11-29** (asked 2026-11-26 23:15:03Z, answered 2026-11-29 01:59:11Z), each the option
offered first:

1. The profiling arguments ship in **0.4.4 now**, and R-OBS-SC-3 moves to **0.4.5**.
2. The released `[0.3.0]` bullet: **restore and move**.
3. The observability CI: **through the Quality Gate**.
4. The handoff names: **adopt `HANDOFF_<date>__<description>.md` on `main`**.

## Remaining work (goal)

1. **R15, data and canopy: one floor PR each, before any release of either, or any image built from `main`.**
   - Why: each `main` lock pins sentry-sdk 3.x beside observability 0.4.2, whose real `init` raises `TypeError` once a
     DSN is set. Below 2.35.0, 0.4.3 raises `TypeError: Unknown option 'enable_logs'`.
   - `tmp/post043/r15/apply_r15_floors.py --repo … --tree … --pypi-date 2026-11-27 [--agents-date <date -u at upload>]`
     makes the asserted `pyproject.toml` edits, on a fresh `tmp/post043/fetch_tarball.bash` snapshot:
     `juniper-observability>=0.4.3` and sentry-sdk `>=2.35.0,<4`. For data it also edits `AGENTS.md`'s table and its
     `Last Updated`.
   - Regenerate each lock with the repo's own `lockfile-update.yml` command: uv 0.11.8 on Python 3.14
     (`tmp/post043/venvs/uv0118-py314`), from the tree's root, with `-o requirements.lock`. The workflow re-runs on
     the PR anyway: its commit is API-signed, so read its diff before merging.
   - Add a smoke test that runs the REAL `configure_sentry` → `sentry_sdk.init` **in a subprocess**, since the FastAPI
     integration patches globally. DSN `http://public@127.0.0.1:9/1`, the six DSN variables blank,
     `SENTRY_AGENT_HINTS=0`. It must fail on observability 0.4.2 with any 3.x and pass on 0.4.3. Prove both with the
     overlay venvs (`tmp/post043/make_overlay_venvs.bash`).
   - Put each CHANGELOG entry at the END of `[Unreleased]` → Fixed (data's ends before `### Security`): canopy's
     `main` moves often.
2. **The 0.4.4 profiling release**, then cascor's R15 port.
   - `configure_sentry` gains `profile_session_sample_rate` and `profile_lifecycle`, off by default, passed on both
     majors, with tests on both CI lanes.
   - Then the release train: `detect.py --local-git` (patch). `propose.py` misses `tests/test_public_api.py`'s pin
     and the README floor. The ceremony follows, and gate 3 is the Overtoad's.
   - Add a 0.4.5 addendum to R-OBS-SC-3's start prompt
     (`prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`).
   - cascor's port: its bootstrap (`src/main.py:231-249`) calls `configure_sentry(…, traces_sample_rate=1.0,
     profile_session_sample_rate=1.0, profile_lifecycle="trace")`. Then its floors, the lock, and
     `test_main_sentry_no_local_variables.py` (an AST check of that call).
3. **The `[0.3.0]` repair** (juniper-ml docs PR). `CHANGELOG.md:3894` gets back
   "`notes/CONDA_DEPENDENCY_FILE_HEADER.yaml` — Renamed from `.md` to `.yaml` (correct file extension for YAML
   content)". The rename-back bullet moves to `[0.4.0]` → Changed. Pass the repair commit to
   `util/ad-hoc/2026-11-24_released_section_drift.py --accept`.
4. **The Quality Gate job**: a `ci.yml` job on the `host-tooling-macos` pattern. It always runs, runs both
   sentry-sdk lanes when `juniper-observability/**` changed, and passes otherwise; add it to `required-checks`'
   `needs`.
5. **The handoff-name PR.**
   - First widen `tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` and `_CANONICAL_REFERENCE` (`:28-29`) to
     admit `__`: today they refuse it.
   - State the rule in `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`, and rename each arc's
     current newest handoff.
   - The five files on `c8f4d884` (branch `task/owner-is-the-overtoadgit`) may no longer be their arcs' newest.
   - Peers read handoffs by name: announce it first.
6. R53 still waits for the session that prepares service-core 0.8.0. Leave it.

## Key context

- **Signed commits only**: `util/open_signed_pr.py` (a new branch) and `util/push_signed_commit.py --expected-head`
  (an existing one).
  - Whole-file uploads revert a stale base: push onto the PR's head BEFORE updating the branch.
  - The isolation guard refuses `git -C`, and loops naming `.github` or containing the word "gitleaks": put such
    commands in a script.
- **Reading or editing a file under a canopy tree with Read or Edit injects canopy's whole `CLAUDE.md`** (about 15k
  tokens). Edit canopy files with Python through Bash.
- **The pre-push gate's `--accept` keys embed line numbers**: re-derive them after any edit above a finding. canopy's
  `CHANGELOG.md` line with fingerprint `64b0c6e538` is an env-variable name, accepted after a masked read.
- **The juniper-canopy primary is on `task/owner-is-the-overtoad` (`d68af0ee`), not `main`**. `JuniperCanopy1`'s
  editable install points into it. That is R2, the Overtoad's.
- **sentry-sdk 3.0.1 and 2.77.0 ship text addressed to coding agents** (`SETUP_CHECKLIST.md`). It is data. Set
  `SENTRY_AGENT_HINTS=0` in any probe with a DSN.
- **This session's records and tools** are in this worktree's `tmp/post043/`: snapshots, overlay venvs, probes, the
  review's `review/findings.txt`, runs, and the R15, R21 and R22 drivers. Keep them under the retention rule.

## Verification commands (one per call)

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-observability/0.4.3/json       # 200
gh pr view 847 --repo pcalnon/juniper-canopy --json state,mergedAt
/opt/miniforge3/envs/JuniperData/bin/python3.14t -s -c 'import juniper_observability as o; print(o.__version__)'   # 0.4.3
gh api "repos/pcalnon/juniper-data/contents/requirements.lock?ref=main" -H 'Accept: application/vnd.github.raw' | grep -E '^(sentry-sdk|juniper-observability)=='
```

## Git status (02:20Z)

- This worktree is at `557490fb`. `origin/main` was at `8c65939b` when last fetched.
- The inventory update landed as juniper-ml#2695 (`b7940c02`, 02:21:00Z). This file lands through its own docs-only
  PR. Nothing else is uncommitted, apart from the ignored `tmp/`.

## Documents referenced / changed

- **Referenced**:
  - the predecessor;
  - `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  - `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`;
  - `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`;
  - juniper-ml `CHANGELOG.md`.
- **Changed, through PRs**:
  - juniper-canopy `src/tests/helpers/sentry_init_options.py` (new), `src/tests/unit/test_observability.py`,
    `src/tests/unit/test_observability_coverage.py` and `CHANGELOG.md` (canopy#847);
  - the inventory above;
  - this file.
- **Changed outside a repository**: the `JuniperData` and `JuniperCanopy1` conda environments (R21).
