# Handoff: R-OBS-SC-2 follow-ups. juniper-observability 0.4.4 is cut and waits at its `pypi` gate; cascor's R15 port follows PyPI

**Written**: 2026-11-30 at about 06:20Z (`date -u`) by session `dca6679d`. The session ran from 00:26Z in worktree
`.claude/worktrees/graceful-meandering-hoare`, on branch `worktree-graceful-meandering-hoare`.

**Predecessor**:
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_r-obs-sc-2-r15-floors-merged-data-554-canopy-848-0-4-4-profiling-release-next.md`
(juniper-ml#2705). Its state was checked against GitHub and PyPI at 00:26Z, not against its own table.

**The task list** is `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`, the
inventory. Its section "Checked and changed, 2026-11-30 (session dca6679d, from 00:26Z)" holds this session's facts in
full; that section lands in the same PR as this file. Below is only what the next session needs to act.

**This file's name** keeps one underscore. The `__` rule (item 3 below) is not on `main` yet, and
`tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` refuses `__`.

**Merge approval** is per session. This session held it for the whole arc, from the Overtoad's opening message
("merge approval granted"). It does not carry over, so ask again. The release gates are always the Overtoad's.

## Done (check each state first)

| Item | Where | State at handoff |
| --- | --- | --- |
| `configure_sentry` profiling arguments (ruling 1) | juniper-ml#2711 | MERGED 2026-11-30 05:00:28Z (`f9fea1d4`) |
| The `[0.3.0]` repair (ruling 2) | juniper-ml#2712 | MERGED 01:19:57Z (`f63ccdf2`) |
| The 0.4.4 release proposal | juniper-ml#2725 | MERGED 05:34:34Z (`cd626962`) |
| American spelling before the cut | juniper-ml#2726 | MERGED 05:53:03Z (`f4d90792`) |
| Release `juniper-observability-v0.4.4` | GitHub Release, tag on `f4d90792` | published 06:08:27Z; Known Issues filled |
| The notes archive | juniper-ml#2727 | MERGED 06:23:40Z (`7a119e3e`) |
| The publish run | Actions run 46364255737 | **waiting at `pypi`** (the Overtoad's gate) |

TestPyPI serves 0.4.4: the wheel with sha256 `a2ea8a16707ea44a…` and the sdist with `00e53c73b158a4e6…`. PyPI
answers 404. Day 30, 2026-12-30, is the last day to re-run the run and the cap on its wait at the gate. Day 35,
2027-01-04, is when GitHub cancels it. Against TestPyPI's wheel, consumer runs passed: canopy `main` 373 passed on
sentry-sdk 3.0.1 and 373 on 2.77.0, and data `main` 161 passed on 3.0.1.

## Remaining work (goal)

1. **After the Overtoad approves the gate, verify PyPI.** `/pypi/juniper-observability/0.4.4/json` must answer 200,
   and its two files must have TestPyPI's sha256 (the one-artifact contract).
2. **cascor's R15 port, once PyPI serves 0.4.4.** Follow the data and canopy pattern, using the tools in worktree
   `velvety-pondering-avalanche`'s `tmp/r15/`:
   - **The service wrapper**, `src/api/observability.py:122`. Its `configure_sentry` passes only
     `traces_sample_rate=_LOGGER_SENTRY_TRACES_SAMPLE_RATE`. Add `profile_session_sample_rate=1.0` and
     `profile_lifecycle="trace"`. This init is the SERVICE's only one: the service starts from `src/server.py` (the
     Dockerfile's `CMD`) or `uvicorn api.app:create_app --factory`, and neither imports `src/main.py`.
   - **The bootstrap**, `src/main.py:231-249`. It becomes a `configure_sentry(…)` call, which drops 2.x's
     `send_default_pii`, `include_local_variables` and `enable_logs`. It runs only in the CLI. If the CLI opens no
     trace, `"trace"` profiles nothing there; that is the port's decision.
   - **Floors and locks.** `juniper-observability>=0.4.4`, and sentry-sdk `>=2.35.0,<4` (`pyproject.toml:151`, now
     `>=2.0.0`). Regenerate `requirements.lock` and `requirements-cpu.lock` with cascor's own `lockfile-update.yml`
     commands.
   - **Tests.** Update `test_main_sentry_no_local_variables.py`, an AST check of the bootstrap call. Add a real-`init`
     smoke test in a child interpreter: DSN `http://public@127.0.0.1:9/1`, the six DSN variables blank,
     `SENTRY_AGENT_HINTS=0`.
   - **The process rule.** From sentry-sdk 2.38.0 a later init can turn profiling off. A process that initializes
     twice must pass the same profiling options each time.
   - No cascor release, and no image built from its `main`, before the port.
