# LMU follow-ups residue: the "OOM restarts" were a test mutant; ml#2947, ml#2944 and rec#267 landed; rec#253 next

**Written**: 2026-12-13 between 11:40Z and 12:30Z (`date -u`) by the session in juniper-ml worktree
`drifting-munching-aurora` (Claude Code session `9d9de773-76b8-4f00-82fd-b4c0c31fddd5`). It started on
`HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md` (juniper-ml#2950; "the predecessor"
below means that file). Every `HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`. **Merge
approval** for this work arc was granted by the Overtoad.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-drifting-munching-aurora/`, with a `SHA256SUMS`
  manifest that `sha256sum -c` passes. It holds:
  - `s-drifting/`: each PR's texts, gate logs, census and mutation JSON, `safe_merge` logs, and `validation/`;
  - `evidence/`: the live mutant, zazzy's uncommitted draft, both ad-hoc scripts, and journal excerpts of both
    mass kills.
- **The rulings this arc works under** are the Overtoad's of 2026-12-12, recorded by the session
  rustling-frolicking-wren in `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md`:
  - **R-Q1**: work the residue, one PR per issue, smallest first (ml#2943, data#569, ml#2947, then ml#2944, rec#267,
    rec#253, ml#2763, harcot#31/#32), and merge under the arc's approval.
    - **Cutting any release waits for the Overtoad's word.**
    - Leave ml#2831 (the reevaluation arc's), ml#2945 (the Overtoad's to assign) and rec#248, which stays unowned by
      the Overtoad's ruling Q3 (recorded in
      `HANDOFF_2026-12-04_lmu-followups-r2-landed-r1-reviewed-apply-findings-then-releases-r3-r4.md`).
  - **R-Q2** ml#2944: drop the README line.
  - **R-Q3** harcot#32: admit `feature_set` and pass it through. An omitted one keeps `'levels'`. Test both.
  - **R-Q4** rec#253: item 3 only (the 1-D `y` crash, fixed as the fixed-ridge paths do). Items 1 and 2 stay open.

## The predecessors' unclean ends were not the OOM killer

Two sessions ran this arc on the predecessor, and both ended uncleanly. The Overtoad read it as "the OOM killer
causing a system restart". It was neither.

- **rustling-frolicking-wren** (transcript `7de4beda-95ce-470c-b3ab-a518d9399d78`) ran from 15:26Z to 15:57Z on
  2026-12-12. It landed ml#2943 and data#569, then drafted ml#2947.
- **zazzy-juggling-rivest** (`407c9c78-6db2-48dc-8a7c-57a28d53648e`) ran from 16:26Z to 16:33Z. It ported that draft.

Each died 1.5 s (rustling) and 0.7 s (zazzy) after starting a mutation loop on the draft's `kill_by_env(entry)` in
`tests/process_cleanup.py`. That helper SIGKILLs every process of the user whose environment holds `entry`.

- **The mechanism.** Mutant 2 replaced the malformed-entry guard with `if False:`, and `TestKillByEnv`'s refusal test
  then called `kill_by_env("")`. An `environ` file ends in a NUL, so its split always holds `b""`. The empty entry
  therefore matched every process the caller could signal, apart from itself. The user's systemd manager survived,
  which is why the kills were logged.
- **The journal.** `evidence/journal_2026-12-12_0957_mass_sigkill.txt` and
  `evidence/journal_2026-12-12_1033_mass_sigkill.txt` record the kills at 09:57:08 and 10:33:54 CST:
  - 48 and 46 user services logged `status=9/KILL`;
  - gdm logged `session closed for user pcalnon` both times.
- **The same kills ended other arcs' sessions.** These were in the worktrees `hidden-scribbling-toast` (transcript
  `fc3ca177…`) and `snug-conjuring-meteor` (`81b9126f…`, then `cc488944…`). Their successors may hold the same "OOM"
  belief.
- **Neither OOM killer acted.** The kernel log holds no OOM event in boots 0 and -1, since 2026-12-09. `systemd-oomd`
  logged only its own start and stop lines in either boot.
- **The one real restart came earlier.** The host has not rebooted since 07:03 CST on 2026-12-12. The boot before
  ended in an orderly logind reboot ("The system will reboot now!", 06:58:48 CST) before either session started. It is
  plausibly the restart the Overtoad remembers.
- **A live mutant was left behind.** The loop's `trap restore EXIT` died with everything else, so zazzy's
  `tests/process_cleanup.py` stayed mutant 2 (sha256 `4e3a9147…`).
  - This session saved it as `evidence/zazzy_process_cleanup_LIVE_MUTANT2_guard_disabled.py.txt` and restored the
    original (`e53cbc5f…`).
  - rustling's copy was already the original when this session read it. No transcript records who restored it.

## Status

| Item | PR | State |
|---|---|---|
| ml#2943 `default_ridge` docs | juniper-ml#2953 | MERGED 2026-12-12 16:01Z (`1740b5c1d`), by rustling's armed net after it died |
| data#569 `CODECOV_TOKEN` docs | juniper-data#570 | MERGED 2026-12-12 15:58Z (`569ec5486`), the same way |
| ml#2947 test hygiene | juniper-ml#2954 | MERGED 2026-12-13 11:46:50Z (`6e48d6f9f`); closed ml#2947 |
| ml#2944 app README `**Version**` | juniper-recurrence#269 | MERGED 2026-12-13 11:37:50Z (`1ed7fceeb`); closed ml#2944 |
| rec#267 client `alignment` | juniper-recurrence#270 | MERGED 2026-12-13 11:39:55Z (`7b96cc1e7`); closed rec#267 |
| rec#253 item 3 | none | **next** |
| ml#2763, harcot#31, harcot#32 | none | not started |

All five merge commits are GitHub-verified.

**juniper-ml#2954 (ml#2947).** `TestHealthGateLiveness` now removes its directories (`_tmpdir()`).
`TestDoUpFailClosedTeardown` runs the launcher as a process-group leader (`_run_own_group`,
`start_new_session=True`). A new `kill_group(pgid)` in `tests/process_cleanup.py` kills what is left of that group.

- Its one kill is `os.killpg`. Through the pure `group_kill_refusal`, it refuses an id `<= 1`, a non-int, and the group
  of this process or of any ancestor.
- The tests hand the dangerous ids only to that check. Of the refused values, `kill_group` itself is handed only
  `-4242`, which glibc's `killpg` rejects with EINVAL.
- The census `util/ad-hoc/2026-12-12_stack_test_leak_census.py` counted 9 directories and 3 `sleep 60` processes on
  `main`, and 0 and 0 with the fix.
- `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` kills 8 of 8 mutants. Each makes the cleanup do less, or
  weakens the pure check (M4 to M6), and each runs on a copy of `tests/` and `util/`.
- The whole file passes: 182 tests in 52 s.

**juniper-recurrence#269 (ml#2944).** The ruling said "README-only". The PR also added the app CHANGELOG's
`[Unreleased]` entry, by that repo's convention.

**juniper-recurrence#270 (rec#267).** `train()` and `crossval()` take
`alignment: Optional[Literal["previous", "current"]] = None`, sent only when given. Every app's `schemas.py` from 0.3.0
to 0.8.1 ignores unknown keys, so an older service fits `"previous"`. 81 client tests pass, 4 of them new, and the
negative control fails 3 of them.

**No release was cut.** The client MINOR and the app release that carries #269's README are the Overtoad's. A client
0.4.0 also needs juniper-ml's `[recurrence]` cap `juniper-recurrence-client>=0.3.0,<0.4.0` (`pyproject.toml:111`) to
move with it.

## Remaining work

1. **rec#253, item 3 only (R-Q4).** Since #251, `LinearReadout(ridge="gcv").fit` in juniper-recurrence-model raises
   `IndexError` on a null-model selection with a 1-D `y`.
   - `_gcv_select` (`juniper_recurrence_model/readouts.py:191`) is shared by `LinearReadout.fit` (`:327`) and
     `RFFReadout.fit` (`:456`), so check the non-null path and the RFF readout too.
   - Before #251, a 1-D `y` returned a `(p+1, rank)` coefficient.
   - Fix it as the fixed-ridge paths do: reshape to `(n, 1)` on entry and return a 1-D coefficient.
   - Test both readouts, on a null and a non-null selection, against the 2-D result.
   - `LMURegressor` always passes a 2-D `y`, so the service is unaffected. Releasing the model is the Overtoad's.
2. **ml#2763** is "R5's F2" in the predecessor's residue table: the teardown after a cross-lock-root port collision.
   **Its proposed fix conflicts with #2954's rule and needs the Overtoad's ruling first.** It sweeps this user's
   `/proc/[0-9]*` for a run-scoped launch variable and stops the matches. Its acceptance criteria ask for a mutant of
   each check (`util/ad-hoc/2026-12-03_r5_port_race_mutation_check.py`).
   - That is the `kill_by_env` shape. Ask for a ruling, or redesign it so the kill is bounded to what the run started,
     such as the run's own process group.
   - Any test or mutant of a sweep runs only inside `unshare --user --pid --fork --mount-proc`.
   - Read `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md` first.
3. **harcot#32** (R-Q3), then **harcot#31** (the NULL_MODEL verdict text). juniper-harcot is private, and its conda env
   is `JuniperHarcot`.
4. **Two small follow-ups to #2954.**
   - Mark `TestKillGroup` and `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` Linux-only. On BSD or macOS,
     `killpg` with a negative id may become `kill(4242)`, and without `/proc` the ancestor check is empty. This is
     unverified on a Mac, and it matters for turing.
   - Reconcile the census with the rule written into `tests/process_cleanup.py`. The census still scans every process
     for `TMPDIR=<its own fresh run dir>` and SIGKILLs the matches; it is guarded, but it is the forbidden shape. Make
     it report-only, or document the bounded exception.
5. **Worktrees.** This session removed its two juniper-recurrence worktrees after #269 and #270 merged; every changed
   file was already on `main`, byte for byte. Remove each later PR's `Juniper/worktrees/` worktree after its merge, and
   check its `tmp/` first.

## Key context

- **Do not resume the sessions `7de4beda…` or `407c9c78…`.** Each transcript ends inside the mutation loop, which a
  resumed model may re-run. This session defused both worktrees, `.claude/worktrees/rustling-frolicking-wren` and
  `.claude/worktrees/zazzy-juggling-rivest`:
  - their two test files are back at the committed versions, with no `kill_by_env` and no `TestKillByEnv`;
  - the loop's restore source `tmp/s-*/ml2947/process_cleanup.py.orig` is renamed `*.SUPERSEDED-HAZARD`;
  - each holds `HAZARD_DO_NOT_RESUME_THIS_SESSION.md`.

  Two warnings sit with the drafts. `README_SUPERSEDED_HAZARD.md` is beside rustling's in
  `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/ml2947_uncommitted/`. The auto-memory
  `reference_kill_helper_mutant_killed_the_desktop.md` holds the lesson. Unhardened census copies remain in both
  worktrees' `util/ad-hoc/`; use `main`'s. Removing either worktree is the Overtoad's call, as the predecessor held.
- **The rule #2954 enforces.**
  - A cleanup never takes its victims from a host-wide scan; it kills only what the test made (a pid, or its own
    process group).
  - Refused values go only to a pure check.
  - A mutant that could widen a kill set runs only in a PID namespace. A copy of the tree still reads the host's
    `/proc`.
  - Mutate a copy anyway, so a crash leaves no mutant behind.
  - Run mutants with `PYTHONDONTWRITEBYTECODE=1` and clear `__pycache__`. This session's first run reported M5's
    verdict as M6's: the two files had the same size and were rewritten within one second, so Python reused M5's
    cached bytecode.
- **The PR route.** There are no local commits, because every repo requires signed commits.
  - Spelling: `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py <dict> <file>`, where `<dict>` is
    `tmp/lmu-followups-20261204/s-rustling-wondering-treasure/codespell-2.4.1/dictionary_en-GB_to_en-US.txt`.
  - `pre-commit run --files`, through `/opt/miniforge3/bin/pre-commit`.
  - For juniper-ml: `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py` and
    `util/ad-hoc/2026-10-05_codeql_python_prescreen.py <paths>`.
  - The gate: run `util/ad-hoc/2026-11-30_pre_push_gate_payload.py` from the target checkout with the changes
    UNSTAGED, then `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`.
  - `util/open_signed_pr.py`, then a blob check.
  - `python3 -u util/safe_merge.py --pr N --repo R --execute`, in the background.
- **Gate findings that live on `main`.** Accept one only after `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py`,
  run on `main`'s copy, shows the same rule and hash. The line moves with any insertion above it, so re-take it. Known:
  - juniper-ml `CHANGELOG.md`: `juniper-b9-assignment:9804369ff5`;
  - juniper-ml `docs/REFERENCE.md`: `juniper-b9-assignment:b6121351f4` and `juniper-header-refusal:617fbd3a74`;
  - juniper-recurrence-client `client.py:210`: `juniper-env-credential:25b2316734`.
- **A cross-repo `Closes pcalnon/juniper-ml#N`** in a juniper-recurrence PR closed ml#2944 at merge.

