# LMU follow-ups residue: rec#253 item 3 landed (rec#271); owner rulings on ml#2763 and harcot#31; harcot#32 next

**Written**: 2026-12-13, from 20:40Z to 21:09Z (`date -u`), by the session in juniper-ml worktree
`peaceful-meandering-charm` (Claude Code session `41adecf7-9fc1-41c0-b6f2-87b46f7056db`). It started on
`HANDOFF_2026-12-13_lmu-followups-residue-oom-was-a-kill-helper-mutant-ml2947-ml2944-rec267-landed-rec253-next.md`
(juniper-ml#2955; "the predecessor" below). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`. **Merge approval** for this work arc was granted by the Overtoad.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-peaceful-meandering-charm/`, with a `SHA256SUMS`
  manifest that `sha256sum -c` passes. It holds:
  - `rec253/`: rec#271's texts, gate and suite logs, coverage, both mutation runs, the archived `main` trees, and
    PyPI's 0.7.0 / 0.8.0 wheels;
  - `rulings/2026-12-13_owner_rulings.md`: S-Q1 and S-Q2 below;
  - `validation/findings.txt`: this file's independent review;
  - `handoff_pr/`: this handoff PR's texts and logs.
- **Rulings.** The predecessor's R-Q1 to R-Q4 still hold. They are recorded by the session rustling-frolicking-wren
  in `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md`:
  - one PR per issue, smallest first, merged under this arc's approval;
  - **cutting any release waits for the Overtoad's word**;
  - leave ml#2831, ml#2945 and rec#248 alone;
  - R-Q3 covers harcot#32.

  Two new rulings came on 2026-12-13 (asked at 13:03Z, answered at 20:38Z; each is posted on its issue):
  - **S-Q1, ml#2763: per-run process groups.** Launch each service as its own process-group leader, and record the
    group id and the leader's start time at launch. Teardown then signals only recorded groups (`kill -- -PGID`),
    refusing ids `<= 1` and the launcher's own or ancestor groups. No `/proc` sweep.
  - **S-Q2, harcot#31: the wording is keyed on the model version.** Record the `juniper-recurrence-model` version
    per attempt and pick the verdict text from it. This session had recommended a version-neutral wording instead.

## Status

| Item | PR | State |
|---|---|---|
| rec#253 item 3 (1-D `y`, GCV path) | juniper-recurrence#271 | MERGED 2026-12-13 12:59:45Z (`801f1480a`), verified; rec#253 stays OPEN (items 1, 2) |
| harcot#32 `feature_set` | none | **next**; designed below, not coded |
| harcot#31 NULL_MODEL text | none | ruled (S-Q2); not started |
| #2954 follow-ups | none | not started |
| ml#2763 teardown | none | ruled (S-Q1); not started; the largest |
| Releases | none | **the Overtoad's**: model (#271), client MINOR (#270), app (#269's README) |

**juniper-recurrence#271.** `_gcv_select` in `juniper-recurrence-model/juniper_recurrence_model/readouts.py` now
selects a 1-D `y` as `y[:, None]` and returns a 1-D coefficient. Both GCV readouts then predict `(n,)`, bit-identical
to the 2-D fit's column on null and on grid-point selections.

- **The defect was wider than the issue said.** Since GCV arrived (`407cac6`, model 0.1.3), a 1-D grid-point
  selection broadcast to `(rank, rank)` and picked the wrong λ (0.00039 against 0.0065, linear). #251 (0.7.0) added
  the `IndexError`. PyPI's 0.7.0 and 0.8.0 wheels carry it: their `readouts.py` is the tags' (sha256 `a9cdd61a…`).
- **Verified.** Six new tests; 312 passed and 1 skipped; coverage 98.44%.
- **Mutation check.** `util/ad-hoc/2026-12-13_gcv_1d_y_mutation_check.py` is new and lands with this handoff's PR,
  as #271's description promised.
  - Results: the control passes; the negative control (`main` before the fix) and three mutants all fail.
  - The first run reused one copy across variants, so #271's description says more than that run did. The script now
    copies afresh for each variant, and its rerun on the merged `801f148` tree gave the same verdicts
    (`rec253/mutants_v2.log`).
