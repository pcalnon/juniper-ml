# HANDOFF 2026-11-04 — P2 canopy Lane A (the Linux host): Phase 16's round 25 reported and archived (both lanes SOUND-WITH-FIXES; Lane 16P-R25B's MAJOR 1: the Overtoad ruled O13's "who pulls" on 2026-11-01, which the artifact still calls open); round 25's pass next, then round 26, then land Phase 16, then #2360 last

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `efa7ae40-de20-403d-994a-314f60fc42b2` wrote and froze round 25's pass from this file on 2026-11-04
> (`util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py`; round 25's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its "about 12:05Z" is its file's time,
> 11:57:24Z, and its line numbers are `c356c26c`'s. Its "twenty" for h1025's Supersedes line counted one of the two
> new handoffs; the line named twenty-one after round 25's pass (round 26's record). Its `main`, `2c4a24f0` in its
> facts since the freeze, its verification comment and its Git state, became `0368c3a2` by 14:24:11Z
> (juniper-ml#2405, #2423 and #2415, the last recording O13's ruling, which it dates 2026-11-03, in other words than
> the Overtoad's question; the parent's O13; round 27's record; "other", round 28, Lane 16P-R28B's NIT 3), and its 25
> open PRs were 41 at 14:27Z, 23 of them sharing a path with #2360 (round 25's record). Its The Overtoad questions leave out
> two parts of O13 that the parent keeps open, who pulls the canopy primary and who made the pulls (round 26, Lane
> 16P-R26B's NIT 3). The "ruled" of its title was a ruling in part, on the four primaries `JuniperCascor1`'s editable
> installs point at, who pulls the canopy primary left open (the parent's O13; round 27, Lane 16P-R27B's MINOR 2).
> Its merge approval was granted again on 2026-11-04, in the session that wrote the pass.

**Written**: 2026-11-04 about 12:05Z by session `6134092a-8ace-4e77-937f-2f0b23c982ca`, in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. The session took its task at 10:40:04Z from
`HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md` ("r24f"), launched round 25 at 10:53Z, archived its
reports and probes, and wrote this at a phase boundary: round 25's pass is not yet written.
**Scope**: as its predecessor's: Phase 16's consensus rounds, its landing, and juniper-ml#2360.
**Merge approval**: the Overtoad granted it in this session's task prompt ("merge approval granted", 2026-11-04), for
Phase 16's PR and #2360. It does not carry across sessions: confirm with the Overtoad before the first merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: write and freeze round 25's pass on `c356c26c`, then run round 26 (round 25
changes a disposition and a number), and more rounds until one changes no number, disposition or owed action; then land
Phase 16, then juniper-ml#2360 last. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`
(untracked in the worktree below). Read it in full, then the round-25 report archive
(`reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round25.md`, untracked) and round
24's record (the last entry of Phase 16's Consensus record in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).

