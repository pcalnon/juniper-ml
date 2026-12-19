<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 14 — validator reports (verbatim)

Two lanes reviewed the frozen local commit c5bb0300 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 13's pass and what came with it: the 46 substitutions of util/ad-hoc/2026-10-28_phase16_ledger_round13_corrections.py, among them the G-TMP step under a DIRTY #2360 with its bringing up to date only as GitHub-signed commits and the two stale /tmp/juniper-e2e defaults named, the log copies (the demo legs' now, the service legs' at their stop, the trio's around its --down), the trio's run directory set per command with 8211 and JUNIPER_E2E_RECURRENCE_PORT, and canopy#776 in item 37, O18 and step 6; the G5 tool's three new refusals; round 12's rebuild check archived; round 13's 29 archived lane probes and the orchestrator's three scripts; and what had happened since that freeze, as observed at launch (2026-10-28 20:57Z): juniper-ml#2360 still DIRTY, conflicting with main in the same three files, its auto-merge armed; main at 9b1f4db7 after three Dependabot workflow bumps, sharing no path with the branch; and canopy main moved by Dependabot bumps. Neither lane was resumed: each report below is the lane's last text. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR14_common_brief.md and lane16PR14{A,B}_phase16_port_brief.md.

## Lane 16P-R14A — replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check

*agent `accc0f812160c4661` · round 1 · last-assistant-text (not resumed) · 20568 chars*

VERDICT: SOUND-WITH-FIXES

Round 13's pass replays byte for byte. Nearly every figure, quote and source line it adds re-derives. All 33 new archived files rebuild exactly, and the G5 tool's three refusals fire on their shapes. I found one MAJOR, four MINORs and three NITs:

- **The MAJOR is an owed action.** h1025 asks for two `/tmp/juniper-e2e` defaults to be added to #2360, or recorded as owed in its convention doc. #2360 already leaves that whole class on purpose, and its convention doc already records them.
- **The MINORs:**
  - the line pin misses two of round 13's own new stack citations;
  - the third G5 refusal is claimed wider than it is;
  - round 13's record omits its own pre-commit run and link check;
  - canopy `main` has moved since the freeze.

Short names: **ledger** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`; **h1025** = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`; **parent** = `…/HANDOFF_2026-10-03_canopy-consolidated.md`; **G5 tool** = `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`; **archive record** = `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`. Line numbers are at `c5bb0300` unless stated. Probes `pNN` are in my scratch directory (Housekeeping).

## Findings

### MAJOR 1: h1025's G-TMP step owes "add them to #2360 or record them as owed" for defaults #2360 leaves on purpose

1. **The claim.**
   - h1025 `:135-139` says: "Two stale defaults #2360 does not touch still name `/tmp/juniper-e2e`: `docs/REFERENCE.md`'s Canopy E2E Dataset Drivers › Environment rows for `JUNIPER_E2E_CANOPY_LOG` and `JUNIPER_E2E_RUN_DIR` (`:2268-2269` at `c77b7be5`) and `util/ad-hoc/e2e_seg17_topology_driver.py:122`; add them to #2360 or record them as owed in its convention doc (nine more `util/ad-hoc/` scripts default to it, all within #2360's baseline)".
   - The same idea appears in the ledger's round-13 "Not taken" (`:15006-15008`: "the two handed over are named, and the rest are counted").
   - It also appears in this round's handoff, step 5 (working tree `:81`): "add the two named stale defaults, or record them as owed".
2. **The evidence.**
   - **#2360 already leaves exactly this class, and says why.**
     - Its convention doc at its head (`git show 96c54b9f:notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`, §10 "Left in juniper-ml, deliberately", `:319-321`) says: "The undated canopy E2E drivers in `util/ad-hoc/` (`e2e_*.py`, `e2e_*.bash`) still default to the old run dir. They operate the LIVE stack, which was launched under the old default, so changing their defaults now would point them away from it. Move them with the next relaunch of the stack."
     - Its PR body (`gh pr view 2360 --json body`) says the same three times:
       - `:62`: "14 canopy E2E drivers … that still default to `/tmp/juniper-e2e`";
       - `:69`: "Docs describing tools left above: the E2E drivers' documented defaults in `docs/REFERENCE.md` and the cheatsheet";
       - `:74`, follow-up 2: "move their defaults to the fixed run dir when the live stack is next relaunched".
   - **The two rows describe two of those drivers.**
     - `JUNIPER_E2E_CANOPY_LOG` has exactly one reader, `util/ad-hoc/e2e_w3_params_driver.py:45`. Its default, `"/tmp/juniper-e2e/logs/juniper-canopy.log"`, is the row's value.
     - `e2e_seg17_topology_driver.py:122` is the `RUN_DIR` default.
     - The cheatsheet carries a third such row (`:615` at `c77b7be5`, still `:614` at `96c54b9f`).
   - **So both options are wrong as written.**
     - "Add them to #2360" reverses #2360's recorded decision.
     - Changing `REFERENCE.md:2268` alone would make it misdescribe the w3 driver's real default.
     - "Record them as owed in its convention doc" is already done (§10).
   - **The count.** At `c77b7be5`, 34 `util/ad-hoc/` scripts default a path under `/tmp/juniper-e2e` (`p10`).
     - 11 default their run directory. This is the orchestrator's `stale_default_files.txt`: the launcher, seg17 and the "nine".
     - 23 default a results file, log or screenshot directory, w3 among them.
     - 14 of the 34 are #2360's undated `e2e_*` drivers; 20 are dated records.
     - Each is within #2360's baseline (1 = 1 each; seg17 3 = 3).
   - **For Lane B or the orchestrator (outside my entry point).** The "next relaunch" is O13's restart, and item 29 puts its run directory in the trio's guard directory. After it, the drivers' defaults point neither at the trio nor at #2360's fixed default.
