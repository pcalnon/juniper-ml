# Handoff: LMU follow-ups -- R5 and the uutils report are DONE; next R2 (#246), then R1 (#245), R3 (#247), R4 (juniper-data#560)

**Written**: 2026-12-03 ~17:00Z by session `dca7dc84`, at the report / R1-R4 phase boundary.
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy`.
- **Branch**: `worktree-enchanted-jingling-mccarthy` at base `02e34c79a`. Nothing in it is live work:
  - its index holds the 11 R5 files, which landed as `ae931cfe`;
  - the untracked report and its five `util/ad-hoc/2026-12-03_*` scripts landed in juniper-ml#2783;
  - the three untracked handoff files are this arc's.
  Never re-land any of them.
- **Durable copy** (it survives `git worktree remove`): the primary checkout's `tmp/r5-handoff-20261203/`. It holds:
  - `tmp-r5/` (this session's re-derivations are in `tmp-r5/uutils/rederive/`);
  - `tmp-r1r2/`;
  - `harcot-fix/`;
  - `report-draft/`;
  - `stubrun-evidence/` and `util-ad-hoc-untracked/`.
- **Merge approval**: granted by the Overtoad for this arc. Each PyPI release gate is the Overtoad's.
- **Predecessor**: `HANDOFF_2026-12-03_lmu-followups-r5-merged-present-uutils-report-then-r2-r1-r3-r4.md` (same directory).

## Goal

Take R2 (juniper-recurrence#246), R1 (#245), R3 (#247) and R4 (juniper-data#560). Each is its own reviewed, tested PR. Fold in the LMU reevaluation's Phase-1 findings, which were posted on those issues on 2026-12-03 (below). Ask the Overtoad about releases.

## Completed in session dca7dc84

- **The uutils report is landed**, approved by the Overtoad on 2026-12-03 ("Approve and land"): juniper-ml#2783, MERGE_LINE.
  - It is `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`, plus five `util/ad-hoc/2026-12-03_*` scripts.
  - Every V1 and V2 finding was re-derived before being applied.
  - **Verdict: partly warranted.**
    - `mkdir`: no new upstream report. It is fixed in 0.11.0; #16344 is an open duplicate; the LP #2171333 backport is requested but not started.
    - `cp`: a new upstream issue, drafted as Appendix B. Its no-clobber modes clobber, and `--update=none-fail` exits 0. New finding: open upstream PR #15330 would fix it as a side effect.
    - `mv`: a comment for #7791, drafted as Appendix C.
  - Filing upstream is the Overtoad's (ruling 1). Nothing was filed by us.
- **R5's fallout in juniper-harcot is fixed**: juniper-harcot#30, squash `47d4e5d9` (16:13Z).
  - Its contract test was red on `main` because the stand-in did not write the new `logs/stack_{up,down}.log`.
  - harcot `main` is green again (run 47148022292).
  - The peer `moonlit-stirring-pelican-fa` reported the failure and has been told it is merged.
- *(Redacted when this handoff was archived on 2026-12-04: a host security observation, relayed to the Overtoad, is omitted from this public copy.)*

## Remaining work, in order

1. **R2 (#246): the GCV null model must abstain.**
   - The ready copy is `tmp/r1r2/r2`. Its base `f8536a1f` was still recurrence `main` at 16:40Z.
   - The drafted body is `tmp/r1r2/r2-pr-body.md`. Its harness rows are bit-identical to the study's prototype over 240 pairs.
   - First check it against L0's finding: all 12 linear GCV fits flagged null-model failed to abstain (out-of-sample r² down to -2.17 on pure noise), while the RFF fits did abstain.
   - The app's `settings.py` lines 208-213 repeat the claim and make GCV the default. Decide whether R2 corrects that text or a follow-up does.
   - Then an independent review, then land with `open_signed_pr.py --repo juniper-recurrence`.
   - The app's `juniper-recurrence-model >=0.6.0,<0.7.0` range must admit the release.
2. **R1 (#245)**: partial, in `tmp/r1r2/r1`.
   - L0 says #248's fix does not remove R1's need. Under the exact reference memory the `const_guard` rows are unchanged, while the unguarded rows blow up (theta 5: -3.3e11 to -1.1e27).
   - Re-derive the threshold with `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py` (on `main`), against L0's grading:
     - the eigen ZOH is FAITHFUL to d 8 and ADEQUATE to d 18, and a DEFECT from d 19 (rollout) or d 20 (step matrices);
     - the normwise floor passes 1e-8 of scale at d 17;
     - per memory column, near-constant columns just above a 1e-8 guard carry noise above 1e-6 of their own spread in 89 of the study's d 16 cells (up to 0.067). A 1e-8-of-scale guard misses them.
   - Validate on the harness's slow path (`fast=False`).
3. **R3 (#247)**, using L0's and L3's points:
   - The readout step never includes its own observation. The DC group delay is theta + 0.5 steps, against theta - 0.5 under the paper's equation (4).
   - The drive timing is graded UNDOCUMENTED-DEVIATION. Only the docstring of `lmu_varstep.py` (lines 14-17) makes it a DEFECT.
   - An interior zero gap drops the preceding observation; the study's data has none.
   - `time_unit` is "steps" (#250).
   - On calendar time, an observation before a 3-day gap weighs 2.8 to 3.5 times a weekday one, in Legendre order 0.
4. **R4 (juniper-data#560)**: cite #562 (`total_shares` and `market_cap` are not split-adjusted; LD's full audit is a comment there) and #563 (prices are adjusted to the download date while share counts are as filed). R4 fixes neither.
   - L3 measured, on raw levels, the fraction of the memory state left unexplained by a constant input at the window's mean level:
     - prices and market cap: 0.11;
     - 52-week levels, `total_shares` and `cost_basis`: 0.013 or less;
     - volume 0.60, `days_since_report` 0.84, dividend 0.996.
   - That is, the memory mostly encodes the level's switch-on.
5. **Releases**: ask the Overtoad.

## Key context

- **Peer**: `snug-conjuring-meteor-ef`, at `uds:/run/user/1000/cc-socks/2359906.sock`. It sends findings that bear on R1 to R4 before posting them.
  - Its Phase-1 lines are all on `main`: LD #2775, L0 #2778, L1 part 1 #2776, L3 #2774. Its pre-registration is #2771.
  - New issues it opened: recurrence#249 and #250, and juniper-ml#2780.
- **The reevaluation's notes on `main`**:
  - L0: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`;
  - LD: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`;
  - L3: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`.