Work in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke` on branch
`docs/canopy-e2e-phase16`. First check with `ListAgents` that no live session works there, and run the verification
commands. **No file is ever written under `/tmp`.** Scratch: `tmp/phase16-round25/` (`o/`, `orch/`).

1. **Re-derive at source every finding not yet re-derived** (list below), before taking it.
2. **Round 25's pass**, `util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py`, anchored on `c356c26c`,
   built as round 24's was. The tools are in `tmp/phase16-round25/o/`, copied and repointed: still owed are
   `r25_build_pass.py`'s `FILES` (only the constants the spec uses), its docstring's round words, and
   `r25_spec_build.py`'s docstring (its code is round 24's: `r25_test_builder.py` T5). Add Lane 16P-R25A's NIT 2 to
   `r25_test_builder.py` (assert round 22's T3 control fails as `end == len(syn) and stop == "next block"`) and rerun
   it (`o/r25_test_builder_stdout.txt`, PASS 5 of 5 now). Write `orch/r25_src_{h1025,ledger,parent,rest}.txt`,
   `orch/r25_record_src.txt` and `orch/r25_archive_src.txt`, and the template parts from round 24's
   (`tmp/phase16-round24/orch/template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`). The
   Round 25 archive section rides on an EXACT block over the archive record's last two lines (`{{+ R25_ARCHIVE}}`).
   **Every trial runs the FULL build** (`r25_build_pass.py`, its `--check`). Measure the PR's paths (`git diff
   --cached --name-only f694a450` after staging every new file) and the link check (the hook's arguments with
   `--exclude tmp`) unapplied, build, then apply. Gates on the final regeneration only, as round 24's freeze message
   lists them; end with the citation sweep (`o/r25_para_sweep.py`). Freeze with `git -c commit.gpgsign=false commit -F
   <file>`. If a gate forces a source change: `git checkout c356c26c --` the pass's files, rebuild, reapply, rerun every
   gate.
3. **Round 26**, briefed from round 25's (`reports/e2e-canopy-2026-09-02/drafts/lane16PR25_common_brief.md`,
   `lane16PR25{A,B}_phase16_port_brief.md`, built by a copy of `o/r25_build_common_brief.py`). Re-probe all four
   `main`s, the open PRs, #2360, the reflogs and the legs right before the launch, and **grep other sessions'
   AskUserQuestion answers for the open Overtoad questions (O13, the menu)** before writing "still open": the lanes may
   not read other transcripts, which is how rounds 22 to 24 missed MAJOR 1.
4. **If a round changes nothing**, land Phase 16 by h1025's Remaining step 1, **then #2360 last** by its G-TMP step.
   Add no driver default before the Overtoad rules on the menu. Then update the auto-memory arc entry and message turing.

## What round 25's pass must take (line numbers `c356c26c`'s; frozen copies in `tmp/phase16-round25/orch/frozen/`)

- **MAJOR (Lane 16P-R25B's MAJOR 1), re-derived, RE-DATED.** The Overtoad answered an AskUserQuestion in session
  `ff40b833-34bb-46d5-8cb1-54cb2783c64d` (worktree `vast-wiggling-parnas`; question at its transcript's line 711,
  2026-11-01 18:56:30Z, answer at line 714, **2026-11-01 19:11:15Z**), not 2026-11-03 as the open juniper-ml#2415
  (consolidated plan v1.15.11) dates it. The question: "O13: who may pull (fast-forward) the primary checkouts that
  JuniperCascor1's editable installs point at (cascor, data, data-client, recurrence)?" Chosen: "Guarded session pulls
  (Recommended)": "A session may fast-forward a primary to origin/main only after ss, /proc/<pid>/cwd and the run-dir
  pid files show no live stack imports it, and it names the pull (time, from→to) in its summary. Both unattributed
  pulls stand. A trio --up still waits for P3-05 (consolidated plan §4 Wave 1)." Places: the parent's O13 (`:530`,
  `:553-561`), h1025 `:724`, r24f's banner. The canopy primary lies outside the question as asked. The ledger's O13
  mentions (`:16158`, `:16218` the legs' leave, still open, `:16479`) and the round handoffs' "The Overtoad questions still
  open" lists: judge each; the old handoffs' lists may be recorded, not changed.
- **Lane 16P-R25B's MINOR 1, re-derived** (launcher `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` `:109`,
  `:110`, `:115`, `:154`): a restarted leg's start must be read BEFORE its `down`. **Trap:** `date -u -d "$(ps -o
  lstart= -p <pid>)"` parses the local time as UTC (`:8052` gives 06:01:47Z for 11:01:47Z); use `date -u -d "$(TZ=UTC
  ps -o lstart= -p <pid>)" +%Y-%m-%dT%H%M%SZ`, or `/v1/health`'s `build_date`; the `.sha` file's mtime survives the
  `down`. Name by seconds. Ledger `:16234-16236`, h1025 `:471-473`.
- **Lane 16P-R25B's MINOR 2, re-derived:** the bar (h1025 `:482-484`) misses `2026-09-08_cascor_leg_swap.bash up`
  (`:8202`, `:71`), `2026-09-08_relay_repair_sequence.bash` (`:53-54`), `e2e_canopy_leg_restart.bash` and
  `e2e_f039_relaunch_canopy.bash` (`:8051`, `:36`, `:39`) and `util/isolated_stack.bash` (all three, `:94-96`).
  Write it as a class with its grep, naming these.
