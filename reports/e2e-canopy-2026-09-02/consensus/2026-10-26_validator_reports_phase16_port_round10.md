<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 10 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 0f552d03 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 9's pass and what came with it: the 33 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py, among them round 8's unrecorded actions, the leg restart's launch settings, what ends the /tmp writes, the reaper check in the run's environment, the landing's G-TMP step and O13's choices; the probe archiver's and the pre-commit helper's docstrings; round 9's 21 archived probes, two edited by the CodeQL fixer, six rewritten for gate G5 by its tool and one by hand; and what had happened since that freeze: two signed commits on juniper-ml#2360, the SessionStart hook's git ceiling, and the owner's rulings on tmp/ and merge approval for Phase 16's PR, given in the session that launched the round. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR10_common_brief.md and lane16PR10{A,B}_phase16_port_brief.md.

## Lane 16P-R10A — replay and re-derivation of round 9's pass, records, probes and docstring changes

*agent `a2cc4a8329d8bd67c` · round 1 · last-assistant-text (not resumed) · 18463 chars*

VERDICT: SOUND-WITH-FIXES

Round 9's pass replays byte for byte, and almost every figure, line citation and count it adds re-derives. All 21 round-9 probes rebuild, the archive figures hold, and the triage reads 86 / 64 / 1 / 2 / 19 with 5 open P1 and 14 open P2. Three findings change a number or an owed action: a wrong G-TMP count, a G-TMP baseline step that would fail or loosen the gate, and a worktree removal that the owner's `tmp/` ruling now forbids. There is no BLOCKER.

**Names.** Lines are at `0f552d03`; code is at `f694a450` unless I say otherwise.
- `EVIDENCE.md` = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- `items-35-37-next.md` = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- `canopy-consolidated.md` = `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- `round8-next.md` = `…/HANDOFF_2026-10-26_canopy-phase16-round8-next.md`
- `phase16_pr_body_draft.md` and `probe_archive_runs.md` are under `reports/e2e-canopy-2026-09-02/`
- The pass is `util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py`
- The checker is `util/tmp_path_literal_check.py` at #2360's head `e331326e`; it is byte-identical at `3286ad6a`.

## Findings

### MAJOR 1: the G-TMP split is wrong; 123 is the total in the passes, not the count inside their strings
- **Claim** (`items-35-37-next.md:89-91`): "222 such lines in 84 files under `util/ad-hoc/`, 123 of them inside the round passes' substitution strings, and each round's probes add more."
- **Evidence.** I ran #2360's own checker against `76d5f2c7`, swapping only its `tracked()` for the freeze's `ls-tree` (`p02_gtmp_count.py`, `p03_pass_literal_split.py`).
  - 222 lines in 84 files is right.
  - The seven round passes hold 123 literal lines: Phase 12's rounds 2 and 4 hold 1 each, and Phase 16's rounds 4 to 8 hold 8, 15, 19, 27 and 52.
  - Only 115 of those 123 are inside the substitution strings. The other 8 are in the passes' docstrings (round 4 at `:20`, round 6 at `:18` and `:20`, round 7 at `:21`, round 8 at `:17`, `:19`, `:20` and `:30`), where a pragma could be added without breaking a replay.
  - At `0f552d03` the exposure is 293 lines in 94 files, all under `util/ad-hoc/`. The eight passes hold 177 of them, 168 inside their strings. Round 9 added 71 lines: 54 in its pass and 17 in nine of its probes. So the passes, not the probes, are most of the growth.
- **Fix:** "222 such lines in 84 files under `util/ad-hoc/`, 123 of them in the seven round passes (115 inside their substitution strings, 8 in their docstrings); at `0f552d03`, 293 in 94 files, 177 in the eight passes (168 and 9), and each round's pass and probes add more."

### MAJOR 2: running `--update-baseline` in this worktree would fail four of `main`'s files and loosen ten
- **Claim** (`items-35-37-next.md:96-97`): "(a file #2360 adds, so rebuild it from `origin/main` as for any shared file, then rerun `--update-baseline`)".
- **Evidence.**
  - `update_baseline()` rewrites every entry from the checkout it scans (`tmp_path_literal_check.py:188-199`). This worktree's non-branch files are `f694a450`'s, so the rerun overwrites whatever was rebuilt from `origin/main`.
  - My whole-scope check of `0f552d03` against #2360's baseline lists 10 non-branch files over it, which the rerun would raise to their old counts:
    - `util/isolated_stack.bash` (4 against 0) and `util/reap_pytest_orphans.bash` (2 against 0);
    - `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (3 against 1);
    - `util/experiment_stack.bash`, `util/headless_signing_preflight.bash`, `util/host_state_probe.bash` and `util/ad-hoc/watch_fable5_availability.bash`;
    - three tests.
  - It also lists 4 files under the baseline, which the rerun would lower or drop:
    - `tests/test_claude_agent_guard.py` holds 23 lines at #2360's head and 20 here. #2360 is 3 commits ahead of `main` (`a829804b`) and 0 behind, and does not touch this file, so 23 is `main`'s count.
    - #2360's three new `util/ad-hoc/2026-10-26_*` files, which do not exist at `f694a450`.
  - After `update-branch` those four fail, and the ten pass silently with looser allowances.
- **Fix:** "(a file #2360 adds: start from `origin/main`'s copy and add one entry for each of this branch's files that holds such lines, with the count #2360's checker gives it, in the form its `render_baseline` writes; never run `--update-baseline` in this worktree, whose other files are `f694a450`'s: it would raise ten files #2360 cleaned back to their old counts, lower `tests/test_claude_agent_guard.py` from 23 to 20 and drop #2360's three `util/ad-hoc/2026-10-26_*` entries, which then fail after `update-branch`)".

### MAJOR 3: removing this worktree deletes `tmp/` contrary to the owner's 2026-10-26 ruling
- **Claims:**
  - `EVIDENCE.md:14846`: "…`distributed-giggling-clarke`, after the merge, with `git worktree remove` alone".
  - `items-35-37-next.md:154-155`: "after the merge and after the last round's probes are archived (its gitignored `tmp/` holds the lanes' scratch from round 8 on, and `git worktree remove` deletes it)".
