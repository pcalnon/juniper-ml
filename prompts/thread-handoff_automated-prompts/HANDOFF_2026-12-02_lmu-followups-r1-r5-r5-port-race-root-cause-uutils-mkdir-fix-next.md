# Handoff: LMU study follow-ups R1-R5 -- R5 (port race) root cause found (uutils mkdir is not exclusive); fix next

**Written**: 2026-12-02 (UTC) by session `e7ac04f4`, worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel` (branch
`worktree-streamed-gathering-pretzel` at `8da31214`, nothing committed; its files are on main or archived, see
"Key context"). **Merge approval**: granted by the Overtoad for this work arc (2026-12-02 prompt).
**Predecessor arc** (closed): the LMU x equities skill study, juniper-ml#2751 (merged 2026-12-02, squash `8213b72d`);
its handoffs `HANDOFF_2026-12-01_lmu-equities-skill-study-validation-and-landing-next.md` and
`HANDOFF_2026-12-02_lmu-equities-skill-study-round1-corrections-and-landing.md` (same directory).

## Goal

Work through the study's five follow-ups, R5 first, each as its own reviewed, tested change:

| R | Issue | What |
|---|---|---|
| R5 | juniper-ml#2752 | `util/experiment_stack.bash --up` hands one port to concurrent launchers; a teardown then kills its neighbours |
| R2 | juniper-recurrence#246 | when GCV selects the null model, return the intercept-only fit (the docstring's promise) |
| R1 | juniper-recurrence#245 | treat a memory column as constant when its train std is ~1e-8 of its feature's input scale |
| R3 | juniper-recurrence#247 | opt-in input alignment so the readout sees the window's last observation (model + app schema + juniper-ml runner allowlist) |
| R4 | juniper-data#560 | `equities_seq`: an opt-in scale-free feature set (log returns, log high/low range) |

Suggested order after R5: R2, R1 (both in `juniper-recurrence-model`, small, defect fixes), then R3, then R4. Each
changes a published package: a PR per repo, tests first, then a release whose PyPI gate the Overtoad approves.

## Completed so far (R5 investigation, this thread)

1. **The race is in the lock primitive, not the allocator's logic.** `allocate_port` (`util/experiment_stack.bash`
   lines 453-490 on main `660e8742`) takes `${LOCK_ROOT}/<port>.lock` with `mkdir` as an atomic test-and-set, then
   probes `ss`. On this host `/usr/bin/mkdir` is **uutils coreutils 0.10.0** (Ubuntu 26.04.1), and it is **not
   exclusive under concurrency**:
   - 8 concurrent `mkdir X` had several winners in 14-16 of 20 rounds;
   - `/usr/bin/gnumkdir` (GNU 9.7): 0 of 20;
   - a sequential second `mkdir X` still fails correctly.
2. **Reproduced against the real code**: `util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash` extracts
   `port_in_use` + `allocate_port` verbatim and releases N allocators at once. 8 allocators -> 3 lockdirs; 5 got the
   same port (exit 1 = RACE).
3. **The study's evidence matches it exactly.** The four same-second C1 cells
   (`~/.local/state/juniper-experiments/20261202T013550Z-{36c5,bbce,6ce6,45ac}/logs/juniper-data.log`) were all given
   8110:
   - two juniper-data processes logged "Uvicorn running on 127.0.0.1:8110" at once (so a `SO_REUSEPORT`-style bind
     somewhere; check `juniper-service-core`'s server);
   - two died with `[Errno 98] address already in use`;
   - every `ports.json` says `"data": 8110` with its own `data_url`.
4. **Second defect, same issue**: `stop_service` (`util/experiment_stack.bash`) kills the run's pidfile pid, then
   ALSO kills whatever listens on the run's recorded port (`port_listener_pid`, verified with an EMPTY cmdline). Once
   two runs share a port, the first teardown kills the other's live service. This is the "torn down early" in G.3.
5. **Observability gap**: `util/experiments/run_suite.py` `execute_cell` runs `--up` / `--down` with
   `capture_output=True` and keeps the output only on failure. No allocation line ("allocated juniper-data port")
   survives anywhere; the logs above were the only witnesses.
6. Unchanged since the study: `git diff 8da31214 origin/main` is empty for `util/experiment_stack.bash`,
   `util/experiments/run_suite.py`, `util/experiments/run_experiment.py`. The lock root
   `/run/user/1000/juniper-experiments` is shared by every cell (no per-cell override in `run_suite`) and was empty.
7. Sweep: in juniper-ml `util/` and `scripts/`, only `util/experiment_stack.bash` takes `mkdir` locks; the sibling
   repos' `util/` and `scripts/` show none by the `.lock`/`lockdir` pattern (`util/isolated_stack.bash` uses
   `mkdir -p` only).

## Remaining work, R5 (in order)

1. **Comment on juniper-ml#2752** with the root cause. Its proposal ("claim the port under the lockdir before probing")
   is already what the code does.
2. **Fix the lock primitive** without trusting any coreutils binary.
   - Candidates:
     - `python3 -c 'import os,sys; os.mkdir(sys.argv[1])'` (a syscall, keeps the dir format that `--down`'s `rmdir`,
       `--status` and the tests expect);
     - bash `set -o noclobber; : > file` (O_EXCL, no binary, but a format change);
     - `flock` (util-linux, holds only while a process keeps the fd, and macOS -- the turing host -- lacks it).
   - Do not hard-code `gnumkdir`: turing has none.
   - Decide, then apply to `allocate_port` (keep the dry-run path read-only).
3. **Fix `stop_service`'s fallback**: kill a port's listener only when it is provably this run's (its cmdline or
   `/proc/<pid>/cwd` names this run's `RUN_DIR`, or the pidfile kill failed and the listener matches the recorded
   cmdline). Never kill a foreign listener; log it instead.
4. **Keep the evidence**: have `run_suite.execute_cell` write `--up` / `--down` stdout+stderr into the run dir
   (e.g. `logs/stack_up.log`, `logs/stack_down.log`), always.
5. **Tests** (`tests/test_experiment_stack_script.py`, `tests/test_run_suite.py`):
   - GitHub runners have GNU `mkdir`, so CI cannot see the race unless the test injects it: put a non-exclusive
     `mkdir` shim (succeeds when the dir exists) first on PATH and prove the new primitive still yields distinct
     ports for N concurrent allocators;
   - a two-runs-one-port teardown test for `stop_service`;
   - the run_suite log capture.

   Mind the memory trap: a dev box is host-advantaged *or* host-disadvantaged; reproduce the constraint.
6. After merge, re-run the repro script (expect exit 0). Then **ask the Overtoad** whether to report the uutils
   race upstream (uutils/coreutils; an outward-facing action, not ours to take unasked), and whether any other
   repo or host script needs the same sweep (turing: macOS `mkdir` is BSD).

## Key context

- **Landing**:
  - never `git commit` (YubiKey signing hangs); use `util/open_signed_pr.py`, then `util/push_signed_commit.py
    --expected-head <full sha>` for follow-up commits;
  - merge with `python3 -u util/safe_merge.py --pr N --repo <repo> --merge-method squash --execute` and read its
    `MERGED` line.
  - **Run the CodeQL prescreen on EVERY `.py` a PR adds** (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`).
    #2751 drew 155 alerts in archived scripts it never screened; you ruled to dismiss them (2 false positive, 153
    used in tests), and 11 review threads then needed `resolveReviewThread`.
