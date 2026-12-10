# HANDOFF 2026-11-16 — P2 canopy Lane A (the Linux host): round 37's pre-launch pass frozen as `983c8963`, both lanes reported (A: 1 MAJOR; B: no MAJOR); next: archive round 37, its pass, round 38

**Written**: 2026-11-16 from 17:35Z, last edited at about 17:36Z (11:36 in America/Chicago; the file's `TZ=UTC
stat` time is the exact one) by
session `40d87071-af95-4393-af00-39b873370e8b`, in juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke`
on the Linux host (started in `flickering-wandering-rocket`; entered here by `EnterWorktree` at about 15:27Z). It took
its task from `HANDOFF_2026-11-16_canopy-phase16-round36-frozen-round37-next.md` (h1116f), untracked here. Times are
UTC.
**Scope**: Phase 16's consensus rounds and its landing.
**Merge approval**: granted in this session's task prompt ("merge approval granted"). It does not carry across
sessions: confirm with the Overtoad before the first merge.
**This file** is untracked in the worktree. It takes a SUPERSEDED banner at round 37's pass freeze and joins the
branch then, with h1116f. Never open a PR to `main` for a round handoff.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host. Round 37's pre-launch pass is frozen as the local commit `983c8963` (2026-11-16
16:24:53Z, tree `f9bcbd8b`, parent `31f33080`, round 36's pass): `util/ad-hoc/2026-11-16_phase16_ledger_round37_prelaunch_corrections.py`,
10 substitutions in 4 files (the ledger, h1025, the PR body draft, the probe-archive record). Its drafter was a FRESH
`general-purpose` Opus agent briefed by a file (`tmp/phase16-round37/orch/r37_prelaunch_pass_brief.md`), not a fork:
agent `aebfcefd5de536314`, which also built the three briefs on the freeze. Lanes 16P-R37A (`adf207b53fd8fce7e`) and
16P-R37B (`a6d0b86896e6e47af`) launched at 16:49:13Z on Opus and BOTH REPORTED SOUND-WITH-FIXES: B at 17:22:03Z (no
MAJOR, 2 MINORs, 8 NITs), A at 17:33:36Z (1 MAJOR, nine numbered MINORs and fifteen NIT bullets, where its summary
line says "12 MINORs and 18 NITs": settle the count at source in the archive, as the report's own words stand). Read
copies are in `tmp/phase16-round37/orch/reports_read/` (TEXT sha256 A `18837067…`, B `774e0b91…`; files `afb620d5…`,
`d83b6d54…`). Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-16_canopy-phase16-round37-prelaunch-frozen-reports-in-archive-next.md`
(untracked in worktree `.claude/worktrees/distributed-giggling-clarke`, branch `docs/canopy-e2e-phase16`; switch in
with `EnterWorktree(path=…)`). Read it in full, then for the forms: round 36's pass session's commands
(`tmp/phase16-round36/orch/r36_inline_cmds_5c37.md` and `_tail.md`), round 36's record (the ledger's "Round 36"
entry), round 37's pre-launch record (the ledger's newest entry before "### Matrix effect and counts"), and this
session's commands (`tmp/phase16-round37/orch/r37_inline_cmds_40d8.md`).

## Steps

1. **Verify** (commands below); `ListAgents`, `git worktree list --porcelain` (no `locked` line) and the newest file
   times here: no other live session works in this worktree.
2. **The owed repoint FIRST, before lane `o`'s archive** (Lane 16P-R37A's MAJOR 1 and Lane 16P-R37B's MINOR 1, both
   about tools no round runs, both against this session's repoint): to each tool's home round (34), in `o/` and in
   round 36's and round 35's archived copies (`util/ad-hoc/2026-11-1{5,6}_phase16_r3{5,6}_o_r3{5,6}_*`), or recorded
   as left: the brace patterns `r37_pre_sweep.py:3` and `r37_rl_build_lanes.py:110` (the latter's line already names
   round 34 too); the base-constant joins `r37_pre_fork_trial.py:22-23`, `:104`, `:118`, `r37_pre_sweep.py:16-17`,
   `:73`, `r37_pre_sweep_paras.py:15`, `r37_rl_build_head.py:18-21` (its `OUT` names round 37's existing
   `orch/r37_common_head.md`) and `r37_rl_build_lanes.py:20`; and round 36's archived `r36_pre_banner.py:37` (Lane A's
   MINOR 5). Make `r37_dead_paths.py` list (or expand) a pattern instead of skipping it silently, and add a check for
   paths joined from a base constant. Keep pre-edit copies; record each edit.
3. **Archive round 37**, as round 36's was (`r36_inline_cmds_5c37.md`, "The archive"): the report archive
   `reports/e2e-canopy-2026-09-02/consensus/2026-11-16_validator_reports_phase16_port_round37.md` by
   `o/r37_archive_reports.py` (its round words moved by hand: `lane16PR37{A,B}`), checked by
   `o/r37_archive_report_check.py`; the lanes' probes from `tmp/phase16-round37/lane16PR37{A,B}/` and their forks'
   directories, minus each report's "leave out of any archive" list (Lane A: `replay37/`, `expect983c/`, …,
   `f2/tree_983c/` is 160 MB; Lane B: `art/`, `runs/`, `diff_*`, `t40d8_*`, … — email-shaped trailers and `@` lines
   in some); then the CodeQL fixer, G5, G-TMP, compile, detect-private-key, marker and email scans. Lane `o`'s archive
   covers this round's `o/` scripts: the 102 copied, the copy and repoint tools, the drafter's five `r37_fp_*.py`
   and its `r37_pre_brief_cites.py` (Lane A's NIT: `o/r37_fp_transcript.py` was edited at 16:22:37Z after it ran,
   with no pre-edit copy). Consider Lane A's MINOR 4: session `5c37c94e`'s line-2799 `python3 -` heredoc (the
   fourteen home-round edits) wrote tracked files and is archived nowhere, the class of Lane 16P-R36A's MAJOR 1.
4. **Write round 37's pass** as round 36's (three Opus forks or fresh agents, two at a time: tools, drafting, check),
   answering every finding of both lanes; banners for h1116f (its slip: written 09:45:03Z, not "about 09:50Z"; Lane
   B's NIT 5 likes: "as read at 09:43Z" when only `main` was read then, the PRs and legs at 09:31:53Z; "Since round
   36's launch" omitting #2592 and #2594) and for this file; freeze; then round 38's pre-launch pass, briefs and lanes.
   Land Phase 16 by h1025's Remaining step 1 once a round changes nothing.

## Key context and traps

- **The repoint rule's blind spots**: `dead_paths`/`was_now` read only full literal paths, and skip `{…}`/`*` patterns
  unlisted; a path joined from a base constant (`R / "orch/…"`) is invisible to both. A directory made later (the
  drafter's `orch/fork_pre/` at 15:43:00Z) turns a "dead, made later" path live and misdirected.
- **A fresh agent briefed by a file worked** for the pre-launch pass and the briefs (one agent: ~41 min and ~23 min;
  about 1.25M subagent tokens); its brief gave rules, reads, task parts A-G and the report's form. Lane B's NIT 1: the
  record states its reason as fact; give it as the orchestrator's.
- **Since the freeze** (read 17:34:45Z): `main` `dad9f1c6`; open PRs #2598, #2599 (another arc's handoff), #2600,
  #2601 (Dependabot, 16:35Z), none sharing a path; no primary HEAD moved after 2026-11-15 11:54:34Z; the four legs on
  their guards' pids, `:8211` with no pid; the trio stopped; cascor's `main` `cf5566e1` (15:46:33Z).
- **Transcripts**: this session's and its three agents' are under this worktree's slug,
  `40d87071-…/subagents/agent-{aebfcefd5de536314,adf207b53fd8fce7e,a6d0b86896e6e47af}.jsonl`, until the session exits
  (then the primary's slug). The task line is 57 (15:24:07Z); the drafter's `Agent` call is line 981.
- **Carried traps**: the worktree guard (compound `git`; the word "digit" contains "git"); `cd` into a subdirectory
  moves the session; the pass carries no system-temp-directory literal (gate G-TMP); a banner-only fill key must stand in a template; edits to `o/`
  after lane `o`'s archive go into the archived copies too; two agents at a time; Fable spent until 2026-11-19 03:00Z;
  `MEMORY.md` is at 22.2 KB, over its 20 KB target (compact by retiring entries, never by stripping hooks).

## The Overtoad questions still open

- **The drivers' defaults menu** (h1025's G-TMP step): the session that takes the ruling opens a juniper-ml issue.
- **O13's standing parts:** the trio's restart (P3-05 and the 2026-11-13 probe record), who made the 2026-11-15 02:04Z
  pulls, who may pull the canopy primary, and the four legs' leave.
- **Gate G-TMP's placeholder pattern:** not this arc's.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # 983c8963
git rev-parse 'HEAD^{tree}'              # f9bcbd8b…
git status --short | wc -l               # 5: h1116f, this file, the three lane16PR37 briefs (untracked)
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
python3 -B util/ad-hoc/2026-11-16_phase16_ledger_round37_prelaunch_corrections.py --check   # refuses: applied
sha256sum tmp/phase16-round37/orch/reports_read/lane16PR37{A,B}_report_as_read.md   # afb620d5…, d83b6d54…
sha256sum -c tmp/phase16-round37/orch/r37_briefs_sha256_983c.txt   # three OK
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # dad9f1c6… at 17:34Z, or later
ss -ltnpH | command grep -E ':(8051|8052|8053|8058|8059|8101|8202|8211) '   # the four legs, and :8211 with no pid
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` at `983c8963` (parent `31f33080`): local and unsigned, no remote branch, no PR.
  Nothing is staged.
- **Untracked (5):** h1116f, this file and the three briefs `reports/e2e-canopy-2026-09-02/drafts/lane16PR37{,A,B}_*`.

## Changed by this session

- **Committed in `983c8963`** (5 paths): `util/ad-hoc/2026-11-16_phase16_ledger_round37_prelaunch_corrections.py`
  (new), `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`,
  `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` and
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`.
- **New, untracked:** this file; the three briefs `lane16PR37_common_brief.md`, `lane16PR37A_phase16_port_brief.md`
  and `lane16PR37B_phase16_port_brief.md` (built by the drafter).
- **Scratch**, kept under the retention ruling, in `tmp/phase16-round37/`: `o/` (102 copied tools, the copy and repoint
  tools, the moved pre-launch tools, the drafter's probes), `orch/` (`r37_prelaunch_findings.md`,
  `r37_inline_cmds_40d8.md`, `r37_prelaunch_pass_brief.md`, `r37_launch_record.md`, `r37_pre_freeze_msg.txt`, the
  facts and sweeps, `pre_hand/`, `pre_repoint/`, `fork_pre/`, `fork_briefs/`, `reports_read/`), and the lanes'
  `lane16PR37A/` and `lane16PR37B/`.
- **Outside the repo:** auto-memory `project_canopy_e2e_validation_arc_2026-08-08.md` (its round-37 status block) and
  its `MEMORY.md` hook.