- **Evidence.**
  - `tmp/phase16-round8/` and `tmp/phase16-round9/` hold much that the archiver never takes, because it takes `.py` only (`archiver:107`):
    - the blob listings;
    - `r8_archive_*.txt` and `r9_archive_*.txt`, and `r8_precommit.txt` and `r9_precommit.txt`;
    - the lanes' non-`.py` outputs, including round 8's bash control.
  - The ruling keeps a work arc's `tmp/` files until they are no longer needed by any arc or for reference, and until what is needed has been archived somewhere non-temporary.
- **Fix:**
  - In `EVIDENCE.md:14846`: "…`distributed-giggling-clarke`, after the merge and only once its gitignored `tmp/` (the lanes' scratch, blob listings and run outputs from round 8 on, which `git worktree remove` deletes) is no longer needed by this or any other work arc or for reference, and what is still needed of it has been archived in a non-temporary directory (the owner's ruling of 2026-10-26), with `git worktree remove` alone,".
  - In `items-35-37-next.md:154-155`, the same condition, adding "archiving the `.py` probes alone does not meet it".

### MINOR 1: G-TMP's scope is understated, and #2360 can merge between the push and `update-branch`
- **Claim** (`items-35-37-next.md:87-88`): "a tracked `.py`, `.bash` or `.yml` file under `util/`, `scripts/`, `tests/`, `conf/` or `.claude/`".
- **Evidence.** The checker's scope is wider (`:100-101`). It covers `.sh`, `.yaml`, `.toml`, `.service` and `.timer` as well, and the six sub-package directories.
- **Fix:**
  - Replace the scope with "a tracked `.bash`, `.sh`, `.py`, `.yml`, `.yaml`, `.toml`, `.service` or `.timer` file under `util/`, `scripts/`, `tests/`, `conf/`, `.claude/` or one of the six sub-package directories".
  - Change "Before the push, read its state" to "Before the push, and again before `update-branch`, read its state".

### MINOR 2: the `TMPDIR` condition is incomplete, and missing where it applies
- **Claim:** "whose `TMPDIR` is outside `/tmp` and under 80 characters" (`EVIDENCE.md:14819`, `canopy-consolidated.md:511-512`, and `phase16_pr_body_draft.md:20` in its own form).
- **Evidence.**
  - The 80 is correct. Python 3.14's `multiprocessing/util.py:179-183` keeps the user's directory only while `len(gettempdir()) + 28 < 108`; JuniperCanopy1's 3.13.13 has the same test.
  - `tempfile`, however, falls back to `/tmp` when `TMPDIR` names a missing or unwritable directory (`tempfile.py:174`, `:220-221`).
  - The leg restart in `items-35-37-next.md:180-183` says only "with the environment it was launched with" and states no `TMPDIR` condition.
  - Item 35's own cascor and new services carry none either (`EVIDENCE.md:14863-14879` and `:14907-14911`; `items-35-37-next.md:243-244` and `:251-256`). Yet Python 3.14 defaults to forkserver (`multiprocessing/context.py:332`), and the live cascor 2857489 has a forkserver child (`p09_proc_bools.py`).
- **Fix:**
  - Read "whose `TMPDIR` names an existing, writable directory outside `/tmp`, under 80 characters".
  - In `items-35-37-next.md:181` and `EVIDENCE.md:14825`, append ", but with `TMPDIR` so set," after "the environment it was launched with".
  - Add the same clause to both "Start every new leg or service…" sentences.

### MINOR 3: the reaper check asks for PROTECT lines the dry run cannot print
- **Claim** (`EVIDENCE.md:14834-14836`, `items-35-37-next.md:207-208`): "PROTECT for every Juniper server then up whose command line the filter matches (`:161`), the trio's cascor, each leg and each process item 35 has started".
- **Evidence.** The trio's data and canopy are not reaper candidates at all; only the cascor and the four legs are (`p09_proc_bools.py`). The stack starts a data service and canopy as bare `python` (`util/isolated_stack.bash:379`, `:521`), so item 35's will print nothing. `canopy-consolidated.md` O13 and `phase16_pr_body_draft.md:19` already use the right form ("every matching Juniper server, item 35's included").
- **Fix:** "…the filter matches (`:161`): the trio's cascor, each leg and each of item 35's processes that it matches (one started as a bare `python`, as the stack starts its data service and canopy, `:379`, `:521`, is no candidate and prints nothing), and WOULD REAP for none of them".

### MINOR 4: round 9's own record repeats the omission it fixed for round 8
- **Evidence.**
  - `tmp/phase16-round9/r9_precommit.txt:21` reads "Validate documentation links….Skipped".
  - Round 9's record in `EVIDENCE.md` (`:14660-14709`) does not say so.
  - No output of a separate link-check run exists in `tmp/phase16-round9/`.
  - I ran the hook's own installed checker (0.1.2, byte-identical to the in-repo copy) with its arguments on a clean extraction of `0f552d03`: "All links valid across 1655 files".
- **Fix:** after `EVIDENCE.md:14674`, add "Its pre-commit run skipped the link check too (`SKIP=juniper-check-doc-links`), and no separate run is recorded; the hook's checker with its arguments passes on a clean extraction of `0f552d03` (1,655 files; round 10, Lane 16P-R10A)."

### MINOR 5: "repeat it before each pass" cannot be done for its own example
- **Evidence.** `util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52` reaps before every cell in one unattended loop, so nothing can run between passes. Its `:35-36` accepts cells as arguments.
- **Fix** (`EVIDENCE.md:14836-14837`, `items-35-37-next.md:209-210`): "…reaps more than once: `util/ad-hoc/2026-08-10_ea_finish_cells.bash` reaps before every cell in one unattended loop (`:50-52`), so run it one cell per invocation (`:35-36`), with the check before each".

### MINOR 6: the G5 records say every rewritten literal was a scratch path; four were not
- **Claims:** `EVIDENCE.md:14213-14215`, `:14620`, `:14672-14673`, and `probe_archive_runs.md:134-135` and `:153`.
- **Evidence.**
  - Round 8's lane `b`: p03's literal is the turing transcript path, and p06 holds pre-commit's gitleaks binary path beside its scratch path.
  - Round 9's lane `b`: p01's literal is this worktree's root, and p04's is the parent `Juniper/AGENTS.md`.
  - The counts (7 and 6 assignments, plus one by hand) all hold.
- **Fix:** "…their scratch paths in five of each, and other home-directory paths in round 8's `p03` and `p06` and round 9's `p01`; a seventh round-9 probe, `p04`, whose literal (the parent `Juniper/AGENTS.md`) is in a chained call…". Make the same change in each place.

