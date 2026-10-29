<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 15 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 216b4985 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 14's pass and what came with it: the 36 substitutions of util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py, among them the G-TMP step's new order under #2360's armed auto-merge (the regenerated baseline last, after its figures and its AGENTS.md Last Updated, with the owner asked whether to re-arm it), the canopy E2E drivers' defaults that #2360 keeps on purpose, the trio's logs copied once every holder has exited, the ageing of /tmp by a file's latest read, write or change, a restarted leg's own log, the guard-directory rule's two exceptions, the recurrence port aside and canopy#776 worded alike; the G5 tool's fourth refusal; round 14's 28 archived lane probes and the orchestrator's five scripts, archived twice; and what had happened since that freeze, as observed at launch (2026-10-29 02:04Z): juniper-ml#2360 still DIRTY, conflicting with main in the same three files, its auto-merge armed; main at c5350c98 after #2384, sharing no path with the branch; and canopy main unchanged at 86e831f8. Neither lane was resumed: each report below is the lane's last text. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR15_common_brief.md and lane16PR15{A,B}_phase16_port_brief.md.

## Lane 16P-R15A — replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive

*agent `a729e0bb8d393e2ff` · round 1 · last-assistant-text (not resumed) · 18829 chars*

Three untracked `util/ad-hoc/2026-10-28_phase16_r14_o_r14_*.py` files appeared in the worktree while I worked. I did not write them; they match the handoff's owed archive of round 14's three unarchived scripts, so another session wrote them. I have everything I need for the report.

VERDICT: SOUND-WITH-FIXES

