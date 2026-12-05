# HANDOFF 2026-11-15 — P2 canopy Lane A (the Linux host): round 34's reports in on `1e5ac104` (Lane 16P-R34A SOUND-WITH-FIXES, 2 MAJORs, 13 MINORs, 34 NITs; Lane 16P-R34B SOUND-WITH-FIXES, 3 MAJORs, 18 MINORs, its NITs; four MAJORs distinct), archived with 194 probes; round 34 changes owed actions, so its pass next, then round 35, both on Opus now, two agents at a time (the Overtoad's ruling of 2026-11-15, Fable being spent until 2026-11-19 03:00Z), then land Phase 16

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `65eabfc3-50d8-4a10-a3b1-0b23e835308c` wrote and froze round 34's pass from this file on 2026-11-15
> (`util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py`; round 34's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`), its fork on Opus by the Overtoad's ruling of
> 00:11:51Z. Its file's time is 00:13:48Z. Its line numbers of tracked files are `1e5ac104`'s;
> `o/r34_pre_build_pass.py:53` is a line of a scratch tool as that file then stood (`:60`, its `return` line, since
> this session edited it), its `:29` and `:73` are lines of two of round 34's lane probes as the G5 tool read them,
> before their hand edits (`:30` and `:74` in the files as archived), and its other line numbers are lines of session
> transcripts (round 34, the orchestrator's, the class of Lane 16P-R34A's MINOR 8). Since then: juniper-ml `main`,
> `16f2512b` at its read, moved to `a949d504` (juniper-ml#2567, 00:40:11Z), and to `e8c97956` (juniper-ml#2569,
> 2026-11-15 01:35:24Z) by the pass's final read, none of its paths the branch's, and canopy's, cascor's, data's and
> cascor-client's `main` moved too, data's to `706f14a2` (juniper-data#539, 00:50:33Z, after juniper-data#538 at
> 00:22:51Z); its "30 open PRs" is `gh pr list`'s default limit of 30, not a count (session `0fe90bb3`'s command of
> 00:02:56Z gave no `--limit`; 33 were open then, by GitHub's open and close times), the facts tool counting 33 at
> the pass's first read and 37 at its final read, at 2026-11-15 01:54:04Z, none sharing a path with the branch (round
> 35, Lane 16P-R35A's MINOR 4 and Lane 16P-R35B's MINOR 4); its G5 account of 136 (126 by the tool, ten by hand)
> became 137, eleven by hand, when the pass's session edited one of lane `o`'s archived scripts by hand; and no
> primary's HEAD had moved after 2026-11-14 09:52:35Z by that read (round 34's record).

