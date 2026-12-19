<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 11 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 6a098df8 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 10's pass and what came with it: the 44 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py, among them the removals under the owner's tmp/ retention ruling, the G-TMP step's figures and both merge orders, the TMPDIR bound of at most 75 characters, the leg restart's command, item 35's servers' TMPDIR, one reaper check everywhere and O13's costs; the pre-commit helper's docstring; round 10's 21 archived probes, eight edited by the CodeQL fixer and one by hand; the round-10 handoff, new with a SUPERSEDED banner; and what had happened since that freeze: the owner's tmp/ rulings carried out as signed commits on the eleven /tmp PRs, juniper-ml#2360 reported DIRTY, and the owner's merge approval. Both lanes stopped on a session limit and were resumed by a message that added one more fact: the owner's revised ruling that a counting script searches the repo with tmp/ excluded or tmp/ alone. Each report below is the lane's last text after that resumption. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md and lane16PR11{A,B}_phase16_port_brief.md.

Each lane header's "(not resumed)" is the extractor's label for a transcript that holds no later round's brief (util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py:153), not a statement that the lane was never resumed (added in round 12, Lane 16P-R12A's NIT 5).

## Lane 16P-R11A — replay and re-derivation of round 10's pass, records, probes and docstring change

*agent `af26cc152e945b352` · round 1 · last-assistant-text (not resumed) · 17522 chars*

All checks are complete. Here is my report.

VERDICT: SOUND-WITH-FIXES

Round 10's pass replays byte for byte. Its figures, quotes and source lines re-derive. All 21 probes rebuild, and the archive and triage counts are exact. There are five MINORs (one stale line pin, one off-path citation, one pass-count wording, one unrecorded gate run, and one owed action affected by #2360's DIRTY state) and five NITs. None changes a number, a disposition or an owed action's substance.

## Findings