- **Gates for new scripts**:
  - G5: no `/home/pcalnon` literal; use `$HOME` / `Path.home()`;
  - G-TMP: no `/tmp`;
  - pre-commit via `/opt/miniforge3/bin/pre-commit run --files ...`.
- **Worktree guard** (isolated sessions): it refuses any command naming git inside loops or assignments, `gh api
  .../git/...` inside `$(...)`, and git aimed at another checkout. Run one plain git command per call, or a script.
- **Do not run recurrence suites in parallel** until R5 lands (`mode: sequential`). Never run the orphan reaper or
  `KILL_WORKERS`.
- **R2 / R1 anchors**: `juniper-recurrence/juniper-recurrence-model/juniper_recurrence_model/readouts.py`:
  - `_standardize_fit` at line 127 (R1: it replaces a std only when exactly 0);
  - `_gcv_select` at line 153;
  - `null_model` at lines 200-201 (R2: it still returns the lambda=1000 fit).

  The tested reference implementations are the study harness's prototypes `const_guard` and `null_abstain`
  (`util/ad-hoc/2026-12-01_lmu_equities_harness.py`; numbers in note E.1 and H.2,
  `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`). juniper-recurrence has no conda env;
  the study used `JuniperCascor1`.
- **Closed-arc residue**:
  - both study worktrees (`mossy-swimming-beaver`, `streamed-gathering-pretzel`) are archived to
    `juniper-ml/tmp/worktree-cleanup-2026-12-02-lmu-equities/` (README there; nothing exists only in them);
  - their removal is the Overtoad's `git worktree remove --force` (commands in that README);
  - the binary archive stays at `Juniper/backups/2026-12-01_lmu-equities-skill-study/` (a second copy: owner).
- **Memory**: `reference_uutils_mkdir_not_exclusive.md` and `reference_experiment_stack_same_second_port_race.md`.

## Verify the starting state

```bash
cd <your new juniper-ml worktree>       # fresh from origin/main
git log -1 --oneline origin/main         # at or after the PR that landed this handoff
/usr/bin/mkdir --version | head -1       # uutils coreutils 0.10.0 (the defect's precondition)
bash util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash 8 18110 18139; echo "exit=$?"   # exit 1 = RACE, before the fix
sed -n '453,490p' util/experiment_stack.bash   # allocate_port, unchanged
gh issue view 2752 --repo pcalnon/juniper-ml --json state --jq .state   # OPEN
```

Git status at handoff: this handoff, the repro script and
`util/ad-hoc/2026-12-02_lmu_equities_worktree_closeout_check.py` land on main together in one small PR, opened from
this thread. Nothing else is uncommitted that is not on main or in the archive above.
