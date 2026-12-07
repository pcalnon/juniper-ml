# Handoff: LMU follow-ups -- R4 (data#564) and R3a (recurrence#261) opened and merging; next the two releases, #252, then R3b

**Written**: 2026-12-04 ~22:05Z (`date -u`) by session `swirling-snacking-wind-b2` [5de1ba].
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/swirling-snacking-wind`, branch
  `worktree-swirling-snacking-wind` at `2b1748ebc`. Nothing is committed there; its gitignored `tmp/r4/` and `tmp/r3/`
  hold the work (the clones `jd` and `rec`, the base trees, the reviews).
- **Durable copy** (survives `git worktree remove`): the primary checkout's `tmp/lmu-followups-20261204/`:
  - `r4-swirling-snacking-wind/` and `r3-swirling-snacking-wind/`, each holding:
    - the diff;
    - the draft, pre-review and final PR bodies, and the commit body;
    - the open, apply and pre-commit scripts;
    - `review/{code,claims}/findings.txt` + `fixes.json`;
    - `final-files/` (every changed file as landed).
  - R3's slow-path validation is in `r3-swirling-snacking-wind/validate/`.
- **Merge approval**: granted by the Overtoad for this arc. **Every PyPI gate is the Overtoad's: never approve one.**
- **Predecessor**: `HANDOFF_2026-12-04_lmu-followups-r1-landed-model-0-7-0-release-in-progress-r3-r4-next.md`.

## Goal

Finish the LMU study follow-ups:
- land R4 and R3a;
- cut juniper-data 0.18.0 and juniper-recurrence-model 0.8.0 up to their PyPI gates;
- land #252;
- after 0.8.0 is on PyPI, land R3b, which closes #247.

## Completed in this session

- **The split (~11:20Z)**: two sessions had been started on the same handoff. `pure-giggling-flask-46` kept the 0.7.0
  release; this session took R4, R3 and item 4 (#252, the app-release question, harcot#31).
  - Model **0.7.0 is on PyPI** (21:25:41Z). `witty-nibbling-shore-fa` verified that it equals tag `9a0b9b46`.
- **R4 = juniper-data#564: MERGED**, squash `a8c36db3` at 2026-12-04 22:08:42Z; it closed #560 (log
  `tmp/r4/safe_merge_564.log`).
  - **What it adds:** `EquitiesSeqParams.feature_set`: `"levels"` (the default, 15 columns) or `"log_return_range"`.
    The latter has two columns:
    - `ln(close_t/close_{t-1})`, where the first row of the CONDITIONED series uses its open; under
      `fundamentals_fill="drop"` that is the first kept row;
    - `ln(high_t/low_t)`.
  - **Default ids unchanged:** a wrap `model_serializer` leaves the default out of the hashed dump. Three pre-field
    ids are pinned, and the default output is byte-identical (84 digests). The serializer has no return annotation,
    on purpose, so the serialization schema survives.
  - **Refusals:** `normalize_features=true` gives a 400 before the cache. A bad or overflowing price gives a 400 with
    the generic body; its message goes to the DEBUG log only.
  - **Tests:** 41 new; the unit suite gives 2,708 passed.
  - **Reviews:** two. Of 34 mutants, the 7 survivors are now killed; 2 refuted claims were fixed.
- **R3a = juniper-recurrence#261: MERGED**, squash `513591ae` at 2026-12-04 22:03:35Z (log
  `tmp/r3/safe_merge_261.log`). It does NOT close #247.
  - **What it adds:** the model's `alignment` (`"previous"` default | `"current"` = equation (4)). It is a keyword of
    `rollout`, `rollout_batch` and `LMURegressor`, where it is a READ-ONLY property with a class default.
  - It reaches the serializer meta (a missing key loads as `"previous"`), `describe_topology()["meta"]` and
    `_drive_scale`, which counts steps `1..idx` under `"current"`.
  - **Validation:** 24 of 24 g04 `current` tasks bit-identical to the study prototype on the slow path. The model
    suite gives 323 tests at 98.74%. Two reviews; the 2 surviving mutants are killed.
  - The model CI runs `ruff check .`, tests included, so `tests/test_lmu_alignment.py` joined the per-file ignores.
- **The Overtoad's rulings** (asked 11:53Z, answered ~21:50Z):
  1. **R3b accepts every readout under `"current"`** and logs a WARNING for `linear` + `ridge="gcv"`. No refusal.
  2. **Cut model 0.8.0 after R3a lands.** #252 lands after 0.7.0's publish (now), and R3b raises the floor to
     `>=0.8.0` after 0.8.0 publishes.
  3. **Cut juniper-data 0.18.0 after R4 lands.**
- **juniper-ml#2831**: the study harness's `ProtoLMU` now raises `AttributeError` on a model with the property. Its
  fix is for the LMU reevaluation arc to schedule, because it pins the harness's sha256 (`pins_manifest.json` et al.).
- **Incident** (an R4 reviewer's probe; contained, nothing minted): mocked AAPL prices sat in
  `~/.cache/juniper_data/equities/ohlcv/` from 11:44 to 12:09Z. See memory
  `reference_review_agent_wrote_mock_prices_into_equities_cache.md`: brief `use_cache=False`.

## Remaining work, in order

1. **Both merges are confirmed** (R4 `a8c36db3`, R3a `513591ae`). Re-run the verify commands below; the arc then
   starts from item 2.
2. **juniper-data 0.18.0** (MINOR: `feature_set`):
   - find juniper-data's release procedure (its `docs/`, and juniper-ml
     `notes/JUNIPER_2026-06-18_JUNIPER-ECOSYSTEM_PYPI-PUBLISH-PROCEDURE.md` §11);
   - version-bump PR (`pyproject.toml`, `AGENTS.md` header, CHANGELOG `[Unreleased]` → `[0.18.0]`);
   - GitHub Release, notes from `notes/templates/TEMPLATE_RELEASE_NOTES.md`, archived;
   - stop at the PyPI gate and give the Overtoad the run URL with its day-30 and cancel dates.
3. **Model 0.8.0**:
   - `gh workflow run release-train.yml --repo pcalnon/juniper-ml -f mode=propose -f packages=juniper-recurrence-model`;
     the CHANGELOG's `### Added` makes the train propose MINOR;
   - read both PRs; merge the ceiling PR (app pins `<0.9.0`) first, then the proposal (precedent #259, then #258);
   - `-f mode=ceremony`, and stop at `PENDING_PYPI_APPROVAL`.
4. **#252** (app). Unblocked: juniper-recurrence#260, the peer's app-CI fix, MERGED as `cbc8425e` (22:07:14Z), on
   top of R3a. Build `juniper-recurrence/pyproject.toml` from main at `cbc8425e` or later: its `filterwarnings` adds
   `"ignore:The opentelemetry._logs module is deprecated:DeprecationWarning"`. Whole-file uploads revert a stale base,
   so run `check_base_blobs.py` first.
   - Floor `juniper-recurrence-model>=0.7.0` in the three pins of `juniper-recurrence/pyproject.toml` (lines 75, 113,
     143 at `9a0b9b46`).
   - The GCV-abstention text in `juniper_recurrence/settings.py` lines 208-213.
   - Re-lock `requirements.lock`, which is pinned at 0.6.0.
   - Then ask the Overtoad about an app release.
5. **R3b** (closes #247), after 0.8.0 is on PyPI:
   - **App:** `alignment: Literal["previous","current"] = "previous"` on `TrainRequest` and `CrossValRequest`; pass it
     through `build_lmu_regressor` (`_readout.py:60`, and the CLI at `main.py:218`).
   - **App:** a WARNING log for `"current"` + linear + gcv; `ReadoutDiagnostics.alignment`; the floor `>=0.8.0`; tests;
     docs; CHANGELOG; re-lock.
   - **juniper-ml:** add `"alignment"` to `TRAIN_KEYS_RECURRENCE` (`util/experiments/run_experiment.py:212`), with a test.
6. **harcot#31**, when harcot's stack moves. Optional follow-ups from R4's consumer sweep:
   - canopy forwards only its dated schema snapshot's params (re-capture it to forward `feature_set`);
   - harcot's study schema refuses the key.

## Key context

- **Landing.** No local commit. `util/open_signed_pr.py` opens a PR; `safe_merge.py` merges it (read its `MERGED`
  line). Blob-check the base first: `tmp/lmu-followups-20261204/r2-review/check_base_blobs.py <repo> main <base-root>
  <paths>`.
- **Guards.**
  - The worktree guard refuses compound commands naming git (`.github` included): put them in a script under `tmp/`.
  - A privacy plugin refuses any Bash command naming juniper-data's `generators/equities/generator.py` (a SEC contact
    string): use the Read tool.
- **Interpreters.**
  - juniper-data: `/opt/miniforge3/envs/JuniperData/bin/python -B`, with `--ignore=juniper_data/tests/unit/test_run_tests.py`.
  - recurrence: `/opt/miniforge3/envs/JuniperCascor1/bin/python -B`, with the tree first on `PYTHONPATH`; print
    `__file__`, because the env has an editable install.
- **The app's CI** installs the model from PyPI under its pin. The app's pytest turns warnings into errors.
- **Memory.** `MEMORY.md` is at 23.3 KB (the owner's target is 20 KB): add nothing without trimming.
- Never write under `/tmp`; never print an environ. #248 stays UNOWNED.

## Verify the starting state

```bash
gh pr view 564 --repo pcalnon/juniper-data --json state,mergeCommit --jq '.state, .mergeCommit.oid'
gh pr view 261 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '.state, .mergeCommit.oid'
gh pr view 260 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '.state, .mergeCommit.oid'
curl -s https://pypi.org/pypi/juniper-recurrence-model/json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['version'])"   # 0.7.0
curl -s https://pypi.org/pypi/juniper-data/json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['version'])"               # 0.17.1
gh issue view 247 --repo pcalnon/juniper-recurrence --json state --jq .state   # OPEN until R3b
gh issue view 560 --repo pcalnon/juniper-data --json state --jq .state         # CLOSED once #564 merges
```