- A comment on rec#253 records what landed.

## Remaining work

1. **harcot#32 (R-Q3).** Admit `feature_set`, pass it through, keep `'levels'` when it is omitted, and test both.
   - **Branch from harcot `origin/main` (`47d4e5d`).** The primary checkout sits one commit behind, at `5e25a28`.
   - **Where it goes.** `juniper_harcot/study.py`: `FIXED_KEYS` (`:64`), `_parse_fixed` (`:462`), `_parse_dataset` and
     the `Study` field. Under `dataset.fixed`, it is one value per study. A sweep axis is the alternative, which
     R-Q3 does not settle; it would change cell names.
   - **Values.** juniper-data's `EquitiesSeqParams.feature_set` is `Literal["levels", "log_return_range"]`.
     `log_return_range` with `normalize_features: true` gets a 400 (`juniper_data/generators/equities_seq/params.py`,
     `_validate_feature_set`), so refuse it at validation.
   - **Compiling.** `juniper_harcot/compile.py` `dataset_params` (`:85`) sends the key only when a study names it, as
     it does `normalize_features` (`tests/test_compile.py:123`).
   - **A silent result on today's stack.** The stack's juniper-data is **0.17.1** (`JuniperData` env), which ignores
     the key and serves the 15 level columns. In `collect.py`, when the resolved config requests a non-default
     `feature_set`, read the cell's stored `data/<dataset_id>.meta.json` and record a **problem** unless
     `meta.params.feature_set` matches. For `log_return_range`, `n_features` is 2. Upgrading the shared `JuniperData`
     env is the Overtoad's call, not this arc's.
   - **Plan note.** The plan goes into a Part C of
     `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md`, shaped like the Part C
     that harcot#30 added to `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-2-RUN-AND-STORE-PLAN.md`.
   - **Checks.** juniper-harcot's `AGENTS.md` sets them: mypy strict, 90% branch coverage, and contract tests that need
     the juniper-ml sibling.
   - **Merging.** `safe_merge.py` fails on harcot, because it has `allow_auto_merge=false` and its rulesets API
     answers 403. Run `gh pr checks <N> --repo pcalnon/juniper-harcot --watch`, read every check, then
     `gh pr merge <N> --squash --match-head-commit <sha>`.