3. **The fix.** In h1025 `:135-139`, replace the sentence up to "(round 13, Lane 16P-R13B)." with:

   ```
        them. Two stale defaults #2360 does not touch still name `/tmp/juniper-e2e`: `docs/REFERENCE.md`'s Canopy E2E
        Dataset Drivers › Environment rows for `JUNIPER_E2E_CANOPY_LOG` and `JUNIPER_E2E_RUN_DIR` (`:2268-2269` at
        `c77b7be5`), which give the defaults of `util/ad-hoc/e2e_w3_params_driver.py:45` and
        `util/ad-hoc/e2e_seg17_topology_driver.py:122`. #2360 leaves them on purpose: its convention doc's §10 keeps the
        undated canopy E2E drivers (`e2e_*`, 14 of them, these two among them) on the old run directory until the
        stack's next relaunch, since they operate the live stack, and its PR body leaves the docs that give their
        defaults (these rows and the cheatsheet's `JUNIPER_E2E_CANOPY_LOG` row). So add none of them to #2360. Of the 34
        `util/ad-hoc/` scripts at `c77b7be5` that default a path under `/tmp/juniper-e2e`, all within #2360's baseline,
        #2360 rewrites one, the leg launcher; 11 default their run directory and 23 a results file, log or screenshot
        directory (rounds 13 and 14, Lanes 16P-R13B and 16P-R14A).
   ```

   - In the handoff's step 5, change the bullet to: "add no driver default: #2360's §10 and its PR body's follow-up 2 leave the undated `e2e_*` drivers and the docs that give their defaults until the stack's next relaunch."
   - Record in round 14's record that round 13's account missed §10 and counted run-directory defaults only.

### MINOR 1: the line pin misses round 13's own new stack citations `:105` and `:213-224`

1. **The claim** (ledger `:13498-13507`): #2360 "moves or rewrites each one cited in … `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them; `:116` → `:130`; `:231-244` → `:245-258`; and every cited line from `:361` on +16".
2. **The evidence.**
   - Round 13's item 29 newly cites `:213-224` and `:105` (ledger `:15190-15191`). So do h1025 (`:334`, `:336`) and O13 (parent `:546-547`).
   - Mapping `f694a450` → `96c54b9f` by difflib (`p08`): `:105` → `:112` and `:213-224` → `:227-238`, with the text unchanged.
   - Every move the pin does state holds. Both `:79-81` → `:82-84` (git's `81a85,88`) and the docstring's `:79-80` → `:82-83` are true.
3. **The fix.** Replace

   ```
       `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them;
       `:116` → `:130`; `:231-244` → `:245-258`; and every cited line from `:361` on +16, among
   ```

   with

   ```
       `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them;
       `:105` → `:112`; `:116` → `:130`; `:213-224` → `:227-238`; `:231-244` → `:245-258`; and every cited line from
       `:361` on +16, among
   ```

   and change "(rounds 10, 11 and\n    13, Lanes 16P-R10B, 16P-R11A, 16P-R11B and 16P-R13A)." to "(rounds 10, 11, 13\n    and 14, Lanes 16P-R10B, 16P-R11A, 16P-R11B, 16P-R13A and 16P-R14A).".

### MINOR 2: the third refusal covers only the case where the tool adds the import

1. **The claim** (archive record `:284-288`): the tool "refuses … a module-level use of `Path` before the module's last top-level import, each of which had compiled and round-tripped but raised `NameError`".
2. **The evidence.**
   - `early` is computed only inside `if needs_path and not has_path:` (G5 tool `:106-118`).
   - Shape 12 in `p04` is `import sys`, then `B = "<needle>/x"`, then `from pathlib import Path`. Both the `cc2bd0ba` tool and the `c5bb0300` tool rewrite it, it round-trips, and the rewritten module raises `NameError`.
   - Two more shapes also pass and still fail:
     - a needle in a function that later assigns `Path` (`UnboundLocalError`);
     - form feeds that shift `str.splitlines()` against `ast`'s line numbers, so a needle inside a string goes unrefused. None of `util/ad-hoc`'s 1,780 `.py` files holds such a character (`p05`).
   - No real file has any of these shapes: my static check flags 0 of the 83 marker files (`p03`), and the same check does flag shapes 5, 9, 12 and 16.
   - The tool's own docstring (`:35-36`, "after which the added import would go") is accurate.
3. **The fix.** I tested this (`p20`: self-test 18 of 18, 83 of 83 rebuild exactly, shape 12 refused, every other answer unchanged). Insert before `:106`:

   ```python
       if needs_path and has_path:
           # A module-level use of ``Path`` before the module's own ``from pathlib import Path`` runs before that import
           # binds it (round 14, Lane 16P-R14A).
           bind = next(n for n in body_nodes if isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" and a.asname in (None, "Path") for a in n.names))
           early = [n.lineno for n in body_nodes if n.lineno < bind.lineno and any(isinstance(x, ast.Name) and x.id == "Path" for x in ast.walk(n))]
           if early:
               raise ValueError(f"line {early[0]}: Path used before the module's own 'from pathlib import Path'")
   ```

   - Also add the case `("a use of Path before the module's own Path import", 'import sys\nB = "' + NEEDLE + '/x"\nfrom pathlib import Path\n')` to the refused list, and set `total = 18`.
   - If the tool stays as it is instead, write "and, where it adds the import, a module-level use of `Path` …" in the archive record `:285`.

### MINOR 3: round 13's record leaves out its own pre-commit run and link check

1. **The claim.** Round 13's archive bullet (ledger `:14964-14967`) states no pre-commit or link-check result. Round 13 added exactly that for round 12 (Lane 16P-R13A's MINOR 5), and rounds 10 to 12's records carry it.
2. **The evidence.**
   - `tmp/phase16-round13/r13_precommit.txt:21` shows "Validate documentation links … Skipped".
   - `r13_pr_paths.txt` lists 799 paths, equal to `git diff --name-only f694a450 c5bb0300`.
   - I ran `juniper-check-doc-links` with the hook's arguments on clean extractions: 1,675 files PASSED at `c5bb0300`, and 1,670 at `cc2bd0ba`.
   - **Instrument trap.** On an extraction under this worktree, both `--repo-root` and the path must be absolute. Otherwise every file falls to a check on its absolute path, whose parts include `.claude`, and the run scans 0 files and prints PASSED.