**Written**: 2026-11-15 about 00:10Z (2026-11-14 in America/Chicago) by session
`0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8`, in juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke` on the
Linux host (started in `transient-honking-wind`; entered here by `EnterWorktree` on 2026-11-14 at about 23:44Z). The
Overtoad named `HANDOFF_2026-11-12_canopy-phase16-round33-frozen-round34-relaunch-next.md` (on `main`, SUPERSEDED); the
session followed its successor, `HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md`
(h1113, untracked here), whose step 3, the archive, it did. Times are UTC.
**Scope**: Phase 16's consensus rounds and its landing.
**Merge approval**: granted in this session's task prompt ("merge approval granted", 2026-11-14). It does not carry
across sessions: confirm with the Overtoad before the first merge.
**This file** is untracked in the worktree, like h1113. Both take a SUPERSEDED banner at round 34's freeze and join the
branch then. Never open a PR to `main` for a round handoff (h1113's step 5).

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: round 34 of Phase 16's review reported on the frozen local commit `1e5ac104`
(round 34's pre-launch pass, on round 33's `4963cb52`), SOUND-WITH-FIXES twice, and session `0fe90bb3` archived it:
the report archive `reports/e2e-canopy-2026-09-02/consensus/2026-11-14_validator_reports_phase16_port_round34.md` and
194 lane probes `util/ad-hoc/2026-11-14_phase16_r34_{a,b}_*.py`, fixed and scanned (below). Write and freeze round 34's
pass, which must change owed actions (four distinct MAJORs, all in h1025,
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`),
so round 35 follows it by the procedure's rule; keep going while a round changes a number, a disposition or an owed
action, applying what is already known before each launch; then land Phase 16 by h1025's Remaining step 1.
The Overtoad ruled on 2026-11-15 at 00:11:51Z (session `0fe90bb3`'s transcript, line 1617), the account's weekly Fable
limit being spent until 2026-11-19 03:00Z (sessions `db29e0f6`, line 356, and `bd3400f6`, line 448): the pass's fork
and round 35's lanes run on Opus now, two agents at a time ("Opus now, 2 at a time"; tell each lane to keep at most
two forks running at once); every round takes a pre-launch pass ("Every round", Lane 16P-R34B's MINOR 10); and the
banner on `main` is corrected by a note in round 34's record, with no PR on `main` ("Note in round 34's record", Lane
16P-R34A's MINOR 8). Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md`
(untracked in worktree `.claude/worktrees/distributed-giggling-clarke`, branch `docs/canopy-e2e-phase16`; switch in
with `EnterWorktree(path=…)`). Read it in full, then h1113
(`HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md`, untracked beside it), then
the two reports (in the report archive, or their read
copies `tmp/phase16-round34/orch/reports_read/lane16PR34{A,B}_report_as_read.md`, the same texts by sha256), then the
pre-launch pass's record (the last entry of Phase 16's Consensus record in
`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`) and the archive record's Round 33 section (the
end of `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`), the form for round 34's. Since the freeze,
the trio primaries were pulled (2026-11-13 09:49:59Z to 09:50:09Z, after O13's list closed; no session's tool call
made them) and the Overtoad ruled the two O13 questions another arc held open (session `218ff61e`, below): the pass
takes both.

## Steps

1. **Verify** (commands below), and check with `ListAgents` that no other live session works in this worktree.
2. **The Overtoad's three rulings of 2026-11-15 00:11:51Z** (goal statement) are taken: the pass carries them (h1025's
   round recipe states the pre-launch pass as the Overtoad's standing instruction for every round; round 34's record
   notes the banner's slip). Re-run the ask sweeps (`o/r34_ask_sweep.py 2026-10-25` and `2026-11-07 ""`) for any later
   answer before writing a question "open".
3. **Round 34's pass**, as round 33's was (h1113's step 4 and the round-33 reports-in handoff's form):
   - rewrite `o/r34_move_tools.py` for base `1e5ac104` (the copied round tools are still round 33's:
     `r34_build_pass.py`, `r34_rebuild_and_gate.bash`, `r34_test_builder.py`, `r34_fill_facts.py`, `r34_banners.py`,
     whose handoff name the copy tool mangled); the builder test's T1 tree is ready (`orch/tree_36ef/`); add a builder
     test for the column-0 `#` rule (Lane 16P-R34A, its calls section); fix `placeholders()` in
     `o/r34_pre_build_pass.py:53` (an unfilled name in an odd-numbered block) and the pass pattern of
     `o/r34_gtmp_branch_count.py` (it misses `…round34_prelaunch_corrections.py`);
   - a fork re-derives the findings at source and drafts the sources; copy its drafts as returned before editing;
     send the orchestrator's own additions back through a fork's check before the freeze (h1113's trap 2);
   - fill only inside a saved tool; re-read before the sources, the build and the final gate; re-measure every figure
     after the last edit;
   - the archive record's Round 34 section from "Round 34's archive" below; lane `o`'s archive takes every `o/`
     script of round 34, the pre-launch pass's tools among them (h1113's step 3: `o/r34_gtmp_branch_count.py`, the
     fork's eleven `o/r34_pre_*.py`, `o/r34_pre_{banner,build_pass,test_builder}.py`, `o/r34_pre_rebuild_and_gate.bash`
     by hand, the fork's brief builders in `orch/fork_relaunch/` and
     `orch/pr2360_probe/wobbly_tmp_pr2360/run_regression_step_local.py`), and this session's (below);
   - banners: h1113 and this file SUPERSEDED, both joining the branch at the freeze;
   - write the inline-commands list after the freeze, before the next launch.
