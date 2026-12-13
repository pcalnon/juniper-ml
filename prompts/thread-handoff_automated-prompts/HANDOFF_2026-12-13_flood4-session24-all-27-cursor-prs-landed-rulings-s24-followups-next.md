# Handoff: flood-4 session 24 -- all 27 Cursor PRs of the 2026-12-04/05 flood landed or closed; rulings S24-Q1 to S24-Q4; their follow-ups next

**Date**: 2026-12-13 (session 24's second instance ran from 2026-12-13 11:13Z; times are UTC, from `date -u` or an API)

**Arc**: the Cursor flood-4 disposition, session 24, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S). It continues
`HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md` (the 2026-12-04/05 Cursor
flood: 100 juniper-ml PRs).

**The running log is the detail**: `tmp/flood4/session24/STATE_S24.txt` holds every ruling's full text, each lane's
result in brief, and each landing. Lane outputs: `tmp/flood4/session24/val/<lane>/` (`findings.txt`, `manifest.json`,
`commit_message.txt`, `pr_body.md`, `close_comments.json`); briefs: `val/COMMON_RULES.txt`, `val/BRIEF_I2_ADDENDUM.txt`
(overrides it), `val/BRIEF_*.txt`; landing logs: `land/`; the ONE dialog: `dialog_draft_i2.json`. RETAIN all of it.

**Merge approval**: session 24's was typed with its first prompt: "Merge approval granted for this work arc." A handoff
cannot carry it: session 25 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition arc (session 25) from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session24/STATE_S24.txt.

Done in session 24 (verify on GitHub):
- ALL 27 Cursor PRs of the flood are closed, each with a comment naming its carrier:
  #2956 (#2878's prune fix, ruling S23-Q3) MERGED 2026-12-13 12:50:47Z as f23bba47;
  #2958 (tests carrier, 10 PRs incl. #2842, carried after its "duplicate" premise was refuted) MERGED 14:17:03Z 8c014ec7;
  #2961 (docs carrier, 11 PRs) MERGED 22:00:17Z 595c66dd;
  #2963 (R53-F1, juniper-service-core's worker pool, 6 PRs, ruling S24-Q1) MERGED 23:14:24Z as 44bffd59.
  #2878 closed naming #2956 and #2958.
- Rulings of 2026-12-13 (texts in STATE_S24.txt and dialog_draft_i2.json):
  S24-Q1 an id-less refused result waits for the sweep like an unknown id (built into #2963);
  S24-Q2 ALL FOUR worker-pool follow-ups; S24-Q3 canopy R54-Q3 "Hybrid, stop always";
  S24-Q4 "Prune it as itself" (a link never protects the run it names) + a test that pins it.
- S24-Q2's first item DONE: filed pcalnon/juniper-cascor#792 (refused result requeued with no attempt limit), #793 (late
  valid result frees the sender's slot), pcalnon/juniper-cascor-worker#245 (heartbeat between a result's JSON and its
  tensor frames). "Each fix gets its own ruling": do not fix them unasked.

Remaining (each a small signed PR with a code lens and a claims lens, landed ONE at a time; re-cut on the latest main --
docs/REFERENCE.md's stamp collides on every landing; it is 0.6.110 on main after #2963):
1. S24-Q4: pin "prune it as itself" in tests/test_list_runs.py: a link naming an in-root run that is a candidate under
   its own name -> that run is PRUNED as itself, the link is left (dangling), exit 0; a preview prints WOULD PRUNE for the
   run and the link's SKIP line. The lens mutant M12 (tmp/flood4/session24/val/f2878-lens/mutate.py, "an in-root target of
   a skipped link is protected too") must die. Reword the "not pinned" texts (the fourth SymlinkCandidateTest docstring;
   REFERENCE's Run lister / pruner prune paragraph; nothing else claims it).
2. S24-Q3: build the canopy hybrid in juniper-canopy (main eeabe61f or later): budget 7.0 s, the still-running message,
   the stop check at every step ALWAYS on, the late outcome with the not-started fix (H4b). Start from
   tmp/flood4/session24/val/r54q3-eval-b/proto/hybrid.diff + tests/ (one order-not-time test per part; 15/15 mutants);
   update the 8 canopy tests that pin the old 2.0 s values; ruling 49: no wall-clock test bounds; never touch #2747/#2929.
3. S24-Q2 "Guard the two pools": worker-pool guards in juniper-ml's tests/test_service_fork_drift.py (no _FORK_REPOS
   change; 13 candidate guards measured, 6 hold in all three pools; per-pool guards need paired rows):
   tmp/flood4/session24/val/cascor-pool/findings.txt. Re-measure against #2963's landed pool first.
4. S24-Q2 "Port Keyed + one retry" to juniper-cascor (src/api/workers/coordinator.py ~+60-80, worker_stream.py ~+4,
   tests ~+300-450), mirroring #2963 as landed (S24-Q1 included). A juniper-cascor worktree; cascor's own tests.
5. S24-Q2 "Plan a migration": a notes/ design note on moving cascor onto service-core's pool (18 design differences with
   file:line in cascor-pool/findings.txt section 9).
6. The record: a new notes/ record of this flood (2026-12-04/05, 100 PRs) and the flood-4 record's §8
   (notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md): S22-Q3/Q5-Q8, S23-Q1..Q4, S24-Q1..Q4,
   #2939 #2948 #2956 #2958 #2961 #2963, juniper-cascor#792/#793, juniper-cascor-worker#245.