3. **The fix.** Anchor on "`…_r12_o_g5_ast_rebuild_check.py`. Lane `a`'s canary, a deliberate prescreen control, is left out." (the second sentence alone also occurs at `:14890`) and append:

   ```
    Its pre-commit
       run, over the PR's 799 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with
       its arguments and `--exclude tmp` passed on 1,675 files, as it does on a clean extraction of `c5bb0300` (recorded
       in round 14, Lane 16P-R14A).
   ```

### MINOR 4 (since the freeze): h1025's Git state names canopy `main` as `3f0fb949`

1. **The claim** (h1025 `:459-462`): "`3f0fb949` since 2026-10-27 22:58:55Z".
2. **The evidence.**
   - `gh api …/juniper-canopy/commits/main` returns `86e831f8`, at 2026-10-28T20:56:50Z (#770).
   - Comparing `3f0fb949...main` gives three commits ahead: #767 `14d33ca1`, #765 `987ce3c1` and #770 `86e831f8`.
   - They touch only `.github/workflows/{ci,claude,codeql}.yml`, `conf/requirements_ci.txt` and `requirements.lock`, so item 37's `dashboard_manager.py` lines stand.
   - The brief's `987ce3c1` was overtaken 10 s before its launch time.
3. **The fix.** Write: "…from 2026-10-25 22:35Z, `3f0fb949` from 2026-10-27 22:58:55Z, six commits later, canopy#776 (the restart dialog, item 37) among them, and three dependency bumps since (canopy#767, #765 and #770, `86e831f8` at 2026-10-28 20:56:50Z), none touching `src/`; the canopy primary, the trio canopy's source, is still at `da08414f` (O13's to pull) (rounds 13 and 14, Lanes 16P-R13B and 16P-R14A)."

### NITs

1. **An attribution gap** (ledger `:14866`): "left incomplete (Lane 16P-R12B's NIT 7)". Lane 16P-R12A's MINOR 2 found the same thing (round-12 reports `:95-101`: "the same class as Lane 16P-R11B's MINOR 2"). Write "(Lane 16P-R12A's MINOR 2, Lane 16P-R12B's NIT 7)".
2. **The tool refuses five shapes that run** (`p04`):
   - a docstring example line holding the needle;
   - a program string `exec`'d in the module's own globals, which the added import does reach;
   - an aliased `Path` import followed by `Path = P`;
   - a needle in a function defined before the last import and called after it;
   - a top-level `try` that binds `Path`.

   Refusal 3 walks every `Path` name in the statement (function bodies and assignments included). The near-misses that should pass do pass. Nothing breaks, because a refusal writes nothing, but the wording is narrower than the check:
   - in the docstring at `:35`, write "a mention of the name ``Path`` anywhere in a top-level statement that starts by the module's last top-level import";
   - in the message at `:86`, write "may not reach".
3. **h1025 `:124`**, "a local merge commit, which is unsigned on this host": this host has `commit.gpgsign true` and `gpg.program gpg2`. The freezes are unsigned only because they are made with `-c commit.gpgsign=false`. Write "which a session here can only make unsigned (signing needs the owner's key)".

## What I checked and found correct

1. **The replay.**
   - All 7 files are byte-identical after the pass (46 substitutions: 15/19/3/1/1/5/2).
   - `--check` writes nothing, and a second `--check` on the result refuses.
   - The docstring's "Not part of this pass" list covers all 47 changed paths.
   - Its parent line numbers are `cc2bd0ba`'s, consistently.
2. **#2360 and `main`.**
   - #2360 is OPEN, DIRTY and CONFLICTING at `96c54b9f`, its squash auto-merge on since 19:19:55Z.
   - Its merge base is `ff6cc37d`. merge-tree is clean with `db3a9087` and gives 3 conflicts with `c77b7be5` (the same 3 with `9b1f4db7`).
   - `96c54b9f` is a verified, GitHub-committed conflict resolution (its parents conflict in `CHANGELOG.md`) at 19:20:49Z.
   - Suite counts are 225 / 227 / 226, the suites are disjoint, and 228 still holds at `9b1f4db7`.
   - #2381 merged at 03:23:15Z (its commit time is 03:23:14Z). #2376 (`efab1e08`) merges cleanly with #2360.
   - Of `main`'s six commits since the base, only `db3a9087` and `c77b7be5` touch #2360's 43 files.
   - `ci.yml` at `c77b7be5`: `:37-47` is right, and none of its 15 checkouts sets `ref:`.
   - I simulated the three-commit path with GNU diff3: it is clean against both `main`s, and the intermediate head leaves both suites unwired, as `test_ci_test_wiring_drift.py` requires.
3. **Stack, swap script and `/tmp`.**
   - Every cited stack and swap-script line holds (`:213` is a blank line).
   - Demo logs: 12:33:36Z and 13:53:01Z. Their atime is older and ctime equals mtime, so 2026-11-06 holds.
   - The data log is deleted; fds 1 and 2 of pid 2856834 still point at it.
   - `tmp.conf:11` reads as cited.
   - All seven guard pids match their listeners.
4. **canopy.** canopy#776 is `c7846b4e`, merged at 00:44:30Z, and closes #735 and #736. `3f0fb949` is six commits past `da08414f`. Lines `:6684`, `:6695`, `:6880` and `:6912` read as quoted. The canopy primary is at `da08414f`, and no leg serves canopy#776.
5. **Other cited figures.**
   - The parent's 17 hunks are all listed in h1025's Changed list and the PR draft's Files.
   - `REFERENCE.md:2268-2269` and seg17 `:122` read as cited.
   - Round 12's outputs: link check "Skipped", 1,670 files, 760 paths.
   - Lane 16P-R12B's tally and finding-by-finding section; the round-10 banner.
   - `ccca5e98` (#2382) and `a9a2db52` (#2383), with no shared paths; "seven round handoffs".
6. **G5 tool.**
   - The self-test passes 17 of 17, and each new case can be satisfied only by its intended refusal.
   - 83 files hold the marker; 85 grep hits, because the tool and `r9_a_p06_g5_marked_count.py` only mention it.
   - All 83 rebuild exactly.
   - The tool finds nothing to rewrite or refuse in the 597 archived probes.
   - Round 12's rebuild check rebuilds exactly (no fixer or G5 edit) and, run on `c5bb0300`'s tree, prints 83 / 83 / 0.
7. **The 33 archived files and the archive record.**
   - All 33 compile and rebuild byte for byte; the fixer reproduces "4 alerts in 3 of 32".
   - The prescreen reports 0 on the 33, on 435 Phase 16 files, on 213 from 2026-10-10 and on all 644 PR `.py` files. The canary gives 3, and the known answer passes.
   - Run counts: 29/0/6,287/0, 3/0/1/0 and 1/0/2/0, each dry run equal to its run.
   - My dry run with the recorded excludes equals `r13_archive_dryrun.txt` line for line.
   - By content: 6,283 + 4. Blob ids confirm the three copies: #2360's checker `13695754…`, and `dashboard_manager.py` `c752bfe1…` at canopy `3f0fb949`.
   - G5 and G-TMP find 0 lines in 34 files. The checker and baseline copies are byte-equal to `96c54b9f`'s, and positive controls report 4 and 1 lines.
   - Markers and the email/secret scan find nothing.
8. **Shape and counts.**
   - No table row is mismatched (one pre-existing mismatch by GFM's rule at ledger `:3584`).
   - No added line exceeds 512. Lines in the 120-wide files are at most 120. The parent's added lines are at most 141 (its prose median is 131). The PR draft's are at most 464.
   - Triage: 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
9. **Since the freeze.** Every fact re-checks. Only MINOR 4 is made false.
   - `main`'s CI on `9b1f4db7` passed at 21:08:51Z.
   - Open PRs are #2360 and #2271, and none is from this branch.
   - The demo logs are still uncopied.

## Housekeeping

- **Scripts I wrote**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round14/lane16PR14A/`: `p01_replay.py`, `p02_rebuild_33.py`, `p03_marker_census.py`, `p04_g5_shapes.py`, `p05_linebreak_chars.py`, `p06_markers.py`, `p07_suites.py`, `p08_stack_line_map.py`, `p09_stack_cites.py`, `p10_stale_defaults.py`, `p11_main_vs_branch.py`, `p12_shape.py`, `p13_gfm_cells.py`, `p14_six_commits.py`, `p15_three_commit_sim.py`, `p16_by_content.py`, `p17_archive_dryrun.py`, `p18_current_state.py`, `p19_parent_widths.py`, `p20_fixtest.py`, `p21_prescreen_pr_py.py`.
  - Sibling imports: `p04` loads `p03`; `p13` loads `p12`; `p20` loads `p04` and `fixtest/g5_tool_fixed.py`.
  - None holds a home-directory needle.
  - `p10` holds 3 G-TMP lines (search strings at `:2`, `:32` and `:42`). After its first run I removed an unused regex constant from it and re-ran it; the output was identical.
  - The prescreen predicts one alert: `p12:40`, unused local `n`, which the fixer's unused-local rule handles.
- **Leave out of any archive:**
  - `ext/*`: git archive extractions;
  - `replay/*`;
  - `rebuild/*`: rebuilds, plus copies of the fixer and prescreen;
  - `gitobj/*`: `git show` outputs, including `wiring_drift_96c5.py`;
  - `fixtest/*`: a modified copy of the G5 tool, a deliberate control;
  - `gtmpcheck/*`: copies of my probes;
  - `p15_mags_66s/*`: diff3 outputs;
  - the root copy `pass_r13.py`.
- **Downloads** were kept as `.json` and `.txt` (four `.tar` archives also sit at the root). `gh_96c5_commit.json` held an email address in a sign-off line. It also appeared in that call's terminal output; I masked it in the file.
- **What I could not check:**
  - the trio's log sizes at the moment round 13 measured them (537 MB and 10.8 MB; now 545.8 MB and 10.9 MB, which is consistent);
  - descriptors beyond fds 0-2 of the data service;
  - the owner's ruling dates;
  - git's own merge of the three-commit path (simulated with diff3, because creating commits is not allowed);
  - the turing transcript, which my entry point did not need.
- **Shell-guard refusals** (all split and re-run):
  - a `<<<` here-string to `git cat-file`;
  - a `for … sed -n "${n}p"` loop;
  - `sed` with a variable file operand;
  - a `grep` whose pattern held backticked `main`;
  - a compound `mkdir`/`cp p*.py`/`python3` command.

---

## Lane 16P-R14B — adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776

*agent `a4c32cd68a20e43e2` · round 1 · last-assistant-text (not resumed) · 23740 chars*

VERDICT: SOUND-WITH-FIXES

Round 13's pass took every round-13 finding in some form, and most of its new text holds against its sources. The three-commit path through #2360 works against `main` at `9b1f4db7`, the stack and launcher citations re-derive at `f694a450`, and canopy#776's lines hold on canopy `main`. There is no BLOCKER. Three MAJORs change owed actions, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires another round.

Short names (lines are at `c5bb0300` unless stated):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **handoff**: `…/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md` (working tree)
- **round-13 reports**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-28_validator_reports_phase16_port_round13.md`
- **#2360's convention doc**: `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` at `96c54b9f`

## Findings

### MAJOR 1: #2360's armed auto-merge lands the first head whose required checks pass, and h1025 lets the regenerated baseline merge #2360 before its figures and Last Updated

1. **Claim.** h1025 `:121-134`: "Tell the owner that #2360 must regenerate its baseline … on a fresh checkout of its head once `main`, with these files, has been merged into it (… three GitHub-signed commits …), never in a worktree still at an older head, and update the baseline's figures in its convention doc's §4.6 (…) and in its CHANGELOG entry (…); else its whole-scope step and baseline test … fail on them." The handoff's step 5 lists these as separate bullets, the figures after the baseline.
2. **Evidence.**
   - **The auto-merge.** `gh pr view 2360` reads OPEN, DIRTY, CONFLICTING, head `96c54b9f`, with a SQUASH auto-merge enabled at 2026-10-27T19:19:55Z.
   - **Required checks.** `gh api …/rules/branches/main` (ruleset 13805432, strict) lists 17 required contexts. "Verify AGENTS.md Last Updated" is not one of them. It fails on #2360 today (check run 122415563626: "does not bump '**Last Updated**:' (still 2026-10-26)"). After the merge the line reads `main`'s 2026-10-27, which is still no bump.
   - **G-TMP with `main` alone** (probes `p03`/`p04`, using #2360's own `literal_lines` and baseline): #2360 merged with `9b1f4db7` holds 314 files and 452 lines, equal to its baseline.
   - **G-TMP with this freeze on `main` too** (`p06`): 428 files and 892 lines (403 files and 807 lines under `util/ad-hoc/`, 374 files dated), with 114 files over the baseline.
   - **What else Phase 16 brings.** Its 799 paths are under `util/` (650), `reports/` (135), `prompts/` (13) and `notes/` (1): no test suite, workflow or `conf/` file.
   - **So, with Phase 16 first:** every head before the regenerated baseline fails the Pre-commit job's whole-scope step (`ci.yml:169-175` at `96c54b9f`). The first head that carries the new baseline passes every required context, and the auto-merge squashes it at once.
   - **The figures.** No test reads them. A third site carries them: `docs/REFERENCE.md:3905` at `96c54b9f` ("When the gate landed the baseline held 314 files and 452 lines; 289 … 260 …").
   - **The squash message** is the body stored when the auto-merge was armed, which says "G-TMP whole scope PASS (2656 files, 452 lines)".
   - **Size.** One commit carrying everything would be about 1.65 MB raw. The landing tool sends 250 KB groups, and only the 1.32 MB ledger alone.
   - **Round 13 dropped this.** Lane 16P-R13B's MAJOR 1 put "with the regenerated baseline" into the third commit and "its **Last Updated** is the run's date" into the step. The pass dropped both: h1025 contains "Last Updated" 0 times.
3. **Fix** (h1025 `:131-134`). Replace "never in a worktree still at an older head, and update the baseline's figures … fail on them." with:

   > "never in a worktree still at an older head; else its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on them. Push that baseline last, as a signed commit of its own, after everything else #2360 still owes: its figures in the convention doc's §4.6 ("314 files and 452 lines; 289 … 260 …"), in `docs/REFERENCE.md`'s G-TMP entry (the same figures, `:3905` at `96c54b9f`) and in its CHANGELOG entry ("314 files, 452 lines"), and its `AGENTS.md` **Last Updated** set to that day's UTC date (the AGENTS.md Date Check, not a required one, fails without it). #2360's auto-merge (squash, armed since 2026-10-27 19:19:55Z) lands the first head whose required checks pass: once this PR is on `main`, every head before the regenerated baseline fails G-TMP on this PR's files, and the first one carrying it passes and merges at once, so nothing pushed after it reaches #2360. Its squash message is the body stored when it was armed ("G-TMP whole scope PASS (2656 files, 452 lines)"): ask the owner whether to re-arm it with the new figures (round 14, Lane 16P-R14B)."

   In the handoff's step 5, put the regenerated baseline last.

### MAJOR 2: the "two stale defaults" are #2360's deliberate, recorded choice; "add them to #2360" contradicts it, "record them as owed" is already done, and "nine more" undercounts

1. **Claim.**
   - h1025 `:135-139`: "Two stale defaults #2360 does not touch still name `/tmp/juniper-e2e`: `docs/REFERENCE.md`'s … rows for `JUNIPER_E2E_CANOPY_LOG` and `JUNIPER_E2E_RUN_DIR` (`:2268-2269` at `c77b7be5`) and `util/ad-hoc/e2e_seg17_topology_driver.py:122`; add them to #2360 or record them as owed in its convention doc (nine more `util/ad-hoc/` scripts default to it, all within #2360's baseline)".
   - The same idea is in the handoff's step 5, in the round-13 handoff's banner, and in round 13's record (`:14977`, `:15007-15008`).
2. **Evidence.**
   - **#2360's convention doc, §10 `:319-321`:** "The undated canopy E2E drivers in `util/ad-hoc/` (`e2e_*.py`, `e2e_*.bash`) still default to the old run dir. They operate the LIVE stack … so changing their defaults now would point them away from it. Move them with the next relaunch of the stack."
   - **#2360's PR body:** line 62 counts "14 canopy E2E drivers … (follow-up 2)", and line 69 lists "the E2E drivers' documented defaults in `docs/REFERENCE.md` and the cheatsheet" as left with them. So the REFERENCE.md rows document, correctly, code that #2360 keeps on purpose.
   - **An unnamed third default.** The `JUNIPER_E2E_CANOPY_LOG` row documents `util/ad-hoc/e2e_w3_params_driver.py:45`. Changing that default would point the driver away from the live trio's log, which pid 2858037 still writes.
   - **Another unnamed doc line.** `docs/REFERENCE.md:2148` at `9b1f4db7` documents the topology driver's `JUNIPER_E2E_SEG17_RESULTS` default under `/tmp/juniper-e2e`.
   - **The count** (`git grep` at `96c54b9f`): 33 `util/ad-hoc/` scripts default something under `/tmp/juniper-e2e`. Ten default a run directory; the other 23 default a results file, log or screenshot directory. None is over #2360's baseline.
   - **After the restart.** The trio's relaunch under O13 goes into `e2e-trio-2026-09-22`, which neither the old default nor #2360's names.
3. **Fix** (h1025, from "Two stale defaults" through "(round 13, Lane 16P-R13B)."):

   > "#2360 keeps the canopy E2E drivers' `/tmp/juniper-e2e` defaults on purpose: its convention doc's §10 ("They operate the LIVE stack … Move them with the next relaunch of the stack") and its PR body, which leaves their documented defaults in `docs/REFERENCE.md` and the cheat sheet with them. They include `util/ad-hoc/e2e_seg17_topology_driver.py:122` and `e2e_w3_params_driver.py:45`, documented at `docs/REFERENCE.md:2148` and `:2268-2269` at `9b1f4db7`; 33 `util/ad-hoc/` scripts in all default a run directory (10) or a results file, log or screenshot directory (23) under it, all within #2360's baseline. Nothing is owed in #2360 for them. The trio's relaunch under O13 puts it in `e2e-trio-2026-09-22`, which neither default names: a driver run against it then takes `JUNIPER_E2E_CANOPY_LOG` and a results directory of its own, outside `/tmp`, on its command (round 14, Lane 16P-R14B)."

   Drop the item from the handoff's step 5. In round 14's record, record Lane 16P-R13B's MINOR 7 as taken wrongly.

### MAJOR 3: the trio's logs are copied "after" a `--down` that does not wait, while cascor's resource tracker and forkserver still hold its log

1. **Claim.** ledger `:15206-15211`, h1025 `:350-356` and O13 (parent `:554-557`): "…and after it the trio's own logs, … into the trio's guard directory under dated names …, checking each with `cmp -s`".
2. **Evidence.**
   - **`--down` does not wait.** `stop_port` (stack `:531-542` at `f694a450`) sends one `kill "${pid}"` (`:538`) and returns. The artifact itself says so ("`--down` signals without waiting").
   - **Two more writers on no port** (probe `p05`, fd links only): cascor 2857489's children 2904570 and 2904571 hold `juniper-cascor.log` on fds 1 and 2. By their command lines they are multiprocessing's `resource_tracker` and `forkserver`. They listen on no port, so neither the port kill nor the "ports free" wait sees them.
   - **The consequence.** A copy made as `--down` returns can miss the servers' shutdown output. `cmp -s` catches that only if a write lands between `cp` and `cmp`.
   - **The data service's log is fine.** Its deleted log (pid 2856834, 16,902 B, last written 2026-10-10 13:39:29Z, nlink 0) is stable, so copying it before `--down` is right.
3. **Fix** (all three places). Replace "and after it the trio's own logs" (O13: "and after it the trio's logs from") with:

   > "and after it, once the three old pids and cascor's two children (its multiprocessing resource tracker and forkserver, which hold `juniper-cascor.log` open and listen on no port) have exited, which `--down` does not wait for (`:538`), and no `/proc/*/fd` link names either log, the trio's own logs"

   After "checking each with `cmp -s`", add "; a copy made while any of them lives can miss its shutdown output and still pass `cmp -s` (round 14, Lane 16P-R14B)".

### MINOR 1: round 13's record presents Lane 16P-R13B's MAJOR 1 and MINOR 2 as taken; each was taken only in part

- **Where.** Record `:14974-14979` and `:14985-14988`. The "Not taken" list (`:15005-15008`) names neither part.
- **What was left out.** From MAJOR 1: the baseline in the third commit, "Last Updated", and "in one order". From MINOR 2: "the recurrence port aside" (see MINOR 2 below).
- **Fix.** Add to round 14's record: "Round 13 took Lane 16P-R13B's MAJOR 1 in part (the third commit's baseline and the **Last Updated** date left out) and its MINOR 2 in part ("the recurrence port aside" left out)."

### MINOR 2: "on its default ports" still bounds a procedure that now sets a non-default recurrence port

- **Claim.** The same wording is in four places:
  - ledger `:15186-15191`: "only by … `--down` and `--up` on its default ports, whose port kills reach only … 8211 … set `JUNIPER_E2E_RECURRENCE_PORT` to a port `ss -ltnH` shows free … on both commands";
  - h1025 `:330-336`, the same;
  - O13 `:544-547`;
  - the PR draft.
- **Evidence.**
  - Stack `:105` reads `JUNIPER_E2E_RECURRENCE_PORT`, and `:600` calls `stop_port "${RECURRENCE_PORT}"`.
  - A failed `--up`'s teardown (`:572-576`) stops that port too, which is why "on both commands" is right.
  - `--up` starts nothing on it without `--with-recurrence` (`:556-560`).
- **Fix.** Change "on its default ports" to "on its default ports, the recurrence port aside". Change "its optional recurrence leg's 8211" to "its optional recurrence leg's port, 8211 unless `JUNIPER_E2E_RECURRENCE_PORT` names another". In O13, change "the trio's and `:8211`" to "the trio's and the recurrence port, `:8211` unless set otherwise".

### MINOR 3: "the one exception" is contradicted by the leg restart that the same item prescribes

- **Claim.** ledger `:15213-15217` and h1025 `:326-329`: "(the owner's `--down` and `--up` of the trio above are the one exception …), where … kill the pid they find".
- **Evidence.** The same item's Legs text (ledger `:15120-15147`, h1025 `:257-271`) runs the launcher with `CANOPY_VERIFY_RUN_DIR=…/e2e-legs-2026-10-10`, which is a guard directory. The launcher's `down` kills the pid it finds there (launcher `:136-154`: `kill "$PID"` … `rm -f "$PIDFILE"`). Round 13's wording introduced the contradiction. The rule does not otherwise leave a reader free to point another tool at a guard directory.
- **Fix.** "(the owner's `--down` and `--up` of the trio above, and a leg's `down` and `up` with `CANOPY_VERIFY_RUN_DIR` set to `e2e-legs-2026-10-10` as the Legs text gives, are the two exceptions; …)".

### MINOR 4: "fixed the swap case" overstates canopy#776 and differs from item 37 and O18

- **Claim.** h1025 `:409-410` and the PR draft `:16` say canopy#776 "has since fixed the swap case". Item 37 and O18 instead describe the change.
- **What canopy#776 changed.** `c7846b4e` and `3f0fb949` hold the same `dashboard_manager.py`, still unchanged at canopy `main` `86e831f8`.
  - The baseline now keeps `sidebar_type` (`:6684`, `:6695`).
  - Confirm re-stages whenever the dataset reads as changed (`:7010`). So an untouched Confirm after a swap now replaces the staged dataset, and all the dialog says is "Confirm re-stages this dataset before the restart." (`:6912`).
- **Why "fixed" is wrong.** F-CANOPY-019's own text (ledger `:4849-4854`) makes exactly that the P1 harm: "Nothing before the click warns that the staged change is about to be dropped." canopy#776 met §5.6.1 point 4's premise for the swap, and in doing so moved the swap into the finding's second arm.
- **Fix.**
  - h1025: "canopy#776 (2026-10-27) has since made an untouched Confirm after the swap re-stage the dataset shown on canopy `main`, which meets point 4's premise but drops the staged dataset with no word of it, as an edit does (item 37)".
  - PR draft: the same in brief.
  - Item 37's last sentence: "a re-stage, after an edit or a swap, is announced with no word that the staged dataset is dropped".

### MINOR 5: "ten days after its last write" is not the ageing rule; any read restarts it, and the copy itself is a read

- **Claim.** ledger `:15161-15164`, h1025 `:284-286` and the handoff `:112-115`.
- **The rule.** tmpfiles.d(5): age is judged by mtime, atime and ctime ("age-by field defaults to abcmABM"). `tmp.mount` mounts `/tmp` with `strictatime`, so every read updates atime.
- **The demo logs' times.** Both have atime 2026-10-10 (nothing has read them since). Their mtime and ctime are 2026-10-27 12:33:36Z (`:8058`) and 13:53:01Z (`:8059`). The cleanup timer runs daily (`OnUnitActiveSec=1d`).
- **So 2026-11-06 is right**, but the copy's own `cp` and `cmp -s` restart the ten days. h1025's reaper text (`:304-306`) already says "last read or written".
- **Fix.** "ten days after it was last read, written or changed (`tmpfiles.d(5)`; `/tmp` is mounted `strictatime`), here its last write; the copy's own read restarts the ten days".

### MINOR 6: "copy that out the same way first" names no destination

- **Claim.** ledger `:15164-15166`, h1025 `:286-287`.
- **Problem 1: overwriting.** "The same way" writes to `canopy-<port>.2026-10-10-stdout.log`, which would overwrite the 2026-10-10 copy with a restarted leg's own log.
- **Problem 2: a vanished source.** A demo log not written for ten days after its copy is deleted while the leg holds it open. A copy "after its `down`" then has no source.
- **Fix.** "…copy that out first, after its `down`, to `canopy-<port>.<its start date>-stdout.log`, never over the 2026-10-10 copy; if a leg's `/tmp` log is gone by its last stop, copy `/proc/<pid>/fd/1` before its `down`, as the data service's".

### MINOR 7 (since the freeze): canopy `main` is now `86e831f8`

- **Claim.** h1025 `:459-462` says canopy `main` is "`3f0fb949` since 2026-10-27 22:58:55Z"; the handoff `:116` says the same. The brief's `987ce3c1` is also out of date.
- **Evidence.** canopy#770 merged at 2026-10-28T20:56:51Z. It is three commits past `3f0fb949` (#767, #765, #770). They touch the workflows, `conf/requirements_ci.txt` (platformdirs) and `requirements.lock` (pydantic-settings 2.16.2). Dash and `src/` are unchanged.
- **Fix.** Append to h1025's Git state: "and `86e831f8` since 2026-10-28 20:56:51Z (canopy#767, #765 and #770: workflows, a CI floor and one lock pin; `src/` unchanged)". The handoff's banner should say the same.

### NITs

1. The PR draft's trio clause omits the `:8211` check, the recurrence port, the held-port step, the `/proc` copy and `cmp -s`. O13 carries all of them (probe `p07`). The ledger and h1025 word the procedure identically apart from h1025's "(O13; item 29's ledger text gives why)".
2. The record (`:14980-14982`) credits "the data service's deleted log before it" to Lane 16P-R13B's MAJOR 2 and NIT 3. Neither contains it; it came from the orchestrator's own re-derivation.
3. Lane 16P-R13B's NIT 3 also said the launcher writes a `canopy-<port>.sha` beside the guards. That is still unstated and unrecorded.
4. "Or a repository's `tmp/`" for the leg copies should name the primary checkout's `tmp/`, because `git worktree remove` deletes a worktree's.
5. The handoff's "The three-commit path needs no owner action" is mechanically true on this host: the token has the `repo` and `workflow` scopes, and no ruleset covers `fix/repo-tmp-dir-2026-10-26`. But the first commit that passes lets the armed auto-merge land #2360, so the handoff's own merge-approval line applies to that commit.
6. The handoff's Git state says `main` is `a9a2db52`; it is now `9b1f4db7`, and its CI/CD Pipeline passed.

## Round 13, finding by finding (item 1)

**Lane 16P-R13A:**
- MINOR 1: taken (but see my MINOR 3).
- MINOR 2: taken.
- MINOR 3: taken. Its premise still holds: `ci.yml` at `9b1f4db7` still pushes only on `main`/`develop` and sets no checkout `ref:`.
- MINOR 4: taken. The ledger's "`:79-81` → `:82-84`" and the docstring's "`:79-80` → `:82-83`" are both right: the four inserted lines sit between two identical blank lines, so git and difflib align them differently.
- MINORs 5, 6 and 8: taken.
- MINOR 7: taken outside the pass (Lane A's entry point; I did not re-derive it).
- NITs 1 to 3 and its notes for the record: taken.

**Lane 16P-R13B:**
- MAJOR 1: taken in part (my MAJOR 1 and MINOR 1).
- MAJOR 2: taken in part. The service legs' copy "now" was not taken, and the record gives a true reason: those logs are being written right now. The trio copy carries my MAJOR 3.
- MAJOR 3: taken, worded differently by place (my MINOR 4).
- MINOR 1: taken (my MINOR 3).
- MINOR 2: taken in part (my MINOR 2).
- MINORs 3 to 6: taken.
- MINOR 7: taken wrongly (my MAJOR 2).
- NITs 1, 2 and 6: taken. NIT 3: taken in part. NIT 4: recorded. NIT 5: placed in "Since the launch".

**New errors that round 13's corrections introduced:** my MAJOR 2, MAJOR 3 (carried over from the lane's own proposal), MINOR 3, MINOR 4 and MINOR 6.

## What I checked and found correct

- **Item 2: the merge.**
  - `git merge-tree --write-tree --name-only 96c54b9f 9b1f4db7` conflicts in exactly `ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`. CHANGELOG and the cheat sheet auto-merge, with one each of Added, Changed and Fixed.
  - The merge base is uniquely `ff6cc37d`. In diff3 form, the base side of the `ci.yml` and REFERENCE.md conflicts is empty; in `AGENTS.md` it is the 225 line.
  - Commit 1's files merge cleanly with `9b1f4db7`. The final `ci.yml` and REFERENCE.md equal the union resolution.
  - Every change block of both sides survives, including `main`'s three `upload-artifact` v7.0.2 pins (`p01`, `p02`). The unittest count goes 225, then 226, then 228, so 228 is still the right sum.
  - The wiring test fails at commit 1's merge ref and at the update-branch head, and passes at the final head. Without Phase 16 on `main`, no other required check differs between those heads. Commit 1's head is BEHIND, so it could not merge anyway.
  - createCommitOnBranch can express commits 1 and 3: three 100644 files each, `expectedHeadOid`, single parent.
- **Item 3: the logs.**
  - All seven guards still match their listeners. The guard directories hold only `.pid` files, and the reaper reads only `*.pid` (`:93-104`), so log copies placed there are inert to it.
  - No later step truncates or overwrites the dated copies, except as my MINOR 6 says.
  - The service legs have no other holder of their logs, and the launcher's `down` waits, so `cp` plus `cmp -s` after it is sufficient.
  - No `/etc` override replaces `q /tmp … 10d`.
- **Item 4: the trio's run directory and 8211.**
  - Setting the run directory per command is right (leg-swap `:41`, `:43`, `:54-60`).
  - `--down` with a non-default recurrence port still stops the trio's three listeners (`:599-602`). `--up` starts nothing on that port.
  - The primary checkout, `main` at `682e72fb`, has the stack, launcher, reaper and leg-swap tool identical to `f694a450`'s.
- **Item 5: canopy#776.** It merged at 00:44:30Z. Lines `:6684`, `:6695`, `:6880` and `:6912` hold. The canopy primary, `da08414f`, is two commits before canopy#776. Item 37's "disclosed but not named" and its edit account are both true.
- **Item 6: the handoff chain and `main`.**
  - All 13 handoff paths in the branch diff are named in h1025's lists and the PR draft's Files, and the seven round handoffs carry their banners.
  - `main` is 65 commits and 247 paths past `f694a450`, none of them shared with the branch.
  - The open PRs, #2360 (43 files) and #2271 (`settings.local.json`), share no path with the branch.
  - Round 13's archive counts hold: 21 + 8, three `o` and one `r12_o`.

## Housekeeping

- **Changed:** no repository file. Everything I wrote is under my scratch directory.
- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round14/lane16PR14B/`:
  - `p01_three_commit_files.py`
  - `p02_t3_keeps_both_sides.py`
  - `p03_gtmp_ids.py`
  - `p04_gtmp_count.py`
  - `p05_fd_holders.py`, which holds three G-TMP literal lines (`:2`, `:5`, `:51`)
  - `p06_union_listing.py`
  - `p07_trio_wording.py`

  None holds a home-path literal.
- **Leave out of any archive** (relative to that directory):
  - `c5/` (freeze extractions)
  - `mt/` (merge reconstructions, tree listings, about 24 MB of `*.bin` blob dumps, gh JSON)
  - `tools/` (#2360's checker, test and baseline)
  - `freeze/` (stack, launcher, reaper, leg-swap and push-tool copies)
  - `canopy/` (canopy extractions)
  - `__pycache__/`
  - every root-level `*.txt` and `*.md`

  Files with an email-address shape: `canopy/c7846b4e_stat.txt`, `canopy/gh_compare_3f0f_86e8.json.txt`, `gh_compare_f694_main.json.txt`, `mt/gh_2360_view.json.txt`, the `mt/` CHANGELOG, `ci.yml` and REFERENCE copies, the `mt/*.bin` dumps, and `tools/test_tmp_path_literal_check_96c5.py`.
- **Could not check:**
  - GitHub's live behaviour for the merge path (no writes). I modelled it with `git merge-file`; the conflicting hunks are well separated.
  - What the ruleset field `require_extra_approval_for_unattributed_changes: true` does. Fetching its documentation would have meant contacting an external site.
  - How long cascor takes to shut down (I sent no signal).
  - What listens on `:8211` (not a permitted port).
  - Future writes to the demo logs.
  - CodeQL itself.
- **Refused by the shell guard:** one command using process substitution with git (`<(git show …)`). I split it into plain commands.

---