4. **Round 35**: rebuild the briefs on round 34's freeze (`o/r34_build_common_brief.py` moved to round 35, the since
   section rewritten), launch on the Overtoad's model, archive, and pass if it changes anything.
5. **Land** by h1025's Remaining step 1, its G-TMP step ending in a signed commit of `main`'s baseline with this
   branch's files listed (the Overtoad's ruling of 2026-11-12 22:59:33Z), as the pass corrects it (Lane 16P-R34B's
   MAJOR 3, MINORs 4 and 5).

## Round 34's findings: why a pass, and the reconciler's open calls

Both reports are in the report archive verbatim. Line numbers are `1e5ac104`'s. Four distinct MAJORs, each changing an
owed action in h1025, each with its replacement text in the report:

- **The landing's resume** (Lane 16P-R34A's MAJOR 1, Lane 16P-R34B's MAJOR 2; round 33's text): `:353-354`'s "the
  script's `--dry-run` lists each group's" fails once a group has landed (`util/push_signed_commit.py:269-271` refuses
  a moved head before it prints its plan; both lanes simulated it). Run the dry run BEFORE the push, keep its output,
  and point the resume at it (both lanes' texts agree; B's adds the cost, 126 calls at 63 groups, and `pack()`).
- **Step 2's pin** (Lane 16P-R34B's MAJOR 1): `:594-600` checks the primary's `util/isolated_stack.bash` equal to
  `f694a450`'s, which it cannot be since #2360. Pin `187e3258`'s blob `9bfb8996` and `util/juniper_repo_tmp.bash`
  (`281df263`), map the cited lines; B's full replacement text. Re-read 2026-11-15 00:0xZ: `9bfb8996`, `281df263`, the
  reaper `45071e05` and the leg launcher `ec77f7b7` are the same blobs at `187e3258`, at the primary's `4a786c81` and at
  `main`'s `16f2512b`.
- **"If `main` moves … regenerate and push the baseline again"** (Lane 16P-R34B's MAJOR 3; the orchestrator's own
  addition, which no fork checked): owed only when `--update-baseline --dry-run` would write; `util/safe_merge.py`
  updates a BEHIND PR itself up to three times and then refuses. B's replacement text.