### NITs
1. **The pass docstring.**
   - Its re-derived list gives `e2e_canopy_leg_restart.bash`'s `:36`, `:38` and `:50-52`, but the pass writes `:36` and `:50-70` (both are correct).
   - The list leaves out `:567-570`, `:113-117`, `:161`, `:88-89` and `:64`.
   - Its "Not part of this pass" list is complete against the 36 changed paths except for the pass file itself, which round 8's docstring also left out.
2. **"walks the directory tree, not the paths it is given"** (`items-35-37-next.md:79`, helper `:25-26`). The hook is given no paths (`.pre-commit-config.yaml:285`, `pass_filenames: false`); it scans from the repository root (`check_doc_links.py:437-438`). Say "is given no paths and walks the whole tree".
3. **`:557-576` starts mid-comment.** The `:8211` pre-check runs only with `--with-recurrence` (`:556-560`). Cite `:556-576`, and say "it pre-checks only `:8211`, and only with `--with-recurrence`".
4. **"run it from a venv there, whose command line the reaper protects (`:113-117`)"** (`EVIDENCE.md:14878`). That protection applies only if the venv's python is invoked by its absolute path. A bare `python` is not a `:161` candidate at all.
5. **`items-35-37-next.md:138` cites the parent's A9 for "never through a cleanup procedure".** But `canopy-consolidated.md:355` prescribes the juniper-ml procedure for juniper-ml worktrees. Write "(for canopy's, the parent's A9)".
6. **The `round8-next.md:9-10` banner says its owner questions are overtaken.** Its O13 question's restart-or-leave options live on in the parent's O13 choices.
7. **"reversible" for r9_b_p04 holds only by hand.** The tool's `--reverse` leaves it unchanged (`phase16_pr_body_draft.md:45`, `items-35-37-next.md:62`).
8. **`items-35-37-next.md:234-236` is re-wrapped:** one 157-character line, then a short one.

## What I checked and found correct
- **The replay.** `--check` printed "all 33 substitutions match once, in order" (10/13/1/2/1/1/2/3). The applied pass gives 8 files that `diff -r` finds identical to `0f552d03`'s copies. The docstring's matching rule and `--check` behaviour match the code.
- **The launcher.**
  - `:64`, `:67-70`, `:77-78`, `:97`, `:109`, `:113`, `:114` and `:122-127` all say what the pass cites.
  - The legs README's `:25-26` agrees.
  - In the legs' environment, `:8058` and `:8059` have DEMO_MODE=1 and data URL `http://127.0.0.1:9`, and `:8052` and `:8053` have 0 and `:8101`.
  - JuniperCanopy1 still has dash 4.2.0.
- **The stack, the leg tools and the reaper.**
  - Stack: `:378`, `:380`, `:412`, `:522`, `:567-570`, `:599-602` and `:608`.
  - Leg tools: `e2e_canopy_leg_restart.bash` `:36` and `:50-70`; the pid-file kills in `cascor_leg_swap.bash` (`:41-43`) and `e2e_f039_relaunch_canopy.bash` (`:37`, `:60-71`); `e2e_f037_ab_premerge_leg.bash` `:27` and `:84`.
  - A1's example: `:42` and `:49-50`; `:62` is a comment.
  - Reaper: `:88`, `:89`, `:113-117` and `:161`; its dry run prints no roots.
  - `restart_leg_preserving_env.py` writes no pid file.
- **The link check.**
  - `check_doc_links.py:191` uses `rglob`.
  - `.pre-commit-config.yaml:264-284` holds the hook's arguments.
  - 1,651 equals `76d5f2c7`'s tracked doc files (1,460 `.md` and 191 `.txt`).
  - `round8-next.md`'s run did skip the hook.
- **pre-commit's behaviour (4.5.1).** `--files` returns the paths as given, and only `--all-files` reads `git ls-files`. This confirms the helper's new reason for `git add -A`.
- **The archiver's docstring.** Rounds 1 and 7 ran in `/tmp` scratchpads and round 8 in `tmp/phase16-round8`. `/tmp` is tmpfs.
- **Freeze times.** The guards were written at 19:26:55Z, after `33d3605e` (10:34Z) and before `76d5f2c7` (20:51Z).
- **The servers.** All 7 guards match their listeners. The cascor log is 506,937,573 bytes. `juniper-data.log` is absent. `.venv-data` holds 0 files. The data service's working directory is `/tmp/juniper-e2e`.
- **The counts.** There are five helpers. 83 G5-rewritten probes = 70 + 6 (7 assignments) + 6 (6 assignments) + 1 by hand. h1021 is right that F-CANOPY-074 is next.
- **The probes.**
  - All 307 compile, and the prescreen reports 0 alerts on 286 and on 21.
  - No file is over the G5 baseline.
  - All 21 round-9 probes rebuild under the archiver's header. The only differences are the fixer's edits in a_p02 and a_p08, which their header lines record, and the six G5 rewrites, which `reverse()` undoes exactly.
  - Undoing p04's hand edit as its marker describes rebuilds its source exactly.
  - Round 8's 28 also rebuild, with only p08's fixer edit as a difference.
  - No probe holds a whole key marker or an email address.
- **The archive.**
  - Round 9's archive classifies 2,224 files: 21 archived, 0 copies, 2,203 excluded, 0 refused.
  - Of the 2,203 excluded, 2,202 are recognised by the listings, and all 2,112 recognised ids exist as juniper-ml blobs.
  - The 1 unrecognised file is the pre-fixer reconstruction of round 8's p08.
  - Every round-9 finding is mapped in the record.
- **Shape.** No table row in Phase 16 is off its header (one row at `EVIDENCE.md:3584`, old content, is off only under GFM pipe-splitting). No added line is over 512 characters; the longest is 507. Code fences balance.

## Housekeeping
All paths below are under `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round10/lane16PR10A/`. Every file I wrote is there; I changed no repository file and no ref, wrote nothing in `/tmp`, and contacted no service.

**Scripts (my probes):**
- `p01_legs_two_vars.py`
- `p02_gtmp_count.py`
- `p03_pass_literal_split.py`
- `p04_rebuild_r9.py`
- `p05_compile_prescreen_g5.py`
- `p06_g5_marker_census.py`
- `p07_r9_archive_census.py`
- `p08_shape.py`
- `p09_proc_bools.py`
- `p10_rebuild_r8.py` (made from p04 with `sed`; its docstring still says round 9)

