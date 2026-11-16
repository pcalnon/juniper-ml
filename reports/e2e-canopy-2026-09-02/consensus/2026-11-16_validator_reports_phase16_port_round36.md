<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 36 — validator reports (verbatim)

Two lanes reviewed the frozen local commit b35c3e5e (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 36's pre-launch pass, on round 35's f89a60a2, and with it round 35's pass, which no lane had reviewed: the 8 substitutions in 4 files of util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py, which the pre-launch session's fork (agent a87a01113712dc2a7) drafted, built and gated, with no lane's report behind it, by the owner's standing instruction of 2026-11-15 00:11:51Z ("Every round"): the probe-archive record's paragraph for round 35's check fork's eleven probes, archived by hand (the round-36 handoff's known slip); round 35's record's account of their one CodeQL fix and of both moves of the ledger's sizes in its gates paragraph (8 bytes, then 165); h1025's landing figures on the pass's tree (5,923 REST calls in 75 groups, 2,736 paths, the ledger 1,735,483 bytes); the pass in h1025's Git state and Changed list and in the PR body draft's Files; and its record; and round 35's pass, the 48 substitutions in 6 files of util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py, its 100 lane probes, the orchestrator's 116 scripts, two gate scripts and its check fork's eleven probes, and its two new banners. Round 36 was launched on b35c3e5e on 2026-11-15 at 22:55:18Z by session 6d72d0f4-739d-4198-b0d7-772e1688305f, from the goal statement of prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md, both lanes on claude-opus-5-5 (the owner's ruling of 2026-11-15 00:11:51Z, "Opus now, 2 at a time"), with juniper-ml main at edea2eb1 (juniper-ml#2591, 13:33:42Z); each prompt pointed to its lane brief and the common brief by path and sha256 rather than carrying the brief verbatim (tmp/phase16-round36/orch/r36_launch_record.md; the briefs' sha256 in orch/r36_briefs_sha256_b35c.txt). Neither lane was resumed, so each report below is its transcript's last assistant text: in each transcript the only plain-string user record is its prompt, line 1. Lane 16P-R36B reported at 23:30:37Z and Lane 16P-R36A at 23:56:55Z; Lane 16P-R36A's report opens with a line written before its VERDICT line, archived as written. Archived by session 5c37c94e-9a2c-4de6-aa9e-ac88b413998a from ~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/6d72d0f4-739d-4198-b0d7-772e1688305f/subagents/, where session 6d72d0f4's transcript stands since its exit. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR36_common_brief.md and lane16PR36{A,B}_phase16_port_brief.md.

## Lane 16P-R36A — replay and re-derivation, on the freeze b35c3e5e, of the two passes no lane has reviewed: round 36's pre-launch pass (replay, builder check, values, four gate runs, the slip's and the clause's evidence, record, figures), then round 35's pass (replay, the tools fork's move, the drafting and check forks and the edits after them, values, five gate runs and the size prediction, build and windows, records, lane o's archive, banners, figures)

*agent `a90a12a0655a55864` · round 1 · last-assistant-text (not resumed) · 16960 chars*

Both forks have returned, and I have re-derived the load-bearing findings from both (F1's MAJOR, its MINORs 2 and 3, and F2's three MINORs). I also found that round 36's own `orch/fork_briefs/` holds two scripts outside `o/`, the same class as F1's MAJOR, for round 36's archive to take. Here is my report.

VERDICT: SOUND-WITH-FIXES

Short names, as the briefs use them: **the ledger** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`; **h1025** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`; **the archive record** = `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`; **the parent** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`; **the round-36 handoff** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md` (untracked); **the pass** = `util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py`; **round 35's pass** = `util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py`. Line numbers are `b35c3e5e`'s unless I say otherwise. Fork F1 took items 15 and 18, fork F2 items 10, 11, 12 and 17; I took everything else, and re-derived each of their load-bearing findings myself.

## Findings

### MAJOR 1 (Part 2): a script round 35 ran is archived nowhere (F1's finding, re-derived)
- **Claim.** The archive record's Round 35 section (`:1980-1983`) gives session `71f42d9f`'s own scripts as "`r35_pre_main_cites.py`, `r35_pre_blob_paths.py` and `r35_pre_grep_rev.py`". Lane `o`'s archive and run classes cover `o/` only.
- **Evidence.**
  - `tmp/phase16-round35/orch/r35_tail_transcript.py` exists (mtime 03:26:47Z, 42 lines). The session's own Bash call at its line 285 (03:26:52Z) ran it on session `65eabfc3`'s transcript.
  - Nothing at `b35c3e5e` holds it. No tree path has its blob `430c19b6`, no round-35 archived body equals it, no archived name contains `tail_transcript`, and `o/r35_archive_run.txt` never names it.
  - `git grep -l tail_transcript b35c3e5e` finds only `lane16PR35_common_brief.md`.
- **Fix (an owed action).** At round 36's archive, archive it by hand under the archiver's header, as the check fork's eleven were, and run the prescreen, G5, G-TMP and the compile on it. Then insert after "`r35_pre_grep_rev.py`" at `:1983`: ", and `orch/r35_tail_transcript.py`, written outside `o/` and run once at 03:26:52Z on session `65eabfc3`'s transcript, which lane `o`'s archive therefore missed (round 36, Lane 16P-R36A), archived by hand in round 36".
  - Round 35's archived `.py` files then number 228. The new paragraph's "227" stays true of the fixer's run.
  - **Its like, for round 36's archive:** `tmp/phase16-round36/orch/fork_briefs/fb_cite_check.py` and `fb_debug_guard.py` sit outside `o/`. Take them as round 35's `r35_copy_fork_scripts.py` took the brief fork's `fb_*.py`.

