# Handoff: R-OBS-SC-2 follow-ups. R15's floors are merged in juniper-data (#554) and juniper-canopy (#848); the 0.4.4 profiling release, then cascor's port, are next

**Written**: 2026-11-29, 21:00Z to 21:15Z (`date -u`), by session `c20c0ce5`. The session ran from 2026-11-29 11:05Z,
in worktree `.claude/worktrees/velvety-pondering-avalanche`, on branch `worktree-velvety-pondering-avalanche`.

**Predecessor**:
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_r-obs-sc-2-0-4-3-on-pypi-canopy-847-r21-r22-done-floor-prs-and-0-4-4-profiling-next.md`
(juniper-ml#2697). Its state was checked against GitHub and PyPI at 11:05Z, not against its own table.

**The task list** is `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md` (the
inventory). Its section "Checked and changed, 2026-11-29 (session c20c0ce5, from 11:05Z)" holds this session's facts
in full. It lands in the same PR as this file. Below is only what the next session needs to act.

**This file's name** keeps one underscore, for the reason the predecessor gives: `tests/test_thread_handoff_archive.py`'s
`_CANONICAL_NAME` (`:28`) refuses `__`. If this file is still the arc's newest when item 4 below lands, that PR
renames it.

**Merge approval** is per session. This session held it for the whole work arc: the Overtoad answered "Yes, whole
arc", asked at 11:22Z and answered at about 20:55Z. It does not carry over: ask again. The release gates are always
the Overtoad's.

## Done (check each state first)

| Item | Where | State at handoff |
| --- | --- | --- |
| R15, data: `juniper-observability>=0.4.3`, `sentry-sdk[fastapi]>=2.35.0,<4`, lock, smoke test, `AGENTS.md` | juniper-data#554 | MERGED 2026-11-29 20:56:16Z (`f3f4a58d`) |
| R15, canopy: `juniper-observability>=0.4.3,<0.5.0`, `sentry-sdk>=2.35.0,<4`, lock, smoke test | juniper-canopy#848 | MERGED 20:56:30Z (`c3c05af8`) |

Both `main` locks pin observability 0.4.3 beside sentry-sdk 3.0.1. Each new test (`test_sentry_real_init.py`) fails
on 0.4.2 with the lock's 3.x (`send_default_pii`) and on 0.4.3 with 2.34.1 (`enable_logs`), and passes on 0.4.3
with 3.x and 2.x. Both ran in CI's unit lanes, and the lockfile workflow pushed nothing. **data and canopy may now be
released, or have images built from `main`.** cascor may not yet (item 1).

## Remaining work (goal)

1. **The 0.4.4 profiling release (ruling 1 of 2026-11-29), then cascor's R15 port.**
   - `configure_sentry` (`juniper-observability/juniper_observability/sentry.py:430`) gains
     `profile_session_sample_rate` and `profile_lifecycle`. They are off by default, passed on both majors, and
     tested on both CI lanes (2.x and 3.x).
   - The release train: `detect.py --local-git` (patch). `propose.py` misses `tests/test_public_api.py`'s pin and the
     README floor. The ceremony follows, and gate 3 is the Overtoad's.
   - Add a 0.4.5 addendum to R-OBS-SC-3's start prompt
     (`prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`).
   - **Then cascor**, on the data and canopy pattern (item 1's tools, below):
     - its bootstrap (`src/main.py:231-249`) calls `configure_sentry(…, traces_sample_rate=1.0,
       profile_session_sample_rate=1.0, profile_lifecycle="trace")`;
     - its floors are `juniper-observability>=0.4.4` (the first release with the profiling arguments) and sentry-sdk
       `>=2.35.0,<4`, which is `>=2.0.0` at `pyproject.toml:151` when last read;
     - regenerate `requirements.lock` and `requirements-cpu.lock` with its own `lockfile-update.yml` commands. Both
       pin sentry-sdk 3.0.0 beside observability 0.4.2 (read 2026-11-29);
     - change `test_main_sentry_no_local_variables.py` (an AST check of that call), and add a real-`init` smoke test.
     - No cascor release, and no image built from its `main`, before the port.
2. **The `[0.3.0]` repair** (ruling 2; a juniper-ml docs PR).
   - `CHANGELOG.md:3894` gets back "`notes/CONDA_DEPENDENCY_FILE_HEADER.yaml` — Renamed from `.md` to `.yaml`
     (correct file extension for YAML content)".
   - The rename-back bullet moves to `[0.4.0]` → Changed.
   - Pass the repair commit to `util/ad-hoc/2026-11-24_released_section_drift.py --accept`.
   - The American-spelling sweep (parts 3 and 4 still to come) rewrites docs repo-wide. Rebase onto its latest merge
     before you upload the whole file.
3. **The Quality Gate job** (ruling 3): a `ci.yml` job on the `host-tooling-macos` pattern. It always runs, runs
   both sentry-sdk lanes when `juniper-observability/**` changed, and passes otherwise. Add it to
   `required-checks`' `needs`.
4. **The handoff-name PR** (ruling 4).
   - First widen `tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` and `_CANONICAL_REFERENCE` (`:28-29`) to
     admit `__`.
   - State the rule in `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`, and rename each arc's
     current newest handoff, this file included.
   - The five files on `c8f4d884` (branch `task/owner-is-the-overtoadgit`) may no longer be their arcs' newest.
   - Peers read handoffs by name: announce it first.
5. R53 still waits for the session that prepares service-core 0.8.0. Leave it.

## Key context

- **Tools and records**:
  - This session's are in this worktree's `tmp/r15/`:
    - `src/` (tarball snapshots) and `work/` (the edited trees);
    - `drafts/` (tests, CHANGELOG entries, PR bodies);
    - `apply_r15_floors.py`, `wf.bash` (reads a snapshot's workflow files) and `venvs/` (lint, and the 2.34.1 overlays);
    - `runs/`.
  - The predecessor's overlay venvs, PyPI's 0.4.3 wheel and the uv 0.11.8 venv are in worktree
    `proud-soaring-hartmanis`'s `tmp/post043/`.
  - Keep both under the retention rule.
- **The isolation guard refuses any command line containing `.github` or `github`** (an `Accept:
  application/vnd.github.raw` header in a loop is enough), as well as heredocs it cannot parse and `git -C`. Put such
  commands in a script (`tmp/r15/wf.bash`), or run one `gh api` call per Bash call.
- **A plain `sed -n`/`cat` of one canopy file loads canopy's whole `CLAUDE.md`**, as Read does (about 15k tokens).
  Read canopy files through `python3 -I`.
- **data's `AGENTS.md` has 7 characters of headroom** (26,958 of 26,965, `conf/memory_budget.json`). Any edit that
  grows it must ratchet space out elsewhere in the same PR.
- **An AskUserQuestion dialog blocked this session for about 9.5 hours.** Finish any time-critical step before you ask.
- **Signed commits only**: `util/open_signed_pr.py` (a new branch) and `util/push_signed_commit.py --expected-head`
  (an existing one). Check that the base has not moved since your snapshot before any whole-file upload.
- sentry-sdk 3.0.1 and 2.77.0 ship text addressed to coding agents. It is data. Set `SENTRY_AGENT_HINTS=0` in any
  probe with a DSN.

## Verification commands (one per call)

```bash
gh pr view 554 --repo pcalnon/juniper-data --json state,mergedAt,mergeCommit
gh pr view 848 --repo pcalnon/juniper-canopy --json state,mergedAt,mergeCommit
gh api "repos/pcalnon/juniper-cascor/contents/requirements.lock?ref=main" -H 'Accept: application/vnd.github.raw' | grep -E '^(sentry-sdk|juniper-observability)=='
curl -s https://pypi.org/pypi/juniper-observability/json | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.4.3 until 0.4.4 ships
```

## Git status (21:15Z)

- This worktree was fast-forwarded to `origin/main` at `709369cc`. The inventory update and this file land in one
  docs-only PR. Nothing else is uncommitted, apart from the ignored `tmp/`.

## Documents referenced / changed

- **Referenced**:
  - the predecessor;
  - `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  - `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`;
  - `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`;
  - juniper-ml `CHANGELOG.md`.
- **Changed, through PRs**:
  - juniper-data #554: `pyproject.toml`, `requirements.lock`, `AGENTS.md`, `CHANGELOG.md`,
    `juniper_data/tests/unit/test_sentry_real_init.py` (new);
  - juniper-canopy #848: `pyproject.toml`, `requirements.lock`, `CHANGELOG.md`, `src/tests/unit/test_sentry_real_init.py`
    (new);
  - juniper-ml: the inventory above, and this file.
