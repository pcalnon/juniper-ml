# Handoff: LMU follow-ups R1-R5 -- R5 (juniper-ml#2752) fix staged, review round 2 nearly done; land it, present the uutils report, then R2, R1, R3, R4

**Written**: 2026-12-03 (UTC) by session `89d7dff2`.
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy`.
- **Branch**: `worktree-enchanted-jingling-mccarthy`, at base `02e34c79a`.
- **State**: the R5 fix is staged, nothing is committed, and three new ad-hoc scripts are untracked.
- **Durable copy** of every scratch file named below: the primary checkout's
  `tmp/r5-handoff-20261203/`, holding `tmp-r5/`, `tmp-r1r2/` and `util-ad-hoc-untracked/`. It survives
  `git worktree remove`, which would delete this worktree's `tmp/`.
- **Merge approval**: granted by the Overtoad for this work arc (2026-12-02 prompt).
- **Predecessor**: `HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md` (same
  directory).

## Goal

Finish R5:
- land the juniper-ml#2752 fix;
- present the validated uutils report to the Overtoad;
- finish the two residue rulings.

Then take R2 (juniper-recurrence#246), R1 (#245), R3 (#247) and R4 (juniper-data#560), each as its own reviewed,
tested PR. Each release's PyPI gate is the Overtoad's to approve.

## Owner rulings, 2026-12-03 (verbatim)

1. "generate a final, validated report for the uutils mkdir race issue and present it to me for approval. once i
   approve, if upstream submission is waranted, i'll take care of reporting the issue."
2. "yes, sweep all active repos for this bug."
3. "the leaked process should be evaluated to determine its status. the process can be killed if it is stalled,
   stuck, not performing work, and/or not referenced by any other process including its parent process and any
   potential child processes."
4. "the test's stray directory should be removed, once we have verified that it is no longer used, needed, or
   referenced."

## Completed so far

- **R5 fix staged**, in nine files:
  - `util/experiment_stack.bash`:
    - `create_lockdir` takes each lock with `os.mkdir` and writes an owner file; `release_lockdir` frees only the
      run's own lock or an ownerless one.
    - `pid_is_this_runs` gates recording, the pidfile kill, the port fallback (which now covers every listener) and
      relays; relays launch from `RUN_DIR`.
    - Teardown writes `not_stopped` to `teardown.json` and exits 1, except for a reused pid; run ids are validated.
  - `util/experiments/run_suite.py`: keeps the `--up`/`--down` transcripts in `stack_{up,down}.log`.
  - `tests/test_experiment_stack_script.py` (163 OK) and `tests/test_run_suite.py` (219 OK).
  - `util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash`.
  - `util/ad-hoc/2026-12-03_r5_port_race_mutation_check.py`: 47 of 47 mutants killed.
  - `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `CHANGELOG.md`.
- **Repro**: the final launcher exits 0 at N = 8, 16 and 30. Main's launcher races.
- **Review**:
  - Round 1 (three reviewers) ran on the first version.
  - Round 2 lanes B (claims) and C (tests) are done and applied. B's fixes are in `tmp/r5/round2_fixes_B.py` and
    `round2_fixes_B_drafts.py`; C's 11 validated tests and the C2-12/13/18 fixes are in `tmp/r5/round2_fixes_C.py`.
  - **Lane A (code) finished after this handoff was first written.** It found 1 BLOCKER, 3 MAJOR, 7 MINOR and 1
    NIT; none is applied yet. Its findings and probes are in `tmp/r5/round2/A-code/` (`findings.txt`), with a
    durable copy. Step 1 below triages them.
- **Drafts**: `tmp/r5/pr-body.md`, `tmp/r5/commit-body.md`, and `tmp/r5/issue-2752-correction.md` (PR_NUMBER is a
  placeholder).
- **Ruling 3 done.** pid 3105487 was idle, had no TCP socket and nothing referenced it. It was stopped at
  2026-12-03T05:34:37Z with SIGTERM and exited cleanly within 1 s. Evidence: `tmp/r5/cleanup/pid-3105487-stopped.txt`.
  - Why it logged "Uvicorn running" with no socket: uvloop 0.22.1 swallows a `listen()` EADDRINUSE that follows a
    successful `bind()` (`tmp/r5/round2/B-claims/uvloop_probe.py`).
- **Ruling 2 done.** The sweep covered 14 repos (not archived, pushed within 90 days) with
  `util/ad-hoc/2026-12-03_mkdir_lock_sweep.py` (untracked); output in `tmp/r5/sweep/sweep-20261203T050327Z.json`.
  - Only `util/experiment_stack.bash` uses `mkdir` as a lock, and this fix covers it.
  - Two retained one-off scripts guard a fresh, timestamped directory the same way:
    `util/ad-hoc/2026-11-26_publish_port_{check_pr_head,verify_all_mains}.bash`. The recommendation is to leave them.
  - An independent census (V1) agrees.