### MINOR 1 (Part 1): the gates clause is credited to the session, but the round-36 handoff had already named it
- **Claim.**
  - The ledger `:18661-18662`: "beside the one slip that handoff records and a clause of round 35's gates paragraph".
  - The ledger `:18685`: "(the session's finding)".
  - The pass's docstring `:18`: "the clause of round 35's gates paragraph that session 6d72d0f4 found".
- **Evidence.** The round-36 handoff `:70-72` reads: "Also consider: the record's `GATES` says the first final run's sizes were moved by "this paragraph's final wording"; the four-run wording moved them eight bytes and the five-run wording 165 more (`orch/size_predict/`)". The common brief repeats the misattribution.
- **Fix.**
  - At `:18661-18662`: "beside the slip that handoff records and the clause of round 35's gates paragraph that it asks to be considered (its "Also consider", `:70-72`), which the session confirmed at source;".
  - At `:18685`: "(the round-36 handoff's "Also consider", confirmed by the session)".
  - The frozen docstring cannot be edited: record it under "Recorded, not changed".

### MINOR 2 (Part 1): the gates bullet misstates trial 2's values (the class of round 35's Lane 16P-R35A MINOR 1)
- **Claim.** The ledger `:18739-18744`: trial 2 ran "on the final values but for the ledger's two sizes …"; trial 3 ran "on those values again".
- **Evidence.**
  - `r36_pre_values_trial2.json` differs from trial 3's in `GATES` (1,986 against 2,257 characters; its wording describes three runs).
  - Trial 3 differs from the final values only in `LBYTES` and `LENC`.
  - The fork's own `orch/fork_pre/fp_inline_cmds.md` says trial 3 took "`GATES` in four runs' words".
- **Fix.**
  - For trial 2: "on the final values but for the ledger's two sizes and this bullet's own account of the runs, then of three, the landing's other figures being those measured on the first run's tree".
  - For trial 3: "on the final values but for the ledger's two sizes, placeholders of the final values' widths (`r36_pre_gate_trial3.txt`)".

### MINOR 3 (Part 2): "no fork checked" omits the eleven probes (F2's finding, re-derived)
- **Claim.** The ledger `:18518-18523` lists what the session wrote after the check fork returned.
- **Evidence.** The list leaves out the by-hand archive of the eleven probes (13:40:54Z) and the fixer's edit (13:41:07Z). Both came after the check fork's last record (13:39:56Z).
- **Fix.** End the list with "…this clause, and, outside the pass, the by-hand archive of the check fork's eleven probes and the CodeQL fixer's edit of one of them, from 13:40:54Z to 13:41:14Z)".

### MINOR 4 (Part 2): `f89a60a2`'s freeze message overstates the check fork's reach (F2's finding, re-derived)
- **Claim.** The message's lines 8-10: "the values filled at the build checked at source by a check fork before this freeze".
- **Evidence.** The fork checked `r35_fill_values_final1.json`. Eleven keys changed after it: `CHECKFORK`, `FINALMAIN`, `FINALT`, `GATES`, `LBYTES`, `LENC`, `NFIRST`, `NPATHS`, `NREST`, `OTOOLSRAN` and `SWEEPT`.
- **Fix.** A commit message cannot be edited, so record it under round 36's "Recorded, not changed", pointing to the ledger `:18518-18523`, which states it correctly.

### MINOR 5 (Part 2, and round 36's tools): the copy tools' dead paths (F2's finding, re-derived and extended)
- **Claim.** The archive record `:1994-1995` names the move's fix as "a path that the copy tool had moved to a round-35 file that does not exist".
- **Evidence.**
  - Round 35's pre-move copies held three such paths, all replaced by the move: `pre_move/r35_fill_facts.py:14`, `r35_build_pass.py:12` and `r35_gtmp_branch_count.py:21`.
  - The archived `util/ad-hoc/2026-11-15_phase16_r35_o_r35_tools_run.py:9` (in the freeze) still names a `tmp/phase16-round35/orch/pre_hand/r35_tools_run.py.txt` that does not exist.
  - Round 36's copies carry three more: `tmp/phase16-round36/o/r36_spec_build.py:10` and `r36_gtmp_branch_count.py:19` (`orch/pre_move/r36_*`, absent), and `r36_tools_run.py:6` (`pre_hand`, absent).
- **Fix.**
  - At `:1994-1995`, "a path" should read "three paths, in the fill, build and G-TMP count tools' docstrings".
  - Record the archived `tools_run` docstring.
  - Before round 36's archive, repoint round 36's three copies to round 35's `orch/pre_move/r35_*.py` and round 32's `orch/pre_hand/r32_tools_run.py.txt`.

### MINOR 6 (Part 2): two cites carry `9645cbbc`'s line numbers (F1's finding, re-derived)
- **Claim.** The ledger `:18627`: "(`:17632-17647` and `:18192`; its MINOR 12)".
- **Evidence.** `:17632-17635` closes round 33's record, and `:18192` falls in round 34's.
- **Fix.** "(`:17636-17651` and `:18226`, `9645cbbc`'s `:17632-17647` and `:18192`; its MINOR 12)".

### MINOR 7 (Part 2): the drafting fork's run span ends early (F1's finding, re-derived)
- **Claim.** The archive record `:2033-2034`: "from 12:21:36Z to 13:09:43Z".
- **Evidence.** The fork's transcript has runs at 13:10:06Z (line 725) and 13:11:06Z (line 735).
- **Fix.** "to 13:11:06Z".

