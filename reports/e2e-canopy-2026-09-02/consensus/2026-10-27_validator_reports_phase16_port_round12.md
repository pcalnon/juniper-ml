<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 12 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 4dcd0cd7 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 11's pass and what came with it: the 44 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round11_corrections.py, among them the kill rule's exception narrowed to the stack's own --down/--up on the trio's ports, copy-first before every removal, the G-TMP step's figures and its DIRTY-state mechanism, the full line pin, the leg restart's run location and demo stop, and the TMPDIR wording everywhere; the pre-commit helper's link-check citation; round 11's 21 archived probes, two rewritten for gate G5; round 10's three orchestrator scripts, archived; and what had happened since that freeze, as observed at launch (2026-10-27 22:33Z): juniper-ml#2360 no longer DIRTY after GitHub's merge of main into it (96c54b9f), with its auto-merge armed; main red on five duplicati tests; and five of the ten sibling /tmp PRs merged. Neither lane was resumed: each report below is the lane's last text. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR12_common_brief.md (its 'Since the freeze' section rewritten at launch) and lane16PR12{A,B}_phase16_port_brief.md (Lane B's item 4 rewritten at launch).

## Lane 16P-R12A — replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts

*agent `a690b6d42743d69dd` · round 1 · last-assistant-text (not resumed) · 20022 chars*

VERDICT: SOUND-WITH-FIXES

Round 11's pass replays byte for byte. Its figures, quotes and source lines re-derive, the line pin holds at #2360's current head, and the archive and triage counts are exact. There is no BLOCKER. There are two MAJORs:

- The G5 rewrite broke one of round 11's archived probes: it now raises `NameError` when run, and every gate passes it.
- One owner-run removal step still has no copy-first condition, although round 11's record says every removal step now has one.

Both change owed actions, so §4 of the consensus procedure requires round 13. Line numbers below are at `4dcd0cd7`.

## Findings

### MAJOR 1: round 11's archived `p06` fails with `NameError`; the G5 tool put its import inside a string

**The claims:**
- `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md:198-199`: "`p06`, whose scratch base is a home-directory path, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (1 assignment, with its marker line)".
- The ledger, `:14814-14815`: "`p06`'s is rewritten by …".
- The tool's docstring, `:27-28`: a file "gains `from pathlib import Path` after its last top-level import".

**The evidence**, in `util/ad-hoc/2026-10-26_phase16_r11_a_p06_af_unix_bound.py`:
- `:22` reads `BASE = str(Path.home()) + "/Development/python/Juniper/juniper-ml/tmp/r11a"`.
- The module-level imports at `:15-20` are glob, os, shutil, socket, subprocess and sys. None of them is `Path`.
- The tool's line `from pathlib import Path  # added by …` is at `:44`, inside `CHILD = r"""…"""` (`:42-55`), right after that string's own `import multiprocessing as mp, os, sys` (`:43`).
- Running the module's statements up to `:22` raises `NameError: name 'Path' is not defined` (probes `p11` and `p12`).

**Why the tool did it:** it picks the insertion point with a line regex (`IMPORT`, `:61`; `last_import = max(…)`, `:91`; the insert at `:96`), and that regex matches an import line inside a string. `HAS_PATH` (`:62`) is line-based the same way. Its `--self-test` passes 6 of 6 and has no such case. On `p06` the tool made three changes: the assignment, the import and the marker (`p09`).

**What did not catch it:**
- Compiling the file.
- The prescreen, which reports 0 alerts in 352 files.
- Pre-commit (`r11_precommit.txt`: "Check Python AST … Passed"). Flake8 is scoped to `^(scripts|tests)/` (`.pre-commit-config.yaml:152`).
- The rebuild check itself: `rewrite(reverse(archived))` equals the archived file.

**Scope:**
- It is the only one of the 83 files carrying the tool's marker (`p10`).
- It is the only one of all 352 archived round probes that uses a name it never binds (`p12`).

**Fix:**
1. In that file, delete `:44` and insert the same line after `:20` (`import sys`). I checked this in scratch:
   - the file compiles, and its statements through `BASE` execute;
   - `CHILD` is again the lane's own text;
   - `--reverse` gives an unchanged result, since it drops that line wherever it stands.
2. In `probe_archive_runs.md`, replace "(1 assignment, with its marker line)" with "(1 assignment, with its marker line, and its `from pathlib import Path`, which it placed inside the probe's `CHILD` string after that string's own import, so the probe as archived raised `NameError` at its `:22`; round 12 moved that line to module level by hand, and `--reverse` still restores the archived text)". Record the same in round 12's record.
3. In the tool, replace `:90-96` with an AST-based insertion point:

   ```python
   top = new_text.splitlines(keepends=True)
   imports = [n for n in ast.parse(new_text).body if isinstance(n, (ast.Import, ast.ImportFrom))]
   if not imports:
       raise ValueError("no top-level import to place 'from pathlib import Path' after")
   top.insert(imports[-1].end_lineno, ADDED)
   ```

   Also add `import ast`, and make `:98` report `imports[-1].end_lineno + 1`. Add a self-test case where an import line sits inside a triple-quoted string. Probe `p14` shows this rule reproduces the tool's placement in all 49 other files that carry its import, and puts `p06`'s at `:21`.

### MAJOR 2: C1's forced removals have no copy-first step

**The claim:** the ledger, `:14824-14826`, says round 11 added "the copy-first condition in every removal step: the parent's A9, `agile-napping-popcorn` and turing's trees in h1021's item 9".

**The evidence**, in the parent (`HANDOFF_2026-10-03_canopy-consolidated.md`):
- C1 (`:483-487`) has the owner remove `jazzy-soaring-minsky`, `bright-crunching-alpaca`, `tender-wibbling-flask` and `enumerated-marinating-puddle`, with "`--force` needed (… also deletes caches and jazzy's three near-empty `logs/*.log`)".
- Its commands (`:579-585`) run `git -C … worktree remove --force` on all four, with no copy step. O15 (`:540`) asks the owner for these removals.
- C1 is a separate step from A9: "A9's juniper-ml worktrees join after A6" (`:487`), and A9's new condition (`:357-360`) covers A9's own list.
- `--force` deletes ignored files (ledger `:2638-2639`). The parent `Juniper/AGENTS.md` Retention bullet says to check a worktree's `tmp/` first.
- `git worktree list --porcelain` shows all four still exist, and none is locked.

