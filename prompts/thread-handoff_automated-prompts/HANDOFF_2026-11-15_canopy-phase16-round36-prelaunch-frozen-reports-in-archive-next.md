# HANDOFF 2026-11-15 — P2 canopy Lane A (the Linux host): round 36's pre-launch pass frozen as `b35c3e5e` (the known slip and round 35's gates clause folded in); round 36's two Opus lanes reported (A: 1 MAJOR, 7 MINORs, 12 NITs; B: 0 MAJOR, 7 MINORs, 16 NITs); next: archive round 36, then its pass, then round 37

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `6d72d0f4-739d-4198-b0d7-772e1688305f` wrote it after round 36's two lanes reported; from it, session
> `5c37c94e-9a2c-4de6-aa9e-ac88b413998a` archived round 36 and wrote and froze round 36's pass
> (`util/ad-hoc/2026-11-16_phase16_ledger_round36_corrections.py`; round 36's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its file's time is 23:59:22Z, and its
> line numbers are `b35c3e5e`'s. It was wrong when written in one matter: it gives the lanes' launch as 22:55:18Z,
> the time of the file written just before it, the two `Agent` calls being at 22:55:24Z and 22:55:28Z (session
> `6d72d0f4`'s lines 1017 and 1019; round 36, the orchestrator's). Since then: juniper-ml `main`, `6541b2cc` at its
> writing, moved to `0961e1ab` (juniper-ml#2594, 2026-11-16 00:03:50Z), and on to `9d9ec797` (juniper-ml#2593,
> 08:47:07Z) and `445ebf4e` (#2596, 09:30:09Z) by round 36's pass's final read, none of their paths the branch's; of
> the four open PRs it names, juniper-ml#2594 merged at 00:03:51Z and #2593 at 08:47:08Z, and #2404 and #2406 were
> closed unmerged at 08:06:00Z and 08:06:03Z, and the open PRs were 2 at round 36's pass's final read, at 2026-11-16
> 09:31:53Z, none sharing a path with the branch; Lane 16P-R36A's MAJOR 1, the owed action it carried, was taken,
> round 35's tail script archived by hand, as were its like, its session's fork's two scripts outside `o/` (the
> probe-archive record's Round 36 section); and its G5 account of 143 became 146 (133 by the tool, thirteen by hand)
> at round 36's archive (round 36's record).

**Written**: 2026-11-15 about 23:59Z (17:59 in America/Chicago) by session `6d72d0f4-739d-4198-b0d7-772e1688305f`, in
juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke` on the Linux host (started in `tidy-hugging-wozniak`;
entered here by `EnterWorktree` at 22:00:39Z). It took its task at 21:57:47Z (its transcript's line 58) from
`HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md` (h1115g), which stays untracked here until round 36's
freeze gives it its SUPERSEDED banner. Times are UTC.
**Scope**: Phase 16's consensus rounds and its landing.
**Merge approval**: granted in this session's task prompt ("merge approval granted", 21:57:47Z). It does not carry
across sessions: confirm with the Overtoad before the first merge.
**This file** is untracked in the worktree. It takes a SUPERSEDED banner at round 36's freeze and joins the branch
then, with h1115g. Never open a PR to `main` for a round handoff.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host. Round 36's pre-launch pass is frozen as the local commit `b35c3e5e` (2026-11-15
22:33:40Z, tree `a7c644e3`, parent `f89a60a2`, round 35's pass):
`util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py`, 8 substitutions in 4 files. It added the
check fork's eleven probes' by-hand archive paragraph to the probe-archive record's Round 35 section (h1115g's known
slip). It gave round 35's record their one CodeQL fix and both moves of the ledger's sizes in its gates paragraph (8
bytes, then 165). It moved h1025's landing figures to its tree (5,923 REST calls, 2,736 paths, 75 groups, 3,187 to the
last group, ledger 1,735,483 bytes), named itself in h1025's Git state and Changed list and in the PR body draft's
Files, and added its record (the ledger's `:18651-18777`). Round 36's two lanes ran on `b35c3e5e` on Opus (the Overtoad's
"Opus now, 2 at a time"), launched 22:55:18Z with pointer prompts, and both reported SOUND-WITH-FIXES:
- Lane 16P-R36A (agent `a90a12a0655a55864`, 23:56:55Z): 1 MAJOR, 7 MINORs, 12 NITs.
- Lane 16P-R36B (agent `a4ba67e50314046cc`, 23:30:37Z): 0 MAJOR, 7 MINORs, 16 NITs.

Lane A's MAJOR 1 is an owed action: round 35's `tmp/phase16-round35/orch/r35_tail_transcript.py` ran (03:26:52Z) and
is archived nowhere. Both lanes also correct records and two living accounts, so round 36's pass follows, then round
37 (§4 of the consensus procedure). Archive round 36 (reports, the lanes' probes, CodeQL and G5 fixes, lane `o` with
the MAJOR's script) as round 35 was archived, write round 36's pass as round 35's was (tools, drafting and check
forks, two Opus agents at a time), then round 37's pre-launch pass, briefs and lanes, and keep going; land Phase 16 by
h1025's Remaining step 1 once a round changes nothing. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md`
(untracked in worktree `.claude/worktrees/distributed-giggling-clarke`, branch `docs/canopy-e2e-phase16`; switch in
with `EnterWorktree(path=…)`). Read it in full, then:
- the two reports (`tmp/phase16-round36/orch/reports_read/`);
- the pre-launch record (the ledger's `:18651-18777`);
- `tmp/phase16-round36/orch/r36_launch_record.md` and `r36_inline_cmds_6d72.md`;
- for the forms, round 35's archive and pass: the probe-archive record's Round 35 section and
  `tmp/phase16-round35/orch/r35_inline_cmds_74ae.md`.

## Steps

1. **Verify** (commands below); `ListAgents`, `git worktree list --porcelain` (no `locked` line) and the newest file
   times here: no other live session works in this worktree.
2. **Archive round 36** as session `74ae8526` archived round 35 (`r35_inline_cmds_74ae.md`, "The archive"):
   - **Blob listings.** `cp -rp tmp/phase16-round35/blobs tmp/phase16-round36/blobs` and `git ls-tree -r
     --format='%(objectname) %(path)'` of `f89a60a2` and `b35c3e5e` into it; `orch/listings/` likewise, plus every
     commit the lanes extracted (Lane B's `x_9645/`, `x_f89a/`, `x_b35c/`; check each lane's dirs).
   - **The reports.** Rewrite `o/r36_archive_reports.py` and `o/r36_archive_report_check.py` whole for round 36 (title,
     intro, `--round`, the agents' ids, the briefs' titles as labels, a never-matching marker, the date). Use the read
     copies' TEXT sha256: A `442e39650554e3b815310da46cbb269cd86fdbdac1d6993008d62f09513ca374`, B
     `da8f4a3c03af47388599f7cdc912fb140bd3229bd85cd0773ba0955ed83898c1`. Each report is its transcript's LAST
     assistant text. **Lane A's first line is a preamble** ("Both forks have returned, …"), its `VERDICT:` line after
     it: check that the archiver and its check take the whole text and do not key on a first-line VERDICT.
   - **The probes.** Rewrite `o/r36_archive_lanes.py` for round 36 (`--round 36`, labels, each lane's excludes from
     its report's "Leave out of any archive"). Lane A's scratch is `tmp/phase16-round36/lane16PR36A/` (forks `f1/`
     and `f2/`, parts `p1/` and `p2/`); **its `p1/fig/g5root/` holds a deliberate G5 control with a home-path literal:
     never archive it**. Lane B's is `…/lane16PR36B/` (forks `forkF1/` and `forkF2/`; `replay_r36pre/` holds a copy
     of the pass; `x_*/` are extractions). Dry run, keep it, real run, `cmp`.
   - **Fixes and gates on the probes.** The CodeQL fixer `--round r36` with `TMPDIR` set to
     `tmp/phase16-round36/codeql_stage` (absolute); G5 by the rewrite tool, hand edits as `Path.home()` derivations
     whose marker gives the value's line AFTER the marker's insertion, each counted (account 143 now); G-TMP by
     `main`'s checker and baseline; compile; `detect-private-key`; the email and secret scan.
   - **Lane `o`, with Lane A's MAJOR 1.** `ln -s ../blobs o/blobs`. Before the archive: repoint the three dead
     docstring paths the copy moved (Lane A's MINOR 5: `o/r36_spec_build.py:10` and `o/r36_gtmp_branch_count.py:19` to
     round 35's `orch/pre_move/r35_*.py`, `o/r36_tools_run.py:6` to round 32's `orch/pre_hand/r32_tools_run.py.txt`;
     Lane B's NIT 9 counts twelve `pre_hand/`/`pre_move/` such paths: check them all); copy the forks' scripts into
     `o/` (`o/r36_copy_fork_scripts.py`, round 35's form: `orch/fork_briefs/fb_cite_check.py` and `fb_debug_guard.py`;
     `orch/fork_pre/` holds no script, Lane A's NIT 5). Archive `tmp/phase16-round35/orch/r35_tail_transcript.py` by
     hand (`o/r36_archive_py_by_hand.py`, round 35's label, blob `430c19b6`), with prescreen, G5, G-TMP and compile,
     and record it in the Round 35 section with Lane A's text and in round 36's.
3. **Round 36's pass** as round 35's was (`r35_inline_cmds_74ae.md`, "The pass"):
   - **Forks** (two at a time): a tools fork (`o/r36_move_tools.py` from round 35's, the builder test first, the
     banner tool for h1115g and this file from kept pre-banner copies); a drafting fork (every finding re-derived at
     source, the spec sources, the record, the archive section, the docstring, the banners; it may stop at its
     200-turn limit: resume it by `SendMessage`); then a check fork on the orchestrator's later edits and values.
   - **Reads** with NEW suffixes only: `pass1`, `final` (this round used `pre1`, `prefinal`, `launch`).
   - **Sizes.** Round 36's pre-launch record states the ledger's own size (`:18719`), so "the ledger's sizes are only
     in h1025" no longer holds (Lane B's NIT 7): fill equal-length placeholders, measure, fill the measured values, or
     predict a wording change by wrapping the filled record at 118 after a byte-for-byte control.
   - **G-TMP.** h1025's count for the pre-launch tree is owed to this pass; Lane B's NIT 3 gives a SUBLINES text that
     adds it without reflowing onto the drivers' run-directory literal.
   - Archive the check fork's probes BEFORE the final measure; measure; gate; pre-commit; freeze.
4. **Round 37**: its pre-launch pass (the Overtoad's "Every round"), its briefs and two Opus lanes.

## The reports, in brief (verbatim texts in `orch/reports_read/`; line numbers `b35c3e5e`'s)

- **Lane A's MAJOR 1** (its fork F1's, re-derived): `tmp/phase16-round35/orch/r35_tail_transcript.py` (42 lines,
  03:26:47Z) was run once by session `71f42d9f` (its line 285, 03:26:52Z) and is in no archive; the probe-archive
  record's `:1980-1983` names that session's own scripts without it. Its like in round 36: `orch/fork_briefs/`'s two.
- **Shared by both lanes** (one fix each):
  - the gates clause is credited to the session; h1115g's "Also consider" (`:70-72`) raised it first (A's MINOR 1,
    B's MINOR 1; the docstring and freeze message to be recorded);
  - round 35's "no fork checked" list (`:18518-18523`) omits the eleven probes' archive and fix (A's MINOR 3, B's
    MINOR 3);
  - `:18627`'s `:17632-17647` and `:18192` are `9645cbbc`'s lines (A's MINOR 6, B's MINOR 5);
  - the pre-launch gates bullet's trial 2 and trial 3 values (A's MINOR 2, B's NIT 2);
  - "the second fork's check" for the third, the check fork (`:18593`, `:18513`; B's MINOR 2, A's NIT 11);
  - the copy tools' dead docstring paths (A's MINOR 5, B's NIT 9);
  - h1115g's banner slips: "about 13:56Z" (13:53:55Z); the docstring's pointing; G5 and G-TMP listed as after the fix;
    "the ledger's sizes are only in h1025" (A's NIT 8, B's NIT 7).
- **Lane B alone:**
  - MINOR 4: "neither took up" is false (round 35's report archive, `:398`);
  - MINOR 6: no living text says what the trio restart's probe is or where its record goes (O13 `:661-664`; h1025
    `:683`);
  - MINOR 7: C6, h1025's trio history and item 37 stop before the 2026-11-15 02:05Z pull batch;
  - NITs, among them: the rewritten clause's cite holds no size (cite the pack sims); the record's "waits for" list
    omits its gate script; `--jq` prints an email-shaped trailer while the head is `f694a450` (`| head -2`); the
    precedent's margin (137,109 bytes); `:8211` listening with no pid.
- **Lane A alone:**
  - MINOR 4: `f89a60a2`'s freeze message overstates the check fork's reach (record);
  - MINOR 7: the drafting fork's runs end at 13:11:06Z, not 13:09:43Z;
  - NITs, among them: "(below)" for "(above)" (`:18765`); the seven Cursor drafts closed 21:36:33-54Z (why 9 became 2);
    the squash and merge times; the siblings' heads at round 35's final read; four more short window lines.
- **Errors in round 36's briefs, not the artifact:** the common brief repeats MINOR 1's credit; Lane A's brief says
  `size_predict/record_wrapped_control.txt` equals `orch/r35_record_wrapped.txt`, which round 35's final build
  overwrote (it now equals `record_wrapped_new.txt`). Keep them out of findings; record them as the briefs'.

## Key context and traps

- **Never reuse a read suffix or a gate output's name** within a round's directory.
- **The worktree guard refuses compound Bash that names git** (several git calls, `&&` chains, process substitution,
  `$(cat …)`): run plain commands, or a small tool in `tmp/phase16-round36/o/`. A `cd` into a subdirectory moves the
  session's cwd: use absolute paths.
- **Two agents at a time** (the Overtoad's ruling of 2026-11-15 00:11:51Z); Fable is spent until 2026-11-19 03:00Z.
- **Transcripts move at their session's exit** to the juniper-ml primary's project slug. This session's lanes and its
  fork (`a87a01113712dc2a7`, which built the pre-launch pass and the briefs) are under this worktree's slug,
  `6d72d0f4-…/subagents/`, until then.
- **Since the launch:** `main` moved to `6541b2cc` (juniper-ml#2592, the release-train fix, 23:36:06Z); open PRs are
  #2404, #2406, #2593 (22:39:13Z, publish one-artifact) and #2594 (23:34:27Z, a handoff), none checked against the
  branch's paths after the lanes' reads (none shared then); no primary's HEAD moved after 11:54:34Z by the lanes'
  reads; the four legs listen, the trio stays stopped.
- **The copy tool's check is not a path check by itself:** round 36's listed every moved path as NOW / WAS /
  NEITHER / PATTERN, but only the NEITHER and PATTERN ones were read by eye; WAS hides a kept copy that the new round
  has not made (Lane B's NIT 9).

## The Overtoad questions still open

- **The drivers' defaults menu** (h1025's G-TMP step): the session that takes the ruling opens a juniper-ml issue.
- **O13's standing parts:** the trio's restart (P3-05 and the 2026-11-13 "Probe per environment" record), who made
  the 2026-11-15 02:04Z pulls, who may pull the canopy primary, and the four legs' leave.
- **Gate G-TMP's placeholder pattern:** not this arc's.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # b35c3e5e
git rev-parse 'HEAD^{tree}'              # a7c644e3…
git status --short | wc -l               # 5: h1115g, this file, the three lane16PR36 briefs (all untracked)
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
python3 -B util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py --check   # refuses: applied
sha256sum tmp/phase16-round36/orch/reports_read/lane16PR36{A,B}_report_as_read.md   # f2e6dc7a… / 6a82808b… (files)
# each read copy is its report's text plus one trailing newline; the TEXT sha256 the archive check compares is
# 442e3965… (A) and da8f4a3c… (B), as each *_as_read_stdout.txt prints
sha256sum -c tmp/phase16-round36/orch/r36_briefs_sha256_b35c.txt   # 3 OK (one line is not a hash)
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 6541b2cc… at 23:58Z, or later
ss -ltnpH | command grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` at `b35c3e5e` (parent `f89a60a2`): local and unsigned, no remote branch, no
  PR. Nothing is staged.
- **Untracked (5):** h1115g, this file, and the three briefs
  `reports/e2e-canopy-2026-09-02/drafts/lane16PR36{_common_brief,A_phase16_port_brief,B_phase16_port_brief}.md`.
- **Elsewhere, as read at 23:58Z:** juniper-ml `main` `6541b2cc`; 4 open PRs; the four legs on their guards' pids.

## Changed by this session

- **Committed in `b35c3e5e`** (5 paths): the pass and the four files it edits,
  `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`,
  `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` and
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`.
- **New, untracked:** the three `lane16PR36*` briefs and this file.
- **Scratch**, kept under the retention ruling, in `tmp/phase16-round36/`:
  - `o/`: `r36_copy_tools.py` and its 99 copies (six of them moved for the briefs by the fork, `r36_facts.py`'s dates
    by this session), with `r36_copy_tools_stdout.txt`;
  - `orch/`: `r36_prelaunch_findings.md`, `r36_inline_cmds_6d72.md`, `r36_copy_tools_check.txt`,
    `r36_pre_freeze_msg.txt`, `r36_launch_record.md`, `r36_launch_{time,main}.txt`, `r36_briefs_sha256_b35c.txt`,
    the pre-launch pass's sources, values and gate outputs, `pass_facts/`, `pre_hand/`, `reports_read/`, and the
    fork's `fork_pre/` and `fork_briefs/`;
  - the lanes' `lane16PR36A/` and `lane16PR36B/`.
- **Outside the repo:** auto-memory `project_canopy_e2e_validation_arc_2026-08-08.md` (its round-36 status block) and
  its `MEMORY.md` hook.