### NITs
1. The ledger `:18765` says "the same count (below)", but the count is in the gates bullet above it (`:18732-18756`). Use "(above)". The error was already in trial 1's record.
2. The ledger `:18703-18704` says "The open PRs numbered 2 at the session's read" without saying why round 35's 9 fell to 2: seven Cursor drafts were closed unmerged from 21:36:33Z to 21:36:54Z, a pre-freeze fact not in the artifact. Insert after "session's read": ", the seven other Cursor drafts open at round 35's final read (juniper-ml#2471, #2476, #2477, #2486, #2488, #2500 and #2501) having been closed unmerged from 21:36:33Z to 21:36:54Z,".
3. The ledger `:18692`: "(juniper-ml#2591, 13:33:42Z)" gives the squash commit's time. Use "13:33:42Z, the squash commit's time; merged 13:33:43Z".
4. The ledger `:18692-18693`: the siblings' `main` "stood where round 35's final read found it", but round 35's record (`:18436-18438`) gives only the first read's heads (F1 found this too). Add there: "; by the final read cascor's is `67588488` (13:15:14Z) and cascor-client's `e8aa7361` (12:23:11Z), none pulled".
5. The ledger `:18729` places "the fork's helpers" in `orch/fork_pre/`, and the docstring `:40-41` puts "tools" there. That directory holds no script (9 txt, 3 diff, 1 md). Use "the fork's reads and inline commands, no script," at `:18729`; record the docstring.
6. The docstring `:33`: "for 2026-11-06 to 2026-11-18" is the facts tool's date list, which runs past both reads. Record it.
7. Four more short lines of `:1859`'s class are unrecorded. Each ends a window of round 35's, and the next line's first token fits on it:
   - h1025 `:349` (50 characters, a max-end stop) and `:364` (23);
   - the parent `:532` (109 of 135) and `:714` (53).

   Add these to "Recorded, not changed".
