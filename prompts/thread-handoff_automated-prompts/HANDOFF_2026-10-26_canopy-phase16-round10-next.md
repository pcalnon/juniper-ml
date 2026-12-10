# HANDOFF 2026-10-26 — P2 canopy Lane A (the Linux host): the /tmp directive handled, Phase 16's rounds 8 and 9 done and frozen; next, round 10, then land the PR

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and, as this file's Scope line says, supersedes it once that PR merges; h1025's Supersedes
> line names this file. Session `8f251e5a-b99a-4166-a0bc-57ef62ceceed` ran rounds 10 and 11 from this file on 2026-10-26
> (Phase 16's Consensus record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`); their lanes'
> scratch is in this worktree's gitignored `tmp/phase16-round10/` and `tmp/phase16-round11/` (round 13, Lane
> 16P-R13A). Each later round follows h1025's Remaining step 1. Of its Overtoad
> questions, the Overtoad answered one in that session: merge approval, for Phase 16's PR and for the eleven `/tmp` PRs
> once each is green, #2360 after Phase 16 lands and its baseline is regenerated. That session also recorded the
> Overtoad's rulings on `tmp/` (the doc-link checker and local Docker builds ignore it, pytest does not, full-tree and
> log copies may live there, and a work arc's files there are kept until no arc or record needs them and they are
> archived as needed), and the Overtoad's later revision that a counting script deliberately searches the repo with
> `tmp/` excluded, or `tmp/` alone, or, only for a stated edge case that needs both, both, which replaced
> "grep/find counts include `tmp/`". The others stand, except its O13 question and its worktree-removal condition,
> which the parent's O13 and the ledger's item 29 supersede (rounds 11 and 12, Lanes 16P-R11A, 16P-R11B and
> 16P-R12B).

**Written**: 2026-10-26 by session `ed80dc09-fc97-4932-be11-a4369b2c58e2` in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. It started in `wondrous-sauteeing-horizon` and
switched with EnterWorktree. It wrote this at a phase boundary, after round 9's freeze, with no agent running.
**Scope**: Phase 16's consensus rounds and its landing, as `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` scoped
them, and the follow-ups of the Overtoad's 2026-10-26 `/tmp` directive. The Linux host's Lane A handoff for the work after
the merge is `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` ("h1025"), which lands
with the PR and supersedes this file once it merges.
**Predecessor**: `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, in the tree since round 8 with a SUPERSEDED banner.
**Merge approval**: none granted in this session. Ask the Overtoad.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: finish Phase 16's consensus rounds, then land its PR. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md` (juniper-ml). Read it in
full, then h1025. Work in the SAME worktree,
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, branch
`docs/canopy-e2e-phase16` (switch with EnterWorktree if the session starts elsewhere): it holds ten local freeze
commits that exist nowhere else. Run the verification commands first. **No file is ever written under `/tmp`** (the
Overtoad's directive, 2026-10-26): scratch goes in this worktree's gitignored `tmp/phase16-round<N>/`, and every command
that creates temp files runs with `TMPDIR` set (the SessionStart hook sets it; if `echo $TMPDIR` is empty, prefix
`TMPDIR=/home/pcalnon/Development/python/Juniper/juniper-ml/tmp`).

1. **Round 10.** Its briefs are ready and untracked: `reports/e2e-canopy-2026-09-02/drafts/lane16PR10_common_brief.md`,
   `lane16PR10A_phase16_port_brief.md` and `lane16PR10B_phase16_port_brief.md`. Launch two `general-purpose` agents in
   one message, each prompted with the full text of its lane brief.
2. **When both report:**
   - archive the reports with `util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py --round 1`, `--session-dir`
     = your session's directory under
     `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/`,
     `--marker "PHASE16-PORT-ROUND10-NO-RESUME-MARKER"`, title and intro as round 9's, and
     `--out reports/e2e-canopy-2026-09-02/consensus/2026-10-2X_validator_reports_phase16_port_round10.md`. If it
     refuses a secret shape, read the match: a bare `AGE-SECRET-KEY-` prefix takes `--allow-shape <agent>=AGE-SECRET-KEY-`;
   - put 21 blob listings in `tmp/phase16-round10/blobs/`: round 9's 20 from `tmp/phase16-round9/blobs/`, plus
     `git ls-tree -r 0f552d03 --format='%(objectname) %(path)'`;
   - archive the lanes' probes with `util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py` (dry run
     first; one `--exclude` per Housekeeping directory and per copied tool), split the excluded with
     `…_excluded_by_content.py`, run `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r10`, rewrite
     home-path literals with `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --apply` (all-or-nothing:
     hand-edit a refused file with a marker line, as round 9 did `r9_b_p04`), and grep the whole key markers.
