# Handoff: LMU follow-ups -- R2 LANDED (recurrence#251); R1 built, validated and reviewed: apply its 14 findings and land it; then releases, R3, R4

**Written**: 2026-12-04 ~02:05Z by session `enchanted-jingling-mccarthy-dd`, at the R1 review / fix phase boundary.
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy`.
- **Branch**: `worktree-enchanted-jingling-mccarthy` at `02e34c79a`.
  - Its index still holds the 11 R5 files. They landed as `ae931cfe`; never re-land them.
  - Untracked here: the uutils report and its five `util/ad-hoc/2026-12-03_*` scripts. They landed in juniper-ml#2783 and are blob-identical to `main`.
  - Also untracked: this arc's four handoff files. They are not on `main`.
- **Durable copy** (it survives `git worktree remove`): the primary checkout's `tmp/lmu-followups-20261204/`. It holds:
  - `r1b/`, the R1 tree;
  - `r2-final/`, `main` after #251 for every model file;
  - `r1-work/`, `r1-review/` and `r2-review/`.

  The older `tmp/r5-handoff-20261203/` stays.
- **Merge approval**: granted by the Overtoad for this arc. Each PyPI release gate is the Overtoad's.
- **Predecessor**: `HANDOFF_2026-12-03_lmu-followups-uutils-report-landed-next-r2-r1-r3-r4.md` (same directory). Its R3 and R4 items carry over unchanged (below).

## Goal

Land R1 (juniper-recurrence#245) after re-deriving and applying its review's 14 findings. Then ask the Overtoad about the release. Then R3 (#247) and R4 (juniper-data#560), each as its own reviewed, tested PR.

## Completed in session enchanted-jingling-mccarthy-dd

- **The uutils report is landed**: juniper-ml#2783, squash `8341ef27` (2026-12-04 00:42:55Z).
  - The predecessor's "landed" was early: the PR was still open.
  - The Overtoad's sweeper ran `update-branch` twice, which canceled the CI runs. `safe_merge.py` then merged it.
  - All six files are blob-identical to the approved copies.
- **R2 is landed**: juniper-recurrence#251, squash `177f33e4` (01:04:18Z). It closed #246.
  - L0's lane L GCV check, re-run verbatim: the base tree reproduces all 24 committed fits. With R2, all 12 linear and all 5 RFF null-model fits abstain exactly. The 7 non-null fits are bit-identical.
  - The 240-pair harness claim is re-derived.
  - Independent review (`tmp/r2-review/independent/findings.txt`): 0 BLOCKER, 0 MAJOR, 6 MINOR, 2 NIT. Applied: the refit caveat, the joint multi-output decision and 3 tests (235 pass).
  - Follow-ups filed:
    - recurrence#252: the app text, the floor and the lock;
    - recurrence#253: the persisted selection mode, a per-column null decision and a 1-D `y`;
    - juniper-harcot#31: the NULL_MODEL verdict text.
- **R1 is built and validated, not landed.** The tree is `tmp/r1r2/r1b`: `main` at `177f33e4` plus R1. Its 7 files: `model.py`, `readouts.py`, `_readout_mlp.py`, `CHANGELOG.md`, `README.md` and `tests/test_{readouts,lmu_model}.py`.
  - **Design.**
    - `_constant_memory_columns`: a column is constant when its train std is at most 1e-8 of its feature's max |X|.
    - `_accepts_constant_columns`: a signature check, so an old readout is fitted unguarded rather than broken.
    - `_standardize_fit(M, constant_columns)` gives a marked column std +inf. This covers linear with a non-zero ridge, RFF and MLP. `ridge=0.0` is untouched.
  - **Threshold analysis** (`tmp/r1-work/r1_column_ratios*.{py,log,json}`): eigen route against an exact `expm` ZOH, on the 12 datasets and all folds.
    - 1e-8's decisions match the exact memory's through d 17.
    - They diverge from d 19.
    - No threshold separates at d 24 and 32.
  - **Slow-path validation** (`tmp/r1-work/r1_slow_validation.py`, `r1_compare.py`): 324 of 324 tasks equal the study's `const_guard` prototype. 310 are bit-identical and 14 are within 4.5e-13.
  - **Tests**: 245 pass at 98.63%. The app (568) and the bench (41) pass.
  - **Independent review**: ship-with-fixes, 0 BLOCKER, 1 MAJOR, 10 MINOR, 3 NIT. See `tmp/r1-review/independent/findings.txt` (exact fix text) and `final-message.txt`. **None is applied yet.**
  - Drafts, to be revised after the fixes: `tmp/r1-review/pr-body.md` and `commit-body.md`.
- **Peer `snug-conjuring-meteor-37`** (the LMU reevaluation):
  - #248 is UNOWNED (the Overtoad's ruling Q3), and the peer advises not to wait for it.
  - The peer's Q7 Phase B PR adds `conf/conda_environment.yaml` and edits recurrence `AGENTS.md` lines 155 and 175-177.
  - It was told that R1 and #252 do not touch `AGENTS.md`, but the release PRs will. Whoever lands second rebuilds `AGENTS.md` from the then-current `main`.
  - The Overtoad ruled that J6 (R2's defect) becomes a one-change arm in L5. #251 is unaffected.
  - **After this handoff was first written (~02:38Z):**
    - The peer's figure V4 landed: juniper-ml#2785, squash `efe1ed38`. It is posted on #248 (issuecomment-7399147037), and the peer says none of it changes R1.
    - juniper-recurrence#254 merged (`0acf0f1a`). It added `conf/conda_environment.yaml` and edited `AGENTS.md`, so recurrence `main` is now `0acf0f1a`.
    - R1's seven base files were re-checked against it, and all match.
    - A `JuniperRecurrence` env (Python 3.14.10) now exists, but nothing launches from it. Keep R1's validation on `JuniperCascor1`, the interpreter its evidence used.

## Remaining work, in order

1. **R1: re-derive each finding, then apply it** (`findings.txt` gives LOCATION, EVIDENCE and FIX).
   - **R1R-1 (MAJOR).** A block wider than F·d (the harness's `theta_multipliers`) raises `IndexError`.
     - Map columns with `(np.arange(w) % (F*d)) // d`, as `const_columns` in the harness does.
     - Skip the guard when the width is not a multiple of F·d.
     - `fixcheck/` holds a verified copy.
  - **R1R-5.** The scale must count only the input steps that reach the memory: `u[0 .. idx-1]` for each window's readout index (`_readout_index`), not padding or the final step. Test it with a padding sentinel.
  - **R1R-6.** Validate the mask: boolean, with shape (columns,). Otherwise raise `ValueError`.
  - **R1R-2.** At `ridge=0.0`, log that nothing is held, and document that `ridge=0.0` stays exposed.
  - **R1R-7/8/9/10/13** (documentation numbers and wording):
    - rounding passes 1e-8 at d 17, and decisions diverge from d 19;
    - 22 constant columns escape at d 18;
    - recount "all but 20 of 2,011";
    - 6.4e-12 to 2.1e-9 is absolute (2.2e-13 to 7.3e-11 relative);
    - the threshold is a robustness rule, not a rounding detector;
    - add theta 42, and explain theta 21: one fold loses its abstention, −0.0057 to −10.79;
    - say "from 0.5.0", not "any version".
  - **R1R-11.** Decide whether to log a WARNING when d ≥ 19.
  - **R1R-12 and R1R-14 (NITs).** Decide between `inspect.unwrap` and a documentation note.
  - **R1R-3.** Add the five tests in `proposed_tests/test_proposed_245.py`, one of them for the MLP.
  - **R1R-4.** Fix `tmp/r1-work/r1_mutants.py`: copy the workflow directory a test reads, and require that the unmutated copy PASSES. Then re-run it on the final tests.
  - Re-run: the suite, app and bench; pre-commit (`tmp/r1r2/precommit_in_scratch_repo.bash`); the pinned ruff on the tests; the CodeQL prescreen; and the slow path (about 20 min on 8 workers).
  - R1R-1, R1R-5 and R1R-6 change code, so run a narrower second review.
  - **Land.**
    - Blob-check the base: `python3 tmp/r2-review/check_base_blobs.py pcalnon/juniper-recurrence main tmp/r1r2/r2 <paths>`.
    - Open the PR by adapting `tmp/r2-review/open_r2_pr.bash`. Add `tests/test_readouts_mlp.py` if the MLP test goes there.
    - Merge: `python3 -u util/safe_merge.py --pr N --repo juniper-recurrence --merge-method squash --execute`, then read the `MERGED` line.