- **The reaper clause** (Lane 16P-R34A's MAJOR 2, Lane 16P-R34B's MINOR 17; the pre-launch pass's new text): `:284-286`
  "until this PR is brought up to date with `main`" becomes "is and stays" (the update is server-side; this branch is
  never rebased or reset).

MINORs, by class (each lane gives its text; take all unless noted):

- **Numbers in records** (MAJOR by the letter of the rule, MINOR by precedent; Lane 16P-R34A's classing note): "64
  lines shorter" is 60 (A6 = B21); "five figures" is four (A5 = B's NIT); "20 never ran" is 19 (A10).
- **The record's account of the pre-launch pass**: "each change … checked by the orchestrator's fork" over-claims
  (A2 = B12; B's text is fuller, naming the fills); "stored no body" (A3); the flagged calls omit the `worktree add -b`
  (A4 = B's NIT); the gloss of "Extend, then close" (B8 = A's NIT 12); line 1265 (B11, A's Could-not-check): it is the
  side agent's note on gate G-TMP matching `<name>/tmp/…` paths, which reached session `07e7105d` with the Overtoad's
  "usage credit issue resolved. continue work" (`tmp/phase16-round34/orch/r34_relaunch_launch_record.md`); no ruling.
- **h1025's G-TMP step and landing**: the PR fails G-TMP from its first run and the ordered list lacks the baseline's
  commit (B4); the regeneration needs a checkout of the PR's head, a push command and a PATCH of the PR body (B5);
  h1025's Changed list omits `conf/tmp_path_literal_baseline.json` (B20); the drivers' ruling goes to an issue no one
  is told to open (B19); "only the call shows whether it fits" (B14, juniper-ml#2054's two larger single-file commits).
- **Stale since #2360**: the parent's and O13's stack-script cites are `f694a450`'s lines (A1 = B16, with the ledger
  map's three missing arrows and `main`'s reaper's two more protected roots); the add/add reason (A7 = B18).
- **O13 and its close**: harcot's three fast-forward merges of `origin/main` on 2026-11-12 (00:44:16Z, 01:28:56Z,
  23:04:27Z) are pulls by the date rule (B7: this changes O13's list, closed at 23:11:06Z, all three before it); the
  close carried into C6, h1025 `:845-846`, item 37 and `:118` (B9); "on this host" claims more than the probes read
  (B13).
- **Facts older than the freeze**: the trio's `/tmp` logs went on 2026-11-10 and the demo legs' on 2026-11-12, their
  `/proc/<pid>/fd/1` reading "(deleted)" (B6).
- **Round 33's texts**: two window cites dated to `36ef1019` that are `1067347f`'s (A9); the G-TMP lines' reason,
  overtaken by #2360 merging first (A11, one "Recorded, not changed" line); the round-33 reports-in handoff's banner
  (A12 `main`'s fifth move, A13 "wrong when written"); the sweep correction (B15).
- **Ruled by the Overtoad on 2026-11-15** (00:11:51Z): every round takes a pre-launch pass (B10: so h1025 keeps it as an
  order, stated as the Overtoad's standing instruction, not B's "may" text); the banner on `main` is corrected by a note
  in round 34's record (A8; no PR on `main`).

NITs: Lane 16P-R34A's 34 and Lane 16P-R34B's list; most are wording, several overlap (the count at `1e5ac104` is 1,218
lines in 169 files, a listed baseline 484 files and 1,671 lines: both lanes; the docstring's PR-draft line, known).
Since the freeze, per both lanes and re-read here: `main` moved, AGENTS.md 239, "On `main` since:" to be bounded; the
juniper-ml primary pulled after O13's close (nothing owed for the list).

## Round 34's archive (for its archive section)

- **Reports:** `o/r34_archive_reports.py` (rewritten whole for the relaunch; its first-launch form in
  `orch/pre_hand/r34_archive_reports.py.launch1.txt`): session `07e7105d`, agents `a4e78eaacb7e0dd1d` (A) and
  `a189e900f9e317343` (B), `--round 1` with a marker no record holds, as round 11's resumed lanes were archived (the
  archiver labels each "not resumed", its name for a transcript read whole; the intro says each was resumed once),
  30,458 and 34,825 characters; `o/r34_archive_report_check.py` (new): each text's sha256 equals the launch record's
  and its read copy's (`r34_archive_report_check.txt`). The lanes' transcripts are under the juniper-ml primary's
  project slug, relocated at session `07e7105d`'s exit (h1113's `ls` path is stale).
- **Probes:** `o/r34_archive_lanes.py` (rewritten whole; Housekeeping excludes; its form as found in
  `orch/pre_hand/r34_archive_lanes.py.launch1.txt`) printed `TOTAL archive=194 left-out-copies=0 excluded=26381
  refused=0` (154 of lane `a`, from its root and twelve forks; 40 of lane `b`), its dry run and real run byte-identical
  (`r34_archive_{dryrun,run}.txt`, `r34_archive_dryrun_kept.txt`), dated 2026-11-14. A first dry run dated 2026-11-15
  was re-dated; its outputs are kept as `*_dated1115.txt`, equal but for the date. Not archived: lane `a`'s
  `forkD1/replay_r33.bash` and `run_build.bash` and lane `b`'s `stub_gh/gh` (the archiver takes `.py` only; round 8's
  precedent). Blob listings: round 33's 44, `4963cb52`'s, and `1e5ac104`'s, new (46).
  - **By content:** 24,725 recognised, 1,656 not (`r34_excluded_by_content.txt`).
  - **By blob** (`o/r34_by_blob.py`, its count moved to 23 by the Edit tool: round 33's 19, `4963cb52`'s, and new,
    `1e5ac104`'s and `main`'s `187e3258`'s and `f9582a74`'s, whose files the lanes' merged trees copy;
    `r34_unrecognised_by_blob.txt`): 111 not copies (106 of `a`, 5 of `b`). `o/r34_unrecognised_cmp.py`, run per lane
    (`r34_unrecognised_cmp_{a,b}.txt`): lane `b`'s five and 92 of lane `a`'s are byte copies of scratch files; lane
    `a`'s other 14 are its controls and rebuilds, each diffed against its original by `o/r34_none_diffs.py` (new;
    `r34_unrecognised_none_diffs.txt`): four one-line mutants of the spec builder (`forkA1/chk_mut_*`), two of round
    33's (`forkD1/testroot_m_*`), the pass built from the fork's drafts and from the two trial values files
    (`forkA1/build_{drafts,trial1,trial2}/`, each with its applied copy), a one-line placeholder control
    (`forkA1/ph_ctl_1`), and the move tool's first-run form (`forkD1/moveroot_run1`).
- **CodeQL:** 96 predicted alerts in 62 of the 194 (82 open-not-closed, 9 unused-local, 3 unused-import, 1
  unused-global, 1 empty-except; `r34_prescreen_probes.txt`), pre-fix copies in `orch/pre_codeql/`. The fixer
  `--round r34`, `TMPDIR` at `tmp/phase16-round34/codeql_stage/`, refused once (`a_forkA1_a1_builder_features`: an
  unused `from pathlib import Path`, a from-import it does not drop) and stopped once (`a_forkA2_a2_minimal_windows`:
  `cover_end` bound twice, renamed at the flagged line only); both were edited by hand by the Edit tool, each with a
  header line, their diffs in `r34_codeql_hand_diff_{a1_builder_features,a2_minimal_windows}.txt`; the third run fixed
  60 files (94 alerts; `r34_codeql_fix.txt`; the first two runs' outputs `r34_codeql_fix_{refused1,still2}.txt`). The
  prescreen is then silent on the 194, and 194 of 194 compile, no `.pyc` in `util/ad-hoc/`.
- **G5:** 13 lines in 13 probes (`r34_g5_check_lanes.txt`). The tool (self-test 18 of 18) rewrote 11
  (`r34_g5_apply.txt`; `--reverse` 11 of 11, `r34_g5_reverse.txt`) and refused two, lane `a`'s
  `forkD1_replay_move` (`:29`) and `forkD1_setup_testroot` (`:73`), each a `TMPDIR=` keyword argument of
  `dict(os.environ, …)`: edited by hand, each value from `Path.home()` with a header line (pre-edit copies in
  `g5_before_hand/`; diffs `r34_g5_hand_diff_a_forkD1_{replay_move,setup_testroot}.txt`). G5 then passes, 0 lines.
  **The G5 account becomes 136 (126 by the tool, 10 by hand)**, in its three living places once the pass takes it.
- **G-TMP:** by `main`'s checker and baseline (copies in `orch/pass_facts/gtmp_main/`, the same blobs as `main`'s
  `16f2512b`, `13695754…` and `372c6ce1…`), `--root .`: 13 lines in 6 probes (`r34_gtmp_lanes_after.txt`): docstring
  and placeholder-root paths, two `split("/tmp/")` lines in a classifier, and lane `b`'s `u_legs_state` (a `stat`-only
  `RUN = Path("/tmp/juniper-e2e")` and three docstring lines), left as archived: this branch's files are listed in
  `main`'s baseline at the landing (the Overtoad's ruling of 2026-11-12 22:59:33Z).
- **Scans:** `detect-private-key` passed on the 194 (`r34_detect_private_key{,_run}.txt`); the four `reports/` files
  hold none of the pinned v6.0.0 hook's ten markers whole (`r34_marker_scan_reports.txt`); the 199 new files (the 194,
  the report archive, the three briefs and h1113) hold no email or secret shape (`r34_email_secret_scan_archive.txt`).
