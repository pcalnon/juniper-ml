# Handoff: LMU follow-ups R1-R5 -- R5 MERGED (juniper-ml#2764); present the uutils report, then R2, R1, R3, R4

**Written**: 2026-12-03 14:20Z by session `d9596d5f`, at the R5 / uutils phase boundary.
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy`.
- **Branch**: `worktree-enchanted-jingling-mccarthy` at base `02e34c79a`.
  - Its index still holds the 11 R5 files. They are **redundant**: they landed as `ae931cfe`, so never re-land them.
  - The untracked files this arc needs: three `util/ad-hoc/2026-12-03_*` scripts and two handoff files.
- **Durable copy** (it survives `git worktree remove`): the primary checkout's `tmp/r5-handoff-20261203/`. It holds
  `tmp-r5/` (refreshed 14:17Z; the sweep's tarballs and sources are excluded), `tmp-r1r2/`,
  `util-ad-hoc-untracked/` and `stubrun-evidence/`.
- **Merge approval**: granted by the Overtoad for this work arc. Each PyPI release gate is the Overtoad's.
- **Predecessor**: `HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md`
  (same directory). Its step 6 (the uutils report) and step 7 (R2, R1, R3, R4) carry over unchanged, except where
  noted below.

## Goal

Present the validated uutils `mkdir` report to the Overtoad for approval, and land it once approved. Then take R2
(juniper-recurrence#246), R1 (#245), R3 (#247) and R4 (juniper-data#560), each as its own reviewed, tested PR.

## Completed in session d9596d5f

- **R5 is landed.** juniper-ml#2764 squash-merged as `ae931cfe876943b042beed6ca5d5cab70ebd48e3`
  (2026-12-03T14:12:03Z), which closed #2752.
  - **Round-2 lane A's 12 findings were all re-derived.** Lane A's probes are in `tmp/r5/round2/A-code/`; the reruns
    against the final code are in `tmp/r5/r5f1/`.
  - **11 are fixed in #2764**, each with a test and a mutant.
    - F1: the lock is published whole, with `renameat2(RENAME_NOREPLACE)` of a staging dir that already holds the
      owner file.
    - F3: `ports_kept`.
    - F4: entity-type checks, and refusal of symlinked run ids.
    - F5: staging cleanup.
    - F6: env values must be absolute, with no `.` or `..` segments.
    - F7: relays record their start time.
    - F8: documented.
    - F9: `list_runs` gains the `not_stopped` state.
    - F10: `O_NOFOLLOW`, `backslashreplace`, mode 0600.
    - N1: a CR or padding in the owner file is trimmed.
  - **F2** went to the follow-up juniper-ml#2763, by the Overtoad's ruling (2026-12-03): "Follow-up issue". The claims
    about it are corrected in the docs.
  - **Measured on the final code**: tests 174 + 223 + 30 OK; mutants 69 of 69 killed (log
    `tmp/r5/mutation_check_round2_laneA.log`); the repro exits 0 at N = 8, 16 and 30, also from main's launcher at
    `ae931cfe`.
  - **CodeQL** caught two alerts the prescreen missed: `py/file-not-closed` and `py/overly-permissive-file`. They were
    fixed in the follow-up commit `0cc9eef4`, and both threads were resolved.
- **#2752's correction comment** is posted:
  `https://github.com/pcalnon/juniper-ml/issues/2752#issuecomment-7381058535`.
- **The peer session was told R5 has merged**, with this condition: every checkout that launches stacks must carry
  `ae931cfe` or later. The peer acknowledged. It is in Phase 1, doing in-process work only.
- **Ruling 4 is done.** `~/.local/state/juniper-experiments/STUBRUN/` was archived to `stubrun-evidence/`, evaluated
  (no users, no references), and removed at about 14:15Z. A checkout older than `ae931cfe` recreates it whenever its
  `test_run_suite` runs; one did so at 12:42Z today.
- **Rulings 2 and 3** were done by the predecessor session.

## Remaining work, in order