This is the same class as Lane 16P-R11B's MAJOR 2.

**Fix:**
- At `:487`, after "`logs/*.log`)", insert: "; first copy each tree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a non-temporary directory, as A9 says (`--force` deletes ignored files; the owner's ruling of 2026-10-26) (round 12 of Phase 16's review)".
- At `:579`, replace the comment with "# C1, owner-run only, after copying each tree's ignored logs/ and every work-arc file in its ignored tmp/ out (A9):".
- In the ledger's round-11 record, replace "in every removal step:" with "in three more removal steps:", and record C1 in round 12.

### MINOR 1: h1025's copy of this worktree's removal condition still has the old inventory

**The claim:** h1025 `:182-184` reads "(each round's lane scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt` from round 8 on, which the rounds' records, briefs and archived probes cite or read)". The ledger's `:14851` says "Not taken: none."

**The evidence:**
- Lane 16P-R11B's MINOR 1 named both the ledger and h1025 (`:170-175` at `6a098df8`).
- The pass changed only the ledger's copy, and no h1025 substitution touches this sentence.
- `tmp/` does hold `ceiling-test`, `tmp-rule-2360` and `tmp-rulings-2026-10-26` (names only).
- The general "no longer used by … any other work arc" rule that follows still protects them.

**Fix:** replace that parenthesis with the ledger's text: "(from round 8 on: each round's lane scratch, `blobs/`, archive-run, pre-commit, link-check, pass-diff and path-list outputs, and the orchestrator's own scratch, which the rounds' records, briefs and archived probes cite or read, the archiver copying `.py` probes only; and the `/tmp` directive's `ceiling-test/`, `tmp-rule-2360/` and `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26, still use; rounds 11 and 12, Lanes 16P-R11B and 16P-R12A)".

### MINOR 2: h1025's message to turing leaves out round 11's new condition on turing's trees

**The claim:** h1025 `:142-144` lists what `main`'s copies do not yet say, but gives only the condition on `sequential-coalescing-boot`.

**The evidence:** round 11 made h1021's item 9 (`:119-122`) remove `…-item34`, `-f065`, `-f069` and `-f028` only after copying each one's `logs/`. `main`'s h1021 does not say this, and turing is the one doing the cleanup. This is the same class as Lane 16P-R11B's MINOR 2.

**Fix:** after "and keeps its branch until O2" insert ", and removes the trees `…/trees/juniper-canopy-item34`, `-f065`, `-f069` and `-f028` only after copying each one's `logs/` to a non-temporary directory, unless Phase 17's evidence already holds what it needs".

### MINOR 3: 8211 is called one of the trio's ports

**The claims:**
- Ledger `:15014` and h1025 `:270-271`: "whose port kills reach the trio's ports alone (8051, 8211, 8202 and 8101, `:599-602`)".
- The parent's O13, `:538`: "kill only on the trio's ports".
- The PR body draft, `:22`: "reach only the trio's ports".

**The evidence:**
- 8211 is `RECURRENCE_PORT`, the stack's "Optional fourth leg" (`util/isolated_stack.bash:103-105`).
- `--down` stops it unconditionally (`:596-602`), killing whatever pid `ss` shows on that port (`:531-542`).
- The stack's own comment says a collision on 8211 is "typically the juniper-deploy compose stack" (`:556-557`).
- The trio is 8051, 8202 and 8101 (h1025 `:231`).

The legs are still not reached, which is the point the sentence serves.

**Fix:**
- In the ledger and h1025, write "whose port kills reach only the stack's four ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's 8211, which `--down` stops whatever holds it (`:596-602`; check `ss -ltnpH` for `:8211` first, `:556-557`)".
- In O13, write "which kill only on the stack's four ports, the trio's and `:8211`".
- In the PR body draft, write "which reach only the stack's four ports, the trio's and `:8211` (O13)".

### MINOR 4 (since the freeze): #2360's state, its armed auto-merge, and `main` being red

**The claims**, in h1025:
- `:101`: "`--json state,mergedAt,mergeStateStatus`".
- `:103`: "#2360 merges last".
- `:105-107`: "while GitHub reports #2360 DIRTY, as it has since 2026-10-26".

**The evidence**, from GETs at 23:01Z on 2026-10-27:
- #2360 is OPEN, BLOCKED and MERGEABLE. Its head is `96c54b9f`, with parents `edb1d0fe` and `ff6cc37d`, committed by GitHub, verification `valid`.
- Its auto-merge (squash) has been armed since 19:19:55Z.
- Five of its 33 check runs fail: Quality Gate, Regression Tests on Python 3.12, 3.13 and 3.14, and Verify AGENTS.md Last Updated.
- `main` is at `ff6cc37d`. Its CI run 40567581970 failed Regression Tests on 3.12 and 3.13 and Quality Gate. Job 122414247188's log reads `FAILED (failures=5)`, and all five failures are in `tests.test_duplicati_scheduled_backup`.
- The merge left the three pinned files, the checker, its test and its baseline unchanged (compare `edb1d0fe...96c54b9f`).
- Neither `main`'s 220 paths nor #2360's 255 overlap the branch's 723.

So "DIRTY" is now false. Once #2360's checks pass it merges by itself, which would put Phase 16 on the "If it has merged" branch. The state reads the text already requires would catch that. A PR brought up to date with `main` also inherits its five failures.