2. **harcot#31 (S-Q2).** The verdict is `juniper_harcot/evaluate.py:330`; the legend is `juniper_harcot/report.py:81`.
   - **Where the version is.** Each stored cell's `logs/launch.log.txt` names it, in one of two forms: `ENV PREFLIGHT:
     pin ok: juniper-recurrence-model <v> satisfies …`, or on a mismatch `version pin: juniper-recurrence-model <v> is
     installed; …`. Under `--skip-env-preflight` the second form carries the prefix `WARNING: ENV PREFLIGHT SKIPPED —`.
   - **When it is unknown.** Only when neither line exists: the log is missing, the probe printed NOPACKAGING, NOAPP or
     NOREQ, or the probe failed. All 78 stored launch logs carry a line.
   - **A second, indirect record.** The stored manifest holds `git."juniper-recurrence".head_sha`.
   - **The trap.** The preflight reads `importlib.metadata`, so an editable install reports its install-time version.
     `JuniperCascor1` reports model 0.6.0, editable from the recurrence primary at `f8536a1`, which lacks #251.
     Fast-forward that primary and the stack runs #251 while every log still says 0.6.0. Do not move it while
     `JuniperCascor1` imports from it (ml#2831 names this risk). Going forward, record `__version__`, the source path,
     and its git HEAD and dirty state (juniper-ml's manifest).
   - **The wording.** Below 0.7.0, keep today's text. From 0.7.0: "the returned fit is the intercept-only model (the
     train mean)". When the version is unknown, use a text true for both.
   - **The ridge suffix.** From 0.7.0, a null-model selection still reports the best grid point as `ridge`
     (`readouts.py`), which is not the fit's penalty. The `" (ridge X)"` suffix (`evaluate.py:328`-`:330`) must not
     present it as one, and the GCV-at-edge next action's "(ridge 1000.0)" needs the same check.
   - **Tests pinning today's text.** `tests/test_evaluate.py:437`, `:438` and `:889`, and `tests/test_smoke_study.py:110`.
     The smoke study ran 0.6.0, so it keeps its text.
3. **#2954 follow-ups**, in one juniper-ml PR.
   - **Linux-only.** Mark `TestKillGroup` (`tests/test_experiment_stack_script.py:2977`) and
     `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` Linux-only. On BSD and macOS, `killpg` with a negative id
     may misbehave, and there is no `/proc` for the ancestor check. This is unverified on a Mac, and it matters for
     turing.
   - **The census.** `util/ad-hoc/2026-12-12_stack_test_leak_census.py` scans every process (`processes_with_env`,
     `:50`-`:77`) and SIGKILLs the matches (`:100`-`:117`), which is the forbidden shape, though guarded. This
     session chose **report-only**, a choice the predecessor delegated. Edit `main`'s copy (`77cd781f…`). The
     copies in the dead worktrees `rustling-frolicking-wren` (`a2a47626…`) and `zazzy-juggling-rivest`
     (`e35f9eea…`) lack the guard.
4. **ml#2763 (S-Q1)**, in `util/experiment_stack.bash`. First read
   `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`.
   - **How the legs launch today.** Data, cascor and recurrence run `nohup … &` with the `&` inside a `( cd …; … )`
     subshell (`:1095`, `:1198`, `:1288`). The parent sees no `$!`, and every server stays in the caller's group. The
     relay is `( cd … && exec nohup socat … ) … &` (`:1334`), where `$!` is the relay. The ruled option says "all
     four legs' launch lines", so the relay is included.
   - **F-6** (`:788`) forbids recording `$!`, because it once named the subshell. With
     `( cd X && exec setsid nohup … ) &`, `$!` is the server and the group id, provided `setsid` does not fork.
     util-linux forks only when the caller already leads a group. Prove this in the launcher.
   - **Helpers to reuse:** `proc_starttime` (`:684`), `pid_is_this_runs` (`:706`) and `kill_verified_pid` (`:853`).
     Port `group_kill_refusal` (`tests/process_cleanup.py`) to bash. Keep the pid path for run directories recorded
     before the change.
   - **S-Q1 breaks #2954's own cleanup.** `_run_own_group` (`tests/test_experiment_stack_script.py:2752`-`:2761`) and
     `tests/process_cleanup.py` (`:30`-`:35`) rely on the launcher calling no `setsid`.
     - The tests must clean up each recorded group through the pure refusal check.
     - Re-run the leak census before and after.
     - Keep the leader's pid in `<svc>.pid`: the reaper (`util/reap_pytest_orphans.bash:93`-`:94`, `:124`-`:130`)
       protects only `*.pid` pids.
     - Check `util/juniper_chop_all.bash` too.
   - **ml#2763's Acceptance section, under S-Q1.**
     - A test with a stand-in that holds no listener and was never recorded: teardown stops it, or lists it under
       `not_stopped` and exits 1.
     - Every check has a mutant in `util/ad-hoc/2026-12-03_r5_port_race_mutation_check.py` or a successor.
     - The cwd and other-uid sweep rules, and the `--down --all-mine` cost, are moot: there is no sweep. The
       recorded-group refusals replace them.
     - The `teardown.json` `services_stopped` change comes from its Proposed fix, and still applies.
   - **The sandbox. `unshare --user --pid --fork --mount-proc` fails on this host** ("cannot change root filesystem
     propagation: Permission denied", because `kernel.apparmor_restrict_unprivileged_userns = 1`). Dropping
     `--mount-proc` leaves the host's `/proc` visible.
     - `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-pid --unshare-user --die-with-parent` works: pid 2, with
       4 processes visible. Add `--bind` for the checkout and its `tmp/`.
     - Assert that `/proc` is private before anything signals.
     - This applies to local mutation and negative-control runs that can signal, not to CI's existing launcher tests.
     - If no sandbox works, run no signaling mutant, and ask the Overtoad.
     - A mutant of the `<= 1` refusal can produce `kill -- -1`.
5. **Releases (the Overtoad's).** PyPI serves app 0.9.0, model 0.8.0 and client 0.3.1. Waiting:
   - a model release carrying #271;
   - a client MINOR (0.4.0) carrying #270's `alignment`, with juniper-ml's `[recurrence]` cap
     `juniper-recurrence-client>=0.3.0,<0.4.0` (`pyproject.toml:111`) moving alongside;
   - an app release carrying #269's README.
6. **Worktrees.** This session removed its juniper-recurrence worktree after #271 merged, with every file byte-equal
   on `main`, and an unused, clean harcot worktree.
   - The rule stands: remove each later PR's `Juniper/worktrees/` worktree after its merge, and check its `tmp/`
     first.
   - The predecessor's `.claude/worktrees/drifting-munching-aurora` is still there (branch at `1740b5c1d`), and its
     `tmp/` holds `s-drifting/`. Check that `tmp/` against the retention rule before any removal.

## Key context

- **Do not resume the sessions `7de4beda…` or `407c9c78…`.**
  - Their worktrees, `rustling-frolicking-wren` and `zazzy-juggling-rivest`, stay defused, and removing them is the
    Overtoad's call.
  - The warning `README_SUPERSEDED_HAZARD.md` sits in
    `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/ml2947_uncommitted/`.
  - The lesson is the auto-memory `reference_kill_helper_mutant_killed_the_desktop.md`. This session corrected its
    sandbox line.
- **The rule #2954 enforces:**
  - a cleanup kills only what it made: a pid, or its own group;
  - refused values go only to a pure check;
  - a mutant that could widen a kill set runs only in a private PID namespace (see item 4);
  - mutate a copy;
  - set `PYTHONDONTWRITEBYTECODE=1`, and clear `__pycache__`.
- **The PR route.**
  - **Spelling:** `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py <dict> <file>`, where `<dict>` is
    `tmp/lmu-followups-20261204/s-rustling-wondering-treasure/codespell-2.4.1/dictionary_en-GB_to_en-US.txt`.
  - **Hooks:** `/opt/miniforge3/bin/pre-commit run --files`. It skips `prompts/` entirely, and black and mypy skip
    `util/ad-hoc/`.
  - **Before the gate:** for juniper-ml, `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py`; then
    `util/ad-hoc/2026-10-05_codeql_python_prescreen.py <paths>`.
  - **The gate:** run `util/ad-hoc/2026-11-30_pre_push_gate_payload.py` from the target checkout with the changes
    unstaged, then `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`.
  - **Landing:** `util/open_signed_pr.py`, a blob check, then `python3 -u util/safe_merge.py --pr N --repo R --execute`
    in the background (not on harcot: see item 1).
- **Gate findings that live on `main`.** Accept one only after `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py`,
  run on `main`'s copy, shows the same rule and hash. Re-take the line number, which moves. Known findings:
  - juniper-ml `CHANGELOG.md`: `juniper-b9-assignment:9804369ff5`;
  - juniper-ml `docs/REFERENCE.md`: `juniper-b9-assignment:b6121351f4` and `juniper-header-refusal:617fbd3a74`;
  - juniper-recurrence-client `client.py:210`: `juniper-env-credential:25b2316734`.
- **Closing keywords.** Never put a closing keyword before an issue number that should stay open; rec#271 wrote "item
  3 of #253". A cross-repo `Closes pcalnon/juniper-ml#N` does close the issue at merge.