8. For the round-36 handoff's banner:
   - its `:68-69` lists G5 and G-TMP among the checks after the CodeQL fix, but they ran before it, at 13:41:03Z (the cause of the fork's first-draft slip);
   - its `:70-72` "Also consider" is the gates clause.
9. Round 35's record `:18442`: "run again at 2026-11-15 13:42:53Z". The sweeps started at 13:41:19Z and 13:41:20Z and were still running at 13:42:41Z. Use "run again from 13:41:19Z (written at 13:42:53Z)".
10. Round 35's docstring gives `main` "from `11cac1af` to `f181856f`"; its record follows `main` to `edea2eb1`. Record it.
11. F2's and F1's NITs, verified at source by them; take their texts from their returns:
    - the inline-commands file was "written after this freeze" (archive record `:2007-2008`);
    - the drafting fork's compaction (12:48:07Z), stop and resumption (13:07:27Z) are not recorded;
    - the move tool's docstring misses five builder-test moves;
    - the check fork is called "a second fork" (ledger `:18513`, `:18593`);
    - `rd_sweep_bytes.txt` holds half the figures it is cited for (`:18470-18471`);
    - "outside the pass" omits the report archive and the three briefs (`:18570-18576`);
    - `r35_build_lanes.py`'s origin is not given (`:1987`).
12. The findings note (`tmp/phase16-round36/orch/r36_prelaunch_findings.md`) repeats slip (b). It is a scratch file, but it is cited as read whole.

**Errors in the briefs, not the artifact:** the common brief repeats MINOR 1. The lane brief calls `size_predict/record_wrapped_control.txt` "equal to `orch/r35_record_wrapped.txt`"; the final build overwrote that file, which now equals `record_wrapped_new.txt`.

## What I checked and found correct

**Part 1**
- **Replay.** `--check` matches 8 of 8 and writes nothing. The applied result equals `b35c3e5e` 4 of 4, and a second run refuses. The diff is 5 paths.
- **Builder test.** It reproduces its stdout and P2 spec, and reads only inside its root. P1 and P2 together suffice: the copy differs from round 35's builder only at docstring lines 10 and 63.
- **Full build.** Reproduced byte for byte: the pass, the stdout and all 11 intermediates.
- **Windows.** My verifier re-derives all 8 blocks from the rule. The Git-state growth (17 lines into 18) is the rule's, and only the named words moved.
- **Values.** The files hold 20 and 11 names. All 13 filled values are true at source. Trial 3's tree (`dec27dcb`) measures the final ledger, 1,735,483 bytes.
- **Gates.** The four runs agree as stated, apart from MINOR 2. The G-TMP window drop was the right call: the count is unchanged and h1025 says "recount". The record's account of the first build (`:212-235`, with the literal at `:230`) is true.
- **Gate script, build tool, builder test.** Each diff against its copied form is as described.
- **The new paragraph and the slip's evidence.** The eleven archived probes equal their sources, except one CodeQL fix (its pre-fix copy equals the source). The times 13:40:55Z, 13:41:03Z, 13:41:07-09Z and 13:41:13-14Z hold. 227 = 70 + 30 + 116 + 11. The sizes 1,722,026, 1,722,034 and 1,722,199 hold, and so does the prediction.
- **The record against its sources.** Line 58 (21:57:47Z, holding the phrase) and line 714 (22:07:58Z) hold, as do the facts, the sweeps (27 and 50, the kept diff reproduced), the reflogs, the PR counts 3 / 18 / 12, the legs, the owner's quote and the `:1859` and `:47` cites.
- **Figures.** The pack simulation on both commits gives the stated numbers. G-TMP is 1,353 in 180, per file equal to the kept run. The link check's 1,793 tracked files plus 1 untracked give 1,794. The scan's ten shapes are round 33's.
- **Shape and gates.** Widths and backticks are clean, and all 97 ledger tables count clean. Triage gives 86 / 64 / 1 / 2 / 19 (5 / 14). On the pass, the prescreen is silent, G5 passes (and fails a planted control) and it compiles.

**Part 2**
- **Item 9.** The replay is 48 of 48 (17 / 19 / 6 / 2 / 3 / 1), 6 of 6 identical, and the second run refuses. The kept replay agrees. 242 = the 6 files, the pass and 235 others. Every block names its source.
- **Item 13.** Every value matches its source. The commits' trees match the kept tree files. The prediction reruns to 1,722,199 and 2,296,268, and it is sound (the ledger states no size of its own). The first final run's outputs were moved aside at 13:49:26Z.
- **Item 14.** The last build reproduces, the pass and 13 intermediates byte for byte. All 46 windows re-derive with no defect.
- **Item 16.** Lane `o`'s 116 equal their sources: 107 exactly, 7 differing only by the fixer, 2 by the archiver's shebang layout. The dry run equals the real run. The pinned shellcheck 0.10.0 passes both gate scripts. All 227 compile, and the prescreen is silent. No file of the 242 holds a whole private-key marker.
- **Forks.** F1 and F2 found the rest of items 10 to 12, 15, 17 and 18 correct, as their returns detail.

**Since the freeze** (re-read at about 23:06-23:17Z)
- `main` is still `edea2eb1`.
- juniper-ml#2593 opened at 22:39:13Z. None of its 19 paths is the branch's. There are now 4 open PRs.
- No primary's reflog has moved since 21:56:41Z.
- The four legs listen under the same pids.
- Phase 16 has no PR or remote branch.
- `b35c3e5e` merges cleanly with `origin/main`.
- None of this makes the artifact false.

## Housekeeping
- **Scripts I wrote.** In `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round36/lane16PR36A/`: `blobcmp.py`, `valdiff.py`, `valword.py`, `tx_narrow.py`, `wincheck.py`, `deadpaths.py`, `batch_split.py`, `batch_tree.py`, `linkscope.py`, `shape.py`, `reflog_since.py`, `compile_all.py`, `marker_scan.py`, `seams.py` and `wait_returns.py`.
  - The forks' scripts are in `…/lane16PR36A/f1/s/` and `…/lane16PR36A/f2/`.
  - Fork briefs: `fork_brief_common.md`, `fork_brief_f1.md` and `fork_brief_f2.md`. Their returns are kept in `f1/return.md` and `f2/return.md`. Working notes are in `part1_findings.md`.
- **Leave out of any archive** (extractions, copies, controls), under `…/lane16PR36A/`:
  - `p1/{replay,f89,b35,ext,btest,fullbuild,fc_archived,fig}` and `p2/{replay35,f89six,build35,sizepred,o_archived,bash_archived,ab_archived,tree_r35_242,pyc227}`;
  - `p2/block_words.py` (a copy) and `consensus_proc.md`;
  - F1's `x/` and `copies/`, and F2's listed directories.
  - **`p1/fig/g5root/`** holds a deliberate G5 control whose file contains a home-path literal. It must never be archived.
- **Could not check.**
  - Session `71f42d9f`'s and its fork's commands after 04:49:44Z.
  - Lane A's line 1751, the lanes' and forks' models, and the "200-turn" figure: not allowed reads.
  - I ran no ask sweep: it reads transcripts beyond Sources.
- **Bounds.**
  - My `tx_narrow.py` bash mode also prints Edit/Write paths. F1's return cites a Write at `71f42d9f`'s line 279, a read the common brief allows only for that session's fork. MAJOR 1 does not depend on it.
  - Narrow read: I tested line 58 of this round's session for the phrase "merge approval granted" as a boolean only.
- **Guard refusals.** Two compound git commands (variables and several git calls; git with process substitution). I split each.

---

## Lane 16P-R36B — adversarial on round 36's pre-launch pass, which no lane has read, and on round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved; then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record

*agent `a4ba67e50314046cc` · round 1 · last-assistant-text (not resumed) · 24870 chars*

VERDICT: SOUND-WITH-FIXES

Lane 16P-R36B, on the freeze `b35c3e5e` (tree `a7c644e3`). Both brief hashes matched. I found no MAJOR, seven MINORs and sixteen NITs. Round 36's pre-launch pass is accurate in every figure and replays exactly. Its faults are in how its record credits the gates clause, in a weak cite in the clause it rewrote, and in an error two lines above that clause, which it left. Round 35's record has four more account errors (fork F1, re-derived), and two living accounts in the parent and h1025 are stale (fork F2, re-derived).

Line numbers are `b35c3e5e`'s. Files:
- "the ledger": `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- "h1025": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- "the parent": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- "the round-36 handoff": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md` (untracked)
- "the archive record": `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`

## Findings

### MINOR 1. The pre-launch record credits the gates clause to the session; the round-36 handoff had already raised it (Part 1, items 3 and 6)
- **Claims.**
  - The ledger, `:18660-18662`: "found nothing new that makes the freeze false, beside the one slip that handoff records and a clause of round 35's gates paragraph".
  - The ledger, `:18685`: "the run the clause cites shows the first move only (the session's finding)".
  - The same credit appears in the pass's docstring (`util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py:18`, "that session 6d72d0f4 found") and in the freeze message.
- **Evidence.**
  - The round-36 handoff (file time 13:53:55Z), lines 70-72: "Also consider: the record's `GATES` says the first final run's sizes were moved by "this paragraph's final wording"; the four-run wording moved them eight bytes and the five-run wording 165 more (`orch/size_predict/`)."
  - The session's `tmp/phase16-round36/orch/r36_prelaunch_findings.md` (22:07:20Z) lists the clause as its own and does not name the handoff.
- **Fix.**
  - At `:18661-18662`, replace "and a clause of round 35's gates paragraph;" with "and a clause of round 35's gates paragraph, which that handoff also put to it ("Also consider"), the session confirming both at source;".
  - At `:18685`, replace "(the session's finding)" with "(the round-36 handoff's "Also consider", confirmed at source by the session)".
  - Record the docstring and the freeze message as frozen.

### MINOR 2. The run list the pass rewrote still says "the second fork's check"; the check fork was the session's third (item 2; fork F1, re-derived)
- **Claims.**
  - The ledger, `:18593-18594`: "on the first final values, before the second fork's check (`r35_gate_final1.txt`)".
  - The ledger, `:18513`: "which a second fork of the session checked at source before the freeze".
- **Evidence.**
  - Session `74ae8526` made three fork calls: line 1636 at 12:17:28Z ("Move round 35's copied tools"), line 1638 at 12:17:53Z ("Re-derive round 35 findings, draft sources") and line 2427 at 13:26:31Z ("Check orchestrator edits and values at source"). It resumed the drafting fork by `SendMessage` at 13:07:27Z (my `p05_agent_calls.py`).
  - The archive record (`:2012`) says "tools fork, drafting fork and check fork".
  - The pass's window started at `f89a60a2`'s `:18594`, two lines below `:18592` "before the second fork's", so the pass reread this run list and kept the error.
- **Fix.**
  - `:18593`: "before the second fork's" → "before the third fork's".
  - `:18513`: "which a second fork of the session checked" → "which the session's third fork, its check fork (agent `adaeaee81d70294fe`), checked".
  - `:18497`: "the session's other fork, which ran on Opus beside the drafting fork (agent `a50ee73708067a265`)" → "the session's tools fork (agent `a50ee73708067a265`), the first of its three, which ran on Opus beside the drafting fork".

### MINOR 3. Round 35's record lists what no fork checked, but leaves out the eleven probes' archive and fix: the same omission as the slip the pass took (item 1; F1, re-derived)
- **Claim.** The ledger, `:18518-18523`: "no fork checked what the session wrote after it returned: the edits that took them (…), the final read's values (`r35_fill_values_final.json`), the landing's figures measured on the final tree, `GATES`, `OTOOLSRAN` …, and this clause".
- **Evidence.**
  - The check fork's last record is at 13:39:56Z.
  - After that, the session archived the eleven probes (line 2520, 13:40:54Z). The fixer then rewrote `fc_sweep_answered` (line 2543, 13:41:07Z), and the session staged the files (line 2547).
  - The frozen `fc_sweep_answered` blob differs from its `pre_codeql_fc/` copy by a `_p16_lines` helper and a fourth comment line at the top (my `p01_fc_archive_verify.py`).
  - The pass added the eleven's fix to the change list (`:18575`) but not to this list.
- **Fix.** After "the final read's values (`r35_fill_values_final.json`)," insert "the check fork's eleven probes, archived by hand at 13:40:54Z, and the CodeQL fix of one of them at 13:41:07Z (the probe-archive record's Round 35 section),".

### MINOR 4. "neither took up" is false (item 14; F1, re-derived)
- **Claim.** The ledger, `:18619-18620`: round 34's 121-character docstring line, "which round 35's pre-launch record left for round 35's lanes and neither took up".
- **Evidence.** The round-35 report archive (`reports/e2e-canopy-2026-09-02/consensus/2026-11-15_validator_reports_phase16_port_round35.md`), `:398`, inside Lane 16P-R35B's report (which starts at `:186`): "Round 34's pass's docstring `:11` (121 characters) … leaving it as frozen is right."
- **Fix.** Replace "and neither took up, as frozen" with "and Lane 16P-R35B found right to leave (round 35's report archive, `:398`), as frozen".

### MINOR 5. Two undated cites in round 35's record give `9645cbbc`'s lines (items 7 and 14; F1, re-derived)
- **Claim.** The ledger, `:18627`: "(`:17632-17647` and `:18192`; its MINOR 12)".
- **Evidence.** At `9645cbbc`, `:17632` opens round 34's pre-launch record and `:18192` is "the frozen text what was known…". At `f89a60a2` and `b35c3e5e` that text is at `:17636-17651` and `:18226`; `:17632` now falls in round 33's record and `:18192` in round 34's. Round 35's pass dated exactly this class elsewhere ("`:438` at `1e5ac104`").
- **Fix.** "(`:17636-17651` and `:18226`; `:17632-17647` and `:18192` at `9645cbbc`; its MINOR 12)".

### MINOR 6. A session cannot check the trio restart's gate from the text (item 12; fork F2, re-derived)
- **Claims.**
  - The parent's O13, `:661-664`: "a session re-runs the probe in each and records the result, and the restart proceeds on that record, on P3-05, with blank Sentry DSNs".
  - The parent's C6, `:513-515`, and O13, `:588`, refer to "the probe record".
- **Evidence.**
  - No living text names the probe, where its record is kept, or which versions the upgrade targets.
  - h1025 has no "P3-05", "probe record", "Sentry" or "DSN" at all (grep count 0). Its step 2 defers the restart to O13 (`:683`), and neither text's restart commands blank any DSN.
  - The probe is identified only in the question of session `218ff61e` at line 1765, which a later session can read only by tool.
- **Fix** (F2's text, checked by me against its call):
  - In O13 `:663`, after "records the result", insert: " (the question's "per-lock Sentry probe", which sends secrets in headers and cookies and checks what reaches Sentry, never exercising the relays; the upgrade is of juniper-observability and juniper-service-core; neither the ruling nor this file says where the record is kept, so the session that makes it names the place, its time and each environment's versions in its summary)".
  - In h1025 `:683`, after "The trio's restart is the owner's (O13)", insert: ", and waits for P3-05 and for the probe record of the owner's ruling of 2026-11-13 (O13), its `--up` run with no Sentry DSN set for any of the three services".

### MINOR 7. The living accounts of the trio primaries' pulls stop one batch short (item 12; F2, re-derived)
- **Claims.** These three passages end at the 2026-11-13 pulls, "as read at 2026-11-15 01:54:04Z":
  - the parent's C6, `:533-538`;
  - h1025's trio-primary history, `:965-973`;
  - item 37 in the ledger, `:19225-19228`.

  Round 35's pass reopened all three passages for Lane 16P-R35B's NIT 14 and added an unbounded data-client clause.
- **Evidence.**
  - The reflogs, read as files (`p06_reflogs.py`), show a 2026-11-15 batch: canopy `55ac2168` → `528efa3c` at 02:05:18Z, data-client → `27b5f2f5` at 02:05:45Z, data → `706f14a2` at 02:05:55Z and cascor → `f97ea0c5` at 02:05:57Z.
  - `git -C juniper-canopy diff --stat 55ac2168 528efa3c` covers the v0.10.0 release (15 files). Under `src/` outside `src/tests/` it changes `src/__init__.py` and `src/canopy_constants.py`, which a restart would load.
  - Round 35's pre-launch record already carries the batch (`:18275-18281`).
- **Fix** (F2's text, verified):
  - Append to C6 after "…Lane 16P-R35B's NIT 14)": ", and all four once more on 2026-11-15 from 02:05:18Z to 02:05:57Z, in a batch of ten primaries' pulls of which no session's transcript records a tool call, canopy to `528efa3c` (`src/__init__.py` and `src/canopy_constants.py` its only files under `src/` outside `src/tests/`), data-client to `27b5f2f5`, data to `706f14a2` and cascor to `f97ea0c5` (nothing in `juniper_data/` or cascor's `src/` outside their tests; round 35's pre-launch record)".
  - Add the same clause to h1025 `:973`.
  - Add to item 37, before its closing parenthesis: "; and at `528efa3c` from a pull on 2026-11-15 at 02:05:18Z, by no recorded actor, that changed nothing under `src/` outside `src/tests/` but `src/__init__.py` and `src/canopy_constants.py`".

### NITs
1. **The rewritten gates clause cites, for "eight bytes", a run whose output holds no size; and "this five-run form" is no longer the paragraph's wording** (the ledger, `:18597-18601`; item 2).
   - All three of `tmp/phase16-round35/orch/r35_gate_{final2,final_first,final}.txt` hold no ledger size.
   - The sizes are in `pass_facts/r35_pack_sim_final2.txt` (1,722,026), `_final_first.txt` (1,722,034) and `_final.txt` (1,722,199). My diffs of the measured trees confirm that only the gates paragraph changed each time.
   - The frozen clause was imprecise, not false: the final values' wording did move the sizes, but its cite showed only the first eight bytes. Correcting a record is within practice, and the pass tags its insertion.
   - Text I would freeze: "with those figures, whose ledger sizes this paragraph's wording then moved, by eight bytes in its four-run form (`r35_gate_final_first.txt`; the sizes in `pass_facts/r35_pack_sim_{final2,final_first}.txt`) and by 165 more in the five-run form round 35 froze, predicted by wrapping the filled record (`tmp/phase16-round35/orch/size_predict/`; round 36's pre-launch pass); and with the ledger's sizes in that wording, as measured on its own tree (`r35_gate_final.txt`; `pass_facts/r35_pack_sim_final.txt`)."
2. **"on those values again" for trial 3 is imprecise** (the ledger, `:18743-18744`).
   - `r36_pre_values_trial3.json` differs from `_trial2.json` in `GATES` alone: the bullet's own text went from three runs to four, 1,986 to 2,257 characters.
   - The ledger moved from 1,735,108 bytes (trial 2's tree) to 1,735,483 (trial 3's).
   - Fix: "on those values, its own gates text rewritten for four runs (`r36_pre_gate_trial3.txt`), the ledger moving from 1,735,108 bytes on the second run's tree to 1,735,483 on the third's (`pass_facts/r36_pre_pack_sim_trial{2,3}.txt`)".
3. **The reason given for leaving the G-TMP count out holds only for a plain GROW window** (the ledger, `:18766-18768`; item 4).
   - The builder offers an optional `maxend` (its `GROW … [maxend]` rule) and SUBLINES blocks with `\n`, either of which adds the count with no reflow and no literal.
   - Leaving the count out is within "Every round": nothing in the text becomes false, the step says "recount on the final tree", and round 35's pre-launch pass did the same.
   - For round 36's pass, a SUBLINES block on h1025 `:214`, replacing its one line with three (115, 115 and 32 characters):
     - `     (`tmp/phase16-round35/orch/r35_gtmp_branch_count.txt`), the same on the tree round 36's pre-launch pass froze,`
     - `     its pass holding none (`tmp/phase16-round36/orch/r36_pre_gtmp_branch_count.txt`); each round's pass and probes`
     - `     add more, so recount on the`
   - Add "and on the tree round 36's pre-launch pass froze the same" to the second list (`:353-356`).
4. **The record's list of what waits for round 36 omits this pass's gate script** (the ledger, `:18729-18731`; items 4 and 13). Append: "; so do its gate script, archived by hand as `…_r36_o_r36_pre_rebuild_and_gate.bash`, and that name in h1025's Changed list (`:1056-1057`) and the PR body draft's `util/ad-hoc/` entry (`:72`), beside round 34's and round 35's". Nothing else is left for round 36 in any record.
5. **The resume's `--jq` prints an email address in the case the step names.**
   - h1025 `:433`: `--jq '.commit.sha, .commit.commit.message'`. While the head is still `f694a450`, that prints its whole message, which holds one email-shaped trailer (counted, not printed). This runs against the file's own "prints no email address" practice (round 19).
   - Fix: append ` | head -2` to the code span, with "(the sha, then the subject; `head -2` keeps any trailer out)". This adds no backslash, which was round 35's reason for not taking the lane's `split` form.
6. **The precedent's margin is unstated** (h1025 `:427-430`; item 9).
   - 1,872,592 − 1,735,483 = 137,109 bytes. The last two passes grew the ledger by 36,695 (round 35's) and 13,284 (round 36's pre-launch), so the margin lasts about three rounds.
   - Append after "MINOR 8)": "; 137,109 bytes above the ledger on the tree round 36's pre-launch pass froze, so before the push compare `git cat-file -s` of the ledger at `HEAD` with 1,872,592: above it, no signed commit in this repository has carried as much".
7. **The round-36 handoff's slips, both confirmed, and others like them, for its banner** (item 3).
   - (a) "about 13:56Z" (line 3): its file time is 13:53:55Z.
   - (b) "and the pass's docstring point to that section" (line 70): the docstring names the eleven only as "archived by hand".
   - Like slip (b), the record's source `r36_prelaunch_findings.md` repeats it ("to which round 35's record … and the pass's docstring point").
   - Line 69 lists G5 and G-TMP with the after-fix files (`r35_fc_{prescreen_after,g5,gtmp,compile_after}.txt`). Both ran before the fix (13:41:03Z), the slip the pre-launch fork then made in its own first draft.
   - Line 76, "the ledger's sizes are only in h1025", was true at `f89a60a2` and is false since `b35c3e5e`: the new record states its own tree's size (`:18719`, 1,735,483 / 2,313,980). Round 36's pass must again use equal-length placeholders, as the pre-launch fork did ("1,740,000", "2,320,000").
   - Banner text: "It gives its writing as "about 13:56Z"; its file's time is 13:53:55Z. It says round 35's pass's docstring points to the archive record's Round 35 section for the eleven probes; only round 35's record does. It lists G5 and G-TMP with the checks made after the CodeQL fix; both ran before it, at 13:41:03Z. Its "the ledger's sizes are only in h1025" stopped holding at `b35c3e5e`, whose record gives the ledger's own size. Its "Also consider" raised the gates clause that round 36's pre-launch pass corrected."
8. **Step 2's `:8211` rule covers only a listener with a pid** (h1025 `:691`).
   - At 23:14Z, `ss` showed `127.0.0.1:8211` listening with no pid.
   - `f694a450`'s `recurrence_port_precheck` uses `port_in_use` and refuses `--up --with-recurrence` on any listener (`:425-431`, `:556-560`). That is safe, but a session following the step as written is blocked.
   - Append: "; and if it shows a listener with no pid, `--down` leaves it but an `--up` given `--with-recurrence` refuses at that pre-check, so set the variable for that `--up` too".
9. **Round 36's tool copy moved docstring paths to kept copies that do not exist** (not in the freeze; round 36's archive will carry them).
   - `tmp/phase16-round36/o/r36_spec_build.py:10` now says round 35's copy "is kept as `tmp/phase16-round36/orch/pre_move/r36_spec_build.py`"; no such directory exists. Eleven more moved `pre_hand/` and `pre_move/` paths are missing, of 180 moves. `orch/r36_copy_tools_check.txt` lists them without flagging any.
   - The round-36 handoff's step 2 asked for "check every path it moves".
   - The record's "round 35's builder copied unmoved" (`:18711`) is true of its code (P1) but not of its two moved docstring lines.
   - Record this at round 36's archive.
10. (F1, re-derived) Round 35's closing paragraph (`:18646-18650`) omits several classes of change: the Git state and pull history, the G-TMP counts, the landing's figures and precedent, how the G5 markers read, C6/A4, and the lists. Its "§4 requires round 36" stands.
11. (F1) `:18632`, "which no frozen text makes": round 35's three briefs are tracked and archived as sent. Read "no living text".
12. (F1, re-derived) h1115f's banner gives GitHub's merge times (01:57:40Z, 02:15:25Z, 02:29:06Z) unlabelled, beside labelled squash-commit times (the commits are at :39, :24 and :05). Add "; GitHub's merge times".
13. (F1) Neither round 35's record nor the archive section mentions the drafting fork's stop at its 200-turn limit (13:06Z) and its resumption by `SendMessage` at 13:07:27Z.
14. (F2) h1025 `:973-975`, "any later pull … follows" the ruling of 2026-11-01: that ruling binds sessions. Read "any later session's pull".
15. (F2) The recipe's "ask if it no longer fits" (`:131`) names no trigger. Add "ask before the first launch after that time".
16. Round 35's record, "item 29, which defers to O13 and h1025's step 2" (`:18624-18625`): item 29 names only O13 (`:18868`); O13's commands wait for step 2's pin. Read "which defers to O13, whose commands wait for h1025's step 2's pin".

## What I checked and found correct
- **Item 1.** Each sentence of the new archive-record paragraph and of the record's slip paragraph is true at source:
  - all eleven probes are under the archiver's three header lines, each body's sha256 its source's;
  - one prescreen alert; the fixer's "1 of 227", where 227 = 70 + 30 + 127 by `--round r35`'s glob;
  - G5 (`util/home_path_literal_check.py`) and G-TMP ran at 13:41:03Z, before the fix; the prescreen and compile ran after it, at 13:41:13-14Z.
  - Only MINOR 3's list still needs the eleven. The archived docstring needs nothing: it gives no fix counts for any set and stays as frozen.
- **Item 2.** The arithmetic holds: 1,722,026 → 1,722,034 → 1,722,199, with predicted 1,722,199 / 2,296,268 and wrapped 30,997 − 30,832 = 165. Only the gates paragraph changed between the measured trees.
- **Item 3.** "Nothing new" holds at `b35c3e5e`, re-read at 23:03-23:16Z:
  - `main` is `edea2eb1`: 1,040 paths in 173 commits since `f694a450`, none shared; `merge-tree` is clean.
  - No HEAD moved after 11:54:34Z, and no fetch after 21:56:41Z.
  - At `edea2eb1`: the checker and baseline are `13695754` / `372c6ce1`; `ci.yml` has `:180` / `:183`; `AGENTS.md` says 260; the ten scripts the landing and step 2 run are the same blobs as at `187e3258`.
  - The legs listen on their guards' pids; the trio's ports and directory are empty.
  - No PR and no remote branch exist.
  - New since the brief: juniper-ml#2593 (22:39:13Z) touches `ci.yml` and `AGENTS.md` (260 → 261 if it merges), but none of the branch's paths or those scripts; #2592 gained `docs/REFERENCE.md` (still 12 distinct paths).
  - The 22:06:15Z owner call is another arc's.
- **Item 5 (and 9).** All figures reproduce from blob sizes by `pack()`'s rule:
  - 75 groups, the largest other group 249,892 bytes;
  - 5,923 = 1 + 6×75 + 2×2,736; the last mutation comes after 3,182 calls and is verified by 3,187;
  - 4×⌈1,735,483/3⌉ = 2,313,980; `f89a60a2` gives 5,921 / 3,186;
  - tree `a7c644e3` is `573a6166`'s.
  - Every cited script line holds. Retries add 3 calls per failed attempt. The budget is shared: 3,451 of 5,000 were left at 23:12Z.
- **Item 6.** My replay on `f89a60a2`'s four files gives 4 of 4 identical, and a second run refuses. Every gates figure matches `r36_pre_gate_final.txt`. All 39 branch commits are unsigned and on no remote. The Git state's other clauses still hold.
- **Item 7.** No living cite points into a moved range. Every cite there sits in a dated record (`:15181` to `:18553`). The new record's `:1899-1902`, `:1859` and `r35_build_stdout.txt:47` hold.
- **Item 8.** The `--jq` prints the sha, then the subject, "…, signed upload i/N -- …" (`:114`; `push_signed_commit.py:278`). The slashed `branches/` endpoint works (tested on #2593's branch). The resume works after any stop and after a second one.
- **Item 9.** The precedent holds: `cba09c0b` is verified (`web-flow`), on #2054's branch and not on `main`, adding 1,872,592 bytes. Its parent added 1,638,062. `8bed2b44` is verified and touches the ledger alone.
- **Items 10 and 11** (F2): every quote in the recipe is the option's words. The G5 account is 143 = 130 + 13, with names and figures equal in all three living places. Leaving round 34's two markers as archived is right.
- **Items 13-16.** The landing's order fits the scripts. The compare API's 300-file fallback is stated. Round 36 will add its probes, lane `o`'s tools (the pre-launch tools among them), its gate scripts, its report archive, its briefs, the bannered handoff and its pass; the landing's formulas and `git cat-file -s` cover them. F1 places every round-35 finding, so "Not taken: none" stands. Sweeps of the claim classes found nothing stale beyond the findings above.

## Housekeeping
- **Scripts** (in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round36/lane16PR36B/`): `p01_fc_archive_verify.py`, `p02_session_bash_cmds.py`, `p03_pack_groups.py`, `p04_line_cites.py`, `p05_agent_calls.py`, `p06_reflogs.py`, `p07_class_sweep.py`, `p08_word_delta.py`.
  - Fork F1's are in `…/lane16PR36B/forkF1/`: `f1_dump_subs.py`, `f1_wdiff.py`, `f1_agent_calls.py`, `f1_phrase_lines.py`, `f1_supersedes_count.py`, `f1_values_keys.py`, `f1_ask_headers.py`.
  - Fork F2's are in `…/lane16PR36B/forkF2/`: `f2_agent_calls.py`, `f2_ask_headers.py`, `f2_g5_classify.py`, `f2_g5_figures.py`, `f2_marker_lines.py`, `f2_reflogs.py`, `f2_show.py`.
  - Their returns: `…/forkF1/forkF1_return.md` and `…/forkF2/forkF2_return.md`.
- **Leave out of any archive** (extractions, copies and controls; several are `.py`, which the archiver would take):
  - directories: `x_b35c/`, `x_f89a/`, `x_9645/`, `x_fc_f89a/`, `replay_r36pre/` (it holds a copy of the pass), `gtmp_check/`;
  - extracted scripts: `codeql_fixer.py`, `push_groups_{b35c,main}.py`, `push_signed_{b35c,main}.py`, `open_signed_pr_b35c.py`, `isolated_stack_{187e,f694}.bash`;
  - other extractions and copies: `consensus_procedure.md`, `h_r36_handoff_copy.md`, `r35_reports_b35c.md`, `agents_main.md`, `ci_main.yml`, `f694_msg.txt`, `freeze_msg_b35c.txt`, and every `*.txt` listing or output here;
  - in `forkF1/`: `tools/`, `subs/`, `pass_r34.py` and its other listed extractions;
  - in `forkF2/`: `x_hand/`, `r34_*_copy.py`, `cascor_settings_f97e.py` and its other listed extractions.
- **Files holding an email-shaped string:** `ci_main.yml`, `f694_msg.txt`, `freeze_msg_b35c.txt`, `forkF1/ci_f181.yml` and `forkF2/sentry_dsn_grep2.txt` (a URL-form placeholder, not a hex key).
- **Could not check:**
  - whether session `74ae8526`'s task prompt holds "merge approval granted" (not among its allowed reads);
  - who owns the `:8211` listener (no pid is shown);
  - who made the two fetches;
  - the branch-wide G-TMP count. I ran `main`'s checker only on the two passes (36 lines and 0), which reconciles 1,317 + 36 = 1,353.
- **Reads beyond the letter of Sources:**
  - Fork F2 printed metadata (timestamp, type, model; no text) of session `71f42d9f`'s Agent calls at lines 1369 and 1371; only line 890 is allowed. I carry nothing that rests on it, and dropped its "05:13:10Z" note.
  - My `p05` printed EnterWorktree times and, for session `6d72d0f4`'s plain-string user records, each one's length and a "merge approval granted" boolean (no text).
- **Shell guard:** it refused one compound command (a `mkdir`, `git show` and checker chain), which I split. F1 had one refusal (a heredoc with `sed -i`), F2 two (a `git show` chain and a heredoc).
- **REST:** about 13 calls, all reads.

---