**Fix:**
- `:101`: add `autoMergeRequest` to the `--json` fields.
- `:105-107`: replace with "(by `update-branch`; GitHub reported #2360 DIRTY from 2026-10-26 until 2026-10-27 19:20:49Z, when a merge of `main` at `ff6cc37d` (`96c54b9f`) resolved its `CHANGELOG.md` conflict, a file this branch does not touch; if it is DIRTY again, by a signed merge of `main` that resolves the conflict)".
- After "#2360 merges last)", insert "; its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z, so it merges once its required checks pass, whether or not this PR has landed: tell the owner, and if it merges first, follow the next sentence".
- After `wait_for_checks.py`, insert "If Regression Tests or Quality Gate fail on tests this branch does not touch, check `main`'s own run first: on 2026-10-27 `main` (`ff6cc37d`) failed five tests in `tests/test_duplicati_scheduled_backup.py`, which every PR brought up to date with it inherits; wait for `main`'s fix, and change nothing outside Phase 16 here."

**Also stale since the round launched:** nine of the ten sibling `/tmp` PRs have now merged. Four did so after 22:33Z: slacker#1 (22:42:04Z), data-client#244 (22:44:36Z), data#494 (22:46:56Z) and canopy#774 (22:58:56Z). juniper-cascor-worker#217 is still OPEN and BLOCKED by eight failing checks. The ledger's dated "(…ten sibling PRs, open on 2026-10-26, still use)" at `:15025` therefore needs "on 2026-10-27 nine merged; #2360 and juniper-cascor-worker#217 still use them".

### MINOR 5: round 11's record leaves out its own pre-commit run and link check

**The claim:** the ledger's round-11 record (`:14813-14817`) says nothing of the run. Round 11 added exactly this to round 10's record (`:14748-14750`).

**The evidence:**
- `r11_precommit.txt` shows the link check as "Skipped" (the SKIP form).
- `r11_pr_paths.txt` lists 723 paths, identical to `git diff --name-only f694a450 4dcd0cd7`.
- `r11_linkcheck.txt` reads "All links valid across 1664 files". I reproduced 1,664 on a clean extraction of `4dcd0cd7`.
- One round-11 probe holds a G-TMP line (`a_p06:59`).

**Fix:** append "Its pre-commit run, over the PR's 723 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with its arguments and `--exclude tmp` passed on 1,664 files, as it does on a clean extraction of `4dcd0cd7`; one probe holds 1 G-TMP line (`a_p06:59`) (recorded in round 12, Lane 16P-R12A)."

### NITs

1. **"Recorded, not changed"** (`:14847-14850`) leaves out what Lane 16P-R11A's MINOR 2 asked to note. Round 10's pass docstring still cites "the checker's root search (`check_doc_links.py:437-438`)", and it says "123 in the seven round passes … 177 in the eight passes". Append both, with their lanes.
2. **The leg restart copies the old log before the stop**, so the log's last lines are lost. The ledger `:14974-14976` and h1025 `:209-211` say to copy `/tmp/juniper-e2e/canopy-<port>.log` "first", then `down`. But `down` touches only its pid file (launcher `:133-155`), and `up` writes its log in the guard directory (`:64`). Say "copy it after the `down`, which leaves it in place".
3. **`agile-napping-popcorn`** (h1025 `:176-177`): the text says `git worktree remove` "refuses a tree with staged changes unless forced", then prescribes `git worktree remove`. The tree is not locked, so write "`git worktree remove --force` (once: it is not locked)".
4. **An attribution gap** (`:14842-14843`): the round-10 banner is credited to Lane 16P-R11B's NITs 3 and 4 only. The pass's comment and the banner itself also credit Lane 16P-R11A's NIT 4.
5. **The report archive's labels:** its lane headers read "(not resumed)" (`:9`, `:197`), but its intro (`:5`) and the ledger say each report is the text after the resumption. The reports do answer the resumption's new fact. Round 10's archive has the same label, so it looks like a fixed label of the extractor. Add one line saying the label is the extractor's.
6. **Line wrap:** the pass re-wrapped h1025's three long lines (182, 178 and 176 characters) but added 15 prose lines of 121 to 141 characters:
   - ledger `:14969`, `:15005`, `:15012`, `:15026`, `:15052`, `:15098`;
   - h1025 `:83`, `:101`, `:103`, `:114`, `:143`, `:210`, `:215`, `:216`, `:299`.

   None is over 512.

## What I checked and found correct

- **The replay:**
  - `--check` reports 44 substitutions (15/18/5/1/1/3/1) and writes nothing.
  - The run makes all 7 files byte-identical to `4dcd0cd7`, and a second `--check` refuses.
  - The docstring is accurate, and its "Not part of this pass" list covers all 37 changed paths.
- **The cited lines:**
  - `kill_all_pythons.bash:4`, the stack's `:599-602` and `:608`, and `ea_finish_cells.bash:16`.
  - The wrappers' `:59`, `:65` and `:82`; canopy's `/api/train/stop` exists at `main.py:3794` at both leg revisions.
  - The README's `:21-26` and `:111-113`, and the launcher's lines.
  - `cli.py:91`, `:95`; `check_doc_links.py:191`, with `:437-438` never reached; `.pre-commit-config.yaml:264-285`.
  - A9 at `:357`, h1025 `:164-166` and h1021 `:119-120` at `6a098df8`.
  - Ledger `:2638-2639`; at `f694a450` the passage is at `:2625-2626`, because the branch inserts 13 lines at `:334`.
  - canopy's `src/logs` links to `../logs` at `v0.5.0`, `25c5c887` and `afed03f0`.
  - The cleanup procedure's Phase 4 harvests nothing.
  - The stdlib: `tempfile.py:164-166`; the forkserver address is `len(TMPDIR)+32`; the fallback starts at 80; 76 to 79 is right.
