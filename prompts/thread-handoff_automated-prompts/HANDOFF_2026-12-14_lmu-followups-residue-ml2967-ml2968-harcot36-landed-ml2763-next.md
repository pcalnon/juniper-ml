# LMU follow-ups residue: the #2954 follow-ups (ml#2967) and ml#2965 (ml#2968) landed, harcot reads the import line (harcot#36); ml#2763 next

Continue the LMU follow-ups residue with Remaining work item 1: juniper-ml#2763 under ruling S-Q1, as one juniper-ml
PR merged under this arc's approval. Cut no release.

**Written**: from 2026-12-14 02:36Z to 2026-12-14 03:30Z (`date -u`), by the session in juniper-ml worktree `cuddly-waddling-riddle` (Claude Code
session `fe269209-3325-4d9d-abb3-6cf4f5a96e50`, started 2026-12-14 01:43:36Z). It started on
`HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md` (juniper-ml#2966;
"the predecessor" below, always with that name). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`. **Merge approval** for this work arc was granted by the Overtoad.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-cuddly-waddling-riddle/`, with a `SHA256SUMS` manifest
  that `sha256sum -c` passes. Its `README.md` lists the contents: `pr2967/`, `pr2968/` and `harcot36/` (PR texts,
  gate logs, test, mutation and census logs, merge and CI logs, the fix-up commits) and `validation/` (this handoff's
  independent reviews: two in round 1, one in round 2).
- **Rulings.** None new. R-Q1 to R-Q4 are in the primary's
  `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md`: one PR per
  issue, smallest first, merged under this arc's approval; **cutting any release waits for the Overtoad's word**; leave
  ml#2831, ml#2945 and rec#248 alone. S-Q1 (item 1's decision of record) and S-Q2 are in the primary's
  `tmp/lmu-followups-20261204/s-peaceful-meandering-charm/rulings/2026-12-13_owner_rulings.md`.

## Status

| Item | PR | State |
|---|---|---|
| #2954 follow-ups: Linux only, a fail-closed check, a report-only census | juniper-ml#2967 | MERGED 2026-12-14 02:16:30Z (`3a1164b3`) |
| ml#2965: the preflight names the model it imported | juniper-ml#2968 | MERGED 2026-12-14 02:58:11Z (`fb9bc06e`); ml#2965 closed |
| harcot reads that line first | juniper-harcot#36 | MERGED 2026-12-14 03:04:43Z (`2244efac`) |
| ml#2763 teardown (S-Q1) | none | **next**; ruled, not started; the largest |
| Releases | none | **the Overtoad's**: model (rec#271), client MINOR (rec#270), app (rec#269's README) |
| `JuniperData` to juniper-data 0.18.0+ (a real `feature_set: log_return_range` run) | none | **the Overtoad's**; the env has 0.17.1 (Part C of juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md`) |

- **juniper-ml#2967** (item 1 of the predecessor `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md`):
  - `group_kill_refusal` (`tests/process_cleanup.py:164`) refuses every group unless `/proc/<own pid>/stat` names
    `os.getpgrp()` (`:180`-`:182`); off Linux the ancestor walk had admitted every group.
  - `TestKillGroup` is Linux-only. `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` exits 2 elsewhere, and on
    Linux probes `killpg(-4242, 0)` for `EINVAL`. FreeBSD's `lib/libc/compat-43/killpg.c` and Apple's
    `compat-43/FreeBSD/killpg.c` compute `kill(-pgid, sig)` (Apple: `__kill(-pgid, sig, _POSIXKILL)`); glibc refuses
    `pgrp < 0`. Not run on a Mac.
  - The census only reports.
  - `tests/test_experiment_stack_script.py`: 183 OK. Mutation check: 10 of 10. Census: 0 and 0 for
    `TestHealthGateLiveness`, `TestDoUpFailClosedTeardown` and `TestKillGroup`.
  - It left the footer stamp of `docs/REFERENCE.md` at 0.6.110. #2968 moved both to 0.6.112: the header in its first
    commit (`937cc287`), the footer in its second (`cd4d3a46`).