- **This session's commands and hand edits:** `tmp/phase16-round34/orch/r34_inline_cmds_0fe9.md`.

## Since the freeze (as read 2026-11-15 00:00Z to 00:10Z; re-read before use)

- **The trio primaries were pulled** on 2026-11-13: canopy `ee265fde` → `55ac2168` (09:49:59Z), cascor `b9167bdc` →
  `66b39a5c` (09:50:08Z), data `c68e6b4c` → `3cf8867c` (09:50:09Z), and data-client at 09:50:13Z
  (`orch/pass_facts/r34_head_reflogs_1113_1115_archive0fe9.txt`). After O13's close (2026-11-12 23:11:06Z), so O13's
  list takes none, but every present-tense statement of those heads (C6, item 37, h1025's Git state and its "a restart
  under O13 would load them") must be bounded by its read; Lane 16P-R34B's MINOR 9 text already allows for it. No
  session's tool call made them (`o/r34_pull_actor.py` over 09:45Z to 10:16Z: three unrelated hits in 23 transcripts;
  `orch/pass_facts/r34_pull_actor_1113_0945_archive0fe9.txt`). Session `1b4fec84` asked the Overtoad on 2026-11-14
  (22:59Z, 23:37Z) for the versions of the juniper-cascor and juniper-canopy releases it is to cut from those very
  commits (`66b39a5c`, `55ac2168`), under an Overtoad's ruling of 2026-11-13.