- **The line pin:** every listed move holds at #2360's head (difflib), every citation of the three files in Phase 16's text is covered, and the reaper's roots are at `:181`, `:186`.
- **G-TMP:**
  - 222/84/123, split 115+8.
  - 293/94/177, split 168+9.
  - 347/107/217, split 206+10+1 (the comment is round 10's `:137`).
  - At `4dcd0cd7`: 389 lines in 109 files, 258 of them in ten of the 21 passes (244 in strings, 11 in docstrings, 3 in comments); round 11 adds 42.
  - No branch file is in #2360's baseline (314 files, 452 lines, matching §4.6), and the cited test lines `:503-506` read as cited.
- **The records:** round 10's 694 paths, its SKIP and its 1,660 files, which I reproduced on a clean `6a098df8` extraction; both lanes' tallies; "Recorded, not changed" (`literal_lines` at `:125-133`, unchanged since `e331326e`; only `b_p04`'s marker names its literal); `8563b535`.
- **The 24 archived files:**
  - All compile, and the prescreen reports 0 in 352; it does flag a canary.
  - 21 rebuild exactly. The other three differ only by the edits their header lines describe: the fixer's `import io`, the hand-dropped `util` (the fixer handles plain imports only, `:151-153`), and `p13`'s value.
  - None holds a G5 literal, a whole key marker or an email shape.
- **The archive:**
  - 21 / 0 / 3,164 of 3,185 (14 + 7), and 3,155 recognised / 9 reconstructions; also 3 / 0 / 2 for round 10's orchestrator scripts.
  - The dry-run and run outputs are identical by design.
  - The blob listings are round 10's 21 plus `6a098df8`, byte-identical.
- **Shape:** 100 tables. The one cell mismatch is pre-existing, at ledger `:3584`. No added line exceeds 512 characters; the longest is 491.
- **Counts:** 86 / 64 / 1 / 2 / 19, no open P0, 5 open P1 and 14 open P2.

## Housekeeping

- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round12/lane16PR12A/`:
  - `p01_gtmp_figures.py`
  - `p02_gtmp_delta.py`
  - `p03_r11_excluded_census.py`
  - `p04_rebuild_24.py`
  - `p05_line_map.py`
  - `p06_cited_lines.py` (heuristic; its output was read by hand)
  - `p07_shape.py`
  - `p08_wrap.py`
  - `p09_gates_24.py`
  - `p10_g5_import_placement.py`
  - `p11_p06_fix_check.py`
  - `p12_unbound_names.py`
  - `p13_linkcheck.py`
  - `p14_ast_placement_check.py`

  None holds a G-TMP or home-directory literal or a whole key marker, and the prescreen reports 0 on them.
- **Leave out of any archive** (globs relative to the lane directory):
  - Directories: `replay/*`, `want/*` and `orig6a/*` (copies of the 7 files), `src/*` (copies), `tars/*` (git archives), `full6a/*` and `full4d/*` (full-tree extractions), `arch_all/*` (352 extracted probes), `tools/*` (copies of the archiver, fixer, G5 tool, prescreen, triage and doc-tools), `dl2360/*` (downloads), `canary/*` (a deliberate prescreen control), `fix/*` (a reconstruction).
  - Single files: `pass_r11.py` (a copy of the pass), and every root `*.txt` and `*.md`.
  - `pr2360_commits.json.txt` and `main_ff6c_job_312_log.txt` each hold an email address.
- **Read beyond the listed sources:**
  - names only of this worktree's `tmp/`, and, inadvertently, the first names in the primary checkout's `tmp/`;
  - `.github/workflows/codeql.yml`, the cleanup procedure and the INDEX handoff, via `git show`;
  - `gh` GETs only: #2360's view, commits, checks and contents; compares; `main`'s runs, jobs and one job log; the ten sibling PRs.
- **Could not check:**
  - whether C1's worktrees or `agile-napping-popcorn` hold ignored files (sibling trees are not permitted sources);
  - whether CodeQL's `+security-and-quality` would flag `p06`'s undefined `Path` (I could not run CodeQL);
  - what listens on `:8211` (not a permitted port);
  - turing's trees;
  - the PyPI doc-tools build the hook installs (I ran the freeze's copy);
  - whether the restarted legs accept the unauthenticated stop POST.
- **Refused by the shell guard:**
  - a `mkdir` built with a shell variable;
  - an `awk` pipeline;
  - a `python3 -c` whose text contained "git ".

  Each was split or moved into a script.

---

## Lane 16P-R12B — adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart

*agent `a0613eda0400efd95` · round 1 · last-assistant-text (not resumed) · 25720 chars*

VERDICT: SOUND-WITH-FIXES

Round 11's pass took almost every round-11 finding, and what it changed re-derives: the line pin holds exactly against #2360's current head `96c54b9f`, and the new citations read as cited. I found no BLOCKER. Four findings change an owed action or a number, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires a round 13:

- The trio exception leaves the trio's own three guard files stale.
- One removal block in the parent still has no copy-first step.
- #2360's armed auto-merge takes the "land first" order out of the landing session's hands.
- Two G5 totals are stale.

Line numbers are at `4dcd0cd7` unless stated. Short names:
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **r10next**: `…/HANDOFF_2026-10-26_canopy-phase16-round10-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **r11 reports**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round11.md`
- **stack**: `util/isolated_stack.bash`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **reaper**: `util/reap_pytest_orphans.bash`

## Findings

### MAJOR 1: the trio exception leaves the trio's own three guards stale, and omits where to run the stack and the port check between `--down` and `--up`

**Claim.** Ledger `:15013-15016` and h1025 `:269-272`: "only by `util/isolated_stack.bash --down` and `--up` on its default ports, … with `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the experiment root, never `e2e-legs-2026-10-10` (`--down` deletes `*.pid` there, `:608`)". Parent O13 `:537-539` has the same exception. PR draft `:21-22`: "…through the stack's own `--down` and `--up` on its default ports, which reach only the trio's ports (O13)."

**Evidence.** For the legs the exception holds:
- `do_down` kills by port only: `stop_port`, `:531-542`, takes the pid from `ss` and runs `kill` without waiting (`:538`), on `:599-602`.
- It never reads a pid file, so the lost `/tmp` pid files do not matter.
- It deletes `${RUN_DIR}/*.pid` only (`:608`).
- So no leg (`:8052`, `:8053`, `:8058`, `:8059`) and no leg guard is touched.

But:
1. **The trio's guards go stale.** `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/` holds `juniper-{data,cascor,canopy}.pid`. These are exactly the stack's pid-file names (`:380`, `:412`, `:522`), and still match 2856834, 2857489 and 2858037 (`p01`).
   - A run directory "of its own" other than this one leaves those guards naming dead pids after a stop. After a restart, `--up` writes the new pids elsewhere.
   - The ledger's `:14998` check and the reaper rule at h1025 `:249-254` ("each guard's first line is the pid `ss -ltnpH` shows for its port") can then never pass again.
   - h1025's verification line `:360` ("7 guards, each its port's listener") reads the stale directory.
   - None of the four places says what happens to these guards. Running with `JUNIPER_E2E_RUN_DIR` set to `e2e-trio-2026-09-22` itself makes `--down` delete them after its port kills, and makes `--up` rewrite them under the same names.
2. **No port check between the two.** `--up` pre-checks no port (`:556-560`), and `wait_for_health` takes any 200 (`:231-244`). An `--up` run before the SIGTERMed trio has exited takes the old listeners' answers as its own, while its own processes fail to bind. This is the trap item 29 already records for the launcher (`:122-127`).
3. **Where to run it.** `PROJECT_DIR` comes from the script's own location (`:79-88`). From any `.claude/worktrees/<name>/` it resolves to `juniper-ml/.claude/worktrees`. `--up`'s `pip install -e "${DATA_DIR}[api]"` (`:368`) then has no juniper-data, and the failed bring-up's `do_down` (`:572-576`) leaves the trio down.
4. **A side effect.** Run from the primary checkout, `--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`).

The four places also differ:
- O13 names neither the ports nor the two forbidden killers (its list covers them).
- The PR draft omits the run-directory condition, the one that keeps `--down` off the legs' guards.

**Fix.**
- **Ledger `:15015-15016` and h1025 `:271-272`.** Replace "with `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the experiment root, never `e2e-legs-2026-10-10` (`--down` deletes `*.pid` there, `:608`);" with:
  > "run from the juniper-ml primary checkout, with `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory, never `e2e-legs-2026-10-10`: `--down` kills by port first (`:599-602`) and then deletes `*.pid` there (`:608`), retiring the trio's three guards, and `--up` writes the new pids there under the same names (`:380`, `:412`, `:522`), so the guards follow the trio (from a worktree under `.claude/worktrees/` the stack takes the wrong ecosystem root, `:79-88`, finds no juniper-data, `:368`, and a failed `--up` leaves the trio down, `:572-576`); run `--up` only once `ss -ltnH` shows 8051, 8202 and 8101 free, since `--down` signals without waiting (`:538`) and `--up` checks no port and takes any listener's health answer for its own (`:231-244`, `:556-560`); `--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`);"
- **O13 (parent `:538-539`).** Replace "with a run directory of its own under the experiment root, never `e2e-legs-2026-10-10`" with:
  > "run from the juniper-ml primary checkout with `JUNIPER_E2E_RUN_DIR` the trio's guard directory `~/.local/state/juniper-experiments/e2e-trio-2026-09-22`, never `e2e-legs-2026-10-10` (its `--down` then retires the trio's three guards after its port kills, and its `--up` writes the new pids under their names, `:608`, `:380`, `:412`, `:522`), and `--up` only once `ss -ltnH` shows the trio's ports free (`--down` does not wait, `:538`)"
- **PR draft `:22`.** Replace "which reach only the trio's ports (O13)." with:
  > "which reach only the trio's ports, run with the trio's own guard directory as the run directory, never the legs' (O13)."
- **h1025 `:360`.** Replace "# 7 guards, each its port's listener" with "# 7 guards, each its port's listener (4 after an owner's stop of the trio)".

### MAJOR 2: the parent's C1 still removes four juniper-ml worktrees with `--force` and no copy-first, and A9's worktrees join it

**Claim.** Ledger `:14824` (round 11's record): "the copy-first condition in every removal step: the parent's A9, `agile-napping-popcorn` and turing's trees". Parent C1 `:483-487`:
> "remove juniper-ml worktrees `jazzy-soaring-minsky`, `bright-crunching-alpaca`, `tender-wibbling-flask` … and `enumerated-marinating-puddle` … `--force` needed (… also deletes caches and jazzy's three near-empty `logs/*.log`). Commands in § Verification. A9's juniper-ml worktrees join after A6."

**Evidence.**
- § Verification `:579-587` runs `git worktree remove --force` on all four. `--force` deletes ignored and untracked files.
- `git worktree list` shows all four still exist.
- C1 says that A9's juniper-ml worktrees join C1's batch after A6. That bypasses round 11's new first sentence of A9 (`:357`).
- The owner's ruling ("`git worktree remove` deletes a worktree's `tmp/`, so check it first") and the ledger's own rule at `:2638-2639` both apply.
- I could not check whether these worktrees hold a `tmp/` (they are not a permitted source). C1 itself records jazzy's `logs/*.log`.

**Fix.**
- **Parent `:485-487`.** Replace "`--force` needed (dirty with untracked copies of merged content; also deletes caches and jazzy's three near-empty `logs/*.log`). Commands in § Verification." with:
  > "`--force` needed (dirty with untracked copies of merged content); it also deletes every ignored file, caches and jazzy's three near-empty `logs/*.log` among them, so first copy each worktree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a non-temporary directory, as A9 requires (round 12 of Phase 16's review). Commands in § Verification."
- **Parent, after `:579`.** Add "# first copy each worktree's ignored logs/ and tmp/ work-arc files out and check the copies (A9)".
- **Ledger `:14824`.** Replace "the copy-first condition in every removal step:" with "the copy-first condition in three removal steps:", and record C1 in round 12's record.

### MAJOR 3 (since the freeze): #2360's auto-merge is armed, so the G-TMP step's "land first" is not the landing session's to keep

**Claim.** h1025 `:101`: "Read its state (`gh pr view 2360 … --json state,mergedAt,mergeStateStatus`)". h1025 `:103`: "If it has not merged, land first (the owner's order, 2026-10-26: #2360 merges last)".

**Evidence.**
- `gh pr view 2360`: OPEN, BLOCKED, MERGEABLE, head `96c54b9f`, `autoMergeRequest` SQUASH enabled 2026-10-27T19:19:55Z.
- `main`'s rules (`gh api …/rules/branches/main`): strict, 17 required checks. "Verify AGENTS.md Last Updated" is not among them. Quality Gate's log fails on "Tests" alone.
- So #2360 is held only by its three Regression Tests jobs and Quality Gate.
- `p07`: those jobs fail on runner image `ubuntu-26.04 20261012.163.1`. All five failing regression jobs on `96c54b9f` and `ff6cc37d` ran there, each with 5 "is tmpfs (RAM-backed)" refusals. `main`'s own 3.14 job on the same commit `ff6cc37d` (job 122414247523) ran on `20261025.179.1` and passed: 225 suites, 0 refusals.
- #2360 touches no duplicati file.
- So a re-run, or any push to #2360, that lands on the newer image can merge it before Phase 16. The step's state read omits `autoMergeRequest`, so a reader sees OPEN/BLOCKED and "lands first" without control of the order.

**Fix (h1025).**
- `:101`: replace `--json state,mergedAt,mergeStateStatus` with `--json state,mergedAt,mergeStateStatus,autoMergeRequest`.
- `:103`: replace "If it has not merged, land first (the owner's order, 2026-10-26: #2360 merges last), and tell the owner that #2360" with:
  > "If it has not merged, land first (the owner's order, 2026-10-26, repeated 2026-10-27: #2360 merges last). Its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z, and its only failing required checks, the three Regression Tests jobs and Quality Gate ("Verify AGENTS.md Last Updated" is not required), fail on one runner image and pass on another, so a re-run or any push can merge it first: before the push, ask the owner whether to disarm it until this PR has merged (`gh pr merge 2360 --repo pcalnon/juniper-ml --disable-auto`, the owner's call); if it merges first, follow "If it has merged" below. Tell the owner that #2360"

### MAJOR 4: the G5 totals in the PR draft and h1025 omit round 11's two rewrites

**Claim.**
- PR draft `:47`: "its G5 rewrite (83 probes: 70 of 2026-10-10 and 13 of rounds 8 and 9; the tool's 82 reversible by its `--reverse`, the one by hand by its marker line)".
- h1025 `:62-63`: "…six of round 8's and seven of round 9's, which are now rewritten to `Path.home()` (one of round 9's by hand)".

**Evidence.**
- `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md:198-201`: round 11 rewrote `p06` by the tool and `p13` by hand.
- `git grep -l` of the tool's marker at `4dcd0cd7` finds 85 files: 70 from 2026-10-10, 6 of round 8, 7 of round 9 (`b_p04`, done by hand, carries the marker too), round 11's `p06`, and the tool itself.
- `r11_a_p13`'s own hand marker is a different line.
- Totals: 85 probes, 83 by the tool, 2 by hand. This is a descriptive count; no triage count moves.

**Fix.**
- PR draft: "its G5 rewrite (85 probes: 70 of 2026-10-10, 13 of rounds 8 and 9 and 2 of round 11; the tool's 83 reversible by its `--reverse`, the two by hand by their marker lines)".
- h1025: "…six of round 8's, seven of round 9's and two of round 11's, which are now rewritten to `Path.home()` (one of round 9's and one of round 11's by hand)".

### MINOR 1 (since the freeze): the G-TMP step's DIRTY clause, its "signed merge", and the figures the baseline regeneration makes stale

**Claim.** h1025 `:105-108`: "(by `update-branch`, or, while GitHub reports #2360 DIRTY, as it has since 2026-10-26, by a signed merge of `main` that resolves its conflict, …) … and update its convention doc's §4.6 figures".

**Evidence.**
- `96c54b9f` has parents `edb1d0fe` and `ff6cc37d`, committer GitHub, 19:20:49Z, `verified: valid`.
- `mergeable` is MERGEABLE.
- `createCommitOnBranch` makes only single-parent commits, so the "signed merge" can only be GitHub's own (update-branch, or its conflict editor, as here).
- I checked its `CHANGELOG.md` against `edb1d0fe`'s, `ff6cc37d`'s and merge base `a829804b`'s (`p02`, plus `git merge-file --diff3`). Line counts: 2,491 / 2,569 / 2,548 / 2,624. All six added top-level bullets occur exactly once. The only difference from a naive union is the two new `### Fixed` headings collapsed into one, with its blank line. No entry is lost or duplicated.
- The figures 314 and 452 are in the convention doc §4.6 (`:159-160`, with "289 of the files are under `util/ad-hoc/`, 260 of them dated records") and in #2360's CHANGELOG entry (`:18`).
- The baseline at `96c54b9f`: 314 files, 452 lines; `tests/test_claude_agent_guard.py` 23; the three `2026-10-26_*` entries; no branch path.

**Fix.** Replace that text with:
> "(by `update-branch`, or, if GitHub reports it DIRTY, as it did from 2026-10-26 until GitHub's own merge of `main`, `96c54b9f`, on 2026-10-27, by such a merge again: `createCommitOnBranch` makes single-parent commits only), never in a worktree still at an older head, and update the baseline's figures in its convention doc's §4.6 ("314 files and 452 lines; 289 … 260 …") and in its CHANGELOG entry ("new; 314 files, 452 lines")"

### MINOR 2 (since the freeze): the landing does not expect the runner-image failure in its own Regression Tests

**Claim.** h1025 `:153`: "Then run `python3 util/wait_for_checks.py --pr N`".

**Evidence.**
- Phase 16 runs the same duplicati test and script as `main` (neither changed since `f694a450`), so its jobs fail on `20261012.163.1` whether or not it is up to date (`p07`).
- On `96c54b9f` the step stopped at suite 16 of 227 (`p03`). 211 suites never ran, among them #2360's own `tests/test_tmp_path_literal_check.py` (226th) and `tests/test_juniper_repo_tmp.py` (227th).

**Fix.** After "`--pr N`;" add:
> "if Regression Tests fail only in `tests/test_duplicati_scheduled_backup.py`, on "… is tmpfs (RAM-backed)", the runner image is at fault (ubuntu-26.04 `20261012.163.1`; `main`'s 3.14 job on `ff6cc37d` passed on `20261025.179.1`): re-run the failed jobs or wait for `main`'s fix, and change neither the test nor the script here;"

### MINOR 3: the leg restart copies the old stdout log too early, to a destination the `up` can truncate

**Claim.** Ledger `:14974-14977` and h1025 `:209-212`: "first copy its 2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, to the experiment root or a repository's `tmp/` …, then its `down`".

**Evidence.**
- The four logs are still being written: `canopy-8052.log` 17,520,895 B and `-8053` 17,514,554 B at 17:47; `-8058` and `-8059` about 330 KB.
- The launcher's `down` touches only the pid file (`:133-155`), so a copy taken first loses the tail written up to and during the stop.
- `up` writes `$RUN_DIR/canopy-<port>.log` (`:64`) through `>"$LOG"` (`:113`). A copy kept beside the guard under its own name is truncated.

**Fix.**
- Remove "copy its 2026-10-10 stdout log … then" from before the `down`.
- After the `down`'s parenthetical ("…`:122-127`);") insert:
  > "then copy its 2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, which the `down` leaves in place and `/tmp` ages out, to `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or a repository's `tmp/`, never as `canopy-<port>.log` in the run directory, which the `up` truncates (`:64`, `:113`), and check the copy's size against the source;"

### MINOR 4: h1025's "This worktree" keeps the old `tmp/` inventory (Lane 16P-R11B's MINOR 1 taken in part)

**Claim.** h1025 `:182-184`: "(each round's lane scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt` from round 8 on, …)". R11B's MINOR 1 named both this line and the ledger's; the pass changed only the ledger's (`:15022-15026`). The ledger's `:14851` nevertheless says "Not taken: none".

**Fix.** Copy the ledger's parenthetical into h1025: "(from round 8 on: each round's lane scratch, … still use)", and correct "Not taken" in round 12's record.

### MINOR 5: `agile-napping-popcorn`'s removal cannot be carried out as written

h1025 `:175-177` says "`git worktree remove` refuses a tree with staged changes unless forced" and then says "with `git worktree remove`".

**Fix.** Replace "(round 11, Lane 16P-R11B), with `git worktree remove`," with:
> "(round 11, Lane 16P-R11B), with `git worktree remove --force` (without it the command refuses the staged tree; it also deletes the untracked and ignored files, hence the copy first),"

### MINOR 6: the copy-first steps name no destination and no check

A9 (`:357-358`), item 29 (ledger `:14944`, h1025 `:168`), `agile-napping-popcorn` (h1025 `:175`) and h1021 (`:120-121`, `:125-126`) all say only "a non-temporary directory". Two precedents exist: the parent's own Lane C harvest (`/home/pcalnon/Development/python/Juniper/backups/worktree-harvest-2026-09-24-canopy-selection-arc/`, checked by `du`) and the ledger's `:2632-2633`.

**Fix.**
- A9: replace "to a non-temporary directory:" with:
  > "to a non-temporary directory, such as `~/Development/python/Juniper/backups/worktree-harvest-<YYYY-MM-DD>-<worktree>/`, as § Lane C's W5 cleanup did, and check each copy before the removal (`diff -rq <source> <copy>` prints nothing):"
- The other four places: add "(where and how: the parent's A9)".

### NITs

1. **"both only for a stated edge case"** (ledger `:14803`, r10next `:13`) can read as applying to each option. Write "or, only for a stated edge case that needs both, both", as `~/.claude/CLAUDE.md` does.
2. **Attribution tags.** Round 11's leg-restart changes are not attributed. Ledger `:14992-14993`: "(rounds 9 and 10, …)" → "(rounds 9 to 11, …, 16P-R11A and 16P-R11B)". h1025 `:229-230`: "(rounds 4 to 10, …)" → "(rounds 4 to 11, …, 16P-R11A and 16P-R11B)".
3. **Over-long lines.** R11B's NIT 2 is taken for its three lines, but the pass added new lines over 120 columns (`p12`):
   - h1025 `:83`, `:101`, `:103`, `:114`, `:143`, `:210`, `:215`, `:216`, `:299` (up to 139);
   - ledger `:14969`, `:15005`, `:15012`, `:15026`, `:15052`, `:15098` (up to 141);
   - h1021 `:121` (123).
4. **"that directory".** h1025 `:216` "its `up` in that directory" now follows the `TMPDIR` clause, so it reads as that directory. Write "in the same run directory".
5. **The demo stop.** It names no sign of success. Add: "it answers `{"status": "stopped"}` (canopy `src/main.py:3794-3812` at `25c5c887`), and the route is open only while the leg has no API key configured (`src/security.py:589-591`)".
6. **Records.**
   - Round 11's "Recorded, not changed" omits round 10's pass docstring `:39-40` (`check_doc_links.py:437-438`), which Lane 16P-R11A's MINOR 2 asked be noted.
   - Its "Not taken: none" misses MINOR 4 and MINOR 5 above.
7. **The message to turing** (h1025 `:142-146`) omits h1021's new copy-first step for the trees. Add "and copies each tree's `logs/` before removing it". It could also point to #2360's convention doc §1, which turing can see.
8. **The handoff chain.**
   - `git status` lists the untracked `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, which nothing names. If it lands, h1025 `:84-89` requires its banner and its name in h1025's Supersedes line and Changed list, the PR draft's Files, and round 12's record.
   - The recipe's round list stops at round 10; add "round 11 from this step".
   - `tmp/phase16-round11/make_r12_common_brief.py` exists only in the gitignored `tmp/`. Archive it, as round 10's three scripts were, if round 12's record rests on it.

## Round 11, finding by finding

- **Lane 16P-R11A.**
  - MINOR 1: taken, merged with R11B's MINOR 4. Correct at `96c54b9f`: `p08`, 0 wrong.
  - MINOR 2: taken in part (NIT 6).
  - MINORs 3 and 4: taken.
  - MINOR 5: taken, merged with R11B's MINOR 3; since overtaken (MINOR 1, MAJOR 3).
  - NIT 1: recorded.
  - NITs 2 and 3: taken.
  - NIT 4: taken; its wording is ambiguous (NIT 1).
  - NIT 5: taken, merged with R11B's NIT 5, wrongly in order and destination (MINOR 3).
- **Lane 16P-R11B.**
  - MAJOR 1: taken in all four places, in differing forms; a new gap (MAJOR 1).
  - MAJOR 2: taken in the three named places; C1 missed (MAJOR 2); the staged tree left open (MINOR 5).
  - MINOR 1: ledger only (MINOR 4). The scripts were archived as `_r10_o_*`, not the proposed `_r10_orch_*`, which is equivalent.
  - MINOR 2: taken, but incomplete (NIT 7).
  - MINORs 3 to 5: taken.
  - NIT 1: taken in every place named.
  - NIT 2: taken, but new long lines were added (NIT 3).
  - NITs 3, 4, 6, 7 and 9: taken.
  - NIT 5: taken (MINOR 3).
  - NIT 8: recorded.
- **New errors introduced by corrections:** MINOR 3, the gap in the narrowed exception (MAJOR 1), NIT 1 and NIT 3.

## Item 4, in short

**Can Phase 16 still land first?** Only if the owner disarms #2360's auto-merge, or nothing re-runs or pushes it first. Neither order merges broken code, because G-TMP fails closed both ways:
- If Phase 16 lands first, #2360 goes BEHIND, and once updated its required Pre-commit whole-scope step fails until its baseline is regenerated.
- If #2360 lands first, h1025's "If it has merged" branch applies.

**What #2360's checks need to pass:**
- the Regression Tests jobs to pass, by a re-run on the newer image or `main`'s duplicati fix merged in;
- the 211 suites that have not run on `96c54b9f` to pass;
- once `main` holds Phase 16's files, the baseline regenerated.

The AGENTS.md date is not required. Its check wants the run's UTC date, `2026-10-27` on that run. Fix it anyway.

**Corrections to the brief's "Since the freeze" facts:**
- Only four of the five failing checks are required.
- `main`'s failure depends on the runner image, not on whether a PR is up to date.
- Nothing in item 29 or the PR draft about #2360 needs changing beyond MAJOR 1.

## What I checked and found correct

- **Guards and legs (`p01`).** All seven guards match their listeners; `:8211` is free. The legs' working directories and their two permitted variables are as the ledger says.
- **Scripts and sources** read as cited:
  - the stack, launcher, reaper and `kill_all_pythons.bash:4`;
  - `tempfile.py:164-174` and `:197-221`;
  - `ea_finish_cells.bash:16`, `:35-36`, `:50-52`;
  - `cli.py:91`, `:95`;
  - the wrappers' `:59`, `:65`, `:82`;
  - canopy's `/api/train/stop` at both served revisions;
  - `src/logs → ../logs` at `3a6dea95` and `da08414f`.
- **#2360.** Its checker's `:100-101` and its test's `:503-506` read as cited. It shares none of the branch's 723 paths.
- **`main` since `f694a450`.** 54 commits, 220 files, 0 shared. Of the cited juniper-ml files `main` changed, `tests/test_claude_agent_guard.py` was last changed on 2026-10-25 (still 23), and `2026-10-04_replay_redrive.py` only hardens its explicit save. The parent `AGENTS.md` is cited by no line.
- **The handoff chain (`p10`).** All ten handoffs are named; counts are 38 evidence files, 25 2026-10-10 briefs, round reports and passes 1 to 11, and 5 gate helpers.
- **Round 11's archive totals** match `tmp/phase16-round11/`.
- **Phase 16's tools** search only their scoped directories.

## Housekeeping

- **Scripts.** `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round12/lane16PR12B/p01_listeners_vs_guards.py` through `…/p13_own_scratch_email_shapes.py`, thirteen files: `p01` to `p13`.
  - `p06` holds two lines gate G-TMP would count (`:3`, `:16`, its regex text).
  - `p03`'s first form printed 0 suites (wrong pattern). I corrected it in place and re-ran it.
- **Leave out of any archive** (under `…/lane16PR12B/`):
  - `freeze/` (git extractions);
  - `canopy/` (canopy `git show` extractions);
  - `gh/` (`gh api` downloads as `.txt`, CI job logs, and the merge reconstructions `mf_ours.txt` and `mf_merged_diff3.txt`);
  - every root-level `*.txt`.
  - These may hold an email address: `gh/commit_96c54b9f.json.txt`, `gh/pr2360_view.json.txt`, the four `gh/CHANGELOG_*.md.txt`, the two `gh/mf_*.txt`, the six `gh/job_regr*.log.txt` and `gh/test_checker_96c54b9f.py.txt`.
- **Read beyond the listed sources:**
  - `git grep` and `git status --short` (names only) in this worktree;
  - `gh api` GETs: rules, check-runs, job logs, compare, commits by path, contents, #2360's files;
  - `ls` of the merge verify worktree's `logs/`.
- **Could not check:**
  - whether C1's worktrees, `agile-napping-popcorn` or turing's trees hold `tmp/` or `logs/`;
  - the canopy primary's `src/snapshots/` (canopy is readable through git only);
  - JuniperCanopy1's dash version now;
  - whether a re-run would land on the newer image (no write calls).
- **Refused by the shell guard:** one heredoc Python script ("too complex to verify"), saved as `p05` instead. Also, `grep` here is ugrep, which rejected one pattern as too complex, and `comm` failed on sort order; both were replaced with Python.
- **Writes.** Nothing outside my lane's scratch and nothing under `/tmp`. I changed no repository file.

---
