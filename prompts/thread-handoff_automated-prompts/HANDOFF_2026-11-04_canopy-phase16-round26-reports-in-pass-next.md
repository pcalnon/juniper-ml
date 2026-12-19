# HANDOFF 2026-11-04 — P2 canopy Lane A (the Linux host): Phase 16's round 26 reported and archived (both lanes SOUND-WITH-FIXES; Lane 16P-R26B's MAJOR 1: the parent's C6 still lists "who may pull primaries" as Remaining, which the Overtoad ruled in part on 2026-11-01); round 26's pass next, then round 27, then land Phase 16, then #2360 last

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `0b8fa86a-0820-4715-b3e5-d91721b055be` wrote and froze round 26's pass from this file on 2026-11-04
> (`util/ad-hoc/2026-11-04_phase16_ledger_round26_corrections.py`; round 26's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its "about 22:30Z" is its file's time,
> 22:23:58Z, and its line numbers are `1956d8d9`'s. The pass recorded Lane 16P-R26A's NIT 6, changing no file, with
> cascor-client's `main` at round 24's freeze, `2b268e16`, which juniper-cascor-client#190 and #191 moved, where the
> lane gave the primary's HEAD, `741c8fb9`, and four commits (round 26's record; round 27, Lane 16P-R27B's NIT 4).
> After it was written, the juniper-ml primary's HEAD went to a new branch at `b22126a4` at 22:55:02Z, moving no
> commit, and the data primary's `origin/main` was fetched to `28078558` at 23:19:33Z, by no recorded actor (round
> 26's record); on 2026-11-06 the juniper-ml primary's HEAD went to a signed commit on its branch, `3c6158a3`, at
> 09:54:15Z, back to `main` at 09:54:58Z and, by `pull origin`, to `8d553b41` at 09:55:01Z and to `87181fed` at
> 13:20:47Z, and eight more primaries were pulled by 13:21:41Z, each by no recorded actor (round 28's record; round
> 28, Lane 16P-R28B's NIT 5). Its `main`, `8a6e2213` in its facts since the freeze, its verification comment and its
> Git state, became `a5eac4e5` at 23:46:34Z (juniper-ml#2453), before the freeze, this repository's `origin/main`
> following at 23:47:00Z, none sharing a path with the branch, and its 45 open PRs were 49 at 23:48Z, 28 of them
> sharing a path with #2360 (round 26's record; round 27, Lane 16P-R27A's NIT 1 and Lane 16P-R27B's NIT 3). Its "9 of
> its 23 comments" that name the round-25 reports-in handoff's Owed are eight, the ninth that names no lane being the
> record's own (round 27, Lane 16P-R27A's MINOR 1). Its merge approval was granted again on 2026-11-04, in the
> session that wrote the pass.

**Written**: 2026-11-04 about 22:30Z by session `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed`, in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. The session took its task at 21:04:23Z from
`HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md` ("r25f"), launched round 26 at 21:23Z, archived its
reports and probes, and wrote this at a phase boundary: round 26's pass is not yet written.
**Scope**: as its predecessor's: Phase 16's consensus rounds, its landing, and juniper-ml#2360.
**Merge approval**: the Overtoad granted it in this session's task prompt ("merge approval granted", 2026-11-04 21:04:23Z),
for Phase 16's PR and #2360. It does not carry across sessions: confirm with the Overtoad before the first merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: write and freeze round 26's pass on `1956d8d9`, then run round 27 (round 26
changes a disposition), and more rounds until one changes no number, disposition or owed action; then land Phase 16,
then juniper-ml#2360 last. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`
(untracked in the worktree below). Read it in full, then the round-26 report archive
(`reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round26.md`, untracked) and round
25's record (the last entry of Phase 16's Consensus record in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).

Work in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke` on branch
`docs/canopy-e2e-phase16`. First check with `ListAgents` that no live session works there (this session,
`canopy-phase16-round25-frozen-round26-next`, will be idle), and run the verification commands. **No file is ever
written under `/tmp`.** Scratch: `tmp/phase16-round26/` (`o/`, `orch/`).

1. **Re-derive at source every finding not yet re-derived** (list below), before taking it.
2. **Round 26's pass**, `util/ad-hoc/<the day's date>_phase16_ledger_round26_corrections.py`, anchored on `1956d8d9`,
   built as round 25's was. The tools are in `tmp/phase16-round26/o/`, copied from round 25's with their paths and
   names repointed (`o/r26_copy_tools.py`). Still owed there:
   - `r26_build_pass.py`: its constants (the spec's `FILES` only, `R26_RECORD`, `R26_ARCHIVE`, the template's name,
     the pass's path) and its docstring's round words.
   - `r26_spec_build.py`: its docstring's round words (its code is round 25's, which `r26_test_builder.py`'s T5
     checks).
   - `r26_test_builder.py`, moved one round on: T1 rebuilds round 25's spec from `tmp/phase16-round25/orch/r25_spec_src.txt`
     with `c356c26c`'s 8 files extracted to `orch/tree_c356/`; T2 rebuilds round 24's with round 25's `tree_da8a/`;
     T5 compares against round 25's builder. Lane 16P-R26A's NIT 7 (T3's messages print the expected values) is
     record-only.
   - `r26_rebuild_and_gate.bash`: anchored on `1956d8d9`, with its marker scan pointed at the v6.0.0 hook copy
     (`~/.cache/pre-commit/repoq1ups93q/…`, by `db.db`), never at `ls … | head -1` (Lane 16P-R26A's MINOR 3).
   Then:
   - Write `orch/r26_src_{h1025,ledger,parent,rest}.txt`, `orch/r26_record_src.txt` and `orch/r26_archive_src.txt`,
     and the template parts from round 25's. **Every trial runs the FULL build.**
   - Measure the PR's paths and the link check unapplied, archive lane `o` before the final build, then build, apply,
     replay and run every gate on the final regeneration (round 25's sequence: `tmp/phase16-round25/o/r25_rebuild_and_gate.bash`).
     Run pre-commit with `SKIP=juniper-check-doc-links`, and the citation sweep after it.
   - Archive the `.bash` gate scripts by hand: the archiver takes `*.py` only.
   - Freeze with `git -c commit.gpgsign=false commit -F <file>`.
3. **Round 27**, briefed from round 26's (`reports/e2e-canopy-2026-09-02/drafts/lane16PR26_common_brief.md`,
   `lane16PR26{A,B}_phase16_port_brief.md`), built by a copy of `o/r26_build_common_brief.py` from
   `orch/r26_common_{head,since}.md` and `orch/r26_open_prs.txt`.
   - Re-probe all four `main`s, the open PRs, #2360, the reflogs and the legs right before the launch.
   - Run `python3 -B util/ad-hoc/2026-11-04_phase16_r25_o_r25_ask_sweep.py 2026-10-25` before any brief says an Overtoad
     question is open.
   - Launch each lane as a `general-purpose` agent with its brief verbatim as the prompt
     (`o/r26_agent_launches.py` shows round 26's launches).
4. **If a round changes nothing**, land Phase 16 by h1025's Remaining step 1, **then #2360 last** by its G-TMP step,
   fetching `main` and #2360's head before any `git merge-tree` (Lane 16P-R26B's MINOR 2). Add no driver default before
   the Overtoad rules on the menu. Then update the auto-memory arc entry and message turing.

## What round 26's pass must take (line numbers `1956d8d9`'s; copies in `tmp/phase16-round26/orch/`: `parent_1956.md`, `h1025_1956.md`, `ledger_1956.md`)

- **MAJOR (Lane 16P-R26B's MAJOR 1), re-derived.**
  - The parent's C6, `:512-513`, reads: "Remaining: whether to restart the trio, … and who may pull primaries under
    any later freeze (O13; round 20 of Phase 16's review)". It is living text.
  - The Overtoad ruled "who pulls" in part on 2026-11-01: guarded session pulls for the four primaries `JuniperCascor1`'s
    installs point at, with the canopy primary's left open.
  - `o/r26_para_sweep.py` over `orch/r26_living3.txt` with `who (may )?pulls? (the )?primar` finds C6 the only living
    statement; the other matches are O13's own question and the ledger's history.
  - Lane 16P-R26B's text is the fix. Record why round 25 missed it: its phrase "who pulls primaries" did not match
    "who may pull primaries".
- **Lane 16P-R26A's MINOR 1 = Lane 16P-R26B's MINOR 1, re-derived.**
  - The archive record's `:848` says "round 24's ten".
  - The wrapper printed `listings 36` (`tmp/phase16-round25/o/r25_archive_run_stdout.txt:1`).
  - The earlier sections' form is "round N's, and juniper-ml `<freeze>`".
- **Lane 16P-R26A's MINOR 2 = Lane 16P-R26B's NIT 2, re-derived.**
  - The archive record's `:873-874` gives the G5 lines "as the lanes wrote them".
  - The lanes wrote them at `:10` (`lane16PR25A/p05_reflogs.py`) and `:13` (`lane16PR25B/p03_reflogs.py`).
  - `:13` and `:16` are the archived lines. The edit was round 25's citation sweep's.
- **Lane 16P-R26A's MINOR 3, re-derived.**
  - `tmp/phase16-round25/o/r25_rebuild_and_gate.bash` (mtime 14:47:26Z) postdates lane `o`'s archive (14:43:01Z), and
    the archiver takes `*.py` only.
  - Its `:32` reads `DPK=$(ls ~/.cache/pre-commit/*/pre_commit_hooks/detect_private_key.py | head -1)`. The lane says
    that is v5.0.0's copy, whose ten markers equal v6.0.0's.
  - Places: the ledger's `:16093` ("21 scripts") and the archive section's lane-`o` bullet.
- **Lane 16P-R26B's MINOR 2, re-derived.**
  - h1025's `:156-157` and `:172` run `merge-tree` against `origin/main` with no fetch first.
  - This repository's `origin/main` moves only when a session fetches. It did so at 21:31:34Z and 22:08:22Z, by no
    recorded actor.
- **Lane 16P-R26B's MINOR 3, re-derived.**
  - r24f's banner (`:12-14`) and r24rp's (`:14-16`) say "who pulls primaries" "had been ruled". It was ruled in part:
    four primaries, the canopy primary's left open.
  - Round 25's record (ledger `:16170`, `:16173`) says the same. Note it in round 26's record rather than rewriting it.
- **NITs, not yet re-derived.**
  - Lane 16P-R26A's NIT 1, which is Lane 16P-R26B's NIT 4's second half: r24rp's banner stops `main` at `b22126a4`.
  - Lane 16P-R26A's NIT 2: r24f's banner omits its "twenty" and "stays 93".
  - Lane 16P-R26A's NIT 3: the hand-wrapped short lines r24f `:30` and r25rp `:37`, `:44`, `:80`, `:89`, `:133`, which
    are not recorded.
  - Lane 16P-R26A's NIT 4: the parent's `:558` "the two unattributed cascor-primary pulls", while `:569-571` records a
    third, of 2026-10-26.
  - Lane 16P-R26A's NIT 5: the pass docstring's `:14`; 9 of its 23 comments name the handoff's Owed.
  - Lane 16P-R26A's NIT 6: the record's "Since the freeze" omits the juniper-ml primary's `origin/main` pull at
    01:21:42Z and cascor-client's move by #191.
  - Lane 16P-R26B's NIT 1: the bar's list omits `e2e_p1wave_redrive.py`'s `f008` step (`:647`).
  - Lane 16P-R26B's NIT 3: r25rp's The Overtoad questions leave out two of O13's open parts.
  - Lane 16P-R26B's NIT 4: r24f's banner leaves its sibling heads and "five open PRs" undated.
  - Lane 16P-R26B's NIT 5: `build_date` (launcher `:109`) and the `.sha` file's mtime (`:115`) can be a second apart,
    and `ls` and `stat` print local time.
- **Owed besides:**
  - the facts since the freeze (below);
  - r25f, bannered outside the pass (its writer's copy: `orch/r25f_before_banner.md`; its "about 14:55Z" is its file's
    time, 14:51:24Z);
  - this file, bannered at the next freeze (`cp -p` it into `orch/` first);
  - h1025's Supersedes line to twenty-three, its recipe (add "round 26 from r25f, its pass from" this file), its
    Changed list, and the PR body draft's Files, naming both;
  - the G5 account stays 95: round 26 made no G5 rewrite.

## Round 26's archive (for the record and the archive section)

- **Reports:** `o/r26_archive_reports.py`; Lane 16P-R26A 13,785 characters, Lane 16P-R26B 16,219; neither resumed.
- **Probes:** `o/r26_archive_lanes.py`, with the excludes from each Housekeeping.
  - It printed `TOTAL archive=31 left-out-copies=0 excluded=5894 refused=0`, by the dry run and the run alike.
  - The two runs' outputs (`tmp/phase16-round26/r26_archive_{dryrun,run}.txt`) are byte-identical.
  - 14 and 17 probes, as `util/ad-hoc/2026-11-04_phase16_r26_{a,b}_*.py`.
  - Blob listings: round 25's 36, and `1956d8d9`'s (`listings 37`).
- **By content:** 5,874 recognised and 20 not.
- **By blob** (`orch/listings/`, round 25's 11 and `1956d8d9`'s; links in `orch/lanes_as_r14/`): none of the 20 is a
  copy.
  - 14 are byte copies of earlier rounds' scratch tools, `cmp`-checked (`tmp/phase16-round26/r26_unrecognised_cmp.txt`):
    lane `a`'s `build/…/r19_wrap_{items,spans}.py`, its `tbuild/…/r2{2,4}_spec_build.py`, and ten unmutated
    companions in `mut/`.
  - 6 are mutated builders in `mut/`, deliberate controls: `r22_raises` and `r22_stops_full` (round 22's), and
    `r25_{comment,func_doc,no_gt,width_off}` (round 25's).
- **CodeQL fixer** (`--round r26`, `TMPDIR` set): 4 alerts in 3 files, all fixed (pre-fix copies of all 31 in
  `orch/pre_codeql/`):
  - lane `a`'s `g5_markers`: `key` → `_key`;
  - lane `a`'s `win_check`: `body` and `comment` → `_body` and `_comment`;
  - lane `b`'s `p11`: its unused `import json` dropped.
  - Afterwards the prescreen is silent on the 31, and all 31 compile (`o/r26_compile_check.py`).
- **G5:** 0 literal lines in the 31, so no rewrite.
- **G-TMP:** 6 lines in 2 files, lane `b`'s `p01_leg_starts` and `p01b_leg_env` (`:10`, `:19` and `:63` of each),
  naming `/tmp/juniper-e2e` for stat-only reads. Recorded, not marked, for #2360's regenerated baseline.
- **Scans:**
  - `detect-private-key` passed on the 31.
  - The four new `reports/` files hold none of the ten markers whole (read from the v6.0.0 copy).
  - The email and secret scan: 35 paths, 0 and 0.

## Facts since the freeze (`1956d8d9`, 2026-11-04 14:48:42Z), at 22:20Z

- **juniper-ml `main` is `8a6e2213`.**
  - It moved by #2438 (21:31:17Z, `1c18106d`, six launcher, docs and test files, four of them #2360's paths) and by
    #2450 (22:08:12Z, one new handoff).
  - That is 90 commits since `f694a450` (320 paths, by Lane 16P-R26A), none of them the branch's. The compare API
    lists 300 files, so the landing still takes its "past 300" branch.
  - This repository's `origin/main` was fetched at 21:31:34Z and 22:08:22Z, by no recorded actor.
- **Siblings, unchanged:** canopy `af650373`, cascor `f3dfee8c`, data `28078558`, cascor-client `c4245a33`. The canopy
  primary's `origin/main` was fetched to `af650373` at 21:03:09Z, with no HEAD move.
- **#2360:** head `0b256139`, OPEN, armed.
  - `mergeStateStatus` read UNKNOWN at 22:20Z (DIRTY until then), recomputing after `main` moved.
  - `merge-tree` against `1c18106d` and `8a6e2213` names the same three files (both lanes).
  - The counts are unchanged: 229 and 229, `AGENTS.md` 227, merged tree 231.
- **Open PRs:** 45 at 22:20Z. At 22:14Z (Lane 16P-R26A): 174 paths counted by PR, 78 distinct, 25 sharing a path with
  #2360 (the same six paths), none the branch's.
- **Primaries and legs:** no primary's HEAD moved. The four legs listen, each guard's pid its listener's, and the trio
  is down.

## Key context and traps

- **The common brief is a record as sent.**
  - Its "No `main` has moved" and "`origin/main` here holds it" were true at the launch (21:22Z), and overtaken at
    21:31Z.
  - Its "the transcript's last record" for `efa7ae40`'s line 1320 means the last *user* record; the file runs to line
    1342.
- **Session `6134092a`'s line 830** (11:40:15Z, 20,042 characters) carries the merge-approval phrase. It is a
  task-notification (`origin.kind` `task-notification`, `promptSource` `system`), not a prompt, so it grants nothing.
- **Lanes may not contact a leg.** Their `build_date` is the leg's `JUNIPER_CANOPY_BUILD_DATE` in `/proc/<pid>/environ`,
  which round 26's common brief now allows.
- **Search the claim, not one phrasing of it.** The MAJOR survived two rounds because round 25's sweep matched a single
  wording.
- **Lane `o` so far** (`tmp/phase16-round26/o/`):
  - New scripts: `r26_copy_tools.py`, `r26_agent_launches.py`, `r26_session_activity.py`, `r26_session_cmds.py`,
    `r26_ask_options.py`, `r26_rewrap_item.py`, `r26_2360_shared.py`.
  - Copied tools that were run: `r26_build_common_brief.py`, `r26_archive_reports.py`, `r26_archive_lanes.py`,
    `r26_open_pr_paths.py`, `r26_head_reflogs.py`, `r26_count_2360_vs_main.py`, `r26_approval_records.py`,
    `r26_marker_scan.py`, `r26_compile_check.py`, `r26_para_sweep.py`.
  - Heredoc one-offs that only edited sources (the since file's sweep line, the rewrap tool's own patch, the lane
    excludes) or printed a check (the 6134092a line-830 key read).
- **Transcripts:** this session's lanes are under
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed/subagents/`.
- **MEMORY.md** is 19,707 bytes (target 20 KB). Retire entries into hubs; never strip hooks.

## The Overtoad questions still open

- **O13**, answered in part on 2026-10-30 (the stop) and on 2026-11-01 (who pulls the four primaries). Still open:
  - whether and when the trio is restarted (it waits for P3-05);
  - who pulls the canopy primary;
  - who made the pulls;
  - the four legs' leave.
- **The menu** for the 14 undated drivers' defaults (h1025's G-TMP step).
- The sweep found no other answer through 21:22Z on 2026-11-04 (`orch/r26_ask_sweep_b.txt`). Re-run it before writing
  "still open".

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # 1956d8d9
git status --short | wc -l               # 37 untracked: r25f, this file, 4 reports/ files, 31 probes
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '{state,mergeStateStatus,headRefOid}'
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 8a6e2213… at writing
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
python3 -B tmp/phase16-round25/o/r25_test_builder.py | tail -1   # PASS: 0 failure(s)
python3 -B util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-11-04_phase16_r26_*.py | tail -1   # 0 predicted alert(s) in 31 file(s)
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` is at `1956d8d9`: local and unsigned, with no remote branch and no PR.
  - Nothing is staged.
  - Untracked: r25f, this file, the round-26 report archive and three briefs, and the 31 archived probes.
- **Elsewhere:** juniper-ml `main` is `8a6e2213`; #2360 is at `0b256139` (OPEN, armed).

## Changed by this session

- **New, untracked:**
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR26_common_brief.md`, `lane16PR26A_phase16_port_brief.md` and
    `lane16PR26B_phase16_port_brief.md`;
  - `reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round26.md`;
  - `util/ad-hoc/2026-11-04_phase16_r26_{a,b}_*.py` (31: four CodeQL fixes in three of them);
  - this file.
- **Scratch**, kept under the retention ruling: `tmp/phase16-round26/`.
  - `o/`: the orchestrator's scripts as run.
  - `orch/`: the brief's sources, the re-probed facts, the sweeps, `r25f_before_banner.md`, `pre_codeql/`,
    `listings/`, `lanes_as_r14/`, and the `1956d8d9` copies of the parent, h1025 and the ledger.
  - The rest: `blobs/`, `pyc/`, the lanes' directories, and the archive, CodeQL, G5 and scan outputs.
- **Outside the repo:** auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` (a status block) and its
  `MEMORY.md` line.