## Carried unchanged from the predecessor

These rows of the predecessor's residue table are untouched and keep their homes and owners there:

- rec#248 (unowned) and rec#253's items 1 and 2;
- ml#2831 (the reevaluation arc's) and ml#2945 (the Overtoad's to assign); harcot#31, harcot#32 and ml#2763 are
  this arc's remaining work (above);
- the P3-03 / P3-09 waiver row;
- the Overtoad's rows: the smokes owed at the next bring-up, removing the study arc's two worktrees, a second backup
  copy, and the upstream uutils reports.

The same applies to its "Related, and not this arc's" list, its warning to check 13 `.claude/worktrees/` worktrees'
`tmp/` before any removal, and its three durable roots. The durable roots are `tmp/lmu-followups-20261204/`,
`tmp/r5-handoff-20261203/` and `tmp/worktree-cleanup-2026-12-02-lmu-equities/`, all kept.

## Changed

- juniper-ml#2954:
  - `tests/process_cleanup.py` and `tests/test_experiment_stack_script.py`;
  - `docs/REFERENCE.md` (0.6.106) and `CHANGELOG.md`;
  - `util/ad-hoc/2026-12-12_stack_test_leak_census.py` and `util/ad-hoc/2026-12-13_kill_group_mutation_check.py`.