**Leave out of any archive** (extractions and copies, not probes):
- `replay/`, `frozen0f/`, `src_f694/`, `tree76/`, `tree0f/`, `arch0f/`, `arch_all/` and `full0f/`.
- `dl_pr2360/`: #2360's files downloaded with `gh api`, plus `head_files/`. Its `.py` files are in no listing, so they must be excluded.
- `__pycache__/` and `dl_pr2360/__pycache__/`.
- The `*.tar` files.
- Copies of repo files: `pass8.py`, `pass9.py`, `archiver_0f.py`, `rewrite_0f.py`, `fixer_0f.py`, `prescreen_0f.py`, `triage_0f.py`, `g5check_0f.py` and `precommit_helper_0f.py`.

**Could not check:**
- The `:8058` and `:8059` cascor URL (not one of the two variables I may read).
- That the data service writes through a deleted file descriptor (`/proc/<pid>/fd` is not allowed).
- The canopy listings against canopy itself (`ls-tree` is not allowed there).
- Whether round 9's orchestrator ran the link check separately (nothing recorded).
- The "2/68/2" figure, which the artifact itself marks unverified.

**Refused by the shell guard:**
- A `find` driven by a shell variable.
- A `sed -n` whose range came from a computed `grep`.

Both were re-run with literal paths.

---

## Lane 16P-R10B — adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13

*agent `ad1327b1ddb9040e1` · round 1 · last-assistant-text (not resumed) · 30075 chars*

VERDICT: SOUND-WITH-FIXES

Round 9's pass replays byte for byte from `76d5f2c7` (33 substitutions, 10/13/1/2/1/1/2/3), a second run refuses, and every round-9 finding was taken except the one its record names. Five corrections, or facts that arrived after the freeze, still change owed actions or a number: the worktree removals, the G-TMP step, the `TMPDIR` bound, the leg restart, and item 35's own servers. No BLOCKER. Because these change numbers and owed actions, §4 of the consensus procedure requires round 11.

**Names** (lines at `0f552d03`; juniper-ml code at `f694a450`, unchanged on the branch):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **stack**: `util/isolated_stack.bash`
- **reaper**: `util/reap_pytest_orphans.bash`
- **README**: `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`

## Findings

### MAJOR 1 — Item 29's removals delete files that the owner's `tmp/` ruling, and the ledger's own rule, say to keep

**Claim.**
- h1025:154-157: "**This worktree,** after the merge and after the last round's probes are archived (its gitignored `tmp/` holds the lanes' scratch from round 8 on, and `git worktree remove` deletes it), with `git worktree remove` alone".
- ledger:14846: "this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone".
- ledger:14799 and h1025:142-144: the canopy verify worktrees go by `git worktree remove` alone, and "their `logs/` is gitignored".
- h1021:11-12 and :121-123: remove `sequential-coalescing-boot` "with `git worktree remove` alone".