- **Lane 16P-R25A's MINOR 1 = Lane 16P-R25B's MINOR 3, re-derived:** h1025 `:147`, `:150` give #2360's head as
  `96c54b9f`, now `0b256139` (the Overtoad's signed one-line `ci.yml` fix, 2026-11-04 01:26:01Z, outside the conflicted
  hunks). Make the step head-agnostic (`gh pr view 2360 --repo pcalnon/juniper-ml --json headRefOid`), and have it
  re-run `git merge-tree` right before resolving and resolve every file it names: at 11:58Z, 13 of the 25 open PRs
  shared a path with #2360 (`ci.yml`, `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `CHANGELOG.md`,
  `scripts/wake_the_claude.bash`, `tests/test_wake_the_claude.py`; `orch/r25_open_pr_paths_bypr_b.txt`).
- **NITs.** Lane 16P-R25B's NIT 1, re-derived (cascor `d042de23` `control_stream.py:142-153`, `:376`: the cooldown is
  checked pre-accept only, per IP, per process): ledger `:16415-16422`, h1025 `:612-618`. **Not yet re-derived:**
  Lane 16P-R25B's NITs 2 to 5 (the keep class's grep, O13's citer class, the restart recipe's order, r24rp's banner)
  and Lane 16P-R25A's NITs 1 to 5 (h1103's and r23rp's banners, T3, r24rp's short lines, the recipe's conditional
  copy, the brief's merge times and #2401's nineteen files).
- **The G5 account becomes 95** (88 by the tool, 7 by hand), in h1025's G5 paragraph (`:78-86`), the ledger's
  Instruments, the PR body draft, the record and the archive record.