- juniper-recurrence#269: `juniper-recurrence/README.md` and `juniper-recurrence/CHANGELOG.md`.
- juniper-recurrence#270, all under `juniper-recurrence-client/`:
  - `juniper_recurrence_client/client.py` and `tests/test_extra.py`;
  - `README.md` and `CHANGELOG.md`.
- `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_lmu-followups-residue-oom-was-a-kill-helper-mutant-ml2947-ml2944-rec267-landed-rec253-next.md`
  (new, this file).
- Outside git, in the two dead worktrees:
  - both test files, restored;
  - two `.orig` files, renamed;
  - two `HAZARD_DO_NOT_RESUME_THIS_SESSION.md`.
- Outside git, in the durable roots:
  - the durable copy;
  - `README_SUPERSEDED_HAZARD.md`, and its line in rustling's `SHA256SUMS`.
- Outside git, in the auto-memory:
  - `reference_kill_helper_mutant_killed_the_desktop.md` (new);
  - one bullet in `reference_verification_discipline_hub.md`;
  - one `MEMORY.md` line.

## Verify the state

```bash
gh pr view 2954 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid[0:9])"'   # MERGED 6e48d6f9f
for p in 269 270; do gh pr view $p --repo pcalnon/juniper-recurrence --json state --jq "\"rec#$p \(.state)\""; done   # MERGED, MERGED
for i in 2947 2944 2763; do gh issue view $i --repo pcalnon/juniper-ml --json state --jq "\"ml#$i \(.state)\""; done   # CLOSED CLOSED OPEN
for i in 253 267; do gh issue view $i --repo pcalnon/juniper-recurrence --json state --jq "\"rec#$i \(.state)\""; done   # OPEN CLOSED
for i in 31 32; do gh issue view $i --repo pcalnon/juniper-harcot --json state --jq "\"harcot#$i \(.state)\""; done   # OPEN OPEN
(cd /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/lmu-followups-20261204/s-drifting-munching-aurora && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
for w in rustling-frolicking-wren zazzy-juggling-rivest; do grep -c 'kill_by_env' /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/$w/tests/process_cleanup.py; done   # 0 and 0
```

**Git**: worktree `drifting-munching-aurora` on branch `worktree-drifting-munching-aurora`, at `1740b5c1d`. It holds
uncommitted copies of #2954's six files, blob-identical to `main` at `6e48d6f9f`, because the PR landed through
GraphQL. Nothing is staged.