- **An owner dialog blocks the session.** S-Q1 and S-Q2 sat open for 7.5 hours, so finish other work first.
- **Test environments.**
  - The recurrence model runs in `JuniperRecurrence`. The model is not installed there, so run from the package
    directory.
  - harcot runs in `JuniperHarcot`.

## Carried unchanged

These rows keep their homes in `HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md`
(juniper-ml#2950), in its section "The arc's open residue, each with its home":

- rec#248 (unowned), and rec#253's items 1 and 2;
- ml#2831 (the reevaluation arc's) and ml#2945 (the Overtoad's to assign);
- the P3-03 / P3-09 waiver row;
- the Overtoad's rows: the smokes at the next bring-up, removing the study arc's two worktrees, a second backup copy,
  and the upstream uutils reports.

The same file holds its "Related, and not this arc's" list and its warning to check 13 `.claude/worktrees/`
worktrees' `tmp/` before any removal. Its durable roots are all kept: `tmp/lmu-followups-20261204/`,
`tmp/r5-handoff-20261203/` and `tmp/worktree-cleanup-2026-12-02-lmu-equities/`.

At 12:48Z the reevaluation (`snug-conjuring-meteor`) and flood4 (`hidden-scribbling-toast`) sessions were live. Both
first prompts still call the 12-12 kills "the OOM killer".

## Validation

One independent lane reviewed the draft and filed 1 BLOCKER, 5 MAJOR, 12 MINOR and 8 NIT findings, plus 1 NOTE. Its
findings are in `validation/findings.txt` in the durable copy. This session re-ran the BLOCKER (the `unshare`
failure, and `bwrap` working) and MAJORs 1, 2 and 4 at source. It re-read the other facts it states: the
`pyproject.toml:111` cap, harcot's `allow_auto_merge=false`, the census hashes, H1212's section and PyPI's versions.
Every finding is applied above.

## Changed

- juniper-recurrence#271: `juniper-recurrence-model/juniper_recurrence_model/readouts.py`,
  `juniper-recurrence-model/tests/test_readouts.py` and `juniper-recurrence-model/CHANGELOG.md`.
- Comments: on juniper-recurrence#253 (what landed), and on juniper-ml#2763 and juniper-harcot#31 (the rulings).
- This handoff's PR: this file and `util/ad-hoc/2026-12-13_gcv_1d_y_mutation_check.py`, both new.
- The auto-memory: `reference_kill_helper_mutant_killed_the_desktop.md` (the sandbox line).
- Outside git: the durable copy.

## Verify the state

```bash
gh pr view 271 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid[0:9])"'   # MERGED 801f1480a
gh issue view 253 --repo pcalnon/juniper-recurrence --json state --jq .state                                              # OPEN
for i in 31 32; do gh issue view $i --repo pcalnon/juniper-harcot --json state --jq "\"harcot#$i \(.state)\""; done     # OPEN OPEN
gh issue view 2763 --repo pcalnon/juniper-ml --json state --jq .state                                                    # OPEN
(cd /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/lmu-followups-20261204/s-peaceful-meandering-charm && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
/opt/miniforge3/envs/JuniperData/bin/python -s -m pip show juniper-data | grep ^Version                                   # 0.17.1: no feature_set
/opt/miniforge3/envs/JuniperCascor1/bin/python -s -m pip show juniper-recurrence-model | grep -E '^(Version|Editable)'   # 0.6.0, editable
git -C /home/pcalnon/Development/python/Juniper/juniper-recurrence merge-base --is-ancestor 177f33e HEAD || echo "primary lacks #251"
git -C /home/pcalnon/Development/python/Juniper/juniper-harcot log -1 --format=%h origin/main                            # 47d4e5d
for w in rustling-frolicking-wren zazzy-juggling-rivest; do grep -c kill_by_env /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/$w/tests/process_cleanup.py; done   # 0 and 0
```

**Git**: worktree `peaceful-meandering-charm`, on branch `worktree-peaceful-meandering-charm` at `d57a7deaf`. Its two
new files land through this handoff's PR (GraphQL), so they stay uncommitted locally. Nothing is staged.
