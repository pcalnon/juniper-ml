<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 13 — validator reports (verbatim)

Two lanes reviewed the frozen local commit cc2bd0ba (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 12's pass and what came with it: the 45 substitutions of util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py, among them the trio's stop or restart from the primary checkout with its own guard directory as the run directory, copy-first in C1 with A9's destination and check, the G-TMP step under #2360's armed auto-merge and BEHIND hold, and the leg restart's log copied after the down; the G5 tool's ast insertion point and round 11's p06 fixed; round 12's 27 archived lane probes and three of the orchestrator's scripts; and what had happened since that freeze, as observed at launch (2026-10-28 10:18Z): juniper-ml#2360 DIRTY since juniper-ml#2381 merged, conflicting with main in three files, with its auto-merge armed; and main at c77b7be5, green, sharing no path with the branch. Neither lane was resumed: each report below is the lane's last text. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR13_common_brief.md and lane16PR13{A,B}_phase16_port_brief.md.

## Lane 16P-R13A — replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix

*agent `acfca9f3205eff4fa` · round 1 · last-assistant-text (not resumed) · 20150 chars*

I have what I need. Nothing was written under `/tmp`, and `TMPDIR` is set to the 55-character primary `tmp/`. Here is my report.

VERDICT: SOUND-WITH-FIXES

Round 12's pass replays byte for byte on `4dcd0cd7`'s eight files: 45 substitutions (ledger 15, h1025 17, parent 4, h1021 2, round-10 handoff 1, PR draft 3, `probe_archive_runs.md` 2, round-11 archive 1). Its docstring is accurate, and its "Not part of this pass" list covers all 47 changed paths. The figures and source lines round 12 added re-derive, the G5 change behaves as recorded on all 83 marker files, `p06` is fixed, and the 30 archived files rebuild exactly. I found no BLOCKER and no MAJOR. There are eight MINORs: the round-12 fix pass introduced four of them (F1, F3, F4, F5), and one is new since the freeze (F2).

Short names: **ledger** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`; **h1025** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`; **parent** = `…/HANDOFF_2026-10-03_canopy-consolidated.md`; **r12pass** = `…/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`; **r10next** = `…/HANDOFF_2026-10-26_canopy-phase16-round10-next.md`; **archive record** = `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`; **r12 reports** = `reports/e2e-canopy-2026-09-02/consensus/2026-10-27_validator_reports_phase16_port_round12.md`. Line numbers are at `cc2bd0ba`.

## Findings

### MINOR 1 (new in round 12): the kill rule forbids what the new trio exception prescribes

1. **Claim.**
   - Round 12's exception (ledger `:15104-15108`, h1025 `:300-304`) says to run the stack "with `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory".
   - The same bullet still ends "Point no stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find" (ledger `:15118-15121`, h1025 `:298-299`).
2. **Evidence.**
   - Before round 12 the exception used "a fixed directory of its own", which agreed with the rule. Round 12's change contradicts it.
   - The stack kills by port and deletes the pid files (`util/isolated_stack.bash:599-602`, `:607-608`), so the rule's reason does not apply to it.
   - The leg-swap tool does apply. It reads the same variable (`2026-09-08_cascor_leg_swap.bash:41`) and kills the pid in `${RUN_DIR}/juniper-cascor.pid` (`:43`, `:54-60`). That is the trio's cascor guard (2857489).
   - So if the variable is exported rather than set per command, a later leg swap in that shell kills the trio's cascor.
3. **Fix.**
   - Ledger: "Point no stack tool's run directory at a guard directory, where" → "Point no other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio above are the one exception), where".
   - h1025: the same change, with "below" instead of "above".
   - Ledger, h1025, and the parent's O13 (`:544`): after the `JUNIPER_E2E_RUN_DIR=…e2e-trio-2026-09-22` assignment, insert "set on each of the two commands, never exported (`util/ad-hoc/2026-09-08_cascor_leg_swap.bash:41`, `:43`, `:54-60` reads it and kills the pid in its `juniper-cascor.pid`)".

### MINOR 2 (since the freeze): #2360 is DIRTY, not BEHIND

1. **Claim.**
   - h1025 `:110-113`: "it is held only while it is BEHIND, as it has been since juniper-ml#2376 merged (2026-10-28 01:21:06Z), since `main`'s strict ruleset holds a BEHIND PR. So run no `update-branch` on it before this PR has merged; the owner's PR sweeper may, and if #2360 merges first, follow "If it has merged" below (round 12, Lanes 16P-R12A and 16P-R12B)."
   - r12pass banner `:11`: "and #2360 is BEHIND (round 12's record; h1025's G-TMP step)."
2. **Evidence.**
   - `gh pr view 2360` now reads OPEN, DIRTY, CONFLICTING, head `96c54b9f`, squash auto-merge armed since 2026-10-27T19:19:55Z.
   - Its merge base is `ff6cc37d`.
   - `git merge-tree --write-tree --name-only` of `96c54b9f` merges cleanly with `efab1e08` and with `db3a9087`.
   - With `c77b7be5` it conflicts in `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`.
   - #2381's `mergedAt` is 03:23:15Z. So #2360 was BEHIND from 01:21:06Z to 03:23:15Z and has been DIRTY since. `update-branch` cannot bring it up to date now, by the session or by the sweeper.
   - h1025's "if it is DIRTY again, by such a merge again" already covers the regeneration path.
3. **Fix.**
   - h1025: replace that passage with "it is held while it is BEHIND or DIRTY: it was BEHIND from juniper-ml#2376's merge (2026-10-28 01:21:06Z), since `main`'s strict ruleset holds a BEHIND PR, and is DIRTY since juniper-ml#2381's (03:23:15Z), whose `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md` conflict with it, which no `update-branch` can resolve. So run no `update-branch` on it and resolve no conflict in it before this PR has merged; if the owner resolves it and it merges first, follow "If it has merged" below (rounds 12 and 13, Lanes 16P-R12A, 16P-R12B and 16P-R13A)."
   - r12pass banner: replace the quoted sentence's tail with "and #2360 was BEHIND from #2376's merge until #2381's (2026-10-28 03:23:15Z), and DIRTY since (round 13's record; h1025's G-TMP step)."
   - The ledger's `:14892` is dated history and stands; round 13's record should add the DIRTY state.

### MINOR 3 (new in round 12): the note after `wait_for_checks.py` gives a diagnosis that cannot hold

1. **Claim.** h1025, in the landing step: "If Regression Tests fail only in `tests/test_duplicati_scheduled_backup.py`, on "… is tmpfs (RAM-backed)", the run's tree predates juniper-ml#2376 (`efab1e08`, 2026-10-28) …: bring the PR up to date".
2. **Evidence.**
   - `ci.yml` at `c77b7be5` (which the branch does not touch) runs `push` only on `main` and `develop` (`:37-47`).
   - No `actions/checkout` sets `ref:`, so every run on Phase 16's PR is a `pull_request` run of its head merged into `main`'s tip. Its own comment at `:143` says so ("an ancestor of the merge ref").
   - `main` has held #2376's fix since 01:21:06Z. A run of this PR therefore cannot have a tree without the fix, and bringing the PR up to date changes nothing such a run tests.
3. **Fix.** Replace "the run's tree predates juniper-ml#2376 (`efab1e08`, 2026-10-28), which fixed that fixture after `main` had failed on it from `ff6cc37d` on the runner image ubuntu-26.04 `20261012.163.1`: bring the PR up to date, and change neither the test nor the script here (round 12, Lanes 16P-R12A and 16P-R12B)" with "juniper-ml#2376's fix to that fixture (`efab1e08`, 2026-10-28, after `main` had failed on it from `ff6cc37d` on the runner image ubuntu-26.04 `20261012.163.1`) no longer holds: this PR's runs test its head merged into `main`'s tip, which holds that fix (ci.yml runs `push` only on `main` and `develop`, and no checkout sets `ref:`), so check `main`'s latest CI/CD Pipeline run, tell the owner, and change neither the test nor the script here (rounds 12 and 13, Lanes 16P-R12A, 16P-R12B and 16P-R13A)".

### MINOR 4 (new in round 12): the line pin misses two new stack citations

1. **Claim.** Ledger `:13496-13504`: #2360 "moves or rewrites each one cited in … `util/isolated_stack.bash` (`:86-88` → `:93-95`, `:116` → `:130`, and every cited line from `:361` on +16, …)".
2. **Evidence.**
   - Round 12 added `:79-88` (ledger `:15113`, h1025 `:309`) and `:231-244` (ledger `:15115`, h1025 `:311`).
   - Mapped by difflib to `96c54b9f` (`p04`): `:79-81` → `:82-84`, and `:82-88` → `:89-95`, because #2360 inserts four lines after `:81` (the `juniper_repo_tmp.bash` source). `:231-244` → `:245-258`.
   - Neither move is listed. Every other citation round 12 added is +16 or the launcher's +12, which the pin already covers.
3. **Fix.**
   - Replace "(`:86-88` → `:93-95`, `:116` → `:130`, and every cited line from `:361` on +16," with "(`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them, so `:86-88` → `:93-95`; `:116` → `:130`; `:231-244` → `:245-258`; and every cited line from `:361` on +16,".
   - Change its tag to "(rounds 10 to 13, Lanes 16P-R10B, 16P-R11A, 16P-R11B and 16P-R13A)".

### MINOR 5: round 12's record leaves out its own pre-commit run and link check

1. **Claim.** Round 12's record (ledger `:14881-14883`) is silent on its gates. Round 12 itself added exactly that to round 11's record (Lane 16P-R12A's MINOR 5).
2. **Evidence.**
   - `r12_pr_paths.txt` holds 760 paths, the same set as `git diff --name-only f694a450 cc2bd0ba`.
   - `r12_precommit.txt` shows every hook Passed or Skipped, with "Validate documentation links….Skipped" (the SKIP form) and G5 Passed.
   - `r12_linkcheck.txt` reads "All links valid across 1670 files".
   - I reproduced 1,670 on a clean extraction of `cc2bd0ba`, with the hook's arguments plus `--exclude tmp`.
3. **Fix.** After "Lane `a`'s canary, a deliberate prescreen control, is left out." append "Its pre-commit run, over the PR's 760 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with its arguments and `--exclude tmp` passed on 1,670 files, as it does on a clean extraction of `cc2bd0ba` (recorded in round 13, Lane 16P-R13A)."

### MINOR 6: the instrument behind "all 83 rebuild exactly" is not archived

1. **Claim.** Archive record `:248-249`: "…rebuild exactly (`rewrite(reverse(f)) == f`, by `tmp/phase16-round12/orch/g5_ast_rebuild_check.py`)".
2. **Evidence.**
   - That file is dated 20:35, after the orchestrator's archive run at 20:31. That run excluded exactly one `orch/` file, the checker copy.
   - `util/ad-hoc/` at `cc2bd0ba` has no copy of it, and the file lives only in the gitignored `tmp/`.
   - Round 12's own test for archiving was whether a record rests on the script (its "Not taken" on `make_r12_common_brief.py`). This record does rest on it.
   - `orch/memory_update_r12.py` (20:51) is also missing from the "Not archived" bullet.
3. **Fix.**
   - Archive it in round 13 as round 12's lane `o`: run the wrapper on `tmp/phase16-round12/orch/`, excluding the checker copy and `memory_update_r12.py`. It yields `util/ad-hoc/<date>_phase16_r12_o_g5_ast_rebuild_check.py`.
   - Append ", archived in round 13 as `util/ad-hoc/<date>_phase16_r12_o_g5_ast_rebuild_check.py`" inside that parenthesis.
   - Add to "Not archived": "`orch/memory_update_r12.py`, which, like `memory_index_update.py`, edits the auto-memory outside the repository and measures nothing."

### MINOR 7: the G5 tool's self-test covers one of the six shapes asked about, and the tool can still make a `NameError`

1. **Claim.** The tool now places its import "after its last top-level import, found by `ast`", with "a self-test (9 of 9)". The ninth check's message reads "Path imported at module level before its first use".
2. **Evidence** (`p06_g5_tool.py`, on the tool at `cc2bd0ba`).
   - The self-test has exactly 9 checks, and only case `e` (an import inside a string) is new.
   - Shapes it does not test, and what the tool does with each:
     - only a docstring: refused;
     - `from __future__` only: works;
     - no import: refused;
     - all imports inside `try`: refused;
     - a plain import, then `try` or `if`: works.
   - Three shapes produce a broken probe:
     - **Imports after code, with a module-level use of `Path` before the last import:** the import is placed after that later import. The file compiles and the round trip passes, so neither `--check` nor the rebuild check can see it, but running it raises `NameError: name 'Path' is not defined`.
     - **A needle assignment inside a string:** it is rewritten inside the string, whose program gets no import.
     - **`from pathlib import Path as P`:** no import is added, and the module raises `NameError`.
   - None of the 83 files has any of these shapes. All bind `Path` at module level. The old and new rules place the import on different lines only in `p06` (`p17`).
   - Round 13's archive runs the tool again.
3. **Fix.**
   - In `rewrite`, raise `ValueError` when a module-level statement before `imports[-1].end_lineno` references `Path`, when a rewritten line lies inside a string constant's span, or when `Path` is imported under an alias.
   - Add self-test cases for these three shapes and the five above.
   - Until then, the archive step needs a static check that each rewritten probe binds `Path` before its first module-level use.

### MINOR 8: the record misstates Lane 16P-R12B's verdict on round 11

1. **Claim.** Ledger `:14879-14880`: "Every round-11 finding was taken, two of them in part."
2. **Evidence.**
   - Lane 16P-R12B opens with "took almost every round-11 finding".
   - Its finding-by-finding section (r12 reports `:445-465`) marks Lane 16P-R11A's NIT 1 and Lane 16P-R11B's NIT 8 "recorded".
   - It marks three findings taken in part: Lane 16P-R11A's MINOR 2, and Lane 16P-R11B's MAJOR 2 and MINOR 1.
   - It marks Lane 16P-R11B's MINOR 2 "taken, but incomplete".
3. **Fix.** Replace that sentence with "It found almost every round-11 finding taken: two recorded, as round 11's record says (Lane 16P-R11A's NIT 1, Lane 16P-R11B's NIT 8), three taken in part (Lane 16P-R11A's MINOR 2, Lane 16P-R11B's MAJOR 2 and MINOR 1) and one incompletely (Lane 16P-R11B's MINOR 2)."

### NITs

1. **r10next's banner** (`:5`) says session `8f251e5a` "ran round 10 from this file". h1025's recipe now says rounds 10 and 11 ran from it, and `HANDOFF_2026-10-26_canopy-phase16-round12-next.md` agrees (written by `8f251e5a`; its title says "rounds 10 and 11 done"). Write "ran rounds 10 and 11 from this file".
2. **A9's check** (parent `:359`), "`diff -rq <source> <copy>` prints nothing", fails for a `tmp/` copied selectively. Write "(`diff -rq <source> <copy>` prints nothing for each directory copied whole, and `cmp` passes for each file copied alone)".
3. **Attribution in h1025's G5 bullet.** It credits the `ast` placement to "Lanes 16P-R12A and 16P-R12B". The placement is Lane 16P-R12A's MAJOR 1; the totals are Lane 16P-R12B's MAJOR 4. Write "(round 12, Lane 16P-R12A's MAJOR 1; the totals, Lane 16P-R12B's MAJOR 4)".

**For round 13's record (not artifact defects):**
- #2381's `mergedAt` is 03:23:15Z. The brief's 03:23:14Z is `c77b7be5`'s commit time; round 12 used `mergedAt` for #2376.
- #2383 was opened at 10:36:29Z, after the launch. It touches none of the branch's paths.
- Step 5 of the round-13 handoff (`HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`) starts with `update-branch` on #2360, which fails while #2360 is DIRTY.

## What I checked and found correct

- **The pass.**
  - `--check` writes nothing. A second `--check` refuses.
  - Every line the docstring cites holds: the stack and launcher lines, canopy's `main.py:3794-3812` and `security.py:589-591`, the parent's C1/A9/O13/W5 lines, h1021 `:119-128`, `p06`, the G5 tool, round 10's docstring lines and the extractor's `:153`.
  - Canopy's stop route and auth are identical at `4f69524b`, which `:8059` serves. The curl sends neither `X-API-Key` nor `Origin`.
- **#2360 and GitHub.**
  - `96c54b9f`: parents `edb1d0fe` and `ff6cc37d`, committed by GitHub at 19:20:49Z, verified.
  - #2360's §4.6 `:159-160`, CHANGELOG `:18` and baseline (314 files, 452 lines, 289 under `util/ad-hoc/`) match the quotes. §1 holds both rulings.
  - Main's runs: 40567581970 failed on `ff6cc37d` (image `20261012.163.1`, 5 tmpfs refusals); 40614515606 passed on `efab1e08`. `main` is green through `c77b7be5`.
  - Every merge time and sha in round 12's record matches. All ten siblings merged, the last at 01:32:00Z.
  - `main` has 60 commits and 232 paths since `f694a450`, none among the branch's 760. No PR exists from `docs/canopy-e2e-phase16`.
- **The live setup.**
  - All seven guards match their listeners, and `:8211` is free.
  - The primary checkout (`main` at `682e72fb`) has the stack, launcher and reaper identical to `f694a450`'s.
  - C1's four worktrees and `agile-napping-popcorn` exist, and none is locked.
- **G5 and `p06`.**
  - The tool's self-test passes 9 of 9.
  - All 83 marker files rebuild exactly: 70 from 2026-10-10, 6 from round 8, 6 from round 9 and 1 from round 11. Each reverses to `4dcd0cd7`'s text.
  - The record's "85 = 83 + the tool + round 9's `a_p06`" holds for a grep of the marker.
  - `p06`'s moved import is its only change. At `4dcd0cd7` it raised `NameError` on import; now it imports cleanly. All four `--reverse` outputs are identical.
- **The 30 archived files.**
  - Each compiles and rebuilds byte for byte from the archiver's header plus its source, with no other edit.
  - The prescreen reports 0 alerts on the 30, on rounds 1 to 11's 352 files, on 182 files from 2026-10-10, on 20 Phase 16 tools and passes, and on the pass, the G5 tool and `p06`. It does flag my canary.
  - There are 4 G-TMP lines in 3 files, at the recorded lines, by the copy of #2360's checker (byte-equal to its blob).
  - They hold no key markers, secrets or emails.
- **The archive record.**
  - The run outputs read 27/0/5,991/0 for the lanes and 3/0/6,032/0 for the orchestrator. Each dry run equals its run.
  - The by-content split re-derives as 5,990 recognised plus the canary, against 23 listings. The `4dcd0cd7` listing equals a fresh `git ls-tree`.
  - Round 11's figures re-derive: 723 paths, 1,664 files, `a_p06:59`.
- **Shape and counts.**
  - The 8 files hold 102 tables, with one mismatched row, pre-existing at ledger `:3584`.
  - All 16 flagged lines were re-wrapped. No added line exceeds 512 characters, and none exceeds 120 in the 120-wide files. The parent (about 140 wide) and the PR draft (one-line bullets) keep their own widths.
  - Triage: 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.

## Housekeeping

- **Scripts**, in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round13/lane16PR13A/`:
  - `p01_replay.py`
  - `p02_job_log_image.py`
  - `p03_merges.py`
  - `p04_line_pin.py`
  - `p05_cite_scan.py`
  - `p06_g5_tool.py`
  - `p07_marker_groups.py`
  - `p08_p06_check.py`
  - `p09_archive_30.py`
  - `p10_extract_rounds.py`
  - `p11_by_content.py`
  - `p12_linkcheck.py`
  - `p13_gtmp_rounds.py`
  - `p14_markers_30.py`
  - `p15_shape.py`
  - `p16_wrap.py`
  - `p17_path_bound.py`
  - `p18_other_siblings.py`
  - `p19_o_run_excludes.py`
  - `p20_open_prs.py`
  - `p21_own_gates.py`

  All 21 compile. They hold no G-TMP line, no G5 literal, no secret or email shape, and the prescreen reports 0 alerts.
- **Leave out of any archive** (relative to the lane directory):
  - Directories: `replay/`, `want/`, `tools/`, `arch30/`, `arch_r1_11/`, `arch_p12/`, `p16tools/`, `full4d/`, `fullcc2/`, and `canary/` (a deliberate prescreen control).
  - Copies at the root: `pass_r12.py`, `p06_4d.py`, `p06_cc2.py`, `canopy_*.py`, and the `*.bash` copies.
  - Every `*.tar`, `*.txt`, `*.md`, `*.json`, `*.yml` and `*.yaml`.
  - These may hold an email address: `gh_96c54b9f_commit.json.txt`, `gh_run_40567581970.json.txt`, `gh_run_40614515606.json.txt`, `gh_job_122414247188_log.txt` and `gh_2360_view.json`.
- **Read beyond the brief's literal list:**
  - `git show` of juniper-ml objects at `96c54b9f`, `c77b7be5` and `682e72fb`, which I took as covered by the brief's "re-check with GETs" and `merge-tree` allowances;
  - `gh` GETs, including one job log;
  - a count-only `find /tmp -maxdepth 1 -newer …` (0 new files).
- **Could not check:**
  - `tmp/phase16-round11/`'s records, which are not a permitted source; I re-derived 723 and 1,664 independently instead;
  - pytest 9.2.0's time on PyPI itself, which I read from worker#219's PR body instead;
  - juniper-data's default store path, behind "an empty store";
  - the lanes' resumption and the date of the owner's choice, which need transcripts I may not read;
  - whether C1's worktrees hold ignored files;
  - CodeQL itself, as opposed to the prescreen.
- **Refused by the shell guard:**
  - one Python heredoc ("too complex to verify"), moved into `p07`;
  - one compound `cd` + `git diff` command with process substitution, split into plain commands.

---

## Lane 16P-R13B — adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy

*agent `abb72000d3c6e1115` · round 1 · last-assistant-text (not resumed) · 27807 chars*

VERDICT: SOUND-WITH-FIXES

Round 12's pass took all 38 round-12 findings in some form. Its stack citations re-derive against `f694a450`, and there is no BLOCKER. Three MAJORs change owed actions, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires a round 14:
- **MAJOR 1 (since the freeze).** #2360 is DIRTY. h1025's G-TMP step and the handoff's steps 4 and 5 now describe a state that has ended, and owe an `update-branch` that GitHub will refuse.
- **MAJOR 2.** The 2026-10-10 stdout logs are copied only on a restart. The demo legs' logs can age out first, and the trio's own `/tmp` logs get no copy at all.
- **MAJOR 3 (outside the six items; unrecorded since 2026-10-27).** canopy#776 changed F-CANOPY-019's swap and the restart plan on canopy `main`. Item 37, O18 and h1025's step 6 describe the old code as current.

Short names (lines are at `cc2bd0ba` unless stated):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **handoff**: `…/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` (working tree)
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **stack**: `util/isolated_stack.bash` at `f694a450`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`

## Findings

### MAJOR 1 (since the freeze): #2360 is DIRTY, so h1025's G-TMP step and the handoff's steps 4 and 5 are wrong

**Claims:**
- h1025 `:110-113`: "it is held only while it is BEHIND, as it has been since juniper-ml#2376 merged … So run no `update-branch` on it before this PR has merged; the owner's PR sweeper may".
- h1025 `:115-117`: "(by `update-branch`; … and if it is DIRTY again, by such a merge again: `createCommitOnBranch` makes single-parent commits only)".
- handoff step 4 (`:91`): "Run no `update-branch` on #2360 before this PR merges."
- handoff step 5 (`:93`): begins with "`update-branch`".
- Also stale:
  - the handoff's Key context (`:127-128`: "BEHIND … The owner's PR sweeper can"), its verification comment (`:150`) and its Git state (`:161`);
  - the banner of `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`: "#2360 is BEHIND".

**Evidence:**
- **#2360's state.** `gh pr view 2360` at 10:28Z reads OPEN, `DIRTY`, `CONFLICTING`, head `96c54b9f`. Its auto-merge (SQUASH) has been armed since 19:19:55Z and is still armed while DIRTY.
- **What made it DIRTY.** #2381 (`c77b7be5`) has `merged_at` 2026-10-28T03:23:15Z.
- **The merges, recomputed.** `git merge-tree --write-tree --name-only 96c54b9f db3a9087` is clean. Against `c77b7be5` it conflicts in `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`; `CHANGELOG.md` and the cheat sheet merge automatically.
  - The merged CHANGELOG is a pure union: 2,657 lines = 2,548 + 76 + 33, with one each of Added, Changed and Fixed.
  - `main` is now `ccca5e98` (#2382). It touches none of #2360's files.
- **The three hunks** (merged tree `1f59f2f5`):
  - `AGENTS.md:70`: the suite count, "227" on #2360's side against "226" on `main`'s. The right merge is **228**.
  - In ci.yml's regression step, and in REFERENCE.md's list after `tests/test_mcp_setup.py`, #2360 adds `tests/test_tmp_path_literal_check.py` and `tests/test_juniper_repo_tmp.py` and `main` adds `tests/test_stats_summary_eval_blocks.py`. Both sides' lines must be kept.
- **How `96c54b9f` was made.** It is a two-parent commit (`edb1d0fe`, `ff6cc37d`), committed by GitHub and verified, made while #2360 was DIRTY. So it came from GitHub's conflict editor; `update-branch` cannot merge a conflicting branch.
- **G-TMP after the merge.** #2360's tree merged with `c77b7be5` still holds 314 files and 452 lines, with none over the baseline (`p02`). `main`'s 15 in-scope changes since `ff6cc37d` and #2382's two scripts hold no literal line (`p02`, `p03`). So, without Phase 16, its baseline and figures still hold.
- **G-TMP once Phase 16 lands.**
  - Phase 16 at `cc2bd0ba` has 113 in-scope files with 416 literal lines, none of them in the baseline.
  - A regenerated baseline would hold about 427 files and 868 lines (402 under `util/ad-hoc/`), plus round 13's.
  - No test pins the §4.6 or CHANGELOG figures. The baseline test is `:503-506`, as cited.
- **An all-signed path through the API exists.** I modelled it with `git merge-file` (`p04`, `p05`):
  1. `createCommitOnBranch` putting the merge base `ff6cc37d`'s text back in the three hunks;
  2. `update-branch`, which is then clean (exit 0 for all three files);
  3. `createCommitOnBranch` restoring #2360's lines after `main`'s.

  The result equals a union resolution, the same lines in a different order, so no change of either side is lost. The heads between the commits leave two suites unwired, so `tests/test_ci_test_wiring_drift.py` (suite 95 of the step) fails on them, and the armed auto-merge cannot land them.

**Item 4, answered:**
- **Can Phase 16 still land first?** Yes, more firmly than while #2360 was BEHIND. While DIRTY, `update-branch` (from a session or the owner's sweeper) cannot move it, and the auto-merge waits. Whoever first resolves the conflicts, by any means, lets the auto-merge land #2360 once its checks pass.
- **What must happen before #2360's checks pass:**
  - the conflicts resolved, with 228 in `AGENTS.md`;
  - Last Updated set to the run's date (that check is not required);
  - once `main` holds Phase 16, the baseline regenerated;
  - the 211 suites that never ran on its tree must pass.
- **The figures.** §4.6 and the CHANGELOG need correcting for accuracy only.

**Fix:**
- **h1025, first passage.** Replace the `:110-113` passage with:
  > "it was held while BEHIND, from juniper-ml#2376's merge (2026-10-28 01:21:06Z), and has been DIRTY since juniper-ml#2381 merged (2026-10-28 03:23:15Z, `c77b7be5`): its head `96c54b9f` conflicts with `main` in `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md` (`git merge-tree --write-tree --name-only 96c54b9f <main>`). While it is DIRTY nothing merges it: GitHub refuses `update-branch`, from a session or the owner's PR sweeper, and the auto-merge waits; the first resolution of its conflicts, by anyone, lets the auto-merge land it once its checks pass. So resolve none of its conflicts and run no `update-branch` on it before this PR has merged, and if #2360 merges first, follow "If it has merged" below"
- **h1025, second passage.** Replace the `:115-117` parenthesis with:
  > "(while it is DIRTY, not by `update-branch` alone, and never by a local merge commit, unsigned on this host: either the owner resolves the conflicts in GitHub's conflict editor, which commits a merge GitHub signs, as `96c54b9f` was at 2026-10-27 19:20:49Z; or three GitHub-signed commits: `createCommitOnBranch` putting the merge base `ff6cc37d`'s text back in the three conflicted hunks, `update-branch`, then clean, and `createCommitOnBranch` restoring #2360's lines after `main`'s, with the regenerated baseline, each upload built from the branch's head at that step. In either, `ci.yml` and `docs/REFERENCE.md` keep #2360's two suites and `main`'s `tests/test_stats_summary_eval_blocks.py` in one order, `AGENTS.md` counts 228 suites, neither side's 227 or 226, and its **Last Updated** is the run's date; a head between those commits fails `tests/test_ci_test_wiring_drift.py`, so the armed auto-merge cannot land it)"
- **Handoff step 4.** Replace its last line with:
  > "**Resolve none of #2360's conflicts and run no `update-branch` on it before this PR merges**: it is DIRTY since #2381 (03:23:15Z), and the first resolution lets its armed auto-merge land it."
- **Handoff step 5.** Begin it with:
  > "bring it up to date as GitHub-signed commits (h1025's G-TMP step: the conflict editor, or the three-commit API sequence; `update-branch` alone is refused while it is DIRTY);"

  Then keep its remaining bullets.
- **Elsewhere.** Make the Key context, the verification comment (`# OPEN, DIRTY since #2381, 96c54b9f, armed`), the Git state and the round-12 banner read "DIRTY since #2381". Record the DIRTY state in round 13's record.

### MAJOR 2: the 2026-10-10 stdout logs are copied only on a restart; the demo legs' may age out first; the trio's own logs get no copy

**Claims:**
- The ledger `:15063-15068` and h1025 `:239-243` copy `/tmp/juniper-e2e/canopy-<port>.log` only inside the restart, "after the `down`", and check "the copy's size".
- The ledger `:15082-15084` and O13 (parent `:530`) keep a leg running under `/tmp` "until item 35's drives on them end" on the owner's leave. Item 29's removal (`:15024-15030`) then copies only the worktrees' `logs/`.
- The trio's exception (`:15104-15116`) has no copy step.

**Evidence:**
- **Logs today** (`stat`):
  - `canopy-8052.log` (18,015,978 B) and `canopy-8053.log` are written continuously.
  - `canopy-8058.log` and `canopy-8059.log` were last written 2026-10-27 at 12:33:36Z and 13:53:01Z. Their atime is 2026-10-10.
- **Ageing.** `/usr/lib/tmpfiles.d/tmp.conf` reads `q /tmp 1777 root root 10d`, so either demo log is deletable from **2026-11-06** unless written again, even while its leg runs. The ledger records the same loss: "the data service's `logs/juniper-data.log` is gone while it still serves".
- **The trio's logs.** `/tmp/juniper-e2e/logs/juniper-cascor.log` is 537,022,163 B and `juniper-canopy.log` 10,786,701 B, both written continuously. `--down` never touches `${LOG_DIR}` (`:604-608`).
- **The size check.** A9 checks copies by content (`diff -rq`); this step checks size only.

**Fix:**
- **Ledger `:15067` and h1025 `:243`.** Replace "and check the copy's size against the source" with "and check it with `cmp -s <source> <copy>`, as A9 checks its copies by content".
- **After "…which needs the owner's leave (O13 asks it)"** (ledger `:15083`, h1025 `:260`), add:
  > "That copy is owed at each leg's last stop too, not only at a restart: a leg stopped for good, by item 29's removal or under O13's leave, leaves its 2026-10-10 log in `/tmp` to age out. Copy all four now as well, under the same names: `systemd-tmpfiles-clean` deletes a file ten days after its last write even while a leg holds it open (`q /tmp 1777 root root 10d`; the data service's log went so), and the demo legs' logs were last written on 2026-10-27 (`:8058` 12:33:36Z, `:8059` 13:53:01Z), so either is gone from 2026-11-06 unless written again (round 13, Lane 16P-R13B)."
- **In the trio's exception** (ledger `:15116`, h1025 `:312`, O13 `:546`), after the `:623` clause, add:
  > "; after the `--down`, copy the trio's own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log` (537 MB and 10.8 MB on 2026-10-28), which it leaves for `/tmp` to age out, to `e2e-trio-2026-09-22/` under dated names such as `juniper-cascor.2026-09-22-stdout.log`, never into its `logs/`, whose three files every `--up` truncates (`:379`, `:411`, `:521`), and check them with `cmp -s`"

### MAJOR 3 (outside the six items; unrecorded since 2026-10-27 00:44:30Z): canopy#776 changed F-CANOPY-019 on canopy `main`

**Claims:**
- h1025 step 6 (`:365-366`), not pinned to a commit: "F-CANOPY-019: the dialog shows one dataset and Confirm applies the staged one, even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset."
- Item 37 (`:15242-15252`) gives the fix as one that "must take that baseline from the staged dataset".
- O18 (parent `:562-565`).
- PR draft `:16`: "§5.6.1 point 4's premise turns out to be false in the code as well."

**Evidence:**
- **canopy#776 (`c7846b4e`, `merged_at` 2026-10-27T00:44:30Z).** It closed canopy#735. Its message: "The enabled[0] swap now counts as a change, so Confirm re-stages the swapped dataset it displays", "keeping the owner's 2026-09-22 ruling".
- **At canopy `main` `3f0fb949`, `src/frontend/dashboard_manager.py`:**
  - `:6684` and `:6695` take the baseline from `sidebar_type`;
  - the comment at `:6689-6694` describes the old failure exactly;
  - the plan says "Dataset unchanged: nothing is re-staged, and the restart uses the dataset already staged or loaded." (`:6880`) and "Confirm re-stages this dataset before the restart." (`:6912`).
- **F-CANOPY-019 stays an open P1.** Without a swap, an untouched Confirm still restarts on the staged dataset, which the plan now mentions but does not name.
- **No running process has the fix.** The canopy primary is at `da08414f`, which predates `c7846b4e`, and the four legs serve `25c5c887` and `4f69524b`.
- **Nothing records it.** The ledger has no mention of canopy#735 or #776.

**Fix:**
- **Item 37's "Read first".** Append:
  > "**Since canopy#776** (`c7846b4e`, merged 2026-10-27 00:44:30Z, for canopy#735), canopy `main` counts the swap as a change, so an untouched Confirm after a swap re-stages the dataset the modal shows (`dashboard_manager.py:6684-6696` at `3f0fb949`), and the plan says when Confirm will not re-stage (`:6880`) or will (`:6912`). It still seeds the fields and the baseline from the sidebar, so the first arm stands, disclosed but unnamed, and an edit's re-stage is announced with no word that the staged dataset is dropped. Re-derive both arms on canopy `main` before O18 goes to the owner; neither the canopy primary (`da08414f`) nor any leg serves it."
- **h1025 `:365`.** Prefix the clause with "by the source at `afed03f0`", and add "; canopy#776 (2026-10-27) fixed the swap on canopy `main` (item 37)".
- **O18.** Add the same pointer.
- **PR draft `:16`.** Change "false in the code as well" to "false in that code as well; canopy#776 has since fixed its swap case on canopy `main` (item 37)".
- **F-CANOPY-019's status** (`:4857`). Append "(canopy#776 has since changed the swap and the plan on canopy `main`: item 37)".

### MINOR 1: "Point no stack tool's run directory at a guard directory" contradicts the trio exception

The ledger `:15118-15121` and h1025 `:298-299` state that rule, and the exception beside it sets `JUNIPER_E2E_RUN_DIR` to `e2e-trio-2026-09-22`. After the owner's restart, that directory is the trio's run directory, which `cascor_leg_swap.bash` and `e2e_f039_relaunch_canopy.bash` would kill from.

**Fix:** write "Point no **other** stack tool's run directory at a guard directory, the trio's included once the owner's `--up` has made it the trio's run directory: `…cascor_leg_swap.bash` and `…e2e_f039_relaunch_canopy.bash` kill the pid they find there".

### MINOR 2: 8211, "which `--down` stops whatever holds it" (ledger `:15106-15107`, h1025 `:302-303`; O13 `:542-543`)

**Evidence:**
- `stop_port` kills only a pid that `ss -tlnpH` shows (`:215-219`, `:531-542`).
- The stack's own comment (`:221-224`) says the expected collider is a root-owned docker-proxy, whose pid `ss` omits for non-root callers, so `--down` leaves it alone.
- The text names no action for the case that matters, a pid of the owner's own on `:8211`.

**Fix:**
> "where `--down` signals whatever process `ss -ltnpH` shows a pid for, one of the owner's own (`:531-542`, `:596-602`); a root-owned listener such as the juniper-deploy stack's docker-proxy shows none and is left (`:221-224`, `:556-557`): check `ss -ltnpH` for `:8211` first, and if it shows a pid, run that `--down` with `JUNIPER_E2E_RECURRENCE_PORT` set to a port `ss -ltnH` shows free (`:105`), as the August sessions did (`HANDOFF_2026-08/HANDOFF_2026-08-20_canopy-e2e-phase1-segment-16.md:137`)"

Make "on its default ports" read "on its default ports, the recurrence port aside". Do not hard-code 8212: it is the A1 wrapper's cascor port.

### MINOR 3: the trio procedure is not worded the same in every place

- **h1025's exception (`:300-316`) has no `TMPDIR`.** Item 29 and O13 require it, the PR draft carries it, and the venv build and cascor's forkserver follow it. After "run from the juniper-ml primary checkout," insert "with `TMPDIR` an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters (O13; item 29's ledger text gives why),".
- **O13 (`:542-547`)** omits the `data/` and venv deletion (`:607`) and the canopy primary's `snapshot_*.h5` (`:623`), although the owner decides from O13. Add both.
- **A port that stays held.** None of the places says what to do if a port stays held after `--down`, which waits for nothing (`:538`). Add "if one stays held, stop that listener's pid from `ss -ltnpH`, never by pattern".

### MINOR 4: round 12's record undercounts what Lane 16P-R12B found taken in part

**Claims:**
- `:14879-14880`: "Every round-11 finding was taken, two of them in part."
- `:14858-14861`, round 11's "Not taken": "two were taken in part".

**Evidence.** Lane 16P-R12B's own breakdown lists five round-11 findings that were not fully taken:
- **taken in part:** Lane 16P-R11A's MINOR 2, and Lane 16P-R11B's MINOR 1 ("ledger only");
- **taken, but incomplete:** Lane 16P-R11B's MINOR 2;
- **missed in part:** Lane 16P-R11B's MAJOR 2 (C1 missed, the staged tree left);
- **taken wrongly:** both lanes' NIT 5 ("wrongly in order and destination").

Its opening says "almost every".

**Fix:**
- At `:14879-14880`: "It found almost every round-11 finding taken: four in part (Lane 16P-R11A's MINOR 2; Lane 16P-R11B's MAJOR 2, MINOR 1 and MINOR 2) and both lanes' NIT 5 wrongly in order and destination."
- At `:14858-14861`, list the same four, each with the round-12 findings that found it, and the NIT 5s.

### MINOR 5: h1025's Changed list (`:434-438`) and the PR draft's Files (`:38`) under-list the parent's changes

`git diff f694a450 cc2bd0ba` on the parent changes the following, which neither list names: A1's `a_n2_stack.bash` note (`:225-229`), A9's copy-first step and canopy-procedure steps (`:357-366`), C1 (`:488-491`) and the § Verification C1 comment (`:586`).

**Fix:** replace "A2's landing line, A9's holds, the verification block's triage comment," with "A1's note on `util/ad-hoc/2026-09-23_a_n2_stack.bash`, A2's landing lines, A9's copy-first step, its canopy procedure's steps and its holds, C1's copy-first step, the verification block's triage comment and its C1 comment,".

### MINOR 6: h1025 `:414-415`, "`main` … is `da08414f` (canopy#764, gitleaks only) since 2026-10-25 22:35Z"

**Evidence.** canopy `main` is `3f0fb949` since 2026-10-27T22:58:55Z. It holds six commits past `da08414f`: #775, #776, #777, #771, #769 and #774.

**Fix:**
> "`main` was `afed03f0` at the port, `da08414f` (canopy#764) from 2026-10-25 22:35Z, and `3f0fb949` since 2026-10-27 22:58:55Z (canopy#775, #776 (the restart modal, item 37), #777, #771, #769, #774); the canopy primary, the trio canopy's source, is still at `da08414f` (O13's to pull)."

### MINOR 7: the handoff owes "the two stale `/tmp/juniper-e2e` defaults" (`:97`) and never names them

This handoff lands with round 13. The item appears nowhere in h1025 or the ledger. At #2360's head, ten `util/ad-hoc/` defaults still name `/tmp/juniper-e2e`, all within its baseline:
- `2026-09-08_cascor_leg_swap.bash:41`
- `…post_growth_sequence.bash:27`
- `…relay_repair_sequence.bash:27`
- `e2e_canopy_leg_restart.bash:38`
- `e2e_cascor_leg_restart.bash:25`
- `e2e_cascor_leg_supervise.bash:64`
- `e2e_f037_ab_premerge_leg.bash:32`
- `e2e_f039_relaunch_canopy.bash:37`
- `e2e_p1wave_redrive.py:87`
- `e2e_seg17_topology_driver.py:122`

**Fix:** name the two meant (perhaps the two the kill rule names), or record all ten as owed, and do so in h1025 as well.

### NITs

1. **A9's copy check.** A9's check, "`diff -rq <source> <copy>` prints nothing", holds only if `logs/` and `tmp/` are copied whole, but it copies "every work-arc file" of `tmp/`.
   - Write "copy `logs/` and `tmp/` whole (`cp -a`), then `diff -rq` each pair".
   - A9 also omits the ruling's "no work arc uses it" condition, which C1 meets only through its in-use probe.
2. **`agile-napping-popcorn`** (h1025 `:197`): "it also deletes the untracked and ignored files, hence the copy first". The copy step covers only work-arc files in `tmp/` and `logs/`.
3. **Logs and files the stack and launcher leave in the guard directories, unstated:**
   - `--up` writes `logs/` into the trio's guard directory and truncates its three logs on every later `--up` (`:379`, `:411`, `:521`);
   - the leg `up` writes `canopy-<port>.log` and `.sha` beside the guards (launcher `:110`, `:113`, `:115`);
   - a second restart truncates item 35's own leg log.
4. **Line width.** Round 12 added 11 prose lines of 126 to 139 characters to the parent (`:358-359`, `:488-490`, `:542-547`), plus the 143-character comment at `:586`. The gate "none over 120 in prose" should name the parent's width.
5. **For round 13's record:**
   - #2381's `merged_at` is 03:23:15Z; the brief's 03:23:14Z is its merge commit's time.
   - `main` is now `ccca5e98` (#2382, 10:31:50Z, after the launch): 61 commits and 235 paths since `f694a450`, none of them the branch's 760, with CI green.
6. **Text that becomes historical after a trio restart.**
   - "is deleted by the trio's own `down` (`util/isolated_stack.bash:608`)" (`:15044`, h1025 `:232-233`) and the guards' provenance sentence (`:15039-15040`) describe the state before an owner's restart.
   - Add "until the owner's restart (O13)".

## Round 12, finding by finding (item 1)

**Lane 16P-R12A:**
- **MAJOR 1:** taken, outside the pass.
  - `p06`'s import is now at `:21` and `CHILD` is restored.
  - The G5 tool now places its import by `ast`, with a ninth self-test case.
  - The archive record was updated.
  - 83 files carry the tool's whole marker line.
- **MAJOR 2:** taken, merged with Lane 16P-R12B's MAJOR 2.
- **MINORs 1, 2 and 5:** taken.
- **MINOR 3:** taken verbatim, carrying an inaccuracy (my MINOR 2).
- **MINOR 4:** taken; overtaken since the freeze (MAJOR 1).
- **NITs 1 to 6:** taken.

**Lane 16P-R12B:**
- **MAJOR 1:** taken in all five places. The forms differ by place (MINOR 3), and the change introduced a new contradiction (MINOR 1).
- **MAJORs 2 and 4:** taken. The record's account of the 85 marker files holds, by my grep.
- **MAJOR 3:** taken, except the disarm question, which is recorded as not taken because the owner answered. Overtaken (MAJOR 1).
- **MINOR 1:** taken; overtaken (MAJOR 1).
- **MINOR 2:** taken in another form (bring the PR up to date), which is fine.
- **MINOR 3:** taken, but incomplete (MAJOR 2).
- **MINORs 4 and 6:** taken. MINOR 6's check does not fit "every work-arc file" (NIT 1).
- **MINOR 5:** taken; its "hence the copy first" overclaims (NIT 2).
- **NITs 1 to 8:** taken. NIT 8's archive is recorded as not taken.

**The record's tally is wrong** (MINOR 4).

**New errors introduced by corrections:** MINOR 1, MINOR 2 and NIT 2.

## Items 2, 3, 5 and 6, in short

- **Item 2: the trio's stop or restart.**
  - `--down` retires exactly the three guards. The directory holds only `juniper-{data,cascor,canopy}.pid`, which `--up` rewrites under the same names.
  - Each `$!` is the listener, since `nohup` and `env` exec. Today all three trio listeners, and the four legs, have pid 13362 (`systemd --user`) as parent.
  - The reaper reads `*.pid` to depth 3 (`:103`), so `logs/`, `.venv-data/` and `data/` add nothing. The data service and canopy start as bare `python` and are no reaper candidates; cascor stays guarded.
  - From the primary checkout (`682e72fb`, whose stack equals `f694a450`'s, as does `main`'s through `ccca5e98`), the services load the primaries, as O13 says.
  - #2360's stack behaves the same when given an explicit run directory.
- **Item 3: C1 and A9's copy step.** The copy step is in all five places, and a reader can carry it out (NITs 1 and 2 aside).
  - C1's and `agile-napping-popcorn`'s branch tips have 0 commits off `main`.
  - The canopy verify worktrees have no `tmp/`. Each `logs/` holds a `system.log` of about 9.2 MB, still written.
- **Item 5: the leg restart's log copy.** The order is right, and no later step can truncate or overwrite the copy. A size check is weaker than A9's content check. The gaps are in MAJOR 2.
- **Item 6: the handoff chain and the landing.** At `cc2bd0ba`, h1025's Supersedes line, recipe and Changed list and the PR draft's Files name all six round handoffs; all 12 handoff paths on the branch are accounted for, and both round-12 handoffs carry banners.
  - The open PRs are #2360, #2355 to #2357 and #2271. None touches a branch path, and #2360's 43 files share none with the branch.
  - There is no PR from `docs/canopy-e2e-phase16`.

## What I checked and found correct

- **The stack's citations:** `:79-88`, `:231-244`, `:361-380`, `:412`, `:522`, `:538`, `:556-560`, `:572-576`, `:596-608` and `:623`.
- **The launcher's citations:** `:58`, `:64`, `:67-70`, `:77-78`, `:97`, `:108-109`, `:113-114` and `:122-127`, and its `down` at `:136-154`.
- **The legs:** all 7 guards equal their listeners. The legs' two permitted variables match the restart's settings (`p07`).
- **canopy's stop route:** `/api/train/stop` at `main.py:3794-3812`, identical at `25c5c887` and `4f69524b`; `security.py:589-591` is identical at both.
- **G-TMP, round 12:**
  - 4 lines in 3 of round 12's 30 archived files (`b_p06` `:6` and `:19`; `o_open_siblings` `:4`; `o_watch_siblings` `:4`);
  - 23 lines in the round-12 pass;
  - `r11_a_p06` still has 1 line, at `:59`.
- **G-TMP, #2360:** its baseline is 314 files and 452 lines (289 under `util/ad-hoc/`, with `tests/test_claude_agent_guard.py` at 23 and the three `2026-10-26_*` entries). The figures are cited at convention doc §4.6 `:159-160` and CHANGELOG `:18`. §1 of the convention doc holds both owner rulings.
- **Merge times:** #2376 01:21:06Z, #2378 02:08:35Z, worker#219 01:27:55Z, worker#217 01:32:00Z, canopy#774 22:58:56Z.

## Housekeeping

- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round13/lane16PR13B/`:
  - `p01_gtmp_objlist.py`
  - `p02_gtmp_counts.py`
  - `p03_gtmp_files.py`
  - `p04_signed_sequence_files.py`
  - `p05_step3_from_step2.py`
  - `p06_gtmp_round12_files.py`
  - `p07_leg_env_two_vars.py`
  - `p08_own_scratch_shapes.py`

  None holds a G-TMP line or a home-path literal (`p08`).
- **Leave out of any archive** (under that directory):
  - `freeze/` (git extractions, including copies of the stack, launcher, reaper and G5 tool);
  - `canopy/` (canopy extractions);
  - `gh/` (gh downloads, including `gh/ccca/`);
  - `mt/` (tree listings, a 29 MB blob batch, and the merge reconstructions `step1_*`, `step2_*`, `final_*` and `union_*`);
  - `tools/` (a copy of #2360's checker);
  - the root files `r12_pass.py` (a copy of the round-12 pass), `ledger_cc2.md`, `r12_reports.md`, `consensus_procedure.md`, `*.diff` and `*.txt`.
  - 24 files under `mt/` hold an email-address shape: the CHANGELOG, REFERENCE and ci.yml copies and the blob batch.
- **Read beyond the listed sources:**
  - `git merge-file -p`, run only on copies in scratch;
  - `/usr/lib/tmpfiles.d/tmp.conf`;
  - `git worktree list` (names) and `git rev-list` counts;
  - `gh api` GETs: #2360's files, contents and check runs, the rules, the compares, and the merged times.
- **Could not check:**
  - `:8211` (not a permitted port);
  - C1's worktrees' `tmp/` and `logs/`, and turing's trees;
  - the canopy primary's untracked `src/snapshots/`;
  - the cascor and data primaries' heads;
  - whether the legs have children still holding their stdout;
  - whether the demo logs are written again before 2026-11-06;
  - GitHub's live answer to `update-branch` or its conflict editor (no write calls);
  - how Sequence Safety reads the three-commit sequence.
- **Refused:** none by the shell guard. `git grep -x` is not an option in this git; `comm` failed on sort order and was replaced with Python.

---