3. **Round 10's pass.** Re-derive every finding at source before taking it. Write
   `util/ad-hoc/2026-10-2X_phase16_ledger_round10_corrections.py` in round 9's form, anchored on `0f552d03`, with
   round 10's record and its archive run. Apply it, then: the triage prints 86 / 64 / 1 / 2 / 19 (5 open P1, 14 open
   P2); `util/ad-hoc/2026-10-26_phase16_orchestrator_table_cells.py` on every touched file; no added line over 512
   characters; `git add -A`; pre-commit over `git diff --cached --name-only f694a450` with
   `SKIP=juniper-check-doc-links`, through `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`, then
   `juniper-check-doc-links` with the hook's arguments and `--exclude tmp`; G5 (`python3 util/home_path_literal_check.py`,
   after `git add -A`); the CodeQL prescreen on every `.py`; and `…_email_secret_scan.py` over the path list. Freeze
   with `git -c commit.gpgsign=false commit -F <message file>`. Repeat until a round changes no number, disposition or
   owed action (§4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`).
4. **Land with h1025's recipe** (Remaining step 1), its new G-TMP step included (juniper-ml#2360). Ask the Overtoad before
   `python3 util/safe_merge.py --pr N --execute`. Then update the memory. Never delete `docs/canopy-e2e-phase16` or
   any `provenance/*` ref; O2 decides.

## Completed (this session)

- **The Overtoad's `/tmp` directive** (2026-10-26: no file under `/tmp`; every repo writes to its gitignored `tmp/`).
  - Cause, measured: `/tmp` is a tmpfs, and `systemd-tmpfiles-clean` deletes files untouched for 10 days
    (`q /tmp 1777 root root 10d`). It had emptied `/tmp/juniper-e2e` of every pid file and the data venv.
  - The seven live servers are guarded: pid files under `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/` and
    `e2e-legs-2026-10-10/`, written 19:26:55Z after each listener's cwd and interpreter matched. The reaper's dry run
    then printed 0 to reap and 5 protected.
  - Host settings: `/tmp/` in every `juniper-*` repo's `.git/info/exclude`. `~/.claude/settings.json` holds
    `env.CLAUDE_CODE_TMPDIR` and a SessionStart hook that exports `TMPDIR`, `TMP`, `TEMP` and
    `GIT_CEILING_DIRECTORIES` per repo; a real new session was shown to get both. The original is at
    `~/.claude/settings.json.bak-2026-10-26`.
  - The rule is in the parent `Juniper/AGENTS.md` (Cross-Project Conventions, "Temporary files") and in
    `~/.claude/CLAUDE.md`.
  - Eleven signed PRs, none merged: juniper-ml#2360 (launcher env, fixed e2e run directory, reaper roots, gate G-TMP,
    and the convention doc `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`),
    juniper-canopy#774, juniper-recurrence#225, juniper-deploy#263, juniper-k8s#14, juniper-slacker#1, juniper-data#494,
    juniper-data-client#244, juniper-cascor#728, juniper-cascor-client#187 and juniper-cascor-worker#217.
- **Round 8** (two lanes on `33d3605e`; both SOUND-WITH-FIXES, 5 MAJORs between them). The pass:
  `util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py`, 32 substitutions in 6 files. The freeze: `76d5f2c7`.
  What it found: the guards end the reaper rule; O13 loses its `/tmp` options; item 35's processes need guards.
- **Round 9** (two lanes on `76d5f2c7`; both SOUND-WITH-FIXES, 7 MAJORs between them). The pass:
  `util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py`, 33 substitutions in 8 files. The freeze: `0f552d03`.
  What it found: round 8's unrecorded actions; the leg restart's own launch settings; that only a stop, or a restart
  under the experiment root with a `TMPDIR` under 80 characters, ends the `/tmp` writes; the check made in the run's
  environment; and the landing's G-TMP step.
- **Gates at `0f552d03`.** pre-commit passes on all 667 PR paths with the link check skipped, and the link check passes
  on 1,655 files with `--exclude tmp`. G5 counts 651 literal lines, equal to the baseline. The prescreen predicts 0
  alerts in 532 `.py` files. The scan finds no email and the 5 known false positives.

## The Overtoad questions asked in this session, not yet answered

- **Merge approval** for the eleven `/tmp` PRs above. #2360 and Phase 16 must not both land without one of them
  refreshing `conf/tmp_path_literal_baseline.json` (h1025's G-TMP step).
- **O13, the trio.** It still writes under `/tmp/juniper-e2e` (the cascor log is past 505 MB). The choices: stop it;
  restart it under the experiment root, which loses the cascor's in-memory network (a snapshot resumes it without its
  metrics history); or let it write until a named date or item.
- **The legs.** Restart them now, as item 29 now prescribes, or let them log under `/tmp` until item 35's drives?
- **Terminals.** Add a `~/.bashrc` hook so interactive shells get a per-repo `TMPDIR`? Today they default to `/tmp`.
- **A stray file.** Lane 16P-R8A over-printed transcript lines into a cached tool output that holds an email address:
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/ed80dc09-fc97-4932-be11-a4369b2c58e2/tool-results/bc49sjfav.txt`.
  Delete it?
- **Carried:** canopy's five reflog-only commits (O2); no canopy write without a yes.

## Key context and traps

- **The freezes.** `3050eaec`, `486e05ba`, `5b6fdb57`, `45f3281f`, `11966d19`, `78e5fd8f`, `9c285e55`, `33d3605e`,
  `76d5f2c7` and `0f552d03`, the last being round 10's input. All are unsigned and local, on
  `docs/canopy-e2e-phase16` only. The landing pushes new signed commits with the same trees.
- **The lanes' scratch is in this worktree's `tmp/`** from round 8 on (`tmp/phase16-round8/`, `-round9/`). `git
  worktree remove` deletes it: keep the worktree until the last round's archive. Round 10's lanes read round 9's.
- **The link-check hook walks the tree**, so it scans the lanes' scratch and fails. Skip it in pre-commit and run it
  separately with `--exclude tmp`.
- **The G5 rewrite is all-or-nothing.** A refused file (a literal in a chained call) blocks the whole batch: apply to
  the rest, then hand-edit it with a marker line that gives the archived text. G5's whole-scope mode reads
  `git ls-files`, so it passes vacuously on unstaged files: check by name, or after `git add -A`.
- **The shell guard** refuses heredocs and `python -c` text that mention git, loops running git or `gh`, and `env` or
  `sed` with computed values. Use the Edit tool, literal paths, and Python scripts that name no git in their text.
- **A session started before the hook has no `TMPDIR`.** Its env folder is read only at startup.
- **G-TMP** (juniper-ml#2360): this branch's `util/ad-hoc/` files hold 222 literal lines in 84 files at `76d5f2c7`,
  more at `0f552d03`. h1025's Remaining step 1 says what to do in each merge order.
- **The MEMORY.md hook** asks for 17.1 KB; the Overtoad's target is 20 KB; the index is about 19.9 KB.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
echo "TMPDIR=[$TMPDIR]"     # juniper-ml's tmp/ in a session started after the hook; empty in an older one
git status --short          # untracked: the three lane16PR10 briefs and this file
git log --oneline -3        # 0f552d03, 76d5f2c7, 33d3605e
git log -1 --format=%G?     # N: a local freeze
git branch --list 'provenance/*' 'docs/canopy-e2e-phase1*' -v
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7     # 86 / 64 / 1 / 2 / 19, open P1 5, open P2 14
gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all   # [] until landing
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '
grep -H . ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid
ls tmp/phase16-round9/
```

## Git state

- **juniper-ml, this branch.** `docs/canopy-e2e-phase16` is at `0f552d03`, cut from `main` `f694a450`. There is no
  remote branch and no PR. Nothing is staged. Untracked: the round-10 briefs and this file. The local refs are
  unchanged: `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12` (both `1c38266a`), and
  `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`.
- **juniper-ml, the `/tmp` PR.** #2360, branch `fix/repo-tmp-dir-2026-10-26`, head `e331326e` (three signed commits).
  Its lane's worktree is `.claude/worktrees/agent-a15c3e16b55091310`; the worktree `wondrous-sauteeing-horizon` holds
  this session's first scratch, now carried by #2360.
- **Other repos.** One branch each for the ten `/tmp` PRs; nothing written to any primary checkout's tracked files.

## Changed by this session

- **Rewritten by rounds 8 and 9:** the ledger, `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
  (Phase 16's records of rounds 6 to 9, items 29 and 35, its instruments); in `prompts/thread-handoff_automated-prompts/`,
  h1025, `HANDOFF_2026-10-03_canopy-consolidated.md` (A1, A2, A9, O13), `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`,
  `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` (new to the
  tree, with a SUPERSEDED banner); `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` and
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`.
- **New outside the passes:** the two passes; `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`; 49
  archived probes (`util/ad-hoc/2026-10-26_phase16_r{8,9}_*.py`); the round-8 and round-9 report archives in
  `reports/e2e-canopy-2026-09-02/consensus/`; the `lane16PR8*`, `lane16PR9*` and (untracked) `lane16PR10*` briefs; and
  this file (untracked). Edited: `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py` (its header and docstring).
- **Outside the repo:** `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, `/home/pcalnon/Development/python/Juniper/AGENTS.md`,
  every repo's `.git/info/exclude`, the guard pid files, and in auto-memory `feedback_never_write_to_tmp_use_repo_tmp.md`,
  `reference_tmp_is_tmpfs_reboot_kills_the_isolated_stack.md`, `project_canopy_e2e_validation_arc_2026-08-08.md` and
  `MEMORY.md`.
