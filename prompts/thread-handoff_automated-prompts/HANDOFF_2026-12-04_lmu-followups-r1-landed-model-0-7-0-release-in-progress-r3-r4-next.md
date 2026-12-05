# Handoff: LMU follow-ups -- R1 LANDED (recurrence#256); model 0.7.0 release APPROVED and in progress; then R3, R4

**Written**: 2026-12-04 ~11:20Z (`date -u`) by session `pure-giggling-flask-46` [1e70e1].
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/pure-giggling-flask`, branch `worktree-pure-giggling-flask` at `efe1ed38f`. Nothing committed there. Its `tmp/lmu-r1/` holds this session's work.
- **Durable copy**: the primary checkout's `tmp/lmu-followups-20261204/r1-final-pure-giggling-flask/`. It survives `git worktree remove`. It holds:
  - the final trees: `r1e` (what landed) and `r1f` (r1e plus #257's CHANGELOG);
  - both reviews: `review2/code/` and `review2/claims/`, each with its `findings.txt` and `final-message.txt`;
  - `validate/` (slow path, threshold, g04 summary), the mutant logs, the drafts and the scripts.
- **Merge approval**: granted by the Overtoad for this arc. **Each PyPI gate is the Overtoad's: never approve it.**
- **Predecessors** (same directory, untracked in worktree `enchanted-jingling-mccarthy`): `HANDOFF_2026-12-04_lmu-followups-r2-landed-r1-reviewed-apply-findings-then-releases-r3-r4.md`, and the 12-03 one before it.

## Goal

Finish the model 0.7.0 release up to its PyPI gate (items 1-3 below). **Nothing else in this list is this handoff's to take.**

**The ownership split, agreed 2026-12-04 ~11:25Z** with session `swirling-snacking-wind-b2` [5de1ba], which the Overtoad started at 11:14Z on the same 12-03 handoff:
- **R4 (juniper-data#560), R3 (juniper-recurrence#247) and item 4** (#252, the app-release question, harcot#31) belong to `swirling-snacking-wind-b2`. Check ListAgents and its own handoff before touching any of them.
- **R3 is not to be merged into recurrence `main` until the Release `juniper-recurrence-model-v0.7.0` is cut.** Whoever cuts it must message that session, or its successor, when it is cut.
- The LMU reevaluation session `snug-conjuring-meteor-37` has ended (its handoff is juniper-ml#2787). Its successor was not told of the split, so tell it if it messages you.

## Completed in this session

- **R1 is landed**: juniper-recurrence#256, squash `c2e58256` (2026-12-04 09:11Z). It closed #245, and `main` equals the reviewed tree for all 8 files.
  - #255 was the first PR for it. CodeQL blocked it on 5 test-only threads: `np.delete` inside an `assert`, and `...` stub bodies. The prescreen cannot see either. It was closed, and its branch deleted, in favor of a fresh single-commit PR.
- **What R1 does.** A memory column is held when its train std is at most 1e-8 of its feature's drive scale.
  - `_drive_scale` counts only the steps whose input reaches the state read out: `u[k]` for `k < readout_index` and `dt[k+1] > 0`.
  - The mask is the overridable `LMURegressor._constant_columns`.
  - Several F*d banks are guarded bank by bank; an unmappable block is logged.
  - The INFO line says "held" only when the std is +inf on every marked column.
  - `fit` WARNs at d > 17.
  - A malformed mask raises `ValueError`.
- **Review record.** All findings were re-derived before being fixed.
  - The first review's 14 (re-derived on the first version) and the second code review's 5. R2C-5 is a harness issue, reported not fixed.
  - A claims review's 12, of which 2 were MAJOR: "74 genuine columns" is really 4, and holding them costs 0.01 cv_r2.
  - 36 of 36 mutants killed. Model 285 pass, app 568, bench 41.
  - The slow path: all 324 g04 tasks equal the `const_guard` prototype (310 bit-identical, the rest within 4.46e-13), and are bit-identical to the first version.
  - The threshold was re-measured with the shipped scale: d16 0 differences, d17 1, d18 22 escapes, d19/20 322 to 736.
- **The peer `snug-conjuring-meteor-37`** (LMU reevaluation) was told R1's PR number (#256) and R2C-5: the harness FAST path fits without the mask. Its runs pin model 0.6.0 and the harness by sha256, so they are unaffected. Its successor handoff is juniper-ml#2787, which names this arc's holder.
- **The Overtoad's ruling (2026-12-04, AskUserQuestion): "Release 0.7.0 now (Recommended)".** The plan the ruling approved:
  - I land the ceiling widening, the version bump and the notes;
  - I cut the Release `juniper-recurrence-model-v0.7.0` and watch the build and TestPyPI;
  - the PyPI gate waits for the Overtoad;
  - after PyPI: #252, and an app release, asked about separately.
- Memory updated: `project_lmu_followups_r1_r5_arc_2026-12-02.md`, and the CodeQL prescreen blind spots in `reference_codeql_unused_global_cascor.md`.

## The release: DONE up to the PyPI gate (this session, 2026-12-04)

1. **#257** merged as `63f4a7c4`. It records `constant_columns` under `### Added` in the model CHANGELOG, so the release train (`detect.py`, `propose_semver`) proposed MINOR, not 0.6.1.
2. **The release-train propose run** was 47323520010. #259 (the ceiling: the app's three pins to `<0.8.0`) merged as `6bf0f3a7`, then #258 (the proposal: `_version.py`, the CHANGELOG `[0.7.0] - 2026-12-04`, the root `AGENTS.md` table) as `9a0b9b46`. Both are App-signed single commits, read before merging.
3. **The release-train ceremony run** was 47324493214. The Release `juniper-recurrence-model-v0.7.0` was cut at 11:22:52Z from `main` `9a0b9b46`. The notes-archive PR juniper-ml#2789 (`notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.7.0.md`) had auto-merge armed: confirm it MERGED.
4. **The publish run** (https://github.com/pcalnon/juniper-recurrence/actions/runs/47324701739) built, published to TestPyPI and verified the TestPyPI install. **"Publish to PyPI" WAITS for the Overtoad's approval of the `pypi` environment.** Never approve it.
   - Deadlines from the run's creation (2026-12-04T11:22:54Z): the approval wait is capped at day 30, **2027-01-03 11:22Z**, the last day a re-run is possible. GitHub cancels the run at day 35, **2027-01-08 11:22Z**.
   - The app, client and image publishers skipped this tag, correctly.

## Owned by `swirling-snacking-wind-b2`, not by this handoff

4. **After PyPI serves 0.7.0** (re-probe `https://pypi.org/pypi/juniper-recurrence-model/json`):
   - #252: the app floor `>=0.7.0`; the GCV-abstention text in the app's `settings.py` lines 208 to 213; re-lock `requirements.lock`, which is pinned at 0.6.0.
   - Then ask the Overtoad about an app release.
   - harcot#31 when harcot's stack moves.
5. **R3 (#247)**, unchanged from the predecessor's handoff:
   - The readout step never sees its own observation: the DC delay is theta + 0.5, against theta − 0.5 under equation (4).
   - The drive timing is graded UNDOCUMENTED-DEVIATION (the `lmu_varstep.py` docstring, lines 14 to 17).
   - An interior zero gap drops the preceding observation.
   - `time_unit` is "steps" (#250).
   - On calendar time, an observation before a 3-day gap weighs 2.8 to 3.5 times a weekday one.
   - The change touches the model, the app schema and juniper-ml's runner allowlist (`util/experiments/run_experiment.py`).
   - **New with R1**: an opt-in "current" alignment changes which `X` steps reach the state. Override or extend `_constant_columns` / `_drive_scale` so the scale follows the aligned drive (review finding R2C-3c).
6. **R4 (juniper-data#560)**:
   - cite #562 and #563 (R4 fixes neither);
   - cite L3's unexplained-state fractions: prices and market cap 0.11; 52-week levels, shares and cost basis 0.013 or less; volume 0.60; `days_since_report` 0.84; dividend 0.996.

## Key context

- **Landing.**
  - No local `git commit`, and never `--no-gpg-sign`.
  - `util/open_signed_pr.py` opens a PR. `util/push_signed_commit.py --expected-head <sha>` appends to one, but **prefer a fresh single-commit PR over a second commit** (memory `squash-merge-first-commit-only`).
  - Merge with `safe_merge.py`, then read its `MERGED` line. "required checks are green but GitHub will not merge ... unresolved review thread(s)" means CodeQL threads: query `reviewThreads`.
  - Blob-check the base first: `python3 tmp/lmu-r1/r2-review/check_base_blobs.py pcalnon/juniper-recurrence main <base-root> <paths>`.
- **CodeQL.** Before opening, check new test code for `np.delete` (or any mutating call) inside an `assert`, and for `...` stub bodies. The prescreen misses both.
- **This worktree's guard.** It refuses a compound command naming git, which includes `.github` and `GIT_CEILING_DIRECTORIES`. Put such commands in a script under `tmp/`, or split them into plain single commands.
- **Interpreter.** `/opt/miniforge3/envs/JuniperCascor1/bin/python -B` with `PYTHONDONTWRITEBYTECODE=1`, the tree under test first on `PYTHONPATH`; print `__file__`. Use the pinned ruff `~/.cache/pre-commit/repoy_fsf0cn/py_env-python3/bin/ruff` (0.15.18).
- **Pinned pre-commit in a scratch repo copy**: `tmp/lmu-r1/run_precommit_r1f.bash`, which wraps `precommit_in_scratch_repo.bash`.
- **Rules.** Never write under `/tmp`, and never print an environ. #248 (eigen ZOH) stays UNOWNED, per the Overtoad's Q3.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/pure-giggling-flask
gh pr view 256 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '.state, .mergeCommit.oid'   # MERGED c2e58256...
gh pr view 257 --repo pcalnon/juniper-recurrence --json state --jq .state                                  # MERGED (or OPEN: item 1)
gh issue view 245 --repo pcalnon/juniper-recurrence --json state --jq .state                              # CLOSED
gh pr list --repo pcalnon/juniper-recurrence --state open --json number,title --jq '.[] | "\(.number) \(.title)"'
curl -s https://pypi.org/pypi/juniper-recurrence-model/json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['version'])"   # 0.6.0 until the gate
gh run list --repo pcalnon/juniper-ml --workflow release-train.yml --limit 3
```