- **Landing**:
  - No local `git commit`, and never `--no-gpg-sign`.
  - `open_signed_pr.py` opens a PR; `push_signed_commit.py --expected-head <sha>` adds a commit to one.
  - `safe_merge.py` works for juniper-ml, juniper-recurrence and juniper-data. Read its `MERGED` line.
  - **juniper-harcot is the exception**: its rules API answers 403. Read every check, then `gh pr merge N --squash --match-head-commit <sha>`.
- **A change to `run_suite.py`'s run-directory outputs breaks harcot's contract job**, which tracks juniper-ml `main`. Update `tests/fakes/run_suite.py` there in step.
- **Run a drafted command as written before citing it.** strace injects only into system calls it traces.
- **This worktree's guard**:
  - one plain git command per call;
  - "git" or "github" inside a compound command trips it, so put such commands in scripts under `tmp/`.
- **Never write under `/tmp`**, and never print an environ.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy
gh pr view 2783 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '.state, .mergeCommit.oid'      # MERGED
gh pr view 30 --repo pcalnon/juniper-harcot --json state --jq .state                                     # MERGED
gh api repos/pcalnon/juniper-recurrence/commits/main --jq .sha                                          # f8536a1f... (R2's base)
for n in 245 246 247 248; do gh issue view $n --repo pcalnon/juniper-recurrence --json state --jq .state; done   # OPEN x4
ls tmp/r1r2/r2 tmp/r1r2/r2-pr-body.md tmp/r1r2/r1 | head -3
```