**Evidence.**
- The landed record cites, and the archived probes read, files that exist only in this worktree's `tmp/`:
  - the round-9 report archive :37 and :401 cite `tmp/phase16-round8/r8_precommit.txt:21`;
  - `lane16PR9A_phase16_port_brief.md:9-10, :45` and `lane16PR9_common_brief.md:44-46` cite `blobs/`, `r8_archive_{dryrun,run}.txt` and `r8_precommit.txt`;
  - `util/ad-hoc/2026-10-26_phase16_r9_b_p01_r8_probe_vs_source.py:18-19` reads `tmp/phase16-round8/lane16PR8{A,B}` and `tmp/phase16-round9/…`, and the `r8_b`/`r9_b` probes read `…/tmp/phase16-round{8,9}/lane16PR{8,9}B`.
  - The archiver takes `.py` only (round 8's record).
- The owner's 2026-10-26 ruling keeps a work arc's `tmp/` files until no arc and no record needs them and they are archived.
- The ledger's own rule (:2638-2639): "`git worktree remove` deletes them. Harvest ignored `logs/` before any sweep."
- The legs' canopy logs are inside the verify worktrees:
  - canopy `25c5c887:src/logs` is a symlink to `../logs`, which `.gitignore:14` (`logs/*`) ignores;
  - the logger writes `logs/` under its working directory (`src/logger/logger.py:190`, `:244-257`);
  - each leg's working directory is `<worktree>/src` (my probe p05).

**Fix.**
- **h1025:154-155.** Replace "after the merge and after the last round's probes are archived (its gitignored `tmp/` holds the lanes' scratch from round 8 on, and `git worktree remove` deletes it)," with:
  > "after the merge, and only once every file under its gitignored `tmp/phase16-round<N>/` that a round's record, brief or archived probe cites or reads (each lane's scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt`, `r<N>_precommit.txt`; the archiver copies `.py` probes only) is copied to a non-temporary directory, or the owner rules it no longer needed: `git worktree remove` deletes that `tmp/`, and the owner's ruling of 2026-10-26 keeps a work arc's `tmp/` files until no arc or record needs them and they are archived. Then remove it"
- **ledger:14846.** After "after the merge", insert:
  > " and after every file under its gitignored `tmp/phase16-round<N>/` that a round's record, brief or archived probe cites or reads is copied to a non-temporary directory (the owner's ruling of 2026-10-26; `git worktree remove` deletes ignored files, `:2638-2639`)"
- **ledger:14799.** Before "Remove each worktree", insert:
  > "First copy each worktree's ignored `logs/` (`src/logs` links to `../logs`, which canopy's `.gitignore:14` ignores: the legs' own canopy logs since 2026-10-10) to a non-temporary directory, since `git worktree remove` deletes it (`:2638-2639`)."
- **h1025:142.** Make the same change.
- **h1021:12 and :122.** After "with `git worktree remove` alone", add:
  > ", after copying any work-arc file in its ignored `tmp/` or `logs/` to a non-temporary directory (the owner's ruling of 2026-10-26)"

### MAJOR 2 — The G-TMP landing step fails in one merge order, and its figures are stale at their own freeze

**Claim.** h1025:89-98, including: "(a file #2360 adds, so rebuild it from `origin/main` as for any shared file, then rerun `--update-baseline`)"; "Before the push, read its state"; "each round's probes add more".

**Evidence.**
- **#2360's state.** OPEN, `mergeStateStatus` CLEAN, head `e331326e`, no auto-merge. `main` is `strict: true` with 17 required contexts.
- **The checker** (`util/tmp_path_literal_check.py` at `e331326e`):
  - it counts per file, and an unlisted file allows none (`:36-39`, `:221`);
  - `--update-baseline` recounts the tracked files of whatever checkout it runs in (`:136-144`, `:188-212`).
- **The tests.** `tests/test_tmp_path_literal_check.py:503-506` requires the whole scope to exit 0; `:508-511` requires the rendered form.
- **The baseline against this branch** (p03). Its 314 entries include three files absent here: #2360's `util/ad-hoc/2026-10-26_{guard_live_e2e_servers,session_tmpdir_hook_probe,tmp_literal_sweep}.py`, at 1, 2 and 3 lines. It gives 23 for `tests/test_claude_agent_guard.py`, which holds 20 on this branch.
- **Order A (#2360 merges first).**
  - The baseline is absent at `f694a450`. A copy rebuilt and pushed before `update-branch`, which is where the shared-file procedure sits, is an add/add against `main`'s, so `update-branch` stops on a conflict.
  - `--update-baseline` on this branch's own tree drops those three entries and writes 20, so the merged tree fails the whole-scope step and `:503-506`.
  - Only a regeneration on the merged tree passes.
- **Order B (this PR first)** is right, if #2360 regenerates its baseline after its own `update-branch` has brought these files in.
- **Timing.** With strict rules, a #2360 merge at any point before this PR's merge turns Order B into Order A. The step reads the state only before the push.
- **Figures.**
  - 222 lines in 84 files and 123 in the passes re-derive exactly at `76d5f2c7`: 241−19 lines and 94−10 files, setting aside #2360's own ten files; the 123 are in seven pass files, all inside strings (p02, p09).
  - At `0f552d03`: **293 lines in 94 files, 177 of them in eight passes**. Round 9's pass added 54 and its probes 17, so "each round's probes add more" leaves out the larger source.

**Fix.** h1025:89-98, from "Its baseline lists none" to the end of the bullet, replace with:
> "Its baseline lists none of this branch's files, which at `0f552d03` hold 293 such lines in 94 files under `util/ad-hoc/` (222 in 84 at `76d5f2c7`), 177 of them inside the round passes' substitution strings; each round's pass and probes add more, so recount on the final tree. Read its state (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt`) before the push, before each `update-branch` and before the merge: `main` is strict, so #2360 merging at any point first makes this PR update again. If it has not merged, land first, and tell the owner that #2360 must regenerate its baseline (`python3 util/tmp_path_literal_check.py --update-baseline`) on its own tree after its `update-branch` has brought these files in, or its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on them. If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside a pass's strings (the pass would no longer replay, and the ledger would carry the comment); ask the owner whether to list these files in the baseline or to rewrite their literals reversibly as G5's were, and record the choice in Phase 16's Consensus record. To list them, push and `update-branch` without the baseline (it is absent at `f694a450`, so a copy pushed first is an add/add conflict with `main`'s), then run `--update-baseline` on a checkout of the PR's head, check that its diff only adds this branch's files, push that one file as a further signed commit, and add it to the PR body's Files. A baseline regenerated on this branch's own tree drops #2360's three `util/ad-hoc/2026-10-26_*` entries and writes 20 for `tests/test_claude_agent_guard.py` (23 on `main`), and fails the same checks (rounds 9 and 10, Lanes 16P-R9B and 16P-R10B)."

### MAJOR 3 — "Under 80 characters" is the wrong bound, and the condition omits that `TMPDIR` must exist (round 9's correction)

**Claim.**
- ledger:14818-14820, parent O13:511-512 and PR draft:20: "whose `TMPDIR` is outside `/tmp` and under 80 characters (else cascor's forkserver sockets fall back to `/tmp`)".
- Round 9's record (ledger:14682-14684) says the same.

**Evidence.**
- **The fallback.** Python falls back to `/tmp` at `len + 28 >= 108`, i.e. from 80 characters (`multiprocessing/util.py:179-183`, JuniperCascor1 3.14.7). That arithmetic assumes an 8-character socket suffix (`:172-178`).
- **The actual socket path.**
  - `connection.py:82-83` names the socket `sock-` plus `os.urandom(6).hex()`, 12 hex characters, so the path is `len(base) + 32`.
  - `forkserver.py:165-167` binds it with no fallback.
  - Measured with that interpreter (p10, relative names in my scratch): 107 characters bind; 108 fails with "AF_UNIX path too long".
  - So **a `TMPDIR` of 76 to 79 characters neither falls back nor binds**, and cascor's forkserver cannot start. Cascor uses `forkserver` explicitly (`src/cascor_constants/constants_model/constants_model.py:54` on cascor `main`).
- **A missing directory.** `tempfile.gettempdir()` skips a `TMPDIR` that does not exist or cannot be written, and uses `TEMP`, `TMP`, then `/tmp` (`tempfile.py:164-174`, `:197-221`).
- **The directive** also forbids `/var/tmp`.
- **Nothing else under `/tmp`.** No server writes there regardless of these two settings:
  - canopy's `src/` at `25c5c887` has no `tempfile`, `/tmp`, `multiprocessing` or `diskcache` outside tests;
  - juniper-data's store is `./data/datasets` under its working directory, which is `RUN_DIR` (settings `:32-33`, stack `:378`);
  - cascor logs to `<checkout>/logs` (`constants.py:420-440`).
- #2360's convention doc §4.7 item 5 (`:163-169`, after the freeze) carries the same "28 more characters … under 80".

**Fix.**
- **ledger:14818-14820 and O13:511-512.** Replace the quoted clause with:
  > "whose `TMPDIR` names an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters (Python skips a `TMPDIR` it cannot write and uses `/tmp`, `tempfile.py:164-174`, `:197-221`; cascor's forkserver socket, `<TMPDIR>/pymp-XXXXXXXX/sock-` and 12 hex characters, is `len(TMPDIR) + 32` long and binds only up to 107, so from 76 characters the forkserver cannot start and from 80 Python moves it to `/tmp`, `multiprocessing/connection.py:82-83`, `util.py:179-183`)"
- **PR draft:20.** Replace "a `TMPDIR` outside `/tmp` and under 80 characters" with:
  > "an existing `TMPDIR` outside `/tmp` and `/var/tmp` of at most 75 characters"
- **Round 10's record.** Note round 9's "under 80" as corrected there; do not edit round 9's record.
- Tell #2360's author about §4.7 item 5.

### MAJOR 4 — The owed leg restart, as written, can silently restart nothing, or bring a leg back unguarded and with its old stamps

**Claim.**
- ledger:14825-14828 and h1025:180-183: "then its `up` in that directory with the environment it was launched with … for `:8058` and `:8059`, `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs at `http://127.0.0.1:9`".
- ledger:14903-14904: "re-stamps its build date (the launcher's `:109`)".

**Evidence.**
- **Followed through the launcher.**
  - `down`, with `CANOPY_VERIFY_RUN_DIR` set to the guard directory, kills the guard's pid (`:140-150`) and deletes the guard file (`:154`).
  - `up` in that directory writes `$!` to the same name (`:65`, `:114`). `$!` is the nohup'd python itself, and today's guards equal their listeners with ppid 13362 (p05).
  - The reaper reads `*.pid` to depth 3 (`:103`) under the `:88` root, so the restarted leg is guarded.
  - Between the `down` and the `up` there is neither file nor process, so nothing is owed for the gap beyond re-running the `ss` check afterwards.
- **(a) "The environment it was launched with" cannot be recovered and invites a wrong reading.**
  - Its only full record is `/proc/<pid>/environ`, which the prescribed `down` destroys. The README records only worktree, port and backends (`:18-26`, `:45`).
  - The repo's own tool for "restart ONE leg … preserving its exact environment", `util/ad-hoc/restart_leg_preserving_env.py`, replays that environment verbatim (`:20-25`, `:58-68`, `:140-149`) and writes no pid file.
  - The replayed environment carries `JUNIPER_CANOPY_GIT_SHA` and `JUNIPER_CANOPY_BUILD_DATE`, which the launcher stamps only when unset (`:108-109`). The leg would then keep `2026-10-10T11:01:48Z` (`2026-10-10_leg8052_health_25c5c887.json`), and it would be unguarded. The artifact never names that tool.
- **(b) The `up` command is not given.** It needs `<worktree>/src <port>` (`:57-62`). Without a port it uses 8052 (`:58`) and, while `:8052`'s guard pid lives, exits 0 "already up" (`:67-70`), leaving `:8053`, `:8058` or `:8059` down.
- **(c) A demo leg auto-starts training on launch** (`:92-96`), which loaded the host on 2026-10-10 until it was stopped (README `:111-113`).
- **(d) A reader following the goal statement never meets the restart.** h1025:28-32 step 2 excludes the legs from item 29, and step 3 runs item 35 with no restart.
- **(e) The guard description no longer fits a restarted leg.** The guards are described as "written only after … its interpreter matched" (ledger:14807-14808; h1025:168-171); a restarted leg's guard is the launcher's own file.

**Fix.**
- **ledger:14825-14828 and h1025:180-183.** Replace from "then its `up` in that directory" to "`README.md:25-26`)." with:
  > "then its `up` in that directory with the 2026-10-10 launch's recorded settings and no others (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`): `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash up <worktree>/src <port>`, adding for `:8058` and `:8059` only `CANOPY_VERIFY_DEMO_MODE=1 JUNIPER_CANOPY_CASCOR_SERVICE_URL=http://127.0.0.1:9 JUNIPER_CANOPY_JUNIPER_DATA_URL=http://127.0.0.1:9` (otherwise the trio's backends, `:77-78`, `:97`). Pass the port: without it the launcher uses 8052 (`:58`) and exits 0 as "already up" (`:67-70`). Set neither `JUNIPER_CANOPY_GIT_SHA` nor `JUNIPER_CANOPY_BUILD_DATE`, which it stamps only when unset (`:108-109`), and never use `util/ad-hoc/restart_leg_preserving_env.py`, which replays the old environment, those two included, and writes no pid file. The `up`'s pid file is the leg's guard from then on (`:114`); check it against `ss -ltnpH`. A demo leg starts its simulated training at launch (`:92-96`): stop it unless the drive needs it (README `:111-113`)."
- **h1025:30, goal step 3.** After "Run item 35's drives on legs here", insert:
  > ", restarting each 2026-10-10 leg first as item 29's Legs bullet says,"

### MAJOR 5 — Item 35's own servers get the run-directory rule but no `TMPDIR` rule

**Claim.**
- ledger:14865-14868 and :14908-14911, and h1025:243-244 and :252-254: start them "with its run directory under the experiment root … never under `/tmp`".
- h1025 never states the `TMPDIR` condition at all.

**Evidence.**
- Item 35's cascor runs the stack's `uvicorn` in JuniperCascor1 (`:405-411`). Its forkserver sockets follow `TMPDIR`, not `RUN_DIR` (MAJOR 3).
- Its stack also runs `python3.14 -m venv` and `pip install -e` (`:365`, `:368`), which build under the temp directory.
- A hooked session's `TMPDIR` (juniper-ml's primary `tmp/`) is 55 characters and fine. This worktree's `tmp/`, where the recipe points `TMPDIR` (h1025:74), is 101 characters. An owner's terminal has none.
- Canopy legs write nothing through the temp directory.

**Fix.**
- **ledger:14868.** After "(the owner's directive, 2026-10-26)", insert:
  > ", with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at most 75 characters (its forkserver's sockets and its data venv's builds follow `TMPDIR`, not the run directory: item 29)"
- **ledger:14911.** After "never under `/tmp`", insert:
  > "; start every new cascor or data service with such a `TMPDIR` too (item 29; a canopy leg writes nothing through it)"
- **h1025:244 and :254.** Make the same additions.

### MINOR 1 — The reaper check reads differently in the four places, and parts of it cannot be carried out as worded

**Evidence.**
- **(a) "Reaps none" against "for none of them".** O13:522 and PR draft:19 say "protects every matching Juniper server, item 35's included, and reaps none". The ledger (:14835-14836) and h1025 (:208-209) say "WOULD REAP for none of them". "Reaps none" forbids any run that would reap a real orphan, such as the GPU-leak reaping in `util/ad-hoc/2026-08-10_ea_finish_cells.bash:41-52`.
- **(b) The PR draft drops "repeated before each pass".**
- **(c) A dry run before every leg action.** The ledger (:14830) requires a dry run before item 35 uses, stops or restarts a leg; h1025:171-172 requires only the `ss` check there.
- **(d) "Each process item 35 has started" includes processes the filter never matches.** Item 35's stack runs its data service and canopy as bare `python` (stack `:379`, `:521`), like the trio's 2856834 and 2858037, which are not candidates (p05). No PROTECT line can appear for them.
- **(e) "Repeat it before each pass" works only one cell per invocation.** The caller runs detached and reaps between cells (`:13-16`, `:50-52`); it takes its cells as arguments (`:29-36`).

**Fix.**
- **O13 and the PR draft.** Replace "and reaps none" with:
  > "and would reap none of them, repeated before each pass of a caller that reaps more than once"
- **ledger:14830.** Split the sentence:
  > "Before item 35 uses a leg, and before stopping or restarting one, check that its guard's first line is the pid `ss -ltnpH` shows for its port. Before any run of the reaper or of its callers (…), check, in the environment the run will have (…), that each guard's …"
- **ledger and h1025.** Replace "each process item 35 has started" with:
  > "item 35's cascor and legs (a stack's data service and canopy run as a bare `python`, which the filter never matches, `util/isolated_stack.bash:379`, `:521`)"
- Append:
  > "; run such a caller one pass per invocation (it takes its cells as arguments, `:29-36`), with the check before each"

### MINOR 2 — O13's costs are incomplete, one is unsourced, and its own kill rule forbids its restart choice

**Evidence.**
- **The service legs' backends.** Stopping the trio leaves `:8052` and `:8053` with no backend; they read its `:8202` and `:8101` (README `:23`; p05). A restart gives them a fresh cascor, so their drives no longer compare with 2026-10-10.
- **A different build.** A restart loads the primaries as they are then (stack `:86-88`, `:368`, `:405`, `:504`): a different build, and it keeps P6's freeze.
- **"A resumed snapshot restores it" has no source.** The traps (parent:368-369) say only "a resumed snapshot has NO metrics history". No source names a snapshot of the trio's network.
- **The legs' leave is asked by no owner question.** Item 29 says it "needs the owner's leave".
- **The kill rule.** O13:523-524, ledger:14837-14840 and h1025:212-216 forbid `util/isolated_stack.bash --down`/`--up` on its default ports "while the trio or a leg is up". Those are the commands the restart needs while the legs stay up, and their port kills reach only the trio's ports (8051, 8211, 8202 and 8101; `:599-602`).

**Fix.**
- **O13.** Replace from "The choices:" to "(P6, also unverified)." with:
  > "The choices: stop the trio; restart it so; or let it write under `/tmp` until a named date or item. A stop or a restart loses the cascor's in-memory network ("2/68/2" by the Lane A traps, which are unverified and also say a resumed snapshot has no metrics history) and the service legs' backends (`:8052` and `:8053` read its `:8202` and `:8101`): after a stop they have none, after a restart a fresh cascor, so their drives no longer compare with 2026-10-10. A restart also loads the cascor, canopy and data checkouts as they are then (`util/isolated_stack.bash:86-88`, `:368`) and keeps the cascor primary's freeze; a stop ends it (P6, also unverified). The same question asks leave for the four legs to keep logging under `/tmp` until item 35's drives on them end, instead of their restart (item 29)."
- **The kill rule, in all three places.** Add "except the owner's own stop or restart of the trio under O13".

### MINOR 3 — Phase 16's juniper-ml line citations are unpinned, and the open #2360 moves every one it cites in three files

**Evidence.**
- "f694a450" appears nowhere in the ledger. "Who, and from what" pins canopy's lines only (:13494).
- #2360 shares no path with the branch, but it moves or rewrites (p11):
  - **reaper:** `:88`→`:110`, `:161`→`:196`; `:89` is rewritten, adding the checkout's `tmp/juniper-e2e` and the legacy `/tmp/juniper-e2e` to the roots;
  - **stack:** `:115` is rewritten, `:557-576`→`:573-592`, `:599-602`→`:615-618`, `:608`→`:624`;
  - **launcher:** `:53` is rewritten and every later line moves +12, so "the launcher's `:109`" (the build date) becomes the demo-mode line;
  - **`.pre-commit-config.yaml`:** gains two lines inside the cited range `:264-284`.

**Fix.**
- **ledger, after :13494.** Add:
  > "- **juniper-ml's own lines** are `f694a450`'s, which this branch leaves unchanged; juniper-ml#2360 (open on 2026-10-26) moves or rewrites each one cited in `util/reap_pytest_orphans.bash` (`:88` → `:110`, `:161` → `:196`; `:89` rewritten, adding this checkout's `tmp/juniper-e2e` and the legacy `/tmp/juniper-e2e` to the roots), `util/isolated_stack.bash` (`:608` → `:624`; `:115` rewritten) and `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12)."
- **h1025's Key context.** Add the same pin.

### MINOR 4 — Round 10's own handoff owes edits that the recipe does not list

**Evidence.**
- This session's start-of-conversation git status lists `?? prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md`.
- h1025:80-84 owes only "Its banner and Supersedes edits". The Changed list (:327-329), the PR draft's Files (:33) and the round's ledger record (cf. :14654-14655) also name the round handoffs.

**Fix.** h1025:80-81. Replace "Its banner and Supersedes edits are owed again only by a round that writes its own round handoff" with:
> "A round that writes its own round handoff gives it a SUPERSEDED banner and names it in this file's Supersedes line and Changed list, the PR body draft's Files, and its round's ledger record"

### NITs

1. **G-TMP's scope.** h1025:87-88 says "a tracked `.py`, `.bash` or `.yml` file under `util/`, `scripts/`, `tests/`, `conf/` or `.claude/`". The scope is `.bash/.sh/.py/.yml/.yaml/.toml/.service/.timer` under those directories and the six sub-packages (`:100-101` at `e331326e`).
2. **The killer list's `--up` pre-check.** ledger:14839-14840 and h1025:215-216 say `--up` "pre-checks only `:8211`". It pre-checks `:8211` only under `--with-recurrence`, and otherwise nothing (`:556-560`). Write: "(it pre-checks no port, or only `:8211` under `--with-recurrence`, `:556-560`, and a failed bring-up runs `--down`, `:572-576`)".
3. **The helper's docstring** (R9A MINOR 4, taken in part) dropped the second reason for `git add -A`. The gitleaks hook scans only the staged diff (`.pre-commit-config.yaml:312-326`). Append: ", and the gitleaks hook scans only the staged diff".
4. **The "Not taken" record and A1.**
   - Round 9's "Not taken" (ledger:14705-14707) is right that `:62` is a comment, but the list sits at `:63`. Its point, that the list lacks 8052, 8053, 8058 and 8059, is met by item 35's ports clause.
   - A1 (parent:226-227) still lacks item 35's restriction. After "copy it with both under `~/.local/state/juniper-experiments/<dir>`", add: ", a directory of its own, never `e2e-trio-2026-09-22` or `e2e-legs-2026-10-10`, with 8052, 8053, 8058 and 8059 added to its `FORBIDDEN_PORTS` (`:63`)".

## Round 9, finding by finding (round-9 archive)

**Lane 16P-R9A:**
- MAJORs 1–3: taken in every named place. The PR draft's 83 is 70 + 6 + 7.
- MINORs 1–3: taken.
- MINOR 4: taken in part (NIT 3).
- NITs 1–6: taken. NIT 1 was taken in R9A's form, which is right.

**Lane 16P-R9B:**
- MAJOR 1: taken in all four places. Its "environment it was launched with" is MAJOR 4's new error.
- MAJOR 2: taken. Its Order A is wrong (MAJOR 2).
- MAJOR 3: taken. Its "under 80" is MAJOR 3's new error, re-derived from `util.py`'s arithmetic, not from the socket name `connection.py` actually uses.
- MAJOR 4: taken in the ledger and h1025, and condensed in O13 and the PR draft into "reaps none" (MINOR 1).
- MINORs 1, 3, 5 and 6: taken. MINOR 5's costs are still incomplete (MINOR 2).
- MINOR 2: taken, except the `:62` citation, which round 9 records as not taken (NIT 4).
- MINOR 4: taken in R9A NIT 1's form.
- NITs 1–4: taken.

Round 9's tallies (3/4/6 and 4/6/4) and its single "Not taken" are right.

## What I checked and found correct
- **The pass.** It replays byte for byte from `76d5f2c7`. Round 9's G5 records match the probes: six by the tool, and `b_p04` by hand with a `<home>` placeholder.
- **The live servers.** All seven guards equal their listeners (ppid 13362; working directories as recorded). The demo legs read data URL `:9` and demo flag 1; the service legs `:8101` and 0. The trio's data service and canopy are not reaper candidates.
- **The `/tmp` state.** The cascor log is 507,066,577 bytes at 22:29Z. The data venv holds 0 files, and `/tmp/juniper-e2e/data` is gone.
- **The cited lines.** Every line of the launcher, stack, reaper, A1 wrapper and `e2e_canopy_leg_restart.bash` is as cited, apart from the NITs.
- **The killers.** `util/juniper_chop_all.bash` (`:82`, `:256`) and `util/experiment_stack.bash` (`:1278-1304`) cannot reach the trio or the legs. The list is otherwise complete, with the general "guard directory" clause covering `util/ad-hoc/2026-10-20_turing_canopy_leg.bash`.
- **`main`.** It is at `a829804b`: 38 commits and 135 files. None is shared with the branch, and none is a cited file.
- **#2360.** It shares no path with the branch. Its cleanup-procedure edit is in the sweep section only.
- **The other `/tmp` PRs.** All ten are OPEN. canopy#774 touches neither canopy's `src/` nor its cleanup procedure.
- **The verify worktrees** are detached at `25c5c887` and `4f69524b`.
- **The Changed lists and the PR draft** hold at `0f552d03`: 667 paths (659 added, 8 modified); 182 lane probes, 10 passes, 17 instruments and tools, 4 repairs, 9 round passes, 307 round probes, 5 helpers, 38 evidence files. The Supersedes line holds.
- **h1021 and the INDEX** give no conflicting answer. Phase 17 builds from `origin/main` after this PR merges.

## Housekeeping
- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round10/lane16PR10B/probes/`:
  - `p01_diff_grep.py`, `p02_gtmp_exposure.py`, `p03_baseline_vs_base_tree.py`, `p04_path_overlap.py`, `p05_live_guards.py`, `p06_killer_scan.py`;
  - `p07_killer_scan_broad.py`, `p08_changed_census.py`, `p09_pass_literal_counts.py`, `p10_af_unix_limit.py`, `p11_citation_drift.py`.
  - They hold one G-TMP literal line (`p10:41`) and no home-path literal, email shape or key marker.
  - The prescreen predicts 6 alerts: `open-not-closed` at `p02:66`, `p03:31`, `p04:40`, `p04:51` and `p08:42`, and `empty-except` at `p09:27`.
- **Leave out of any archive** (each under `…/lane16PR10B/`):
  - `f/`: extractions from the freeze;
  - `dl_pr2360/`: #2360's checker, test, baseline, doc, reaper, stack and launcher, downloaded and never executed;
  - `replay/` and `want/`: the pass's replay;
  - `sockt/`: an empty control directory;
  - `replay_pass_r9.py`, `consensus_procedure.md`, `cascor_constants_main.py`, `cascor_constants_model_main.py`, `data_settings_main.py`, `canopy_src_25c5c887.diff`, every `*.tar`, and every root `*.txt`, `*.json`, `*.tsv`, `*.diff` and `*.patch`.
- **Read beyond the listed sources:**
  - JuniperCascor1's `tempfile.py` and `multiprocessing/{util,connection,forkserver}.py`;
  - cascor and juniper-data `main` by `gh api` GETs (code search and three files);
  - canopy `src/` at `25c5c887` via `git -C … diff <empty tree>` and `show`;
  - `main`'s ruleset.
- **Side effects.** p10 bound six sockets inside `sockt/` and removed them. Nothing was written under `/tmp`.
- **Could not check:**
  - the demo legs' cascor URL, and the original launch environment (not permitted);
  - JuniperCanopy1's dash version;
  - turing's `sequential-coalescing-boot`;
  - `JuniperProject.pid` (it is in the primary's working tree);
  - the verify worktrees' cleanliness (`git status` there is not permitted);
  - the reaper dry run (forbidden).
- **Refused by the shell guard:**
  - a chained `git show … > file && …`, which I split into separate commands;
  - a heredoc-written probe run in the same command, which I rewrote with the Write tool and ran alone.

---