7. For the Overtoad, not asked (put them in the record): a clean worker disconnect logs ERROR "Unexpected error in worker
   stream" (service-core worker_stream.py:193-194, receive() at :286; _message_loop branches only on text/bytes);
   pinning the unruled frame-abort paths (R53-F1 lens CODE-02); main-verify's battery runs 102 of 283 suites (CL-7);
   REFERENCE's two test_experiment_suite_yamls.py entries and test_run_suite.py's misplaced continuations; British
   `unlabelled` near REFERENCE line 4394; D11's remaining GitHub differences (session 23).
Ask the Overtoad in ONE dialog, only if a new question arises, after anything time-critical has merged.
```

## Key context (traps met in session 24)

- **The 2026-12-12 "OOM restarts" were not OOM.** A peer session's mutation run of a process-kill helper (`kill_by_env`,
  guard mutated off) SIGKILLed every uid-1000 process at 15:57:08Z and 16:33:54Z, killing instance 1 (fc3ca177) and its two
  lanes. Memory: `reference_kill_helper_mutant_killed_the_desktop.md`. `val/BRIEF_I2_ADDENDUM.txt` item 4 forbids testing
  any process-killing helper against the real /proc; keep it in every brief.
- **main moves every hour or two (the LMU sessions land docs).** Every carrier was re-cut, some twice. When both sides bump
  REFERENCE to the same number, only the history-row hunk conflicts: BOTH `**Version:**` stamps and every "0.6.1xx
  follows" text merge silently -- fix all of them, not just the conflict.
- **safe_merge's exit code is not the verdict.** #2956 merged by its net while safe_merge printed "went BEHIND" and died
  on update-branch 422 (exit 3); #2961 was re-synced once (update-branch) and merged. Read the PR's state.
- **An AskUserQuestion dialog blocks the session** (session 24's took 6h39m); lanes keep running meanwhile.
- **Write log times from `date -u`, never estimates** (13 entries of STATE_S24.txt were corrected from file mtimes).
- **juniper-cascor runs its own worker pool**; nothing imports service-core's (re-measured across 11 checkouts).

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet
git log --oneline -8 origin/main
tail -40 tmp/flood4/session24/STATE_S24.txt
gh pr view 2963 --repo pcalnon/juniper-ml --json state,mergedAt,mergeCommit --jq '{s:.state,at:.mergedAt,c:.mergeCommit.oid[0:8]}'
gh pr list --repo pcalnon/juniper-ml --state open --limit 300 --json number,author --jq 'group_by(.author.login)|map("\(.[0].author.login)=\(length)")|join(" ")'
gh issue view 792 --repo pcalnon/juniper-cascor --json state,title --jq '.state+" "+.title'
python3 util/ad-hoc/2026-12-13_flood4_s24_check_carriers.py tmp/flood4/session24/val/r53f1-fold
git status --short
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'flood4|hidden-scribbling-toast' --texts 1 --tools 1
```

(Run the git commands one per line: the isolation guard refuses compound ones.)

## Git status

- S: branch `worktree-hidden-scribbling-toast`, fast-forwarded to main as of this handoff. Untracked: this handoff and the
  four `util/ad-hoc/2026-12-13_flood4_s24_*.py` scripts (this handoff's PR lands them), and `tmp/`. After it merges,
  compare S's copies with main's, remove the untracked ones, and fast-forward S.
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 24

- **Landed**: juniper-ml#2956 -- `util/experiments/list_runs.py`, `tests/test_list_runs.py`, `docs/REFERENCE.md` (0.6.107),
  `CHANGELOG.md`. juniper-ml#2958 -- eight new `tests/` suites (incl. `tests/test_stack_log_missing_logs_dir.py` and
  `tests/test_list_runs_symlink_non_candidates.py`), two `juniper-ci-tools/tests/` files, `.github/workflows/ci.yml`,
  `.github/workflows/main-verify.yml`, `docs/REFERENCE.md` (0.6.108), `CHANGELOG.md`. juniper-ml#2961 --
  `docs/REFERENCE.md` (0.6.109), `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `docs/DOCUMENTATION_OVERVIEW.md`,
  `juniper-ci-tools/README.md`, `juniper-ci-tools/CHANGELOG.md`, `CHANGELOG.md`. juniper-ml#2963 --
  `juniper-service-core/juniper_service_core/workers/coordinator.py`, `.../websocket/worker_stream.py`, six
  `juniper-service-core/tests/` files, `juniper-service-core/CHANGELOG.md`, `docs/REFERENCE.md` (0.6.110), `CHANGELOG.md`.
- **Filed**: pcalnon/juniper-cascor#792, #793; pcalnon/juniper-cascor-worker#245.
- **This handoff's PR**: this file (new) and `util/ad-hoc/2026-12-13_flood4_s24_{check_carriers,verify_pr_blobs,
  file_cascor_issues,transcript_tail}.py` (all new).
- **Uncommitted**: `tmp/flood4/session24/` (STATE_S24.txt, briefs, every lane's outputs, land/ logs, i2/tools/).
- **Referenced**: the flood-4 record `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`; the previous
  handoff `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md`.