1. **The uutils report** (`tmp/r5/uutils/uutils-mkdir-race-report.md`). Apply V1
   (`tmp/r5/uutils/review/V1-facts/findings.txt`) and V2 (`.../V2-conclusions/findings.txt`). Both are unread by
   session d9596d5f, and each is long. Re-derive each finding before applying it.
   - **Re-derive V2's cp/mv claim yourself:**
     - inject faults with strace into `/usr/lib/cargo/bin/coreutils/cp`, comparing `/usr/bin/gnucp`;
     - read upstream main's `cp.rs`;
     - search upstream issues.
   - **The verdict becomes PARTIALLY:**
     - mkdir needs no new report. #13970 was fixed in 0.11.0, and #16344 is an open duplicate. LP #2171333 has a
       tested debdiff awaiting a sponsor since 2026-11-03, with no Resolute task and no upload. Its "Fix Committed"
       was set upstream.
     - cp's no-clobber modes (`-n`, `--update=none-fail`) are unreported upstream: draft a scrubbed issue.
     - mv has open issue #7791: propose adding the `--update=none-fail` exit-0 case to it.
   - **Other edits:**
     - Drop option 4 (`coreutils-from-gnu`), since it removes `build-essential`.
     - Add the security angle: on 0.10.0, `mkdir -m 700` can accept another user's directory (a TOCTOU).
   - **Correct section 6 for the merge:**
     - The fix is #2764 (`ae931cfe`), and it publishes the lock with `renameat2(RENAME_NOREPLACE)`, not `os.mkdir`.
     - Our exposure is closed only in checkouts that carry it.
     - Every 26.04 system is affected, GitHub's `ubuntu-latest` runners included.
   - **Present the report for approval**, quoting it in full or summarizing it.
   - **Once approved**, land `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md` together with the
     untracked `util/ad-hoc/2026-12-03_{mkdir_lock_sweep.py,r5_residue_evaluation.py,uutils_mkdir_race_reproducer.bash}`.
     Use one small PR through `util/open_signed_pr.py`; all four are new files, so whole-file upload is safe. Before
     opening it, run the gates: pre-commit (G-TMP included), the CodeQL prescreen on both `.py` files, and doc links.
   - **If the Overtoad approves an upstream submission**, he files it himself (ruling 1).
2. **R2**: the ready copy is `tmp/r1r2/r2`. Its base `f8536a1f` was still recurrence main at 14:18Z.
   - It needs independent review, then landing through `open_signed_pr.py --repo juniper-recurrence`.
   - The app's `juniper-recurrence-model >=0.6.0,<0.7.0` range must admit the release.
3. **R1**: partial, in `tmp/r1r2/r1`.
   - First re-derive #248's crossing with `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py` (on main). The
     eigen route's error is 3e-8 at d = 17 and 4e-9 at the default d = 16, against a 1e-8 relative guard.
   - Choose the threshold, then validate on the harness's slow path (`fast=False`).
4. **R3**, then **R4** (cite juniper-data#562, which R4 does not fix). Ask the Overtoad about releases.

## Key context

- **Peer**: session `snug-conjuring-meteor-ef`, at `uds:/run/user/1000/cc-socks/2359906.sock`. Its address changed from
  `...975922.sock`. It sends findings that bear on R1 to R4 before recording them. Its plan is v0.5 (juniper-ml#2761).
- **Landing**:
  - No local `git commit` (only GitHub-signed commits land), and never `--no-gpg-sign`. Probe commits are local
    only, and are reset.
  - The worktree guard allows one plain git command per call: no heredocs naming git, and no compound git. Write
    scripts into `tmp/` and run them.
  - `push_signed_commit.py --expected-head <sha>` adds a signed commit to an open PR. A follow-up commit only
    OUTDATES CodeQL threads: resolve each with `resolveReviewThread`.
  - `safe_merge.py` can die on a network timeout after arming the net. Re-run it, and read its `MERGED` line.
- **`git show <sha>:<path> > f`** on an unfetched sha fails misleadingly and leaves an empty `f`. Fetch first.
- **Never write under `/tmp`.** Never print an environ unfiltered: they hold tokens.
- *(Redacted when this handoff was archived on 2026-12-04: a host security observation, relayed to the Overtoad, is omitted from this public copy.)*

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy
gh pr view 2764 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '.state, .mergeCommit.oid'   # MERGED ae931cfe...
gh issue view 2752 --repo pcalnon/juniper-ml --json state --jq .state                                 # CLOSED
gh issue view 2763 --repo pcalnon/juniper-ml --json state --jq .state                                 # OPEN
git status --short          # 11 staged (redundant; landed as ae931cfe) + 3 untracked util/ad-hoc/2026-12-03_* + 2 handoffs
ls tmp/r5/uutils/review/V1-facts/findings.txt tmp/r5/uutils/review/V2-conclusions/findings.txt
gh api repos/pcalnon/juniper-recurrence/commits/main --jq .sha                                         # f8536a1f... (R2's base)
ls ~/.local/state/juniper-experiments/STUBRUN 2>&1 | head -1   # absent, unless a pre-fix checkout recreated it
```