- **Report draft**: `tmp/r5/uutils/uutils-mkdir-race-report.md`, validated by two lanes. Their findings are not yet
  applied: `tmp/r5/uutils/review/V1-facts/findings.txt` and `.../V2-conclusions/findings.txt`.
- **Peer arc** "LMU Recurrence Model Equities Skill Study Reevaluation" (worktree `snug-conjuring-meteor`) filed two
  issues:
  - juniper-recurrence#248: ZOH accuracy falls with `d`. **Corrected by the peer on 2026-12-03 (not yet re-derived
    here):** the eigen route's normwise relative window-end memory error crosses R1's ~1e-8 threshold at **d = 17**
    (3e-8), not d >= 24.
    - At the default d = 16 it is 4e-9, within about 2.5x of the threshold.
    - Other values: d14 3e-10, d15 3-5e-9, d18 7e-8, d19 4e-7, d20 1e-6, d21 1e-5, d22 2e-5.
    - Method: the model's own `rollout_batch` against a scipy `expm` reference, with a price-like level input near
      150, 64-step weekday windows with holidays, and theta 44 and 91 (both agree).
    - Check, on main since juniper-ml#2758 (`85214129`): `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py`.
      It is read-only; its header says how to run it. Its output is
      `reports/2026-12-03_lmu-skill-reevaluation/evidence/crossing_d_check.out`.
    - The peer is adding these figures to #248.
  - juniper-data#562: `total_shares` is not split-adjusted. R4 cites it and does not fix it.

  The peer's plan is on main: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`
  (v0.4, juniper-ml#2758). Its Part 4.3 fences off every file this arc owns.

  The peer starts no stacks or suites until told R5 has merged. Its address is
  `uds:/run/user/1000/cc-socks/975922.sock`.

## Remaining work, in order

1. **Lane A.** Read `tmp/r5/round2/A-code/findings.txt` and re-derive each finding before acting (its probe scripts
   are beside it). For each fix, add a test and a mutant, then re-run both suites, the mutation check and the repro,
   and correct the counts in `CHANGELOG.md` and `tmp/r5/pr-body.md`.
   - **F1, BLOCKER.** A new lock has no owner file for under 1 ms, between `os.mkdir` and the owner write. A stale
     `--down`'s `release_lockdir` can take it for an older launcher's lock and delete it, so the port is handed out
     twice. Lane A's looping-releaser stress test deleted it 184 times in 200.
     - Fix options: create the lock with its owner already inside (build it as a temp dir, then rename it into place
       without replacing, using RENAME_NOREPLACE), or remove an ownerless lock only when it is older than a grace
       period.
     - Then reword every "releases only its own" / "(an older launcher's lock)" claim in the drafts, the docs, the
       CHANGELOG and the code comments.
   - **F2, MAJOR.** When two runs with different lock roots collide on a port, the losing server idles with no
     socket (uvloop), and teardown records it as stopped. So "the run-ownership rule is the backstop" is false.
     Lane A proposes a teardown sweep of this user's processes by run-scoped variable, which would also close the
     3105487 limitation. That is a scope increase: ask the Overtoad whether to do it here or as a follow-up issue,
     and either way correct the claim.
   - **F3, MAJOR.** `teardown.json`'s `ports_released` lists ports whose lock was left in place. Give
     `release_lockdir` distinct return codes, and list only the ports actually released.
   - **MINOR:**
     - F4: check the type of every removal target. Symlinked lockdirs, owner files or run ids are dangerous;
       `--down latest` with `latest` a symlink to a run writes into the real run.
     - F5: `create_lockdir`'s cleanup should unlink `owner` before `rmdir`.
     - F6: env values that are relative or contain `..`.
     - F7: relays have lost their pid-reuse guard; require `/proc/PID/exe` to be socat.
     - F8: a launcher from before this change that shares the lock root still races. Add it to Known limitations.
     - F9: `util/experiments/list_runs.py` ignores `not_stopped`, so `--prune` would delete a run dir that still
       holds a live process.
     - F10: `_keep_stack_log` writes through symlinks, and a `UnicodeEncodeError` escapes its `except OSError`.
   - **N1 (nit):** a CRLF owner file is read with the carriage return as part of the name.
   - Lane A's report says it followed "your instruction on removal targets", but session `89d7dff2` gave it no such
     instruction. Its writes stayed in its scratch dir; just be aware of it.
2. **Gates** on the nine files:
   - `/opt/miniforge3/bin/pre-commit run --files ...` (G-TMP included);
   - the CodeQL prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`), where two alerts on main's own lines
     are expected;
   - `juniper-check-doc-links ... --exclude tmp --cross-repo skip`;
   - `juniper-symbol-loss-check` and `juniper-docs-additions-check`, run on a local
     `git -c commit.gpgsign=false commit` probe followed by `git reset --soft HEAD~1`;
   - confirm origin/main has not moved under the nine files. As of 2026-12-03 it had moved by #2757 and #2758
     (`85214129`), neither of which touches them.
3. **Land**:
   - open the PR with `python3 util/open_signed_pr.py --repo juniper-ml --branch fix/2752-exclusive-port-locks --add
     <file>:<file> ...`, with `--title`, `--body-file tmp/r5/pr-body.md`, `--commit-body-file tmp/r5/commit-body.md`
     and `--message`;
   - watch CI;
   - merge with `python3 -u util/safe_merge.py --pr N --repo juniper-ml --merge-method squash --execute`, and read the
     `MERGED` line.
4. **After the merge**:
   - post `tmp/r5/issue-2752-correction.md` on #2752, with PR_NUMBER filled in;
   - re-run the repro from a checkout of main (expect exit 0);
   - message the peer session that R5 has merged.
5. **Ruling 4** (`~/.local/state/juniper-experiments/STUBRUN/`, holding one `manifest.json` written by main's
   unpatched `GrafanaBridgeToggleTest`):
   - after the merge, copy it to the durable directory;
   - re-run `util/ad-hoc/2026-12-03_r5_residue_evaluation.py dir <path>` to confirm nothing uses or names it;
   - then `rm -r` it.

   A checkout older than the merge recreates it whenever its `test_run_suite` runs.
6. **The uutils report**: apply V1 and V2.
   - Re-derive V2's cp/mv claim yourself: inject faults with strace into `/usr/lib/cargo/bin/coreutils/cp` and
     compare `/usr/bin/gnucp`; read main's `cp.rs`; search upstream.
   - The verdict becomes PARTIALLY:
     - **mkdir**: no new report. #13970 was fixed in 0.11.0, and #16344 is an open duplicate. LP #2171333 has a
       tested debdiff waiting for a sponsor since 2026-11-03, but no Resolute task and no upload. Its "Fix
       Committed" was set upstream.
     - **cp's no-clobber modes** (`-n`, `--update=none-fail`) are unreported upstream: draft a scrubbed issue.
     - **mv** has open issue #7791; propose adding the `--update=none-fail` exit-0 case to it.
   - Drop option 4 (`coreutils-from-gnu`): it removes `build-essential`.
   - Add the security angle: on 0.10.0, `mkdir -m 700` can accept another user's directory (a TOCTOU).
   - Fix the exposure statements: nothing is closed until the merge, and every 26.04 system, including GitHub's
     `ubuntu-latest` runners, is affected.
   - Present the report for approval. Once approved, land it as
     `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`, together with the three untracked
     `util/ad-hoc/2026-12-03_*` scripts, in a small PR.
7. **R2, then R1, R3 and R4**:
   - **R2**: the ready copy is `tmp/r1r2/r2` (base `f8536a1f`, still recurrence main). It needs independent review,
     then landing through `open_signed_pr.py --repo juniper-recurrence`. The app's `juniper-recurrence-model
     >=0.6.0,<0.7.0` range must admit the release.
   - **R1**: partial, in `tmp/r1r2/r1`. Re-check its design against #248 before choosing a threshold. A 1e-8
     relative guard sits below the eigen route's own error from d = 17 up, and within about 2.5x of it at the default
     d = 16. Re-derive that first with `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py` (on main). Then
     validate with the harness slow path (`fast=False`).
   - Then **R3**, then **R4** (cite #562).
   - Releases: ask the Overtoad.

## Key context

- **Landing**:
  - Never `git commit` for landing, and never `--no-gpg-sign`. Probe commits are local only and are reset.
  - The worktree guard allows one plain git command per call: no heredocs and no compound git. Write scripts into
    `tmp/` and run them.
- **Never write under `/tmp`.**
- **Never print an environ unfiltered**: they hold API tokens.
- *(Redacted when this handoff was archived on 2026-12-04: a host security observation, relayed to the Overtoad, is omitted from this public copy.)*
- **Pre-existing test hygiene** (lane C, outside R5):
  - `TestHealthGateLiveness` leaks 9 temp dirs per run;
  - `TestDoUpFailClosedTeardown` orphans up to 3 `sleep 60` processes.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy
git log -1 --oneline                         # 02e34c79a
git status --short                           # 9 staged (M/A) + 3 untracked util/ad-hoc/2026-12-03_* scripts
git diff --cached | sha256sum; sha256sum tmp/r5/r5-staged-final.patch   # equal until lane A's fixes are applied
ls tmp/r5/round2/A-code/                     # lane A output (findings.txt)
python3 -m unittest tests.test_experiment_stack_script 2>&1 | tail -1   # OK (163 tests)
python3 -m unittest tests.test_run_suite 2>&1 | tail -1                 # OK (219 tests)
gh issue view 2752 --repo pcalnon/juniper-ml --json state --jq .state  # OPEN until the PR merges
gh api repos/pcalnon/juniper-recurrence/commits/main --jq .sha          # f8536a1f... (R2's base)
```