2. **Releases: ask the Overtoad, with AskUserQuestion, once R1 lands.**
   - Recommend **juniper-recurrence-model 0.7.0**. R1 adds an optional `constant_columns` keyword to the public `Readout` / `LinearReadout` / `RFFReadout` `fit`, which makes it MINOR under the Overtoad's SemVer ruling (memory `feedback_semver_beats_consumer_cap`).
   - Order:
     - (a) widen the app's ceiling to `<0.8.0` (`juniper-recurrence/pyproject.toml` lines 75, 113 and 143);
     - (b) the Release, with its version-bump PR (`_version.py`, the CHANGELOG heading, the root `AGENTS.md` table);
     - (c) after PyPI: #252 (floor `>=0.7.0`, the app text, re-lock `requirements.lock`, pinned at 0.6.0 today), then an app release;
     - harcot#31 when harcot's stack moves.
3. **R3 (#247)**, from the predecessor's item 3:
   - The readout step never sees its own observation: DC delay theta + 0.5 against theta − 0.5 under equation (4).
   - The drive timing is UNDOCUMENTED-DEVIATION (the `lmu_varstep.py` docstring, lines 14 to 17).
   - An interior zero gap drops the preceding observation.
   - `time_unit` is "steps" (#250).
   - On calendar time, an observation before a 3-day gap weighs 2.8 to 3.5 times a weekday one.
   - It touches the model, the app schema and juniper-ml's runner allowlist (`util/experiments/run_experiment.py`).
4. **R4 (juniper-data#560)**:
   - cite #562 and #563 (R4 fixes neither);
   - cite L3's unexplained-state fractions (prices and market cap 0.11; 52-week levels, shares and cost basis ≤ 0.013; volume 0.60; `days_since_report` 0.84; dividend 0.996).

## Key context

- **Interpreter.** `/opt/miniforge3/envs/JuniperCascor1/bin/python -B` with `PYTHONDONTWRITEBYTECODE=1`.
  - That interpreter has the PRIMARY recurrence checkout's model installed editable. Run from the tree's package directory, or put the tree first on `PYTHONPATH`, and print `__file__`.
  - App suite: from `juniper-recurrence/`, with `PYTHONPATH=../juniper-recurrence-model`.
- **Harness.**
  - Copy: `tmp/r1-work/2026-12-01_lmu_equities_harness.py`, with the registry `tmp/r1-work/datasets.json` (all 36 files exist).
  - Loading it with importlib: set `sys.modules["harness"]` before `exec_module`, because its dataclasses need it.
  - Its slow path is `H._worker({..., "slow": True})`.
- **Lint.**
  - The ruff hook covers package code only. Lint the tests with the pinned ruff, `~/.cache/pre-commit/repoy_fsf0cn/py_env-python3/bin/ruff` (0.15.18).
  - The CodeQL prescreen flags a class attribute in a class nested inside a test function. Use module-level helpers.
- **Landing.**
  - No local `git commit`, and never `--no-gpg-sign`.
  - This worktree's guard: one plain git command per call. Put compound git in scripts (`tmp/r2-review/extract_from_main.bash`).
- **Rules.** Never write under `/tmp`. Never print an environ.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy
gh pr view 251 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '.state, .mergeCommit.oid'   # MERGED 177f33e4...
gh pr view 2783 --repo pcalnon/juniper-ml --json state --jq .state                                        # MERGED
gh api repos/pcalnon/juniper-recurrence/commits/main --jq .sha      # 0acf0f1a... (#254) or later: re-blob-check R1's base
gh issue view 245 --repo pcalnon/juniper-recurrence --json state --jq .state                              # OPEN
command grep -c '^ID: R1R-' tmp/r1-review/independent/findings.txt                                                # 14
(cd tmp/r1r2/r1b/juniper-recurrence-model && PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B -m pytest -q -p no:cacheprovider -o addopts="-p no:dash -p no:playwright" 2>&1 | tail -1)   # 245 passed
```