- **Owed besides:** the facts since the freeze (below); r24f, bannered outside the pass (its writer's copy:
  `orch/r24f_before_banner.md`); this file, bannered at the next freeze (`cp -p` it into `orch/` first); h1025's
  Supersedes line to "twenty", its recipe (add "round 25 from
  `HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`, its pass from" this file), its Changed list and
  the PR body draft's Files naming both.

## Round 25's archive (for the record and the archive section)

- **Reports:** `o/r25_archive_reports.py`; Lane 16P-R25A 11,349 chars, Lane 16P-R25B 19,134; neither resumed.
- **Probes:** `o/r25_archive_lanes.py` (excludes from each Housekeeping): `TOTAL archive=23 left-out-copies=0
  excluded=177 refused=0`, dry run and run byte-identical (`tmp/phase16-round25/r25_archive_{dryrun,run}.txt`); 16 and
  7 as `util/ad-hoc/2026-11-04_phase16_r25_{a,b}_*.py`. Blob listings: round 24's 35 and `c356c26c`'s.
- **By content:** 160 recognised, 17 not. **By blob** (`orch/listings/`, round 24's ten and `c356c26c`'s; links in
  `orch/lanes_as_r14/`): 4 copies (lane `a`'s three `src_cascor/*_d042.py`, of cascor `d042de23`, and
  `g5root/gtmp/tmp_path_literal_check_96c54b9f.py`, of `96c54b9f`); 13 not: `build/…/r19_wrap_{items,spans}.py` and
  `tbuild/…/r2{2,3}_spec_build.py` (byte copies of rounds 19, 22 and 23's scratch tools, `cmp`-checked), four
  `unfixed31/` rebuilds of round 24's CodeQL-fixed probes (the archiver's header without the fixer's edits), and five
  `mut/` builders (deliberate controls).
- **CodeQL fixer** (`--round r25`, `TMPDIR` set): 1 alert in 1 file, lane `b`'s `p07` (`open()` outside a `with`),
  fixed; pre-fix copies in `orch/pre_codeql/`. The prescreen is then silent on the 23, and all compile.
- **G5:** lane `a`'s `p05` (`:13`) and lane `b`'s `p03` (`:16`) refused (`ROOT = Path(` a home literal `)`), rewritten
  by the tool (self-test 18 of 18); `--reverse` restores both exactly (`r25_g5_reverse_*.txt` vs
  `r25_g5_before_*.py.txt`). **G-TMP:** 0 lines in the 23. `detect-private-key` passed on the 23; the four new
  `reports/` files hold none of its ten markers whole; the email and secret scan: 27 paths, 0 and 0.

## Facts since the freeze (`c356c26c`, 2026-11-03 20:40:57Z), at 11:56Z

- **juniper-ml `main` is `2c4a24f0`**: #2399 (00:23:35Z merged, `e4f13205`), #2400 (01:32:21Z, `b8a1de04`), #2401
  (02:00:23Z, `b22126a4`, 19 workflow files), #2408 (11:09:03Z, `733929fb`) and #2411 (11:22:02Z, `2c4a24f0`); 85
  commits and 314 paths since `f694a450`, none the branch's. **The compare API lists only 300**, so the landing takes
  its "past 300" branch. Use GitHub's merge times, not commit times (Lane 16P-R25A's NIT 5).
- **Siblings:** canopy `af650373` (canopy#788 merged 10:48:31Z, after eight bumps), cascor `f3dfee8c` (cascor#723
  01:26:15Z), data `28078558` (data#508 09:59:28Z), cascor-client `c4245a33`.
- **#2360:** head `0b256139`, OPEN, DIRTY, armed since 2026-10-27 19:19:55Z; the same three conflicts with `main`;
  counts unchanged (`orch/r25_count_2360.txt`).
- **The juniper-ml primary:** checked out to #2360's branch at 01:21:15Z, committed there at 01:26:01Z, back to `main`
  at 01:27:23Z, pulled at 01:27:31Z and 09:16:01Z, and on #2360's branch from 09:16:12Z to 09:29:39Z; no other primary
  moved (`orch/r25_reflogs_*.txt`). The four legs listen, each guard's pid its listener's; the trio is down.
- **Open PRs:** 25 at 11:58Z (113 paths by PR, 67 distinct), none the branch's; juniper-ml#2415 is the one with
  the O13 ruling.

## Key context and traps

- **The round-24 session's second "merge approval granted"** (its transcript's line 1209, 2026-11-03 21:41:00Z) is a
  compaction summary (`isCompactSummary: true`), not a prompt; that session did no round-25 work.
- **The pass's line numbers** are `c356c26c`'s. A line-adding edit moves every later cite: date or re-grep.
- **Records lists:** write each as a class with its grep (round 24's lesson, and Lane 16P-R25B's NITs 2 and 3).
- **Transcripts:** this session's lanes are under
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/6134092a-8ace-4e77-937f-2f0b23c982ca/subagents/`.
- **`git fetch` once failed with "Permission denied (publickey)"** at about 10:44Z; `ssh -T git@github.com-juniper-ml`
  then succeeded. Retry before assuming a key problem.
- **MEMORY.md** is about 21 KB. Retire entries; never strip hooks.

## The Overtoad questions still open

- **O13**, answered in part on 2026-10-30 (the stop) and on 2026-11-01 (who pulls, as above). Still open: whether and
  when the trio is restarted (not before P3-05), and the four legs' leave.
- **The menu** for the 14 undated drivers' defaults (h1025's G-TMP step).

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # c356c26c
git status --short | wc -l               # 29 untracked: r24f, this file, 4 reports/ files, 23 probes
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '{state,mergeStateStatus,headRefOid}'
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 2c4a24f0… at writing
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
python3 -B tmp/phase16-round25/o/r25_test_builder.py | tail -1   # PASS: 0 failure(s)
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` is at `c356c26c`: local and unsigned, with no remote branch and no PR. Nothing
  is staged. Untracked: r24f, this file, the round-25 report archive and three briefs, and the 23 archived probes.
- **Elsewhere:** juniper-ml `main` is `2c4a24f0`; #2360 is at `0b256139` (OPEN, DIRTY, armed).

## Changed by this session

- **New, untracked:** `reports/e2e-canopy-2026-09-02/drafts/lane16PR25_common_brief.md`,
  `lane16PR25A_phase16_port_brief.md`, `lane16PR25B_phase16_port_brief.md`;
  `reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round25.md`;
  `util/ad-hoc/2026-11-04_phase16_r25_{a,b}_*.py` (23: one CodeQL fix in lane `b`'s `p07`, two G5 rewrites, lane `a`'s
  `p05` and lane `b`'s `p03`); this file.
- **Scratch**, kept under the retention ruling: `tmp/phase16-round25/` (`o/` the orchestrator's scripts as run,
  `orch/` the brief's sources, re-probed facts, `frozen/`, `tree_da8a/`, `listings/`, `lanes_as_r14/`, `pre_codeql/`;
  `blobs/`, `pyc/`, the lanes' directories, and the archive, CodeQL, G5 and scan outputs).
- **Outside the repo:** auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` (a status block) and its
  `MEMORY.md` line.
