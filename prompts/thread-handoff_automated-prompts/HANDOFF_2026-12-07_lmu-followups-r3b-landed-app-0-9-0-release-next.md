# Handoff: LMU follow-ups -- R3b landed (juniper-recurrence#266, juniper-ml#2917); the app's 0.9.0 release is next

**Written**: 2026-12-07 ~18:12Z (`date -u`) by session `peppy-nibbling-seal`.
- **Worktrees**: juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/peppy-nibbling-seal`
  (branch `worktree-peppy-nibbling-seal`; nothing committed locally; its `tmp/r3b/` holds the venvs). The
  juniper-recurrence worktree `juniper-recurrence--feat--r3b-app-alignment--20261207-1116--5dbda748` is REMOVED (no
  `tmp/`, only caches; its 12 files were blob-identical to `main`), with its local branch; GitHub deleted both remote
  branches on merge.
- **Durable copy** (survives `git worktree remove`): the primary checkout's
  `tmp/lmu-followups-20261204/s-peppy-nibbling-seal/`: every script, log, PR body and mutation record of this session.
- **Merge approval**: granted by the Overtoad for this arc (again on 2026-12-07). **Every PyPI gate is the Overtoad's:
  never approve one.**
- **Predecessor**: `HANDOFF_2026-12-05_lmu-followups-model-0-8-0-data-0-18-0-at-pypi-gates-r3b-app-0-9-0-next.md`
  (on `main` since ml#2911).

## Goal

Cut juniper-recurrence's app **0.9.0**, the Overtoad's ruling 2 of 2026-12-05: one release carrying #252, R3b and
ruling 1 of 2026-11-09's floors (`juniper-observability>=0.4.2`, `juniper-service-core>=0.7.2`; R19 of
`notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`). Then stop at its `pypi` gate.

## Completed in this session

- **Both gates were approved before this session started.** PyPI served juniper-recurrence-model 0.8.0 and
  juniper-data 0.18.0 from 2026-12-07 17:11Z. `util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py`
  (landed in ml#2917) found every check passing: each file's sha256 equals TestPyPI's (model wheel `74f67090…`, sdist
  `d503d21d…`; data wheel `2f9855c9…`, sdist `fccd00f2…`); every archive member is blob-identical to its tag; the
  model's `alignment` and data's `[api]` floor and `log_return_range` are inside. Its `--control` fails as it must.
- **R3b = juniper-recurrence#266, MERGED `d9f1005f` (17:58:05Z)** (closed #247). `alignment` (`"previous"` default, or
  `"current"`) on `TrainRequest` / `CrossValRequest`, through `build_lmu_regressor` on every rung, the CLI
  `--alignment` and the YAML `train:` key; `ReadoutDiagnostics.alignment` (required); floor
  `juniper-recurrence-model>=0.8.0,<0.9.0` in the three pins; lock model 0.7.0 -> 0.8.0 TARGETED (31 pins, dated
  header paragraph). Per the ruling of 2026-12-04 no rung refuses `"current"`. The linear readout with a GCV ridge
  (explicit or the default) logs `CURRENT_ALIGNMENT_GCV_WARNING` once per request: crossval's per-fold builds pass
  `warn_alignment=False`.
  - 606 passed on Python 3.12.16, 3.13.13 and 3.14.7 (the published model 0.8.0; 98.56%; per-file gate PASS).
    Also 606 on the image's locked set, and the bench gave 40 passed, 1 skipped.
  - 16 of 16 targeted mutants killed. The dry runs resolve the lock's 31 pins on x86_64 and aarch64.
  - First CI run: `Lint (ruff)` failed N806. The lane runs `ruff check .` from `juniper-recurrence/` with the app's
    `N` rules; pre-commit does not. Fix-up `d0b127aa` renamed the fixture's `X`.
  - Then CodeQL posted 12 `py/log-injection` threads, which block the merge, on the two start-log lines I had
    extended with `req.alignment`. `main` holds 5 open alerts on each of those lines. Fix-up `98446455` restored both
    lines; the per-fit `training diagnostics` / `cross-validation diagnostics` lines already log the alignment. The
    threads auto-resolved on CodeQL's next analysis.
- **juniper-ml#2917, MERGED `7ac57309` (18:12:29Z)**: the runner takes `train.alignment` (`TRAIN_KEYS_RECURRENCE`,
  `_SAVE_MODEL_FLAG_MAP`) and stops a run whose service ignored it (`_train_alignment_mismatch`; exit 2). A pre-0.9.0
  app drops the key and answers 200. `docs/REFERENCE.md` 0.6.102. 5 of 5 mutants killed.
- **Filed**: juniper-recurrence#267 (the client's `train()` / `crossval()` cannot send `alignment`). Not taken: #247 scoped the app
  and the runner.

## Remaining work, in order

1. Confirm this handoff's PR MERGED, and #247 CLOSED.
2. **Ask the Overtoad, before proposing**: the train's propose run for the app will open a juniper-ml ceiling PR for
   `[recurrence]`'s `juniper-recurrence<0.9.0`. Should it merge? `juniper-recurrence-model<0.7.0` there already keeps
   app 0.9.0 (which floors model `>=0.8.0`) out of `juniper-ml[recurrence]`, and a meta release is the Overtoad's.
3. **Propose** with juniper-ml's `release-train.yml`: `gh workflow run release-train.yml --repo pcalnon/juniper-ml
   -f mode=propose -f packages=juniper-recurrence`. That is the shape of model 0.8.0's runs (47491261110 propose,
   47492308875 ceremony); confirm it against `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` §11.
   The bump is MINOR (R3b adds a request field). Check `detect.py` proposes 0.9.0 (ceremony-traps memory, 2026-10-26
   item 1, if not).
4. **Co-change commit** on the `release/juniper-recurrence-v0.9.0` branch (`util/push_signed_commit.py
   --expected-head`):
   - floors: `juniper-service-core>=0.7.2,<0.8.0` (`juniper-recurrence/pyproject.toml:72`) and
     `juniper-observability[prometheus]>=0.4.2,<0.5.0` (`:106`). The lock already pins both, so it does not move.
   - `[0.9.0]` text:
     - the `### Security` entry ends "The `pyproject.toml` floors move in the next release PR." That PR is this one,
       so say so and name the two floors;
     - #252's `Fixed` entry says the three model ranges "move to `>=0.7.0,<0.9.0`". R3b moved them again in the same
       release, to `>=0.8.0`, so say so;
     - R3b's entry says "in a companion PR". Name juniper-ml#2917.