### MINOR 1: the new "Who, and from what" pin maps a citation round 10 removed, and omits the ones it added
- **Claim** (ledger `:13499`): "`util/isolated_stack.bash` (`:557-576` → `:573-592`, `:599-602` → `:615-618`, `:608` → `:624`; `:115` rewritten)". The reaper's list is "(`:88` → `:110`, `:161` → `:196`; `:89` rewritten, …)".
- **Evidence:**
  - All seven listed moves are right (`p08_line_moves.py`: difflib over `f694a450` against #2360's head `8563b535`). Every cited line is indeed moved or rewritten.
  - But `:557-576` now appears only in the pin. Round 10 itself replaced it with `:556-560` and `:572-576` (ledger `:14938-14939`, h1025 `:248`), and the pin lists neither.
  - The pin also omits the stack's `:86-88` (→ `:93-95`) and `:378-380`, `:412`, `:521-522`, `:567-570`, `:604-607` (all +16).
  - It omits the reaper's `:113-117` (→ `:140-144`), whose `:113` #2360 rewrites (the loop now iterates `PROTECTED_ROOTS`).
  - #2360 also adds `$TMPDIR/juniper-e2e` as a legacy root when `TMPDIR` is set (its `:113-115`).
- **Fix:**
  - Replace "(`:88` → `:110`, `:161` → `:196`; `:89` rewritten, adding the checkout's `tmp/juniper-e2e` and the legacy `/tmp/juniper-e2e` to its roots)" with "(`:88` → `:110`, `:113-117` → `:140-144` with `:113` rewritten, `:161` → `:196`; `:89` rewritten, adding the checkout's `tmp/juniper-e2e`, the legacy `/tmp/juniper-e2e` and, when `TMPDIR` is set, `$TMPDIR/juniper-e2e` to its roots)".
  - Replace "(`:557-576` → `:573-592`, `:599-602` → `:615-618`, `:608` → `:624`; `:115` rewritten)" with "(`:86-88` → `:93-95`; `:115` rewritten; every cited line from `:368` on +16, among them `:556-560` → `:572-576`, `:572-576` → `:588-592`, `:599-602` → `:615-618` and `:608` → `:624`)".

### MINOR 2: `check_doc_links.py:437-438` is not on the hook's path
- **Claim:** h1025 `:80-82`, "the hook is given no paths and walks the whole tree (`pass_filenames: false`, `:285`; `juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`, `:437-438`)". The same citation is in the pre-commit helper's docstring `:26-27` and the pass docstring `:39-40` ("the checker's root search").
- **Evidence:**
  - The hook runs the CLI. `cli.py:91` sets `repo_root = (args.repo_root or Path.cwd())` and `cli.py:95` sets `search_paths = … if args.paths else [repo_root]`, then passes them explicitly. So `validate_directory`'s `if search_paths is None:` default (`check_doc_links.py:437-438`) is never reached from the hook.
  - The behaviour stated is right. On a clean extraction of `6a098df8` with the hook's arguments the check passes on 1,660 files. With a copy of a note planted under `tmp/` it scans 1,661 and fails with 6 broken links in the copy. With `--exclude tmp` it passes on 1,660 (`p13_linkcheck_control.py`).
- **Fix:** in h1025 and the helper's docstring, replace "`juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`, `:437-438`" with "`juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`; `check_doc_links.py:191`". The pass docstring is a record: note the correction in round 11's record.

### MINOR 3: "the seven round passes" and "the eight passes" are not the branch's passes
- **Claim:** h1025 `:95-96`, "123 of them in the seven round passes (115 inside their substitution strings, 8 in their docstrings), and at `0f552d03` 293 in 94 files, 177 in the eight passes (168 …, 9 …)". The same wording is in ledger `:14750-14751` and the pass docstring `:18-20`.
- **Evidence:** every figure re-derives with #2360's own checker (`p03`–`p05`):
  - **At `76d5f2c7`:** 222 lines in 84 files, all under `util/ad-hoc/`.
    - The branch then holds 18 round passes (Phase 16's 8 and the ten 2026-10-10 passes).
    - The 123 lines are in the seven pass files that hold any: Phase 16's rounds 4 to 8 (8, 15, 19, 27, 52) and the 2026-10-10 rounds 2 and 4 (1 each).
    - Phase 16's own passes hold 121.
  - **At `0f552d03`:** 293 in 94; 177 in eight of the 19 passes, split 168 and 9.
  - **At `6a098df8`:** 347 lines in 107 files. The passes hold 217 in nine of the 20: 206 inside substitution strings, 10 in docstrings, and 1 in a comment (round 10's pass `:137`), a class where a pragma would not break replay. Round 10's probes hold 14 lines in 12 files.
  - Recounting "on the final tree", as h1025 asks, cannot reproduce "seven" or "eight" from this description.
- **Fix** (h1025): "123 of them in seven of the round passes (Phase 16's rounds 4 to 8 and the 2026-10-10 passes of rounds 2 and 4; 115 inside their substitution strings, 8 in their docstrings), and at `0f552d03` 293 in 94 files, 177 in eight (the same and Phase 16's round 9; 168 inside their strings, 9 in their docstrings); at `6a098df8` 347 in 107, 217 in nine (206, 10, and 1 in a comment of round 10's pass)".
  - In ledger `:14750-14751`, replace "123 in seven passes" and "177 in eight passes" with "123 in seven of the round passes" and "177 in eight".

### MINOR 4: round 10's record omits its own pre-commit run and link check
- **Claim:** ledger `:14739-14743` ends "… twelve hold 14 G-TMP lines." Rounds 8's and 9's records (as corrected) state their skipped link check and its separate run. Round 10's does not, which is the same omission Lane 16P-R10A's MINOR 4 fixed for round 9.
- **Evidence:**
  - `tmp/phase16-round10/r10_precommit.txt` reads "Validate documentation links…Skipped", the SKIP form, without "(no files to check)".
  - `r10_linkcheck.txt` excludes the hook's directories plus `tmp`, with cross-repo skip, and passes on 1,660 files.
  - Its path list `r10_pr_paths.txt` holds the PR's 694 paths, identical to `git diff --name-only f694a450 6a098df8`.
  - I reproduce the 1,660 on a clean extraction.
- **Fix:** after "twelve hold 14 G-TMP lines." add "Its pre-commit run, over the PR's 694 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with its arguments and `--exclude tmp` passed on 1,660 files, as it does on a clean extraction of `6a098df8` (recorded in round 11, Lane 16P-R11A)."

### MINOR 5 (since the freeze): #2360 is DIRTY, so "after its `update-branch`" cannot happen as written
- **Claim** (h1025 `:100-102`): "#2360 must regenerate its baseline … on its own tree after its `update-branch` has brought these files in".
- **Evidence:**
  - `gh pr view 2360` reports `mergeStateStatus: DIRTY` and `mergeable: CONFLICTING`, head `8563b535`.
  - GitHub's `update-branch` cannot merge a conflicting branch. This is inferred; I made no write call.
  - The substance stands: the baseline must be regenerated once `main` with Phase 16's files is merged in.
- **Fix:** "… on its own tree once `main`, with these files, has been merged into it (by `update-branch`, or, while GitHub reports #2360 DIRTY, as it has since 2026-10-26, by a signed merge of `main` that resolves its conflict), or its whole-scope step …".

### NIT 1: the pass docstring has small inaccuracies
- `:25`: "a 76- or 77-character `TMPDIR`" should be 76 to 79 (`len + 32` exceeds 107 from 76, and `util.py:182` keeps the base below 80).
- `:17-18`: "`literal_lines` and `update_baseline` at `:188-212`". `literal_lines` is at `:125-133`.
- `:34`: "the leg's three logs". The logs are shared by two legs, `:8052` and `:8058` (or `:8053` and `:8059`).
- `:41`: "the archived G5 marker lines of round 8's `b_p03`/`b_p06` and round 9's `b_p01`". The tool's marker is fixed text; those literals are in the rewritten assignments (`p03:22`, `p06:17-18`, `p01:17`). Only `b_p04`'s hand-edit marker names its literal.
- The pass replays unchanged, so record these in round 11's record rather than editing it.

### NIT 2: two attribution tags were not updated
- Ledger `:14943-14944` and h1025 `:252-253` still end "(rounds 5 to 9, Lanes … 16P-R9B)". Round 10 edited that sentence: the O13 exception (Lane 16P-R10B's MINOR 2) and the `--up` pre-check (Lane 16P-R10A's NIT 3, Lane 16P-R10B's NIT 2). The parent's O13 already says "rounds 5 to 10".
- **Fix:** "(rounds 5 to 10, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B, 16P-R9B, 16P-R10A and 16P-R10B)".

### NIT 3: "the probe now refuses such a base" names no file
- Ledger `:14783-14785`. The probe exists only in the gitignored `tmp/phase16-round10/orch/af_unix_bound.py`, whose `:14-15` refuses `len(base) + 28 >= 108`. That is correct.
- **Fix:** add "(`tmp/phase16-round10/orch/af_unix_bound.py`, in this worktree's gitignored `tmp/`)" after "the probe".

### NIT 4 (the coordinator's new fact): the earlier grep/find ruling is quoted in the present tense
- **Where:** ledger `:14727-14729` and the round-10 handoff's banner `:10-11` ("pytest and grep/find counts do not").
- **Not false:** both record what was ruled when round 10 ran.
- **A reader would likely take it as current.** It is present tense, with no mark of revision. Both the parent `AGENTS.md` (`:147`) and `~/.claude/CLAUDE.md` (`:30-33`) now state the revised rule ("revised the same day").
- **No owed action depends on it.** The artifact's counting instructions are single-file `grep -c` (h1025 `:334`, parent `:562`, h1021 `:160`). Its recorded counts come from git trees, the archiver's walk of the lane directories (deliberately `tmp/` only), and the link checker with `--exclude tmp`.
- **Fix:** in both places, replace "pytest and grep/find counts do not," with "pytest does not, and grep/find counts did not until the owner revised that ruling the same day, after round 10's freeze (a counting script now searches the repo with `tmp/` excluded, or `tmp/` alone),".

### NIT 5: "from its worktree", now beside a juniper-ml-relative command
- Ledger `:14907-14908` and h1025 `:195-196` say "a restart before item 35 uses it, from its worktree". Round 10 added `bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash …`, which fails with "No such file" if run from the canopy worktree.
- **Fix:** "… before item 35 uses it, serving its worktree, with the commands below run from a juniper-ml checkout's root:".

## What I checked and found correct
- **Replay (item 1).**
  - With `0f552d03`'s 7 files, `--check` reports 44 substitutions (12, 18, 5, 2, 1, 4, 2) and writes nothing.
  - The run makes all 7 byte-identical to `6a098df8`.
  - Mutation controls hold: a missing last match and a doubled first match each exit 1 with every file unchanged, and no substitution's old string occurs in an earlier one's new text.
  - The "Not part of this pass" list is complete against all 35 changed paths.
  - The helper's change is docstring-only.
  - The round-10 handoff carries its SUPERSEDED banner.
- **Re-derivations (item 2), apart from the findings above:**
  - Against #2360's baseline, ten other files are over it (all ten touched by #2360), `tests/test_claude_agent_guard.py` is 20 against 23 (23 on `main` `ecc05079`), and #2360's three entries are absent. This is the same at `6a098df8`.
  - #2360's checker scope `:100-101`; its test `:503-506`; `main` strict (17 checks); baseline absent at `f694a450`.
  - **The `TMPDIR` bound**, measured in `JuniperCascor1` (Python 3.14.7) under a 60-character base, removed afterwards, with no `/tmp` write:
    - an `AF_UNIX` path binds at 107 bytes and fails at 108;
    - the forkserver address is `len(TMPDIR) + 32` at 60, 70 and 75, and at 75 it starts;
    - the cited lines in `connection.py`, `util.py` (`_SUN_PATH_MAX = 108`), `forkserver.py`, `tempfile.py` and `context.py:331-332` say what the text says.
  - **The leg launcher, README and restart helper:** every cited line of the launcher, README `:21-26` and `:111-113`, and `restart_leg_preserving_env.py` (replays the environment, writes no pid file).
  - **The legs and guards:** all 7 guards are single-line and match their listeners. The demo legs carry `http://127.0.0.1:9` and demo flag `1`; the service legs `:8101` and `0`.
  - **The stack, reaper and helpers:**
    - every cited line of the stack, the reaper, `ea_finish_cells.bash` and A1's `FORBIDDEN_PORTS` (`:63`) reads as cited;
    - the trio's canopy and data service are not reaper candidates, while the cascor and all four legs are (booleans only).
  - **The canopy verify worktrees:** `src/logs` links to `../logs`, `.gitignore:14` reads `logs/*` at both revisions, and the logs date from 2026-10-10 and are still written. The ledger's `:2638-2639` says what it is cited for.
  - **The hook and the gitleaks hook:** `.pre-commit-config.yaml:285` is `pass_filenames: false`. The gitleaks hook at `:312-326` runs v8.24.3's `gitleaks git --pre-commit --redact --staged --verbose` with `pass_filenames: false`.
  - **The G5 literals:** round 8's five scratch paths plus `p03`'s transcript and `p06`'s gitleaks binary (7 assignments); round 9's five scratch paths plus `p01`'s worktree root (6 assignments), and `p04` by hand (the parent `AGENTS.md`).
- **Probes (item 3).**
  - All 21 compile, and the prescreen is silent on them and on rounds 1 to 9's 307 (round 1 has 55: Lanes A, B and C).
  - Rebuilt from the lane sources under the archiver's header, 12 are unchanged and 8 match exactly after the fixer (10 `open()`, 1 `unused-local` rename).
  - `p09` differs only by its hand-edit header line and the commented `pass`.
- **Docstring change (item 4).** Both reasons for `git add -A` and the link-check reason match the behaviour:
  - pre-commit 4.5.1: `--files` uses the paths as given (filtered by `lexists`); only `--all-files` runs `git ls-files`;
  - the gitleaks hook scans the staged diff only;
  - the link checker walks the whole tree (subject to MINOR 2's citation).
- **Archive (item 5).**
  - 8,679 files: 21 archived (the same set as at the freeze), 0 copies left out, 8,658 excluded.
  - By content, 8,651 recognised copies and the 7 named downloads.
  - No file falls outside these. The non-`.py` files are lane `b`'s `f/` copies.
- **Shape (item 6).**
  - 100 tables and 692 rows in the 8 files; no added line over 512 characters (the longest is 476).
  - One GFM cell mismatch at ledger `:3584` (a `|` inside a code span). It is pre-existing on `main` (`f694a450`'s `:3571`), outside Phase 16.
- **Counts (item 7).** 86 / 64 / 1 / 2 / 19, with no open P0, 5 open P1 and 14 open P2.
- **Round 10's record.** Lane 16P-R10A's 3/6/8 and Lane 16P-R10B's 5/4/4 tallies, and the attributions, match the report archive.
- **Since the freeze.**
  - The rulings and retention rule in the parent `AGENTS.md` and `~/.claude/CLAUDE.md` agree with the artifact's removal conditions.
  - `8563b535`'s "at most 75" agrees with the artifact's bound.
  - #2360 adds `--exclude tmp` to juniper-ml's own hook, which only matters after it merges; Phase 16 lands first.
  - Neither the merge approval nor the unchanged servers falsifies anything.

## Housekeeping
- **Scripts.** All of these are in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round11/lane16PR11A/`:
  - `p01_pass_mutation.py`
  - `p02_shape.py`
  - `p03_gtmp_counts.py`
  - `p04_gtmp_pass_files.py`
  - `p05_gtmp_pass_classes.py`
  - `p06_af_unix_bound.py`
  - `p07_legs_env.py`
  - `p08_line_moves.py`
  - `p09_cited_lines.py` (heuristic; its output was unreliable and was replaced by a grep)
  - `p10_g5_literals.py`
  - `p11_rebuild_r10.py`
  - `p12_r10_archive_census.py`
  - `p13_linkcheck_control.py`
  - `p14_reaper_filter_bools.py`
- **Leave out of any archive (globs relative to the lane directory):**
  - Directories:
    - `replay/*` (0f552d03 copies)
    - `want/*` (6a098df8 copies)
    - `mut/*`, `mutA/*`, `mutB/*`, `mutC/*` (controls)
    - `tars/*` (git archives, about 322 MB)
    - `full6a/*` (a full-tree extraction)
    - `arch_p16/*` (328 extracted probes)
    - `rebuild_r10/*` (reconstructions; 9 of them match no blob)
    - `tools/*` (copies of the archiver, fixer and prescreen)
    - `dl2360/*` (gh downloads, saved as `.txt`)
  - Single `.py` copies at the lane root:
    - `pass_r10.py`
    - `triage_6a.py`
    - `precommit_helper_6a.py`
    - `check_doc_links_6a.py`
    - `doc_tools_cli_6a.py`
    - `restart_leg_preserving_env_6a.py`
    - `g5_rewrite_6a.py`
    - `archiver_6a.py`
    - `fixer_6a.py`
    - `prescreen_6a.py`
  - `gitleaks_v8.24.3_pre-commit-hooks.yaml.txt` is a download.
- **Outside my scratch:** `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/r11a` was created and removed by `p06`.
- **Read beyond the brief's list:** pre-commit 4.5.1's installed source, read-only, which item 4 needed.
- **Could not check:**
  - the PyPI juniper-doc-tools wheel the hook installs (only GitHub may be contacted);
  - cascor's own use of the forkserver (juniper-cascor is not an allowed source);
  - canopy's source writing nothing through `TMPDIR` (no tree-wide search is allowed);
  - the demo legs' cascor URL (only two variables are permitted);
  - whether `update-branch` would actually be refused for #2360 (no write calls).
- **Refused by the shell guard:**
  - a compound `mkdir … && cd … && git show` built with a shell variable;
  - an `awk` with a `|` after `printf`;
  - `sed -n` on a variable path.
  - Each was split or replaced with the Read tool.

---

## Lane 16P-R11B — adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step

*agent `a15483ef83ef6b445` · round 1 · last-assistant-text (not resumed) · 21664 chars*

VERDICT: SOUND-WITH-FIXES

Round 10's pass took every finding except the two its record names. I found no BLOCKER. Two corrections leave owed actions that a reader following them would carry out wrongly:

- **The new kill-rule exception is too broad.** As worded, it lets the owner stop or restart the trio with the pattern killers it lists, and those kill the legs.
- **Round 10's harvest-first condition reached only three of the removal steps.** A9, the `agile-napping-popcorn` removal and turing's trees still delete ignored work-arc files without it.

Both change owed actions, so §4 of the consensus procedure requires round 12.

Lines are at `6a098df8`. File names used below:
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **r10next**: `…/HANDOFF_2026-10-26_canopy-phase16-round10-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`; **stack**: `util/isolated_stack.bash`; **reaper**: `util/reap_pytest_orphans.bash`

## Findings

### MAJOR 1: the kill rule's new exception lets the owner's trio stop use killers that destroy the legs (a new error from R10B MINOR 2)

**Claims.** Three places carry the exception:
- ledger:14934-14936 and h1025:243-245: "run nothing that kills by pattern or by port, which no guard stops, except the owner's own stop or restart of the trio under O13: `util/kill_all_pythons.bash`, …".
- parent O13:531-534: "except the owner's own stop or restart of the trio under this question (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`, … `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, …)". Here the parenthesis now reads as the list of the owner's tools.

The PR draft:21 says instead "Nothing that kills by pattern or by port runs while the trio or a leg is up". That has no exception, so it contradicts O13's stop choice.

**Evidence.**
- `util/kill_all_pythons.bash:4` runs `ps aux | grep python` and then `sudo kill -9` on every match. Probe `p05` shows the four legs run JuniperCanopy1's `python`, so it kills them, along with any process item 35 starts.
- `e2e_f037_ab_premerge_leg.bash down` runs `fuser -k` on `:8052`, which is a leg.
- Only the stack's own `--down` and `--up` kill on the trio's ports alone (8051, 8211, 8202 and 8101; stack:599-602).
- O13 allows "a restart whose run directory is a fixed one under the experiment root" but does not exclude `e2e-legs-2026-10-10`. The stack's `--down` deletes `*.pid` in its run directory (stack:608), so using that directory would delete the legs' guard files.
- R10B's own reasoning covered only `--down` and `--up`; the wording it proposed exempts any tool.

**Fix.**
- **ledger and h1025.** Replace ", which no guard stops, except the owner's own stop or restart of the trio under O13:" with ", which no guard stops:". Then, before "; and point no stack tool's run directory", insert:
  > "; the one exception is the owner's own stop or restart of the trio under O13, and only by `util/isolated_stack.bash --down` and `--up` on its default ports, whose port kills reach the trio's ports alone (8051, 8211, 8202 and 8101, `:599-602`), with `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the experiment root, never `e2e-legs-2026-10-10` (`--down` deletes `*.pid` there, `:608`); never `util/kill_all_pythons.bash` (`sudo kill -9` on every `python`, `:4`, the legs among them) or `e2e_f037_ab_premerge_leg.bash down` (it kills the `:8052` leg)"
- **O13.** Move the exception after the parenthesis:
  > "…run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`, …, `util/ad-hoc/e2e_canopy_leg_restart.bash`), except the owner's own stop or restart of the trio under this question by the stack's `--down` and `--up` on its default ports alone, which kill only on the trio's ports (`util/isolated_stack.bash:599-602`), with a run directory of its own under the experiment root, never `e2e-legs-2026-10-10`"
- **PR draft:21.** Append: ", except the owner's stop or restart of the trio through the stack's own `--down`/`--up` on its default ports, which reach only the trio's ports (O13)."

### MAJOR 2: three removal steps still delete a work arc's ignored files without the copy-first condition round 10 added elsewhere

**Claims.**
- **parent A9:357-362.** "juniper-ml worktrees per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`; canopy worktrees by `git -C … worktree remove <path>` alone … Eligible now: canopy `…control--main--20260923-1423--3a6dea95`".
- **h1025:164-166.** `agile-napping-popcorn` "with `git worktree remove`".
- **h1021:119-121.** "the trees `~/.local/state/juniper/turing-e2/trees/juniper-canopy-item34` and `-f065` (copies; no `.git`), and the predecessor's `-f069` and `-f028`".

**Evidence.**
- canopy's `src/logs` is a tracked symlink to `../logs` at both `v0.5.0` and `25c5c887` (`git show`). So any leg served from a canopy tree logs into that tree's ignored `logs/`. The verify worktrees show it: `logs/system.log` is 8.4 MB and still being written.
- The juniper-ml procedure's Phase 4 (Step 9, `git worktree remove`, with `--force` on failure) copies nothing out first.
- The ledger's own rule says to harvest ignored `logs/` first (:2638-2639).
- The parent `Juniper/AGENTS.md` Retention bullet now says to "check a worktree's `tmp/` against this rule before removing the worktree".
- Round 10 applied the condition only to item 29's canopy worktrees, this worktree and `sequential-coalescing-boot`.

**Fix.**
- **A9.** After "**A9 (cleanup, gated on A6).**", insert:
  > " First copy each worktree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a non-temporary directory: `git worktree remove` deletes ignored files (the ledger's `:2638-2639`; the owner's ruling of 2026-10-26), a canopy leg served from a worktree's `src/` logs into its `logs/` (canopy's tracked `src/logs` links to `../logs`), and juniper-ml's procedure harvests nothing (its Phase 4). Then"
- **h1025:164.** After "what #2196 merged", insert: " and any work-arc file in its ignored `tmp/` or `logs/` is copied to a non-temporary directory (the owner's ruling of 2026-10-26)". I could not check the tree, but `git worktree remove` refuses a tree with staged changes, so also say what happens to its staged copies.
- **h1021:121.** After "`-f028`", insert:
  > ", each after its `logs/` (its legs' canopy logs; canopy's tracked `src/logs` links to `../logs`) is copied to a non-temporary directory, unless Phase 17's evidence already holds what it needs (the ledger's `:2638-2639`)"

### MINOR 1: this worktree's removal condition lists only part of what its `tmp/` holds, and the orchestrator's scripts are not archived

**Claim.** ledger:14945-14951 and h1025:170-175 describe the `tmp/` contents as "(each round's lane scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt` from round 8 on …)".

**Evidence.** I listed names only, no contents. The worktree's `tmp/` also holds:
- the orchestrator's own files: `phase16-round10/orch/`, with `gtmp_exposure.py`, `gtmp_whole_scope_vs_baseline.py`, `af_unix_bound.py` and the #2360 downloads, plus `r<N>_pass_diff.txt`, `r<N>_pr_paths.txt`, `r<N>_freeze_msg.txt`, `r10_linkcheck.txt` and `r9 gtmp_vs_branch.txt`;
- another, still-open work arc's files: `ceiling-test/` (the fixture behind #2360's convention doc §4.7 item 1 measurement), `tmp-rule-2360/` and `tmp-rulings-2026-10-26/` (which holds two scripts and `siblings/`).

Round 10's record rests on the three `orch/` scripts ("each re-derived by the orchestrator", "the socket-path bound measured", and the orchestrator's own `/tmp` write). They are not under `util/ad-hoc/`, which the Script placement rule requires, and none of the 694 paths is one of them.

**Fix.** Replace the parenthetical with:
> "(from round 8 on: each round's lane scratch, `blobs/`, archive-run, pre-commit, link-check, pass-diff and path-list outputs, and the orchestrator's own re-derivations, round 10's in `orch/`, which the rounds' records, briefs and archived probes cite or read, the archiver copying the lanes' `.py` probes only; and the `/tmp` directive's `ceiling-test/`, `tmp-rule-2360/` and `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26, still use)"

Also archive the three `orch/` scripts as `util/ad-hoc/2026-10-26_phase16_r10_orch_*.py`, and name them in round 10's record.

### MINOR 2: h1025's message to turing misstates h1021's item 9

**Claim.** h1025:135-136: "h1021's item 9 now removes `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2".

**Evidence.**
- Round 10 added a copy-first condition to h1021 item 9 (h1021:122-124), but this message was not updated.
- The rulings that ground that condition are in the parent `Juniper/AGENTS.md`. That file is unversioned and no other host sees it (juniper-ml `AGENTS.md`).

**Fix.** Read:
> "h1021's item 9 now removes `sequential-coalescing-boot` with `git worktree remove` alone, only after copying any work-arc file in its ignored `tmp/` or `logs/` to a non-temporary directory, and keeps its branch until O2; the owner's 2026-10-26 `tmp/` rulings (retention, and counting scripts that exclude `tmp/` or search only it) are in the Linux host's `Juniper/AGENTS.md`, which turing cannot see"

### MINOR 3: G-TMP's Order B names a mechanism that cannot run while #2360 is DIRTY

**Claim.** h1025:100-103: "#2360 must regenerate its baseline … on its own tree after its `update-branch` has brought these files in".

**Evidence.**
- `gh pr view 2360`: OPEN, `mergeStateStatus` DIRTY, `mergeable` CONFLICTING, head `8563b535`.
- The server-side `update-branch` refuses a conflicting branch.
- #2360 and `main` since `f694a450` share 8 paths: `AGENTS.md`, `CHANGELOG.md`, `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `.github/workflows/ci.yml`, the release-train runbook, `util/host_state_probe.bash` and `tests/test_host_state_probe.py`. None is this branch's.
- Running the regeneration in #2360's stale lane worktree would repeat the trap h1025 warns about for this worktree.

**Fix.** Read:
> "on a fresh checkout of its head once `main`, with these files, has been merged into it (GitHub reported it DIRTY on 2026-10-26; its conflict with `main`, in files this branch does not touch, must be resolved first), never in a worktree still at its older head"

Add "(the owner's order, 2026-10-26: #2360 merges last)". Add `mergeStateStatus` to the `gh pr view` fields.

### MINOR 4: the line pin maps a range the text no longer cites and omits most of the cited lines that #2360 moves

**Claim.** ledger:13496-13501 (also h1025:318-319): "`util/isolated_stack.bash` (`:557-576` → `:573-592`, `:599-602` → `:615-618`, `:608` → `:624`; `:115` rewritten)", and for the reaper "(`:88` → `:110`, `:161` → `:196`; `:89` rewritten …)".

**Evidence.**
- Round 10's own NIT 2/3 correction replaced `:557-576` with `:556-560` and `:572-576`. `:557-576` now appears only in the pin.
- Probe `p06` (difflib against #2360's head) gives these moves:

| file | cited lines | at #2360's head |
|---|---|---|
| stack | `:86-88` | `:93-95` |
| stack | `:116` | `:130` |
| stack | every cited line from `:361` on | +16 (`:379` → `:395`, `:521` → `:537`, `:556-560` → `:572-576`, `:572-576` → `:588-592`, `:604-607` → `:620-623`) |
| stack | part of `:355-360` (cited at h1025:256) | rewritten |
| reaper | `:103` | `:130` |
| reaper | `:113` (in `:113-117`, cited at ledger:14986) | rewritten |

**Fix.**
- Stack: replace the parenthetical with "(`:86-88` → `:93-95`, `:116` → `:130`, every cited line from `:361` on +16, among them `:379` → `:395`, `:521` → `:537`, `:556-560` → `:572-576`, `:599-602` → `:615-618` and `:608` → `:624`; `:115` and part of `:355-360` rewritten)".
- Reaper: read "(`:88` → `:110`, `:103` → `:130`, `:161` → `:196`; `:89` and `:113` rewritten, …)".

### MINOR 5: "stop it unless the drive needs it" names no means, and its citation does not give one

**Claim.** ledger:14920-14921 and h1025:210-211: "A demo leg starts its simulated training at launch (`:92-96`): stop it unless the drive needs it (the README's `:111-113`)".

**Evidence.**
- README:111-113 records that the runs were stopped, not how.
- The 2026-10-10 wrappers used `curl -s --max-time 10 -X POST "$URL/api/train/stop"` on the leg (`2026-10-10_pacer_demo_training_census_pair.bash:59`, `:65`; `…_demo_full_mode_cadence_pair.bash:82`).

**Fix.** Read:
> "unless the drive needs it, stop it with `curl -s --max-time 10 -X POST http://127.0.0.1:<port>/api/train/stop`, as the 2026-10-10 wrappers did (`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59`, `:65`)"

### NITs

1. **The `TMPDIR` bound's wording.** Only ledger:14901 and O13:513 say "it can write". Ledger item 35 (twice), h1025's Legs and item 35 (twice), A1 and the PR draft drop it. Add it in each. Also:
   - Python tries `TEMP` and `TMP` before `/tmp` (`tempfile.py:164-166`), so "skips a `TMPDIR` it cannot write and uses `/tmp`" is short.
   - A1 is not tied to a host. On macOS, `util.py:144`'s 92-byte limit moves the sockets from 64 characters, so add "on the Linux host".
2. **R10A NIT 8 was taken wrongly.** The over-long line moved and grew: h1025:267 is 176 characters. R10B MAJOR 4's insertion made h1025:31 182 characters.
3. **The owner's revised counting ruling (the coordinator's new fact).** Two places quote the earlier ruling: ledger:14727-14729 (round 10's record) and r10next:10-11.
   - Neither is false as a record of that time.
   - r10next's banner sits beside "The others stand", so a reader would take it for the current rule. Append: "(revised later that day: a counting script deliberately excludes `tmp/` or searches only `tmp/`, both only for a stated edge case)". Record the revision in round 11's record.
   - No count or sweep the artifact prescribes conflicts with the new rule; the list is under "What I checked and found correct".
4. **r10next's banner endorses stale owner questions.** "The others stand" also covers its O13 question's unsourced "a snapshot resumes it without its metrics history" (:101-103) and the old "keep the worktree until the last round's archive" (:116-117). Add: "its O13 question and worktree-removal condition are superseded by the parent's O13 and item 29 (round 10)".
5. **The restart abandons the old stdout logs.** It leaves each leg's 2026-10-10 stdout log in `/tmp/juniper-e2e/canopy-<port>.log` (16.5 MB each for the service legs) to `/tmp`'s ten-day aging. The `up` truncates the new guard-directory log on every `up` (launcher `>"$LOG"`). The ruling allows log copies in `tmp/`; say whether to copy them first.
6. **`ea_finish_cells.bash` logs to `/tmp` by its own usage line.** The artifact names it as a caller to run one cell per invocation, but its usage line (`:16`) sends output to `/tmp/ea_finish.log`. Note it.
7. **The PR draft's reaper check** lacks "which runs one pass per invocation".
8. **R10B MAJOR 3's last fix** ("tell #2360's author") was carried out after the freeze, as `8563b535`. Round 11's record owes that line.
9. **Two G-TMP wording details.**
   - Order A's "check that its diff only adds this branch's files" may also show entries lowered for files `main` cleaned. That is harmless, so say so.
   - Order B leaves #2360's convention doc §4.6 figures ("314 files and 452 lines") stale.

## Round 10, finding by finding

- **Taken:**
  - R10A: MAJORs 1-3, MINORs 1-6, NITs 2-7.
  - R10B: MAJORs 1-5, MINORs 1-4, NITs 1-4.
- **Merged forms:** R10A MAJOR 2 with R10B MAJOR 2; R10A MAJOR 3 with R10B MAJOR 1; R10A MINOR 2 in R10B MAJOR 3's bound; R10B MINOR 1(d) in R10A MINOR 3's form; R10A NIT 3 in R10B NIT 2's form. Each re-derives.
- **Not taken, as the record says:** R10A NIT 1, and R10B's "177 inside". The split is 168 inside and 9 in docstrings, confirmed below.
- **Taken wrongly:** R10A NIT 8 (NIT 2 above).
- **New errors introduced by the corrections:**
  - the kill exception (MAJOR 1);
  - the pin's stale range (MINOR 4);
  - the turing message, which was not updated (MINOR 2).
- **Left:** A9, `agile-napping-popcorn` and turing's trees (MAJOR 2).

## What I checked and found correct

- **The guards and the legs.**
  - All seven guards equal their listeners; each guard file is 8 bytes, one line.
  - The legs' ppid is 13362, and their start times match README:110 (`:8052` at 11:01:47Z; the others at 11:06:57Z to 11:07:09Z).
  - The service legs read DEMO_MODE 0 and data URL `:8101`; the demo legs read 1 and `:9`.
  - The trio's data and canopy are not reaper candidates; its cascor and the four legs are.
- **The leg restart.** I traced it through the launcher (`:53`, `:58`, `:64-70`, `:77-78`, `:90`, `:97`, `:107-114`, `:136-154`).
  - It reproduces each leg's recorded settings (README:21-26).
  - The control-stream origin defaults to the leg's own port, which matches README:45.
  - #2360's launcher keeps `CANOPY_VERIFY_RUN_DIR`'s precedence (`:62`).
  - canopy's `RotatingFileHandler` appends (logger:257), so a restart does not truncate the worktrees' `logs/`.
- **The verify worktrees** hold no ignored work-arc file besides `logs/{system,training,ui}.log`. Everything else is `__pycache__/`.
- **The `TMPDIR` bound.** It holds for Linux:
  - A socket path binds up to 107 characters, and the forkserver's path is `len(TMPDIR)+32`; the stdlib reads `util.py:138-139`, `:179-183` and `:195`, `connection.py:82-83`, and `forkserver.py:165-167`.
  - juniper-data's service code uses no `multiprocessing` (GitHub code search). canopy's legs need only an existing directory.
  - The cascor log under `/tmp/juniper-e2e` is now 507,858,209 bytes. `.venv-data` holds 0 files, and `data/` is absent.
- **G-TMP.**

  | freeze | literal lines | files | in the round passes | inside their strings | in their docstrings |
  |---|---|---|---|---|---|
  | `76d5f2c7` | 222 | 84 | 123 (seven passes) | 115 | 8 |
  | `0f552d03` | 293 | 94 | 177 (eight passes) | 168 | 9 |
  | `6a098df8` | 347 | 107 | 217 (nine passes) | 207 | 10 |

  - Round 10 adds 54 lines in 13 files: its pass 40 (39 and 1), and 12 of its 21 probes, 14 lines.
  - The whole scope against #2360's baseline: 10 files over, `tests/test_claude_agent_guard.py` 20 against 23 (23 also on `main` `ecc05079`), and 3 entries absent.
  - The step is right in both orders. `update_baseline` writes `render_baseline(counts)`, and only `test_tmp_path_literal_check.py:503-506` and `:508-511` read the checkout; both pass after a regeneration. No test pins a total.
- **`main` and the open PRs.**
  - `main` is at `ecc05079`: 41 commits and 144 files since `f694a450`. None is shared with the branch or cited by it.
  - #2360 (43 files) shares no path with the branch. canopy#774 (OPEN) touches no cited canopy path.
- **The branch's paths.** There are 694 (686 added, 8 modified). h1025's Supersedes line, recipe and Changed list, and the PR draft's Files, match them. The INDEX and the parent's Lane A pointers agree with h1025 and h1021.
- **The revised counting ruling.** Every count or sweep the artifact prescribes already chooses its scope explicitly, so none conflicts:
  - G-TMP and G5 by their scope directories over tracked files;
  - the link check by `--exclude tmp`;
  - the archiver and the excluded-by-content helper by a `tmp/`-only path;
  - the scans by path lists;
  - the verification greps by named files.

## Housekeeping

- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round11/lane16PR11B/probes/`: `p01_path_overlap.py`, `p02_changed_census.py`, `p03_gtmp_figures.py`, `p04_sets_and_counts.py`, `p05_live_guards.py`, `p06_line_pin_map.py`, `p07_own_probe_gates.py`. None holds a G-TMP literal, a home-path literal, an email shape or a key marker (`p07`).
- **Leave out of any archive** (all under `…/lane16PR11B/`):
  - `f/`: extractions, among them the `.py` copies `pass10.py`, `restart_leg_preserving_env.py` and `allow_arm_drive.py`;
  - `dl2360/`: `gh api` downloads of #2360's and `main`'s files, kept as `.txt`;
  - the `*.tar` files;
  - every root-level `*.txt`, `*.md`, `*.json` and `*.tsv`. `gh_ecc05079.json` holds an email address (a commit's co-author trailer).
- **Read beyond the listed sources:**
  - names only of this worktree's `tmp/`, `tmp/phase16-round8/`, `tmp/phase16-round9/`, `tmp/ceiling-test/`, `tmp/tmp-rule-2360/` and `tmp/tmp-rulings-2026-10-26/`, for item 29's inventory;
  - `/proc/stat`'s btime, for start times;
  - `gh api` GETs: compare, commits, #2360's files, patches and contents, a code search of juniper-data, and canopy#774.
- **Could not check:**
  - the legs' environment beyond the two permitted variables, so "and no others" rests on the README;
  - whether A9's worktrees, `agile-napping-popcorn` or turing's trees hold `logs/` or `tmp/` (not permitted sources, or another host);
  - which of the 8 shared paths actually conflict in #2360;
  - the AF_UNIX bind limit, which I did not re-measure (it is read from the stdlib and prior measurements);
  - the replay of round 10's pass, which is left to Lane A.
- **Refused by the shell guard:**
  - a `for` loop running `sed` on a variable;
  - one command with three `gh api` downloads through `$D`.

  I split both into plain commands.

---