- **The juniper-ml primary**, on `feat/backup-phase-d-acceptance-probe-and-finish-tool` since 2026-11-13 01:24:59Z,
  was pulled on that branch at 09:52:04Z and 10:02:42Z (pulls of a branch, not of `main`), checked out to `main` at
  10:03:32Z and pulled there at 10:03:40Z and 10:14:22Z (`pull --tags origin main`), with no session's tool call in the
  window above, so by every sign the Overtoad's, the last after the "Guarded session pulls" ruling (10:10:51Z, below);
  then four times on 2026-11-14 (04:40:26Z to 09:52:35Z, to `4a786c81`), their actors not probed. juniper-harcot was
  pulled at 2026-11-14 09:52:31Z.
- **The Overtoad's rulings of 2026-11-13** in session `218ff61e` (its round 2), O13's "two questions another arc holds
  open": the trio restart's test gate, "Probe per environment" (02:40:52Z, line 1777: after the three environments
  are upgraded, a session re-runs the probe in each and records it, and the restart proceeds on that record, on P3-05,
  with blank Sentry DSNs); and who may move the juniper-ml primary, "Guarded session pulls (Recommended)" (10:10:51Z,
  line 1808: O13's rule extended to juniper-ml, a session may fast-forward it to `origin/main` only when it is on
  `main` and clean, after checking listening ports, process working directories and run directories' pid files show
  no live stack imports it, and records the pull; sessions never switch its branch; the Overtoad's own moves stay free).
  The pass takes both into O13 and h1025's Overtoad questions.
- **`main`** is `16f2512b` (juniper-ml#2566, 2026-11-14 23:10:06Z), 150 first-parent commits past `f694a450`; its
  G-TMP checker and baseline are the blobs above. 30 open PRs; no PR or remote branch for Phase 16.
- **The four legs** listen (`:8052` 2902773, `:8053` 2913427, `:8058` 2913613, `:8059` 2913899); `:8051`, `:8101`,
  `:8202` free; triage 86 / 64 / 1 / 2 / 19.

## Key context and traps

- **Opus, two agents at a time** (the Overtoad's ruling, Fable being spent until 2026-11-19 03:00Z). Lane 16P-R34A used
  twelve forks (937 MB of scratch) and Lane 16P-R34B five at once; an agent that finished used 0.48M to 0.66M tokens
  (session `bd3400f6`'s question). Round 35's briefs must say both: the model, and at most two forks at once.
- **Session transcripts move at their session's exit**: session `07e7105d`'s now stands under the primary's slug
  (`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/07e7105d-…`), not this worktree's.
- **The CodeQL fixer's limits**, met again: it refuses a from-import and renames only the flagged binding of a name
  bound twice; hand-edit with a header line and rerun (it writes nothing on a refusal).
- **The G5 tool refuses a needle as a keyword argument** of a call (`dict(os.environ, TMPDIR="…")`): hand-edit.
- **The guard** refuses shell loops that name git, `git -C` into another checkout, and compound commands mixing
  `$(…)` with git: read other repositories' reflogs with `o/r34_head_reflogs.py` (as files).
- **MEMORY.md** edits: narrow replacements only; another session may edit it in the same minute.

## The Overtoad questions still open

- **Ruled 2026-11-15, no longer open**: the model (Opus now, two at a time), the pre-launch pass (every round) and
  the banner on `main` (a note in round 34's record).
- **The drivers' defaults menu** (h1025's G-TMP step): its ruling goes to a follow-up issue (B19 asks who opens it).
- **O13's standing parts**, less the two the Overtoad ruled on 2026-11-13 (above): the trio's restart itself (P3-05),
  who made the pulls, who may pull the canopy primary, and the four legs' leave.
- **Gate G-TMP's placeholder pattern** (`<repo>/tmp/x`): not this arc's.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # 1e5ac104
git rev-parse 'HEAD^{tree}'              # 8f435312…
git status --short | wc -l               # 200: the 194 probes, the report archive, three briefs, h1113, this file
python3 -B tmp/phase16-round34/o/r34_archive_report_check.py reports/e2e-canopy-2026-09-02/consensus/2026-11-14_validator_reports_phase16_port_round34.md   # ALL EQUAL
python3 -B util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-11-14_phase16_r34_*.py | tail -1   # 0 in 194
python3 -B util/home_path_literal_check.py util/ad-hoc/2026-11-14_phase16_r34_*.py | command grep summary:     # PASS
sha256sum -c tmp/phase16-round34/orch/r34_briefs_sha256_relaunch.txt
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
ss -ltnpH | command grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` at `1e5ac104` (parent `4963cb52`): local and unsigned, no remote branch, no PR.
  Nothing is staged.
- **Untracked (200):** the 194 probes, the report archive, round 34's three briefs, h1113 and this file.
- **Elsewhere:** juniper-ml `main` `16f2512b`; the juniper-ml primary on `main` at `4a786c81`.

## Changed by this session

- **New, untracked:** `reports/e2e-canopy-2026-09-02/consensus/2026-11-14_validator_reports_phase16_port_round34.md`;
  194 probes `util/ad-hoc/2026-11-14_phase16_r34_{a,b}_*.py`, 60 of them edited by the CodeQL fixer, 11 by the G5 tool
  and four by hand (`a_forkA1_a1_builder_features`, `a_forkA2_a2_minimal_windows`, `a_forkD1_replay_move`,
  `a_forkD1_setup_testroot`); and this file.
- **Scratch**, kept under the retention ruling, in `tmp/phase16-round34/`: the tools rewritten or new in `o/`
  (`r34_archive_reports.py`, `r34_archive_lanes.py`, `r34_by_blob.py` edited, `r34_none_diffs.py`,
  `r34_archive_report_check.py`), their prior forms in `orch/pre_hand/*.launch1.txt`, `blobs/blobs_ml_1e5ac104.txt`,
  `orch/listings/blobs_ml_{1e5ac104,187e3258,f9582a74}.txt`, the archive's and the fixes' outputs at the top level,
  `orch/pre_codeql/`, `codeql_stage/`, `g5_before/`, `g5_before_hand/`, `g5_reverse/`, `pyc/`,
  `orch/pass_facts/r34_{ask_sweep,ask_sweep_all_1107}_archive0fe9.txt`, `r34_head_reflogs_1113_1115_archive0fe9.txt`,
  `r34_pull_actor_1113_0945_archive0fe9.txt`, and `orch/r34_inline_cmds_0fe9.md`.
- **Outside the repo:** auto-memory `project_canopy_e2e_validation_arc_2026-08-08.md` (a status block) and its
  `MEMORY.md` hook.