5. **Release-day review.** The section is ~217 lines, from 2026-11-04 on: an outside-reader review, then a second
   review of the corrections (the 2026-12-05 section of the ceremony-traps memory). The section has
   `### Security`, so fill the notes' security header: a tracked `util/ad-hoc/` script driving
   `util/ad-hoc/2026-10-10_fill_security_notes_placeholders.py`, as
   `util/ad-hoc/2026-12-05_juniper_data_0_18_0_security_notes_header.py` did.
6. **Ceremony** (`mode=ceremony`, same `packages`), then fill the Release body and the archive
   (`notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`; refuse unless both equal the reviewed render). Run
   to `pypi` pending.
7. After the Overtoad's gate: verify (a copy of this session's verifier), then the deploy image pin (the Overtoad's call).
8. **Not this arc's to take unasked**: P3-03 / P3-09; juniper-data's docs on the Dependabot `CODECOV_TOKEN`
   (D18-21); juniper-ml#2831; harcot#31; canopy's `feature_set` schema snapshot; #248 (UNOWNED); the client issue #267
   above; `docs/REFERENCE.md` § Recurrence Crossval Hyperparameters' stale `default_ridge` 0.0 rows (flagged in
   ml#2917).

## Key context

- **Landing**: no local commit. `util/open_signed_pr.py`, `util/push_signed_commit.py --expected-head`,
  `util/safe_merge.py` (read its `MERGED` line). Blob-check every whole-file upload's base first.
- **Lint as CI does**: `ruff check .` from each touched recurrence package directory, not only pre-commit.
- **CodeQL**: before editing a line that logs request fields, list `main`'s alerts on it (the memory
  `reference_codeql_unused_global_cascor.md`, entry of 2026-12-07). The prescreen cannot see taint.
- **The worktree guard** refuses compound commands that name git (and reads "gitleaks", ".gitignore", heredocs in
  `&&` chains as git): put such steps in a script.
- **Interpreters**: the app at CI's resolution, a fresh venv per Python (`mkvenv_app.bash` in the durable copy).
- **Memory**: the arc's file is `project_lmu_followups_r1_r5_arc_2026-12-02.md`. `MEMORY.md` is ~24.8 KB against a
  20 KB target: add nothing without trimming.
- Never write under `/tmp`; never print an environ.

## Verify the starting state

```bash
gh pr view 266 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED
gh pr view 2917 --repo pcalnon/juniper-ml --json state --jq .state                                                  # MERGED
gh issue view 247 --repo pcalnon/juniper-recurrence --json state --jq .state                                        # CLOSED
gh api repos/pcalnon/juniper-recurrence/contents/juniper-recurrence/juniper_recurrence/_version.py --jq .content | base64 -d | grep __version__   # 0.8.1 until the proposal merges
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-recurrence/0.9.0/json                        # 404 until the gate
gh release list --repo pcalnon/juniper-recurrence --limit 3                                                         # newest app Release: juniper-recurrence-v0.8.1
```