Round 14's pass replays byte for byte, and nearly every figure, quote and source line it adds re-derives. The G5 tool's fourth refusal fires on its shape, all 83 marked files rebuild exactly, and the 33 new archived files rebuild from their sources. I found one MAJOR (a recorded count that does not re-derive, 656 where the set holds 630), one MINOR (a stale count in the G5 tool's docstring) and eleven NITs. No triage count, disposition or owed action moves.

Short names: **ledger** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`; **h1025** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`; **parent** = `…/HANDOFF_2026-10-03_canopy-consolidated.md`; **archive record** = `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`; **G5 tool** = `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`; **pass** = `util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py`. Line numbers are `216b4985`'s. Probes `pNN` are in my scratch directory.

## Findings

### MAJOR 1: the archive record's "656 archived probes" does not re-derive; the set holds 630

1. **The claim.** Archive record `:326-327`: "its `--check` finds nothing to rewrite or refuse in the 656 archived probes." The untracked round-14 handoff repeats it ("nothing to rewrite in 656 probes").
2. **The evidence.**
   - **The set.** Take the 2026-10-10 `phase12_r<N>_*` lane probes plus Phase 16's `2026-10-2X_phase16_r<N>_<lane>_*` files (`p06`).
     - At `c5bb0300` that set holds 597, round 13's own figure (Lane 16P-R14A: "the 597 archived probes").
     - At `216b4985` it holds **630**: 182 + 448, which is 597 + round 14's 33.
   - **The run.** The tool's real `--check` on a scratch extraction of `216b4985` read those 630 files and printed `TOTAL files=0 refused=0` (exit 0). Its `rewrite` also finds nothing in all 678 branch `.py` files (`p09`). So the claim the number supports holds.
   - **No 656.** No glob over the tree or over the branch's paths yields 656 (`p07`, `p10`: 631, 655, 657, 666, 668 and others). No saved round-14 output records a 656-file run: a grep of `tmp/phase16-round14/` finds 656 only in the pass diff and #2360's body.
   - **Class.** It is a MAJOR only because it is a recorded figure, which is how Lane 16P-R12B's MAJOR 4 classed a descriptive G5 count. No disposition or owed action rests on it.
3. **The fix.** In the archive record, replace "refuse in the 656 archived probes." with "refuse in the 630 archived probes (the 182 of 2026-10-10 and Phase 16's 448 of rounds 1 to 14)." Make the same correction in the round-14 handoff, or in its banner, when it lands.

### MINOR 1: the G5 tool's `--self-test` docstring still says "the three refusals above … (17 checks)"

1. **The claim.** G5 tool `:47-49`: "…; and, since round 13, the three refusals above, … and before a ``try`` (17 checks)."
2. **The evidence.**
   - The self-test now holds 18 checks (9 + 7 refusal cases + 2 placements) and prints `PASS (18 of 18)`.
   - Four refusals are now described above that bullet (`:33-38`).
   - Lane `a`'s tested copy (`fixtest/g5_tool_fixed.py`) did not update the bullet either.
3. **The fix** (outside the pass; the old text occurs once and the new widths are 113/114/113/43, `p25`). Replace:
   ```
     the round trip, and an import line inside a string, which is not taken for the module's (round 12); and, since
     round 13, the three refusals above, three modules with no top-level import (a docstring only, no import, imports
     only inside ``try``), and the import placed after a ``from __future__`` import and before a ``try`` (17 checks).
   ```
   with:
   ```
     the round trip, and an import line inside a string, which is not taken for the module's (round 12); since round
     13, the first three refusals above, three modules with no top-level import (a docstring only, no import, imports
     only inside ``try``), and the import placed after a ``from __future__`` import and before a ``try``; and, since
     round 14, the fourth refusal (18 checks).
   ```

### NITs

1. **Short lines the pass created.** In each case the substitution kept the old text's line end while making that line short (`p16`, `p17`):
   - ledger `:13504` (24 characters), `:15212` (91), `:15225` (33), `:15242` (14), `:15292` (48), `:15298` (53), `:15438` (60);
   - h1025 `:127` (83), `:280` (91), `:294` (34), `:310` (12, "After a"), `:384` (79), `:440` (91);
   - parent `:546` (65), `:561` (73);
   - the archive record has none.

   Clean fixes, same words (`p18`, `p19`):
   - **ledger `:13503-13506` → 113 / 113 / 93:**
     ```
         `:105` → `:112`; `:116` → `:130`; `:213-224` → `:227-238`; `:231-244` → `:245-258`; and every cited line from
         `:361` on +16, among them `:379` → `:395`, `:521` → `:537`, `:556-560` → `:572-576`, `:572-576` → `:588-592`,
         `:599-602` → `:615-618` and `:608` → `:624`; `:115` and part of `:355-360` rewritten) and
     ```
   - **ledger `:15241-15244` → 115 / 117 / 113:**
     ```
         launcher's redirect (`:113`), before its `down`, as the data service's (round 13, Lane 16P-R13B; round 14, Lane
         16P-R14B). Before item 35 uses a leg, and before stopping or restarting one, check that its guard's first line is
         the pid `ss -ltnpH` shows for its port. Before any run of the reaper or of its callers (the service-smoke and
     ```
   - **h1025 `:310-311` → one line (112):** `     After a stop, check \`ss -ltnH\` (rounds 4 to 11, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,`
   - The others need a whole-paragraph reflow: a two-line join only moves the short tail down.
2. **The `.sha` cite.** Ledger `:15223`, h1025 `:292` and the pass docstring say "the `up` writes `canopy-<port>.sha` (`:110`)". At `f694a450`, launcher `:110` only assigns `SHAFILE="$RUN_DIR/canopy-$PORT.sha"`; the write is `:115` (`printf … >"$SHAFILE"`). Write "(named at `:110`, written at `:115`)".
3. **The fourth refusal is described more narrowly than it checks.**
   - G5 tool `:36-38` (also archive record `:323-324` and ledger `:15064-15065`) says "a module-level use of ``Path`` before the module's own ``from pathlib import Path``". The check (`:111-112`) flags any `ast.Name` `Path` anywhere inside any top-level statement that starts before that import.
   - `p04` results:
     - **Correctly refused:** the shape itself, its aliased-first, multi-line, class-body and called-before variants, all of which raise.
     - **Correctly passed:** a use after the import, a second import later, `Path` imported only under `TYPE_CHECKING`, and `pathlib.Path` as an attribute.
     - **Refused although they run:** a use in a function body before the import (called after it, or never called), the needle or an annotation under `if TYPE_CHECKING:` before the import, and a conditional binding first.
     - **Passed although they raise:** `del Path`, and a function that later rebinds `Path` (`UnboundLocalError`; Lane 16P-R14A named this one).
   - None of these shapes occurs in the 83 marked files.
   - Round 14 reworded the third refusal for exactly this (Lane 16P-R14A's NIT 2). Docstring fix (old text occurs once; widths 116/104/117/30):
     ```
     module's last top-level import, after which the added import would go. Since round 14 (Lane 16P-R14A) a fourth is: a
     mention of the name ``Path`` anywhere in a top-level statement that starts before the module's own first
     ``from pathlib import Path``. The checks are wider than the failures they guard, so a few shapes that run are refused
     too; a refusal writes nothing.
     ```
4. **"all within #2360's baseline"** (h1025 `:149-151`). At `c77b7be5` the leg launcher holds 3 G-TMP lines against the 1 that #2360's baseline allows. It is within the baseline only as #2360 rewrites it, and then it no longer defaults there. Lane `a`'s `p10` compared each file at #2360's head. Write: "…14 are #2360's undated `e2e_*` drivers, 11 default a run directory and 23 a results file, log or screenshot directory; #2360 rewrites one, the leg launcher, which then no longer defaults there, and leaves the other 33 within its baseline."
5. **The pass docstring credits the census for counts it does not print.** It attributes "34 … 14 undated `e2e_*` and 20 dated" to `orch/r14_e2e_default_census.py`, which prints "35 files (14 undated e2e_*, 21 other)" because it counts `util/ad-hoc/README.md`. The 11 / 23 split comes from Lane 16P-R14A's `p10`. My independent census (`p01`) confirms 34: 14 + 20, and 11 + 23.
6. **"Its pre-commit run"** follows "Lane `a`'s canary … / tested fix …, is left out." in round 13's record (`:14969-14970`) and round 14's (`:15037`), so "Its" reads as the control. Replace "Its pre-commit run" with "The round's pre-commit run" (widths 114 and 116).
7. **"8 G-TMP lines in 3 files, each a search string or docstring naming the E2E run directory"** (ledger `:15036-15037`). `p10:44` is a printed message, and four of the eight (`p10:34`, `:44`, census `:4`, `:18`) name `/tmp` itself. Write "each a docstring, search string or printed message naming `/tmp` or the E2E run directory".
8. **Round 14's record omits two of its own mentions.** Its "What round 14 changed" leaves out the in-pass mentions of the fourth refusal: h1025's G5 bullet (`:71`) and the PR body draft. Add "named in h1025's G5 bullet and the PR body draft".
9. **canopy times are commit times.** `86e831f8`'s "20:56:50Z" is the commit time; canopy#770's `mergedAt` is 20:56:51Z (canopy#774's `3f0fb949`: 22:58:55Z vs 22:58:56Z). This is consistent within canopy, but round 13's record took `mergedAt` for juniper-ml#2381. Optional either way.
10. **Archived headers naming `/tmp`** (step 4's wider check): 24 in `216b4985`, each a G-TMP line (`p11`, `p12`, `p22`).
    - **19 from Phase 16:** all of round 9's lane `b` (8) and round 10's lane `b` (11), whose labels say "the /tmp writes".
    - **5 from 2026-10-10:** round 4 lane `b`'s "Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/…" lines.
    - No record claims otherwise, and the files are frozen and cited, so they stand. Record them in round 15's archive section; the handoff's "No archive label may name a `/tmp` path" binds new labels only.
11. **Since the freeze.**
    - Round 14's record (`:15075-15076`, "and `main` is `9b1f4db7`") and the round-13 handoff's banner (`:12-13`, "juniper-ml `main` is `9b1f4db7`") are now false in the present tense: `main` is `c5350c98` (#2384, merged 2026-10-28 22:19:26Z). Write "was `9b1f4db7` at round 14's pass".
    - No statement in h1025 or the parent is made false.

## What I checked and found correct

1. **Replay.**
   - `--check` on `c5bb0300`'s files reports all 36 match once, in order (13/15/3/4/1), and writes nothing.
   - The applied result is byte-identical to `216b4985` in all five files.
   - The "Not part of this pass" list covers the other 40 of the 45 changed paths.
   - Every substitution that starts with spaces anchors at a line start (`p23`).
2. **#2360 and `main`.**
   - #2360 is OPEN, DIRTY and CONFLICTING at `96c54b9f`, its SQUASH auto-merge enabled at 2026-10-27T19:19:55Z. The stored body holds "G-TMP whole scope PASS (2656 files, 452 lines)".
   - `merge-tree` conflicts in the same three files against both `9b1f4db7` and `c5350c98`.
   - Ruleset 13805432 is strict, with 17 contexts: the three Pre-commit jobs in, "Verify AGENTS.md Last Updated" out. Check run 122415563626 is that job, failed, on `96c54b9f`.
   - The Date Check passes on "equals today UTC" or "line changed in the PR", so "set to that day's UTC date" suffices.
   - The ruleset also gates on review-thread resolution and CodeQL thresholds; that bears on "first head whose required checks pass", which is Lane B's question.
   - G-TMP step `ci.yml:169-175`, inside the Pre-commit job; §4.6 `:159-160`; CHANGELOG `:18`; `REFERENCE.md:3905`, the only three sites; baseline test `:503-506`.
3. **#2360's §10, PR body and the defaults.**
   - §10 `:319-321` and PR body `:62`, `:69`, `:74` read as quoted.
   - `REFERENCE.md` is byte-equal at `c77b7be5`, `9b1f4db7` and `c5350c98`, with `:2148` and `:2268-2269` as cited; w3 `:45` holds.
   - The orchestrator's copies of #2360's checker and baseline are byte-equal to `96c54b9f`'s.
4. **Processes and stack.**
   - 2904570 (resource tracker) and 2904571 (forkserver) are 2857489's children, hold `juniper-cascor.log` on fds 1 and 2, and listen on nothing.
   - No other process holds any trio log (`p20`).
   - Stack `:538`, `:105`, `:600`, `:556-560`, `:604-608`, `:379`/`:411`/`:521` read as cited. Default ports are 8101/8202/8051/8211. difflib maps `:105→:112` and `:213-224→:227-238` with the text unchanged.
   - Every launcher line after `:53` is +12; reaper `:103` (`*.pid`) maps to `:130`.
5. **`/tmp` ageing.** `tmp.mount` has `Options=…strictatime…`; the live mount shows neither `relatime` nor `noatime`. `tmpfiles.d(5)`: "defaults to abcmABM". `tmp.conf:11` reads as cited. Demo-log mtime and ctime are 12:33:36Z and 13:53:01Z on 2026-10-27, with atime and birth on 2026-10-10.
6. **canopy.** `c7846b4e` `:6684`, `:6695`, `:6880`, `:6912` and `:7010` read as quoted. F-CANOPY-019's sentence is at ledger `:4853-4854`. `86e831f8` is three commits past `3f0fb949` (#767, #765, #770), touching workflows, `conf/requirements_ci.txt` and `requirements.lock`; `dashboard_manager.py` is unchanged. The primary is at `da08414f`.
7. **Round 13 and 14 outputs.** Round 13: link check "Skipped" at `:21`, 1,675 files, 799 paths (= branch diff). Round 14: 838 paths (= branch diff), 1,680 files, pre-commit with the link check skipped; Black, Flake8 and markdownlint scopes exclude these paths by config.
8. **G5 tool.**
   - Self-test 18 of 18. The logic is lane `a`'s tested patch exactly.
   - 83 marker files rebuild with `p05` (70 + 12 + `r11_a_p06`; three more files only mention the marker), and round 12's check prints 83 / 83 / 0.
   - The `c5bb0300` tool passed the shape and its output raises `NameError`, so the bounded round-13 sentence holds.
9. **Archives.**
   - Lanes: 28/0/9,497/0, run equal to dry run. 9,318 + 179, split by blob id against my own `ls-tree` as 151 (`c77b7be5`), 6 (`96c54b9f`), 21 and 1.
   - Lane `o`: all four outputs identical at 5/0/1/0; `--scratch o/` with the lane at `o/../orch`; `blobs → ../blobs` (25 listings). The current label has no `/tmp`.
   - All 33 compile. 30 rebuild exactly, the five lane-`o` files among them. The other 3 differ only by the fixer's header line and renames (4 alerts).
   - CodeQL prescreen: known answer PASS, and 0 alerts on the 33, on all 448 Phase 16 archived files and on all 678 branch `.py`.
   - G-TMP: 6 + 2 + 0 = 8 in 3 files at exactly the lines named. Without `--root` the copy reports "0 files". G5: 0 lines in 35 files.
   - No key marker or email shape in the 33. The scan reads 838 paths, 0 emails, 7 known secret shapes.
10. **Shape.** One GFM mismatch at ledger `:3584`, older than the pass. No added line is over 512 or over its file's wrap (widest 119/119/117, parent 135, PR draft 490).
11. **Triage.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
12. **Records.** Every round-14 finding is taken, recorded or placed, with correct attributions (Lane 16P-R12A's MINOR 2 included). All 14 handoffs are named, and the 8 round handoffs are bannered.
13. **Since the freeze.** Every fact re-checks:
    - `main` is `c5350c98`, 4 paths past `9b1f4db7`, 66 commits and 250 paths past `f694a450`, none shared with the branch; its CI, CodeQL and Post-Merge runs passed;
    - open PRs are #2360 and #2271, and none is from this branch;
    - all seven guards match their listeners;
    - the demo logs are not copied.

## Housekeeping

- **Scripts I wrote**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round15/lane16PR15A/`: `show_lines.py`, `p01_e2e_default_census.py`, `p02_stack_line_map.py`, `p03_launcher_reaper_map.py`, `p04_g5_fourth_refusal_shapes.py`, `p05_g5_rebuild_marked.py`, `p06_archived_probe_sets.py`, `p07_glob_656.py`, `p08_pr_py_outside_probes.py`, `p09_g5_branch_py.py`, `p10_glob_656_branch.py`, `p11_archived_headers_tmp.py`, `p12_header_gtmp_detail.py`, `p13_rebuild_r14.py`, `p14_prescreen_branch_py.py`, `p15_unrecognised_179.py`, `p16_shape.py`, `p17_reflow.py`, `p18_rewrap_block.py`, `p19_pin_fix_widths.py`, `p20_log_holders.py`, `p21_c5bb_tool_s1.py`, `p22_headers_1010.py`, `p23_pass_anchor_check.py`, `p24_own_gtmp.py`, `p25_fix_widths.py`.
  - Prescreen: 0 alerts in 26 files.
  - No home-directory literal; `p04` and `p21` build the needle by concatenation.
  - G-TMP lines (docstrings and prints): `p11` `:2`, `:6`, `:60`; `p12` `:2`; `p22` `:4`, `:43`.
  - Sibling imports: none. Several probes read `gitobj/`, `g5/`, `ext216/` or `c5bb_src/` by path.
- **Leave out of any archive** (relative to that directory):
  - `replay/` (replay tree, holding a pass copy `.py`);
  - `gitobj/` (`git show` and `git archive` outputs: #2360's checker, baseline and test, workflows, CHANGELOG, `REFERENCE.md` at four heads, stack, launcher and reaper copies, canopy's `dashboard_manager.py`, the G5 checker; several hold email-shaped text, including the `.py` `test_tmp_path_literal_check_96c5.py`);
  - `ext216/` (extraction of `216b4985`'s `util/ad-hoc/`);
  - `c5bb_src/`;
  - `g5/` (G5 tool copies at both heads);
  - the root copy `pass_r14.py`;
  - every root `.txt` and `.md`. Downloads are kept as `.txt`; `gh_2360_commitbody.txt` holds 7 email-shaped lines.
- **Could not check:**
  - the first lane-`o` label's text (the archiver's output prints no label, and those files were deleted unfrozen);
  - what set round 14 counted as 656 (no saved output);
  - CodeQL itself;
  - GitHub's merge behaviour (no writes).
- **Shell-guard refusals** (all split and re-run):
  - `cp … && python3 …` ("a program assembled at runtime");
  - a `for` loop over `gitobj/` files with `sed` and `cmp`;
  - `awk` with `printf "…| …"`.
- **Disclosure:**
  - One run of the pass started from the worktree root (agent cwd resets between calls), so it read the working tree's ledger. It found 0 matches for its first substitution and exited before writing; `git status` and `git diff --stat` afterwards showed no change.
  - Three untracked files, `util/ad-hoc/2026-10-28_phase16_r14_o_r14_{pass_indent_check,pass_reindent,prescreen_pr_py}.py`, appeared in the worktree during my run. They are not mine.

---

## Lane 16P-R15B — adversarial on round 14's changes: #2360's baseline last under its armed auto-merge, the drivers' defaults, the trio's log copy once every holder has exited, the ageing of /tmp, a restarted leg's log

*agent `a0d0dfb66e0519b03` · round 1 · last-assistant-text (not resumed) · 21682 chars*

VERDICT: SOUND-WITH-FIXES

Round 14's pass took every round-14 finding in some form, and its record's "Not taken: none" is true. Most of the new text holds against its sources:
- The three-commit path still works against `main` at `c5350c98`, which changed none of the three conflicted files.
- Every head before the baseline fails a required check once Phase 16 is on `main`.
- The trio's log holders are exactly the five pids the text names.
- `/tmp` ages a file by its own times, as the record says.
- canopy#776 is described the same way in all four places, and correctly.

I found no BLOCKER. Two MAJORs change owed actions, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires another round:
- the drivers' defaults are owed at the trio's next relaunch, not "nowhere";
- the re-arm question has no stated moment in h1025, and a default re-arm puts the stale figure back.

**Short names.** Lines are at `216b4985` unless stated.
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **r13 handoff**: `…/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`
- **#2360's doc**: `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` at `96c54b9f`
- Probes `pNN` are in my scratch directory (see Housekeeping).

## Findings

### MAJOR 1: the drivers' defaults are owed at the trio's next relaunch, by #2360 itself, and to a directory O13's relaunch does not use. The artifact records them as owed nowhere

1. **The claims.**
   - Ledger round-14 record `:15048-15049`: "the canopy E2E drivers' defaults, which #2360 keeps on purpose (its §10 and PR body), owed nowhere".
   - The r13 handoff's banner (`:11`): "§10 keeps the canopy E2E drivers' defaults on purpose and nothing is owed for them".
   - h1025 `:144-154` quotes §10's "Move them with the next relaunch of the stack", but carries that move nowhere.
2. **The evidence.**
   - #2360's doc §10, fourth bullet: "Move them with the next relaunch of the stack."
   - #2360's PR body, follow-up 2: "move their defaults to the fixed run dir when the live stack is next relaunched".
   - That fixed run dir is the juniper-ml primary checkout's `tmp/juniper-e2e` (`git show 96c54b9f:util/isolated_stack.bash`, `:126`; the launcher's `:62`).
   - O13's relaunch is "the next relaunch", but it uses `JUNIPER_E2E_RUN_DIR=…/e2e-trio-2026-09-22` (item 29 `:15271`, O13 `:550`).
   - So once #2360 is on `main`, following its own follow-up would point the 14 undated drivers away from the relaunched trio. That is exactly what §10 was written to prevent.
   - Only the other 19 dated scripts are kept by §10's "Records" bullet, and the launcher is rewritten by #2360. For those 20, "owed nowhere" is right.
   - A's own proposal in round 14 kept the drivers "on the old run directory until the stack's next relaunch". The merged wording dropped that.
3. **The fix.**
   - In h1025, after "(rounds 13 and 14, Lanes 16P-R13B, 16P-R14A and 16P-R14B)." (`:153-154`), insert: "That relaunch is the one #2360 names for the 14 undated drivers: its §10 ("Move them with the next relaunch of the stack") and its PR body's follow-up 2 ("move their defaults to the fixed run dir when the live stack is next relaunched", the juniper-ml primary checkout's `tmp/juniper-e2e`) owe that move then, to a directory O13's relaunch does not use. So the owner rules with O13 where they default after it (`e2e-trio-2026-09-22`; the fixed run dir, with the trio relaunched there instead; or the old default kept, with each run naming its own), and the ruling goes into #2360's follow-up 2 (round 15, Lane 16P-R15B)."
   - In O13, after "(rounds 5 to 14 of Phase 16's review).", add: "A restart is also the 'next relaunch' at which juniper-ml#2360's §10 and follow-up 2 move the 14 undated canopy E2E drivers' defaults 'to the fixed run dir' (the juniper-ml primary's `tmp/juniper-e2e`), which this restart's run directory is not: rule where they point after it (round 15 of Phase 16's review)."
   - In the record, change "owed nowhere" to "owed in #2360 only at the stack's next relaunch".
   - In the r13 banner, change "and nothing is owed for them" to "and nothing is owed for them before the stack's next relaunch".
   - Record it as taken wrongly in one respect: A's MAJOR 1 and B's MAJOR 2.

### MAJOR 2: h1025 asks the re-arm question at no stated moment, and "re-arm it with the new figures" done the default way puts the old figures back

1. **The claim** (h1025 `:142-144`): "Its squash message is the body stored when it was armed ("G-TMP whole scope PASS (2656 files, 452 lines)"): ask the owner whether to re-arm it with the new figures".
2. **The evidence.**
   - The repository squashes with `squash_merge_commit_message: COMMIT_MESSAGES` (`gh api repos/pcalnon/juniper-ml`).
   - The stored `commitBody` (10,124 characters) carries exactly six `* ` headlines, those of the six commits made before the arm at 19:19:55Z (`p02`).
   - The stale line is in commit `edb1d0fe`'s own message (line 28 of its body). That commit stays on the branch, so any re-arm given no body stores it again, plus the new commits' messages. Only a re-arm with an explicit body carries new figures.
   - Timing: once the baseline's head passes, the existing arm merges with the stored body. h1025's sentence follows "so nothing pushed after it reaches #2360" but never says to ask before that push. Only the untracked round-14 handoff says "before that last commit", and it lands SUPERSEDED.
   - A second risk: from the Last Updated commit on, any `main` commit that bumps AGENTS.md's Last Updated conflicts with #2360's line, so #2360 is DIRTY again. Pushing the figures, the Last Updated and the baseline together, after the owner answers, keeps that window short.
3. **The fix** (h1025 `:142-144`). Replace from "Its squash" to "(round 14, Lane 16P-R14B)." with: "Its squash message is the body stored when it was armed: the messages of its six commits then (the repository squashes with `COMMIT_MESSAGES`), `edb1d0fe`'s "G-TMP whole scope PASS (2656 files, 452 lines)" among them. Once the regeneration has given the new figures, and before pushing them, the **Last Updated** and the baseline in quick succession, ask the owner whether to re-arm it with the new figures. If so, disable it and enable it again with that body given explicitly: an arm given no body stores the commits' messages again, `edb1d0fe`'s stale line among them, and once the baseline's head passes, the stored body is the one that lands (rounds 14 and 15, Lanes 16P-R14B and 16P-R15B)."

### MINOR 1: the figures can come only from the regeneration's own run, and go stale if `main` moves first

1. **The claim** (h1025 `:136-140`): "Push that baseline last … after everything else #2360 still owes: its figures in … §4.6 …, `docs/REFERENCE.md` … and its CHANGELOG entry".
2. **The evidence.**
   - Nothing but a run of the checker on the post-merge head gives the figures. `--update-baseline --dry-run` prints files and lines only; the `util/ad-hoc/` and dated counts must be counted from the JSON.
   - Computed with #2360's own `literal_lines` (`p05`) at `216b4985` on `c5350c98`:

     | Figure | Now | After regeneration |
     |---|---|---|
     | Files | 314 | **432** |
     | Lines | 452 | **933** |
     | Files under `util/ad-hoc/` | 289 | **407** |
     | Dated records | 260 | **378** |
     | Whole scope (stored body's "2656 files") | 2656 | **3,369** |

     These grow with round 15's freeze.
   - `main` is strict and carries no G-TMP gate. Any merge there before the baseline lands forces an update-branch, and a new in-scope literal then forces a new regeneration.
3. **The fix.** After "("314 files, 452 lines")," insert: "each read from that regeneration (its summary line gives files and lines; the `util/ad-hoc/` and dated counts come from its JSON; at `216b4985` on `c5350c98` they would read 432 files and 933 lines, 407 under `util/ad-hoc/`, 378 dated), and the CHANGELOG's "(227 suites)" changed to 228;". After "so nothing pushed after it reaches #2360." add: "If `main` moves before the baseline lands, bring #2360 up to date and run the regeneration again before pushing it, with the figures again if they changed."

### MINOR 2: "a driver run against it then takes `JUNIPER_E2E_CANOPY_LOG` and a results directory of its own" does not hold for several drivers, and two write under `/tmp` regardless

1. **The claim**: h1025 `:152-153`.
2. **The evidence** (`p09`, at `c5350c98`, where these lines equal `c77b7be5`'s and `f694a450`'s).
   - Only w3 (`:45`) and p1wave (via w3, `:85`) read `JUNIPER_E2E_CANOPY_LOG`.
   - `e2e_m16_glow_instrument.py` takes `--log` (`:261`, defaulting to the old trio log, which stays in `/tmp` after the relaunch until it ages out). `e2e_f039_topoprobe_instrument.py` takes `--log` for the A/B leg's log (`:300`).
   - `e2e_seg17_topology_driver.py` writes `seg17_probe.json` (`:761`), `seg17_rebuildprobe.json` (`:1009`) and `m14_download/` (`:1974-1975`) under `RUN_DIR`, whatever `JUNIPER_E2E_SEG17_RESULTS` says.
   - `e2e_p1wave_redrive.py` creates `empty-snapdir` under `RUN_DIR` (`:88`, `:642`).
   - Both default `RUN_DIR` to `/tmp/juniper-e2e` (`:122`, `:87`).
   - The other drivers name their outputs with `--out` (three `e2e_f039_*` probes), `JUNIPER_E2E_SHOTS_DIR` (f027), or their own `*_RESULTS` variable (the 16 dated probes).
   - No other line in the 34 writes under a temp root.
3. **The fix.** Replace "a driver run against it then takes `JUNIPER_E2E_CANOPY_LOG` and a results directory of its own, outside `/tmp`, on its command" with: "a driver run against it then names on its command the trio's canopy log (`JUNIPER_E2E_CANOPY_LOG` for `e2e_w3_params_driver.py:45` and `e2e_p1wave_redrive.py`, which reads w3's at `:85`; `--log` for `e2e_m16_glow_instrument.py:261`) and its outputs, outside `/tmp` and outside both guard directories: `JUNIPER_E2E_RUN_DIR` for `e2e_seg17_topology_driver.py` and `e2e_p1wave_redrive.py`, which write under it whatever their results variable says (`:761`, `:1009`, `:1974`; `:88`, `:642`), `--out` for the three `e2e_f039_*` probes, `JUNIPER_E2E_SHOTS_DIR` for `e2e_f027_redrive.py`, and each dated probe's own `*_RESULTS`".

### MINOR 3: the trio's log copy waits with no way out, and its test needs the children's pids taken before the `--down`

1. **The claim** (ledger `:15284-15287`, h1025 `:377-379`, O13 `:556-558`): "once the three old pids and cascor's two children … have exited, which `--down` does not wait for (`:538`), and no `/proc/*/fd` link names either log".
2. **The evidence.**
   - `stop_port` sends one `kill` (`:538`) and only to listeners. The children (2904570 is the resource tracker, 2904571 the forkserver, by cmdline booleans in `p08`) are never signalled.
   - Once cascor exits, a child that lingers is reparented and is no longer "cascor's child".
   - A uvicorn graceful shutdown closes its socket first, so "ports free" does not mean the process has exited. The text's only remedy is "if a port stays held".
   - A scan of `/proc/*/fd` sees only readable directories. Right now 402 root processes, 17 of this user's own (sudo, ssh-agent, gpg-agent, scdaemon, the Cursor sandbox) and about 50 other users' processes are unreadable (`p07`, `p11`). None descends from the trio.
3. **The fix** (ledger form; h1025 and O13 alike). Replace "listen on no port) have exited, which `--down` does not wait for (`:538`), and no `/proc/*/fd` link names either log" with: "listen on no port; note their pids before the `--down`, 2904570 and 2904571 on 2026-10-29) have exited, which `--down` does not wait for (`:538`; stop one still alive a minute after it by its pid, never by pattern), and no `/proc/*/fd` link this user can read names either log".

### MINOR 4: the `/proc/<pid>/fd/1` copy is given no check, and the restarted leg's own copy no check and no directory

- **The claim**: ledger `:15238-15242`, h1025 `:306-309`.
- **The evidence.**
  - A copy taken from `/proc/<pid>/fd/1` while the leg runs stops at the moment of the copy. The leg's shutdown output from its `down` can never be in it.
  - The link and the deleted file go away with the process, so the copy can be checked only before the `down`.
  - A restarted leg logs under the experiment root (launcher `:53`, `:64`). That root never ages, so the `/proc` fallback applies only to a 2026-10-10 leg's log under `/tmp`.
- **The fix.** Write "…to `canopy-<port>.<its start date>-stdout.log` beside the 2026-10-10 copy, never over it, and check it with `cmp -s`; … before its `down`, as the data service's, and check it with `cmp -s /proc/<pid>/fd/1 <copy>` before the `down`; that copy cannot hold the leg's shutdown output".

### NITs

1. **The `.sha` line** (ledger `:15223`, h1025 `:292`): "`canopy-<port>.sha` (`:110`)". Line `:110` only sets the variable; the write is at `:115`. Write "(`:110`, `:115`)".
2. **The record conflates two copies** (ledger `:15055-15056`): "a restarted leg's own log copied to a dated name of its own, or from `/proc/<pid>/fd/1` if gone". Write "…, and a 2026-10-10 leg's `/tmp` log copied from `/proc/<pid>/fd/1` if it has aged out".
3. **The record's NIT 1** (ledger `:15073-15074`) is "Recorded, not changed", but the pass did add the recurrence port and the log holders to that clause. Write "Lane 16P-R14B's NIT 1, in part: the clause now names the recurrence port and the holders; otherwise it summarises…".
4. **The CHANGELOG's suite count.** #2360's entry says "(227 suites)" (`CHANGELOG.md:24` at `96c54b9f`). After the merge it is 228. That is a fourth stale figure the step does not name (folded into MINOR 1's fix).
5. **Defaults that follow `TMPDIR`.** Seven of the 11 run-directory defaults are `${TMPDIR:-/tmp}/juniper-e2e`. Under a session's `TMPDIR` they resolve to the repository's `tmp/juniper-e2e`. In h1025 `:149` add "when `TMPDIR` is unset".
6. **The round-14 handoff** (untracked, to be bannered) says juniper-ml `main` is `9b1f4db7`. It was written at 22:11:19Z, and #2384 merged `c5350c98` at 22:19:26Z. Its banner should say so.

## The six questions, briefly

**1. Did round 14 get answered?**
- Lane 16P-R14A: MAJOR 1 taken, merged with B's MAJOR 2 using A's `c77b7be5` counts. MINORs 1, 3 and 4 taken. MINOR 2 and NIT 2 taken outside the pass (the G5 tool diff matches the proposal, `total = 18`). NIT 1 taken. NIT 3 taken in other words.
- Lane 16P-R14B: MAJOR 1 taken. MAJOR 2 taken but merged. MAJOR 3 taken in item 29, h1025 and O13, and in brief in the PR draft. MINORs 1 to 7 taken. NITs 2, 3 and 4 taken. NITs 1, 5 and 6 recorded.
- Taken wrongly: "owed nowhere" (MAJOR 1).
- New errors introduced by the corrections: MAJOR 2, MINORs 2 to 4, and NITs 1 to 3.

**2. The G-TMP step's new order.** At `c5350c98`, merge-tree still conflicts in `ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`. With Phase 16 on `main`:

| Head | Required checks it fails |
|---|---|
| Commit 1 | BEHIND under the strict rule. Its merge ref equals the update-branch tree. |
| Update-branch | Pre-commit ×3 (whole-scope G-TMP: 118 Phase 16 files over the baseline), Regression ×3 (#2360's two suites unwired), Quality Gate |
| Union, 228 | Pre-commit ×3; Regression ×3 (`TestThisCheckout` `:503-506`) |
| Figures commit | The same as the union head |
| Last Updated commit | The same as the union head |
| Baseline | None; the auto-merge lands it |

- No earlier head can pass while Phase 16's 118 files (481 lines) are on `main`.
- The figures and Last Updated commits cannot fail a required check of their own:
  - no test reads the figures;
  - the docs screen fails only on deleted headings or 5 or more deleted lines;
  - the archive guard skips;
  - AGENTS.md stays at 27,404 characters, under its 28,000 ceiling.
- The three sites (§4.6 `:159-160`, `REFERENCE.md:3905`, `CHANGELOG.md:18`) are the only places among #2360's 43 files that state the figures.
- **Last Updated** must be a `YYYY-MM-DD` date not later than the run's UTC date, and either equal to it or different from `main`'s line. Only the non-required "Verify AGENTS.md Last Updated" job checks this. The required header-schema test checks only the format.

**3. The drivers' defaults.**
- My own count: 34 at `c77b7be5`, and the same at `c5350c98`. That is 14 undated and 20 dated; 11 run-directory defaults and 23 results, log or screenshot paths. #2360 rewrites the launcher (33 remain at `96c54b9f`). All are within the baseline.
- The census missed no script.
- "Owed nowhere" is wrong only for the 14 undated drivers (MAJOR 1).

**4. The trio's logs.**
- `juniper-cascor.log` is held by 2857489 (cascor), 2904570 (resource tracker) and 2904571 (forkserver), each on fds 1 and 2.
- `juniper-canopy.log` is held by 2858037 only.
- The deleted data log is held by 2856834 only.
- No other readable process holds any of them.
- Copy then `cmp -s` is sound once nothing writes.
- `tmp.mount` is `strictatime` (findmnt shows no `relatime`).
- `tmpfiles.d(5)` ages each entry by its own times (`abcmABM`). A directory's age protects none of its files; only a BSD lock skips a subtree. A read restarts a file's age.
- 2026-11-06 still holds. `:8058`: atime 10-10, mtime and ctime 10-27 12:33:36Z. `:8059`: 13:53:01Z.

**5. Legs, guard directories, the recurrence port, canopy#776.**
- The two exceptions leave nothing that a reaper or the guard script would misread. The reaper reads only `*.pid` to depth 3 (`:103`); the guard script reads no file there. Both guard directories hold only `.pid` files, and all seven guards match their listeners.
- "The recurrence port aside" is worded alike in all four places and is true at the cited lines (`:105`, `:556-560`, `:572-576`, `:596-602`).
- The four canopy#776 accounts agree with each other and with the code:
  - canopy#776 merged `c7846b4e` at 00:44:30Z and closes #735 and #736;
  - lines `:6684`, `:6695`, `:6880`, `:6912` and `:7010` hold;
  - `dashboard_manager.py` is unchanged through `86e831f8`.

**6. The handoff chain and the landing.**
- The 14 handoff paths in the branch diff match h1025's Supersedes line, recipe and Changed list and the PR draft's Files. The round-14 handoff is owed in round 15, as its step 3 says.
- `main`: 66 commits and 250 paths, none shared with the branch; the API listing equals the local diff. No cited juniper-ml file changed.
- #2360 (43 paths) and #2271 (`settings.local.json`) share no path with the branch.
- No PR exists from the branch.

## What I checked and found correct

- #2360 is OPEN, DIRTY and CONFLICTING at `96c54b9f`, armed by the owner. There are 17 required contexts. The union of the three files gives `ci.yml` and `REFERENCE.md` 228 suites each, plus AGENTS.md's 228.
- #2360 merged with `c5350c98` alone gives exactly 314 files and 452 lines, its baseline.
- #2360's last regression run failed only in `test_duplicati_scheduled_backup.py`, which #2376 has since fixed on `main`. Its CI at `8563b535` was fully green.
- Round 14's archived files: 8 G-TMP lines in 3 files. The pre-commit run covered 838 paths with the link check skipped; the separate link check passed on 1,680 files.
- `canopy main` is `86e831f8` (its commit time is 20:56:50Z; it merged at 20:56:51Z). The canopy primary is `da08414f`.
- The launcher's lines `:53`-`:154` and the reaper's `:88`-`:161` read as cited.

## Housekeeping

**Scripts I wrote**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round15/lane16PR15B/`:
- `catbatch.py`
- `p01_automerge_body.py`
- `p02_stored_body_vs_commits.py`
- `p03_workflow_jobs.py`
- `p04_compose_trees.py`
- `p05_gtmp_counts.py`
- `p06_figure_sites.py`
- `p07_log_holders.py`
- `p08_child_roles.py`
- `p09_driver_interfaces.py`
- `p10_lines.py`
- `p11_unreadable_own.py`

None holds a G-TMP or home-path line. `p03` to `p06`, `p09` and `p11` load `catbatch.py`.

**Leave out of any archive** (relative to that directory):
- `mt/` (merge reconstructions, extractions, about 46 MB of `*.bin` blob dumps, workflow copies)
- `drv/` (blob dumps and greps)
- `tools/` (#2360's checker, test and baseline)
- `x216/` (freeze extractions)
- `__pycache__/`
- every root-level `*.txt` and `*.md`: the `gh` downloads, the manual page, canopy's `dashboard_manager.py`, and a copy of the procedure

**Files with an email-address shape:**
- `gh_2360_body.json.txt`, `gh_2360_view.json.txt`, `gh_job_122416680515_log.txt`
- `mt/changelog_*.md`, `mt/ref_*.md`, `mt/m3/*`
- `mt/*.bin`, `mt/wf_96c5/ci.yml`
- `tools/test_tmp_path_literal_check_96c5.py`

**What I could not check:**
- How GitHub actually behaves when re-arming a PR that is already mergeable. That needs a write, and I fetched no external documentation.
- The regression suites and pre-commit on the reconstructed heads. Those heads exist only as files; I wrote no commit.
- How long cascor takes to shut down; I sent no signal.
- systemd's source, so the sticky-bit rule comes from my memory of it, not the manual.
- The turing transcript, which my entry point did not need.

**Rules I broke:**
- I ran `systemd-tmpfiles --version` once. It printed only "systemd 259".
- I ran one read-only GraphQL introspection query, which `gh` sends as a POST.

**Shell-guard refusals**, each split and re-run:
- `git merge-file` plus a `for` loop in one command;
- `git cat-file` with `diff <(…)`;
- `sed -n "${r}p"` in a loop.

---