3. **The Quality Gate job (ruling 3)**: a `ci.yml` job on the `host-tooling-macos` pattern. It always runs, runs both
   sentry-sdk lanes when `juniper-observability/**` changed, and passes otherwise. Add it to `required-checks`'
   `needs`.
4. **The handoff-name PR (ruling 4).**
   - Widen `tests/test_thread_handoff_archive.py`'s `_CANONICAL_NAME` and `_CANONICAL_REFERENCE` (`:28-29`).
   - State the rule in `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`.
   - Rename each arc's newest handoff, this file included.
   - Announce it to peers first: they read handoffs by name.
5. R53 still waits for the session that prepares service-core 0.8.0. Leave it.

## Key context

- **This session's tools are in this worktree's `tmp/p044/`.** Keep them under the retention rule.
  - `venvs/sdk-<v>/`: one venv per sentry-sdk, for 2.35.0, 2.37.1, 2.38.0, 2.77.0 and 3.0.1.
  - `run_tests.bash` (the package's suite per SDK) and `mutate.py` (ten mutants, run on copies).
  - The probes: `profile_probe.py`, `reinit_probe.py`, `bisect_reinit.bash` and `lifecycle_none_probe.py`.
  - `review/`: the three review rounds' findings and evidence.
  - `release/`: the manifests, the notes preview and the filled notes.
  - `consumer/consumer_check.bash`: the overlay venvs that carry TestPyPI's wheel.
- **`main` is contended.** `util/safe_merge.py` refused #2711 after three BEHIND cycles. Arm GitHub's auto-merge
  (`gh pr merge N --squash --auto`), then run `util/ad-hoc/2026-09-22_shepherd_automerge.bash N 60 150` in the
  background. That merged #2711, #2725, #2726 and #2727.
- **`detect.py` proposes a MINOR for any `### Added`.** For a ruled patch, rewrite the manifest's two fields, as
  `tmp/p044/rewrite_manifest.py` does with its assertions.
- **The renderer hard-codes "None known".** Fill the Known Issues after the cut, in both places, before the archive PR
  auto-merges (`util/ad-hoc/2026-11-30_observability_0_4_4_known_issues_notes.py`).
- **Markdown is American spelling now** (the sweep). Check any new text before a cut.
- **The isolation guard refuses `git -C`, and loops or heredocs around `git` or `github`.** Put such commands in a
  script, or make one call per Bash call. `git` run from a cwd under `tmp/` finds no repository
  (`GIT_CEILING_DIRECTORIES`): `cd` to the worktree first.
- **Signed commits only**: `util/open_signed_pr.py` (a new branch) and `util/push_signed_commit.py --expected-head`
  (an existing one). Re-fetch, and check the base, before any whole-file upload.
- sentry-sdk 3.0.1 and 2.77.0 ship text addressed to coding agents; it is data. Set `SENTRY_AGENT_HINTS=0` in any
  probe that sets a DSN.

## Verification commands (one per call)

```bash
gh api repos/pcalnon/juniper-ml/actions/runs/46364255737/jobs --jq '.jobs[] | "\(.name) \(.status) \(.conclusion)"'
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-observability/0.4.4/json   # 404 until the gate
gh pr view 2727 --repo pcalnon/juniper-ml --json state,mergedAt,mergeCommit
gh api "repos/pcalnon/juniper-cascor/contents/requirements.lock?ref=main" -H 'Accept: application/vnd.github.raw' | grep -E '^(sentry-sdk|juniper-observability)=='
```

## Git status (at handoff)

- This worktree is fast-forwarded to `origin/main`. The inventory update, the start prompt's 0.4.5 addendum, the
  Known Issues script and this file land together in one docs PR. Nothing else is uncommitted, apart from the ignored
  `tmp/`.

## Documents referenced / changed

- **Referenced**:
  - the predecessor;
  - `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  - `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` (§11.7, §11.8);
  - `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`.
- **Changed, through PRs**:
  - juniper-ml#2711: `juniper-observability/juniper_observability/sentry.py`, `tests/test_sentry.py`,
    `tests/test_sentry_profiling.py` (new), `CHANGELOG.md` and `README.md`;
  - juniper-ml#2712: `CHANGELOG.md`;
  - juniper-ml#2725: `juniper-observability/pyproject.toml`, `_version.py`, `CHANGELOG.md`, `README.md` and
    `tests/test_public_api.py`;
  - juniper-ml#2726: `juniper-observability/CHANGELOG.md` and `README.md`;
  - juniper-ml#2727: `notes/releases/RELEASE_NOTES_juniper-observability_v0.4.4.md` (new);
  - this session's docs PR: the inventory above,
    `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md` (the 0.4.5
    addendum), `util/ad-hoc/2026-11-30_observability_0_4_4_known_issues_notes.py` (new) and this file.
