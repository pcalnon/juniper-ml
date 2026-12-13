# Handoff: flood-4 session 23 -- the local-main carrier (#2939) and D11 (#2948) landed, rulings S23-Q1 to S23-Q4; the builders next

**Date**: 2026-12-12 (session 23 ran from 2026-12-11 15:14Z; times are UTC, from `date -u` or an API)

**Arc**: the Cursor flood-4 disposition, session 23, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S). It continues
`HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md` (the 2026-12-04/05 Cursor
flood: 100 juniper-ml PRs).

**The running log is the detail**: `tmp/flood4/session23/STATE_S23.txt` holds every ruling's full text, each lane's
result in brief, and each landing. Lane outputs: `tmp/flood4/session23/val/<lane>/` (`findings.txt`, `manifest.json`
naming the lane's scratch repo, `commit_message.txt`, `pr_body.md`, `close_comments.json`); briefs:
`val/COMMON_RULES.txt`, `val/BRIEF_*.txt`, `val/BRIEF_LENS_COMMON.txt`; landing logs: `land/`. RETAIN all of it.

**Merge approval**: session 23's was typed with its first prompt (2026-12-11 15:14Z): "Merge approval granted for this
work arc." A handoff cannot carry it: session 24 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition arc (session 24) from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session23/STATE_S23.txt.

Done in session 23 (verify on GitHub):
- 22 armed auto-merge nets disarmed on FIX/CARRY PRs (tmp/flood4/session23/disarm_s23.log); none open now.
- #2939 (local-main carrier, all 40 PRs, S22-Q7/Q8 + S23-Q4) MERGED 2026-12-12 03:56:56Z as fe895cfd; all 40 closed
  with comments naming it. Its reviews found that from git 2.54 a fetch/merge auto-prunes worktree registrations (CI
  runs 2.56.1, this host 2.53.0): the tool now runs every git with maintenance.auto=false and gc.auto=0.
- #2948 (D11 + GitHub fidelity, juniper-doc-tools; count 0 newly broken / 0 newly accepted links on all ten repos'
  main) MERGED 2026-12-12 05:40:40Z as 49a57623, after a CodeQL py/bad-tag-filter thread was fixed by restructuring
  (HTML block ends as plain strings; GitHub's `--!>` behavior pinned) and resolved; its 8 PRs closed naming it.
- Item 10 resolved: the real local main was repaired 2026-12-11 11:04Z (54fedcd on backup/main-20261211T110403Z).
- Rulings (full text in STATE_S23.txt): S23-Q1 R53-F1 = "Keyed + one retry" (free + requeue only when the refused
  result names the held task or none, once per task per round; oversize-frame/parse paths unchanged) -- AND the
  Overtoad wants to DISCUSS "no consumer uses service-core's worker pool (juniper-cascor runs its own fork)" (my
  re-probe and four options were posted 2026-12-12 ~02:40Z; their answer is pending); S23-Q2 R54-Q3 = EVALUATE a
  hybrid (raise the budget; show "still running, waiting for <stop|reset|pause|start>"; stop within a step AFTER a
  timeout; update the status as it changes); S23-Q3 #2878 = prune skips a symlinked run and keeps going; S23-Q4
  #2939 = name one registration, never prune (done).

Remaining (each a small signed PR with a code lens and a claims lens, landed ONE at a time; re-cut on the latest
main -- CHANGELOG [Unreleased] and docs/REFERENCE.md's stamp collide; REFERENCE is 0.6.104 on main):
1. (done in session 23: #2939 and #2948 landed, their 48 PRs closed; 27 Cursor PRs remain: tests 10, docs 11, service-core 6.)
2. R53-F1 (S23-Q1): built at c40ce943 on de98209f (tmp/flood4/session23/val/r53f1/; 1327 tests x3; carries #2820
   #2822 #2825 #2827, supersedes #2797 #2798). Its CODE lens: SHIP-WITH-FIXES (val/r53f1-code/findings.txt,
   fixes.json, suggested/). MAJOR-01 needs a NEW RULING before it lands: a LATE result with no task_id still takes
   back the worker's current task on all three paths (my prototype question's premise "a result with no id is never
   a late copy" was wrong; juniper-cascor-worker always sends an id, worker.py:351) -- keep "(or names none)", or
   let id-less results wait for the sweep like an unknown id? MAJOR-02: rebase. Then a claims lens, fold fixes (a
   new builder: val/BRIEF_r53f1_builder.txt + the rulings + both lenses' files; scratch repo val/r53f1/repo),
   re-cut (util/ad-hoc/2026-12-12_flood4_s23_recut.py, _open_carrier.py), open, land, close the 6. Open PR #2929
   (the Overtoad's) also touches coordinator.py: check for a conflict first.
3. The consumer discussion (S23-Q1): wait for the Overtoad's answer; options offered: measure cascor's own pool for
   the two defects; port option 1 to cascor; a worker-pool guard in tests/test_service_fork_drift.py; migration.
4. Tests carrier: built at 3dc3906d on 81c58aa3 (val/tests/): 9 of 10 carried; #2842 NOT (duplicate of landed #2834's
   test_stack_log_file_mode.py: close it as such). It mirrored its 7 suites into main-verify.yml "per ruling 34"
   unasked: check ruling 34 in notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md before keeping
   it (#2939 left main-verify out). Needs both lenses, a re-cut (conflicts expected), open, land, close the 10.
5. #2878's defect (S23-Q3): a small PR -- prune prints `SKIP (symbolic link, not followed): <run_id>`, prunes the
   rest, keeps --json; --dry-run says the same; keep #2869's test green; repro util/ad-hoc/2026-12-12_flood4_s23_repro_2878.py.
6. R54-Q3 (S23-Q2): an evaluation lane (canopy main 9aa8669a or later): prototype + measure the hybrid against cases
   (a)-(f) of tmp/flood4/session23/val/r54q3/findings.txt; no wall-clock test bounds; bring the Overtoad the result.
7. Docs carrier: 11 PRs (#2794 #2796 #2833 #2837 #2839 #2844 #2848 #2856 #2857 #2859 #2876); brief ready:
   val/BRIEF_docs_builder.txt. #2822 #2827 moved to R53-F1; the 5 doc-tools docs PRs went to #2948.
8. The record: a new notes/ record of this flood; the flood-4 record's §8 (S22-Q3/Q5-Q8, S23-Q1..Q4, #2939, #2948,
   follow-up 2 closed by #2790).
9. For the Overtoad, not asked: D11's remaining GitHub differences (REFERENCE.md lists them; each needs its own count
   and inverts a landed pin); fragment case (a browser check); the juniper-doc-tools release stays theirs.
Ask the Overtoad in ONE dialog, only after anything time-critical has merged (session 23's took 6h15m).
```

## Key context (traps met in session 23)

- **CI's git is 2.56.1, this host's 2.53.0.** From 2.54 `git fetch`/`merge` start auto-maintenance that deletes a
  registration with an empty gitdir file, or one gone and older than 3 months; lanes tested 2.53 only and two carried
  tests failed on CI's git. A 2.56.1 build is at `tmp/flood4/session23/val/localmain-r2/git-2.56.1/bin/git` (put its
  directory first on PATH). Memory: `reference_git_254_auto_maintenance_prunes_worktrees.md`.
- **update-branch 422 on adjacent CHANGELOG insertions** (main and the PR both insert right after an empty
  `## [Unreleased]`): a signed upload of the resolved file still conflicts. Fix (#2939):
  `util/ad-hoc/2026-12-12_flood4_s23_unwedge_2939.py` -- set the files to main's versions, update-branch, put yours back.
  Better: re-cut BEFORE opening (`_recut.py` cherry-picks onto current main; `_open_carrier.py` refuses a stale base).
- **The sweeper is the Overtoad's**: validate before opening a PR; its nets merge what they see.
- **Builders resumed by SendMessage keep their context** (session 23 ran four rounds on one builder); a new session
  cannot resume session 23's agents: brief new ones from the lane files.
- **GitHub's POST /markdown in `markdown` mode carries heading ids** (only `gfm` omits them): ground truth for slugs.
- **Agents are told** to prepend S/tmp to GIT_CEILING_DIRECTORIES, run every git sequence from a script, write
  findings.txt (a .md Write may be refused), and keep their scratch copy first on PYTHONPATH.
- **#2747 and #2929 are the Overtoad's canopy phase-16 PRs**: never touch them.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet
git log --oneline -6 origin/main
tail -30 tmp/flood4/session23/STATE_S23.txt
gh pr view 2948 --repo pcalnon/juniper-ml --json state,mergedAt,mergeCommit --jq '{s:.state,at:.mergedAt,c:.mergeCommit.oid[0:8]}'
gh pr list --repo pcalnon/juniper-ml --state open --limit 300 --json number,author --jq 'group_by(.author.login)|map("\(.[0].author.login)=\(length)")|join(" ")'
ls tmp/flood4/session23/val/r53f1-code/
git status --short
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'flood4|hidden-scribbling-toast' --texts 1 --tools 1
```

(Run the git commands one per line: the isolation guard refuses compound ones.)

## Git status

- S: branch `worktree-hidden-scribbling-toast`, fast-forwarded to `49a57623` (#2948). Untracked: this handoff and the
  11 `util/ad-hoc/2026-12-12_flood4_s23_*.py` scripts (this handoff's PR lands them), and `tmp/`. After it merges,
  compare S's copies with main's, remove the untracked ones, and fast-forward S.
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 23

- **Landed**: juniper-ml#2939 -- `util/local_main_sync.py`, `tests/test_local_main_sync.py`, seven new
  `tests/test_local_main_*.py` suites, `.github/workflows/ci.yml`, `docs/REFERENCE.md` (0.6.103), `CHANGELOG.md`,
  `notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md`. juniper-ml#2948 --
  `juniper-doc-tools/juniper_doc_tools/check_doc_links.py`, its tests, README and CHANGELOG, `docs/REFERENCE.md`
  (0.6.104), `CHANGELOG.md`.
- **This handoff's PR**: this file (new) and `util/ad-hoc/2026-12-12_flood4_s23_{open_carrier,recut,run_suites,
  run_one_v,run_pytest,check_scratch,close_carried,unwedge_2939,wait_merge,r3_diff,repro_2878}.py` (all new).
- **Uncommitted**: `tmp/flood4/session23/` (STATE_S23.txt, briefs, every lane's outputs, land/ logs, tools/).
- **Referenced**: the flood-4 record `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` (§8
  and its Still open list); the previous handoff
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md`.