- **juniper-ml#2968**: `util/recurrence_env_preflight.bash` 1.1.0 prints
  `ENV PREFLIGHT: imported juniper-recurrence-model <__version__> from <__file__> (<git state>)`.
  - The git state is `git <HEAD>, clean|dirty` for a file a checkout tracks, else `not tracked by a git checkout`
    (the rarer values are in `docs/REFERENCE.md` § Recurrence Env Preflight).
  - A `__version__` that is not the metadata's is a finding (PEP 440 equality when `packaging` imports), as are `?`
    and an exit 0 without the line. On `JuniperCascor1`: 0.6.0 from the recurrence primary at `f8536a1f`, clean.
  - Mutation check: 10 of 10. Six suites, 346 tests.
  - **Blind spot**: `__version__` moves only at a release bump. rec#251 (`177f33e`) lands five commits before the 0.7.0
    bump (`9a0b9b4`). The line's git HEAD shows it, as, indirectly, does each run manifest's
    `git."juniper-recurrence".head_sha`; harcot reads neither.
- **juniper-harcot#36**: `model_version` (`juniper_harcot/collect.py`) reads `IMPORTED_MODEL_LINE` first.
  - One version is that version; `?` or two versions is `None`; a log without the line falls back to the pin lines.
    Part D of juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-3-EVALUATE-AND-REPORT-PLAN.md` records it.
  - Unit tests: 1270 passed and 3 skipped, 10 new. `util/run_coverage.bash` (`-m "not integration"`, so with the 23
    contract tests): 1293 passed, 100.00% branch coverage.
  - Contract tests in the CI layout at juniper-ml `fb9bc06e`: 23 passed. Mutation check: 6 of 6.
  - Both stored reports re-render identically under `main`'s code and the change (`harcot36/rerender.log`).

## Remaining work

1. **ml#2763 (S-Q1)**, in `util/experiment_stack.bash`. Read item 4 of
   `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md` in full,
   then `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`. Updates on `main` `fb9bc06e`:
   - **Anchors.** Launch: `proc_starttime` `:684`, `pid_is_this_runs` `:706`, F-6 `:788`, the legs `:1095`, `:1198`,
     `:1288`, the relay `:1334`. Teardown: `kill_verified_pid` `:853`, `bridge_down` `:1400` (it already checks a
     `$!`-recorded process by start time and run identity, not cmdline: the model for the leader), `stop_service`
     `:1576`, `write_teardown_json` `:1627`, `teardown_run` `:1645`; ml#2763's comment `:612`. A cmdline read right
     after `$!` is often nohup's or empty (`:1339`-`:1340`). Tests: `_run_own_group`
     `tests/test_experiment_stack_script.py:2753`, `TestKillGroup` `:2979`, `_extract_experiment_fn` `:130`.
   - **`setsid` must not fork** (item 4 of `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`:
     "prove this in the launcher"): a runtime check. Record `$!` and its start time at launch; after the health gate,
     fail the leg unless `/proc/$!/stat` shows pgrp and session both `$!` with that start time. Read right after `&`,
     it may still be the launcher's. The relay has no health gate: poll `/proc/$!/stat` (bounded) before its pidfile.
   - **The bash port of `group_kill_refusal`.** Bash has no `getpgrp`, and `ps` reads `/proc` too. Read `/proc/self/stat`
     with the builtin `read` (no fork), refuse every group unless its first field is `$BASHPID`, take this process's
     group from the same line (after the last `)`, as `proc_starttime` splits), then walk the ancestors. Measured
     2026-12-14: the two agree on the host and inside `bwrap --proc /proc` (2 and 2); inside `bwrap` without `--proc`,
     `/proc/self/stat` names the host pid while `$BASHPID` is 2, so the check refuses. Test the refusal alone
     through `_extract_experiment_fn`, never through a kill.
   - **Not settled by S-Q1: a recorded leader that is gone while its group lives.** The tests make it: `stop_service`
     kills the recorded pid first, and a stub's `sleep 60` stays in the stub's group. The leader's start time can then
     not be checked, and pids here wrap in about 2.4 days. Settle it before coding, asking the Overtoad early (S-Q1
     sat 7.5 hours). Suggested: verify the leader (alive, its recorded start time, `pid_is_this_runs`) and signal its group before the
     pid path; signal no group whose leader is gone or does not verify; list it under `not_stopped`.
   - **S-Q1 breaks #2954's cleanup and #2967's mutation check.** `_run_own_group` and `tests/process_cleanup.py`
     (`:30`-`:35`) rely on the launcher calling no `setsid`. M1 and M2 of
     `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` mutate `_run_own_group`'s exact text (it exits when that
     text is not found once), and its controls run the launcher's teardown: update it (and C5 of
     `util/ad-hoc/2026-12-14_kill_group_linux_only_check.py` if its `host_refusal()` gains a sandbox check).
   - **Before and after**: the report-only census on `TestHealthGateLiveness`, `TestDoUpFailClosedTeardown` and
     `TestKillGroup`. The "before" is
     `pr2967/evidence/census_after.log` in the durable copy.
   - **The reproduction**: scenario `s8` of the uncommitted `p4_live.py` (ml#2763's "R5 worktree"), two identical copies:
     the primary's `tmp/r5-handoff-20261203/tmp-r5/round2/A-code/` and
     `.claude/worktrees/enchanted-jingling-mccarthy/tmp/r5/round2/A-code/`. Never run it where it sits: a scenario first
     removes its stored evidence (`:146`-`:147`), and it tests the launcher four directories above itself (`:25`).
     Copy it into your own `tmp/`, set `A_CODE_SCRIPT=<checkout>/util/experiment_stack.bash`, and run it in the sandbox.
   - **The sandbox.** Once teardown can `kill -- -PGID`, every local run that can signal (the changed suites, the census
     "after", a mutation script's controls and mutants, the `s8` probe, a negative control; wider on purpose than item 4
     of `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`, which
     exempted CI's launcher tests) runs only inside `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-pid
     --unshare-user --die-with-parent --bind <checkout>/tmp <checkout>/tmp --setenv TMPDIR <checkout>/tmp/<run> --chdir
     <checkout> -- …`, `<checkout>` being your worktree (never the primary) and `<checkout>/tmp/<run>` made first. Run the
     controls once that way before any mutant (this narrower bind is not yet proven). Never bind the primary or its
     `tmp/` (it holds every durable copy). The script that signals refuses itself (exit 2, as `host_refusal()` does)
     unless, inside the sandbox, `/proc/self` resolves to `os.getpid()`, `/proc/1/comm` is `bwrap` and `/proc` lists a
     handful of pids. Comparing `/proc/self/ns/pid` with the host's shows only that the PID namespace is not the
     host's, not that `/proc` is private. `unshare --mount-proc` fails on this host.
   - The reaper protects a server only through a `*.pid` (`util/reap_pytest_orphans.bash:93`-`:94`, `:124`-`:130`; its
     other key, a run root in the cmdline, `:95`-`:96`, never matches a server): keep the leader's pid in `<svc>.pid`.
     `util/juniper_chop_all.bash` needs nothing: it stops what `JuniperProject.pid` (`:60`) or its systemd units name,
     and `KILL_WORKERS=1` matches cascor workers; none reads a run directory.
   - The W1.9 `recurrence_launch.model_version` (`util/experiment_stack.bash:1217`) still reads the metadata; with
     #2968's finding only a `--skip-env-preflight` run can carry drift. Not filed: if filed, as its own issue (R-Q1).
2. **Releases** (the Overtoad's). PyPI serves app 0.9.0, model 0.8.0 and client 0.3.1 (re-probed 2026-12-14). Waiting:
   a model release with rec#271; a client MINOR (0.4.0) with rec#270's `alignment`, moving juniper-ml's cap
   `juniper-recurrence-client>=0.3.0,<0.4.0` (`pyproject.toml:111`) alongside; an app release with rec#269's README.
3. **Worktrees.** This session removed its harcot worktree after the merge (every file equal to `main`, `tmp/` empty) and deleted its local branch. Still present, each to be checked against the retention rule in
   `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` before any removal:
   - this session's `.claude/worktrees/cuddly-waddling-riddle`: `tmp/s-cuddly/` (60 MB at 03:30Z: gate payloads, the
     rehome tool's file copies, logs; the durable copy keeps every log needed);
   - `refactored-herding-kettle`, the worktree of
     `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md` (no `tmp/`);
   - `drifting-munching-aurora` (of `HANDOFF_2026-12-13_lmu-followups-residue-oom-was-a-kill-helper-mutant-ml2947-ml2944-rec267-landed-rec253-next.md`;
     `tmp/` holds `s-drifting/`) and `peaceful-meandering-charm` (of
     `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`; empty `tmp/`).
   - The rule of that file's item 5 stands: remove each later PR's `Juniper/worktrees/` worktree after its merge,
     checking its `tmp/` first.

## Key context

- **Do not resume the sessions `7de4beda…` or `407c9c78…`** (worktrees `rustling-frolicking-wren`,
  `zazzy-juggling-rivest`; removing them is the Overtoad's call). Their census copies lack the guard (`a2a47626…`,
  `e35f9eea…`); leave them. The hazard files, `grep -c kill_by_env` (0 in both) and the auto-memory
  `reference_kill_helper_mutant_killed_the_desktop.md` are as in the predecessor
  `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md`'s Key context.
- **The rule #2954 enforces**: a cleanup kills only what it made, a pid or its own group; refused values go only to a
  pure check; a mutant that could widen a kill set runs only in a private PID namespace; mutate a copy, set
  `PYTHONDONTWRITEBYTECODE=1`, clear `__pycache__`. New: the helpers are Linux-only, and the check fails closed off it.
- **`docs/REFERENCE.md` has two version stamps**: the header (`**Version:**` `:5`, `**Last Updated:**` `:7`) and the
  footer (the last `**Last Updated:**` / `**Version:**` pair, near `:11195`). Move both and add the Version History
  row. The flood-4 session's S24-Q4 carrier (item 1 of
  `HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md`) re-cuts onto #2968
  at 0.6.113, so a later change here takes the next number after whatever `main` holds.
- **The PR route**, as in the predecessor `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md`'s
  Key context: the spelling helper on the added lines; `/opt/miniforge3/bin/pre-commit run --files …`;
  `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py` and `util/ad-hoc/2026-10-05_codeql_python_prescreen.py`; the gate
  (`util/ad-hoc/2026-11-30_pre_push_gate_payload.py`, then `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`);
  `util/open_signed_pr.py`, a blob check, then `python3 -u util/safe_merge.py --pr N --repo juniper-ml --execute`.
  - A whole-file `CHANGELOG.md` + `docs/REFERENCE.md` upload meets three `main`-resident gate findings (`9804369ff5`,
    `b6121351f4`, `617fbd3a74`) at lines shifted by your insertions. Prove each on `git show origin/main:` copies
    with `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py --scan-dir`, read it with
    `util/ad-hoc/2026-10-05_masked_finding_shape.py --root <dir> --keys-file <file>` (`random-looking=0`), then accept
    the printed key (for example `docs__REFERENCE.md:4379:1311:juniper-b9-assignment:b6121351f4`) in
    `<PAYLOAD_DIR>/accept.files.txt`.
  - One more commit on an open PR: `util/push_signed_commit.py --expected-head <full sha>` (take the sha from the API,
    never from memory). Before it, stop `safe_merge.py` and run `gh pr merge N --disable-auto`; re-arm after.
  - The CodeQL pre-screen flags a standard-library `import x` beside `from x import y`; write `import x.y` when `y` is
    a submodule (`import unittest.mock`), else keep `import x` and write `x.y`.
  - On harcot: `gh pr checks N --repo pcalnon/juniper-harcot --watch`, then `gh pr merge N --squash
    --match-head-commit <sha>`.
- **Worktree-isolation traps.** The Write tool refuses the primary checkout's `tmp/`, and the isolation guard refuses
  git in the shared checkout or another worktree: write scratch into your worktree's own `tmp/` and copy durable evidence with Bash; read the primary's branch
  from its `.git/HEAD`. A `cd` inside a Bash command that ends in the worktree sticks: use absolute paths. To carry
  uncommitted edits onto a new `main`, use `util/ad-hoc/2026-11-12_rehome_worktree_edits_on_new_main.py`; an untracked
  file that `main` now tracks blocks it, so park it first when it is byte-equal to `main`'s blob.
- **harcot's contract tests** (harcot PRs only; they use a fake launcher, so ml#2763 does not need them) take the first
  sibling juniper-ml checkout they find, and the primary is on `cursor/technical-documentation-upkeep-refused-result`
  (`428416a3`). Run them as CI lays them out: `git archive origin/main` of juniper-ml into `<dir>/juniper-ml`, the harcot
  checkout without `.git` and `tmp/` into `<dir>/juniper-harcot`, then `HARCOT_REQUIRE_CONTRACT=1 python -m pytest tests
  -m contract` there, with `GIT_CEILING_DIRECTORIES=<dir>`. `util/run_coverage.bash` runs them too, against the primary.
- **Do not move the juniper-recurrence primary** (`f8536a1`, which lacks rec#251) while `JuniperCascor1` imports the
  model editable from it. The preflight now refuses a version change, but not a move inside 0.6.0, and past R3a it
  breaks the LMU harness's `ProtoLMU` (juniper-ml#2831).
- **Unchanged from the Key context of
  `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md`**: `JuniperHarcot` has juniper-ci-tools 0.10.1, so
  `tests/test_run_tests.py` runs locally; read a worktree path from where you recorded it (this session kept the harcot
  one in `tmp/s-cuddly/harcot_worktree_path.txt`); gate findings on `main` (also juniper-recurrence-client
  `client.py:210`, `juniper-env-credential:25b2316734`), closing keywords, owner dialogs and test environments are as in
  the Key context of `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`.

## Carried unchanged

The "Carried unchanged" section of
`HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md` stands: rec#248,
rec#253's items 1 and 2, ml#2831, ml#2945, the P3-03 / P3-09 waiver row, and the Overtoad's rows. Their homes are in
`HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md` (juniper-ml#2950), with its list of 13
`.claude/worktrees/` worktrees whose `tmp/` must be checked before any removal.

## Validation

Three independent lanes reviewed the draft at source. Their final reports, and both drafts they read, are in
`validation/` of the durable copy.

- **Round 1, an adversarial fact-checker** (`round1_fact_check.txt`): 0 BLOCKER, 3 MAJOR, 7 MINOR, 8 NIT.
  - It confirmed every PR state, anchor, count, SHA, PyPI version and libc source it could reach, and ran the Verify
    commands that did not wait on a merge.
  - Its MAJOR findings were residue that the predecessor
    `HANDOFF_2026-12-14_lmu-followups-residue-harcot32-harcot31-landed-ml2965-filed-2954-followups-next.md` carried and
    the draft dropped: the `JuniperData` row, four Key-context items, and that file's own worktree with the removal rule.
  - One MINOR: harcot's 1293 included its 23 contract tests. Measured since, there are 1270 unit tests;
    juniper-harcot#36's second commit corrects Part D.
- **Round 1, a fresh-session procedure auditor** (`round1_procedure_audit.txt`): 0 BLOCKER, 5 MAJOR, 10 MINOR, 6 NIT.
  - All five MAJOR findings were in item 1: how to prove `/proc` is private; that bash has no `getpgrp`; the unsettled
    case of a gone leader; where the `s8` reproduction is, and why it must not run in place; and rulings cited without
    filenames.
- **Round 2, on the revised draft** (`round2_review.txt`): 0 BLOCKER, 1 MAJOR, 7 MINOR, 11 NIT.
  - Its MAJOR: the Changed list missed two PR-description edits and two memory edits.
  - It judged item 1's safety instructions sound when followed literally, except a writable bind that was too wide. The
    bind is now `<checkout>/tmp` only.
- **This session** re-verified each finding at source before applying it, and ran the `bwrap` line and the `$BASHPID`
  check itself. It applied every finding but one, the ~1,200-word target. Status, Remaining work and Key context run to
  2,141 words. That is inside the procedure's interquartile range (778-2,718), and most of the excess is item 1's safety
  detail, which the reviewers asked for.

## Changed

- juniper-ml#2967: `tests/process_cleanup.py`, `tests/test_experiment_stack_script.py`,
  `util/ad-hoc/2026-12-12_stack_test_leak_census.py`, `util/ad-hoc/2026-12-13_kill_group_mutation_check.py`,
  `util/ad-hoc/2026-12-14_kill_group_linux_only_check.py` (new), `docs/REFERENCE.md` (header 0.6.111; footer left at
  0.6.110), `CHANGELOG.md`.
- juniper-ml#2968: `util/recurrence_env_preflight.bash`, `tests/recurrence_env_fakes.py`,
  `tests/test_recurrence_env_preflight.py`, `tests/test_recurrence_env_preflight_script_silence.py`,
  `util/ad-hoc/2026-12-14_imported_model_version_mutation_check.py` (new), `docs/REFERENCE.md` (0.6.112, both stamps;
  the footer in the second commit, `cd4d3a46`), `CHANGELOG.md`.
- juniper-harcot#36: `juniper_harcot/collect.py`, `tests/stored_study.py`, `tests/test_collect.py`,
  `tests/test_evaluate.py`, `util/ad-hoc/2026-12-14_imported_model_line_mutation_check.py` (new), and
  `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-3-EVALUATE-AND-REPORT-PLAN.md` (its second commit, `70f495b7`, counts
  the unit tests apart from the contract tests).
- Issues: juniper-ml#2965 closed by #2968.
- PR descriptions, through the REST API: juniper-ml#2968's (the second commit, `cd4d3a46`, moves the footer stamp)
  and juniper-harcot#36's (the unit tests counted apart from the contract tests).
- The auto-memory: `reference_commit_pr_mechanics_hub.md` (the two version stamps) and `MEMORY.md` (that hub's index
  line).
- This handoff's PR: this file,
  `HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md`.
- Outside git: the durable copy.

## Verify the state

```bash
# from a juniper-ml worktree at origin/main (the primary may sit on another branch)
for n in 2967 2968; do gh pr view $n --repo pcalnon/juniper-ml --json state,mergeCommit --jq "\"ml#$n \(.state) \(.mergeCommit.oid[0:9])\""; done   # MERGED 3a1164b30, fb9bc06e4
gh pr view 36 --repo pcalnon/juniper-harcot --json state,mergeCommit --jq '"harcot#36 \(.state) \(.mergeCommit.oid[0:9])"'                       # MERGED 2244efac1
for i in 2763 2965; do gh issue view $i --repo pcalnon/juniper-ml --json state --jq "\"ml#$i \(.state)\""; done                                    # OPEN CLOSED
(cd /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/lmu-followups-20261204/s-cuddly-waddling-riddle && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
grep -n 'class TestKillGroup\|^def _run_own_group\|^def _extract_experiment_fn' tests/test_experiment_stack_script.py                               # 130, 2753, 2979
grep -n '^proc_starttime()\|^pid_is_this_runs()\|^kill_verified_pid()\|^bridge_down()\|^stop_service()' util/experiment_stack.bash               # 684, 706, 853, 1400, 1576
grep -c 'os.kill' util/ad-hoc/2026-12-12_stack_test_leak_census.py                                                                                  # 0: report-only
bash util/recurrence_env_preflight.bash --python /opt/miniforge3/envs/JuniperCascor1/bin/python | grep 'imported juniper-recurrence-model'          # 0.6.0 … (git f8536a1f…, clean)
git -C /home/pcalnon/Development/python/Juniper/juniper-recurrence merge-base --is-ancestor 177f33e HEAD || echo "primary lacks rec#251"             # expected; do not move it
cmp /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/r5-handoff-20261203/tmp-r5/round2/A-code/p4_live.py /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/enchanted-jingling-mccarthy/tmp/r5/round2/A-code/p4_live.py && echo "s8 probe: 2 identical copies"
bwrap --ro-bind / / --dev /dev --proc /proc --unshare-pid --unshare-user --die-with-parent -- sh -c 'echo $$; cat /proc/1/comm; ls -d /proc/[0-9]* | wc -l'   # 2, bwrap, a handful
```

**Git**: worktree `cuddly-waddling-riddle`, on branch `worktree-cuddly-waddling-riddle` at `fb9bc06e4` (`main` at
write time), clean apart from this file. It lands through this handoff's PR (GraphQL), so it stays
uncommitted locally. Nothing is staged.
