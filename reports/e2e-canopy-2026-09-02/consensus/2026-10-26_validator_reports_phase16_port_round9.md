<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 9 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 76d5f2c7 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 8's pass and what came with it: the 32 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py, among them the guards that end the reaper rule on a check, O13 without its /tmp options and the trio's and legs' /tmp writes, item 35's guards, the port killers, A9 and round 8's record; the probe archiver's round-8 header; a fifth gate helper; round 8's 28 archived probes, one edited by the CodeQL fixer and six rewritten for gate G5; and what had happened since that freeze: ten open /tmp PRs in the other repos, then juniper-ml#2360, and two side effects of a tmp/ inside a checkout. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR9_common_brief.md and lane16PR9{A,B}_phase16_port_brief.md.

## Lane 16P-R9A — replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper

*agent `aab575937dde354d2` · round 1 · last-assistant-text (not resumed) · 16904 chars*

VERDICT: SOUND-WITH-FIXES

Round 8's pass replays byte for byte, and every figure, quote and source line it adds re-derives. All 28 probes rebuild, the archive census and triage match, and the archiver change is exactly what it says. The fixes are things round 8 did outside the pass but recorded nowhere, two stale counts, and a next-round gate that will fail as written.

**Names used** (lines at `76d5f2c7` unless marked; cited code at `f694a450`, unchanged on the branch):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **r8h**: `…/HANDOFF_2026-10-26_canopy-phase16-round8-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **runs**: `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
- **pass**: `util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py`
- **helper**: `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`
- **archiver**: `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`

## Findings

### MAJOR 1: the next round's pre-commit gate fails on the lanes' own scratch, and round 8's run skipped that hook without saying so
**Claim.**
- h1025:70-75 puts every scratch file under "this worktree's gitignored `tmp/phase16-round<N>/`" and runs "the gates with the archived `…_orchestrator_*.py` helpers".
- r6h:53-55, which h1025's recipe points to, defines those gates: "`pre-commit run --files` over every path in `git diff --cached --name-only f694a450`".
- helper:11 and :22: "Run pre-commit over every path … Exit status is pre-commit's". It sets no `SKIP`.

**Evidence.**
- Round 8's own pre-commit output, `r8_precommit.txt` (`:21`), reads `Validate documentation links…Skipped`, with no `(no files to check)`.
- In the installed pre-commit 4.5.1, `commands/run.py:153-162` prints a bare `Skipped` only when the hook id is in `SKIP`. A hook with no files gets `(no files to check)` instead (`:167-176`).
- The hook did have a file to run on. The ledger survives the global exclude (`.pre-commit-config.yaml:41-62` drops only `prompts/` and `reports/`) and matches `files: \.md$` (`:286`). So round 8's recorded run had `SKIP=juniper-check-doc-links` set.
- The hook walks the tree rather than the paths it is given:
  - `pass_filenames: false` (`:285`), and its arguments exclude no `tmp` (`:264-284`);
  - `juniper-doc-tools/juniper_doc_tools/check_doc_links.py:189-200` uses `rglob`, and its skip set (`:41-53`) has no `tmp`.
- Round 8's scratch holds 63 `.md` files and mine holds 27. This agrees with the brief's measurement: 55 broken links, all in lane scratch.
- No record mentions the skip: no pre-commit or doc-link text from ledger line 14300 on, none in runs, and `git grep precommit_files 76d5f2c7` finds only the helper itself.

**Fix.**
- **h1025:74-75.** After "…not re-created ones (round 8, Lanes 16P-R8A and 16P-R8B).", add:
  > "The link-check hook walks the directory tree, not the paths it is given (`juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`), so the lanes' scratch under `tmp/` fails it: run pre-commit with `SKIP=juniper-check-doc-links`, as round 8's run did, and then `juniper-check-doc-links` with the hook's arguments (`.pre-commit-config.yaml:264-284`) and `--exclude tmp` (round 9, Lane 16P-R9A)."
- **helper's docstring.** Add the same instruction.
- **ledger's round-8 record**, after :14616. Add the following, with the orchestrator confirming the figures, which I could not re-run:
  > "Its pre-commit run skipped the link check (`SKIP=juniper-check-doc-links`), which fails on the lanes' scratch; `juniper-check-doc-links --exclude tmp` passed on 1,651 files."

### MAJOR 2: the fifth gate helper is in the freeze but recorded nowhere, and two Changed lists still count four
**Claim.**
- h1025:315-316: "the orchestrator's four gate helpers (`2026-10-26_phase16_orchestrator_*.py`)".
- PR draft:45: "the orchestrator's four gate helpers".
- The pass's docstring (:28-31) and the ledger's round-8 record (:14642-14644) list what lies outside the pass, and neither names it.

**Evidence.**
- `git ls-tree 76d5f2c7 -- util/ad-hoc/` holds 5 files matching that glob; `33d3605e` holds 4.
- `git diff --name-only 33d3605e 76d5f2c7` has 42 paths. The docstring's "Not part of this pass" accounts for every one except `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`.

**Fix.**
- h1025:315-316 → "the orchestrator's five gate helpers (`2026-10-26_phase16_orchestrator_*.py`; the fifth, `…_precommit_files.py`, from round 8)".
- PR draft:45 → "the orchestrator's five gate helpers".
- ledger:14643, after "(Lane 16P-R8A's MINOR 1);", insert:
  > " a fifth gate helper, `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`, which runs pre-commit over a file of paths and keeps its output;"

### MAJOR 3: six of round 8's probes were rewritten for gate G5 and no record says so; two counts still say 70
**Claim.**
- ledger:14614-14616: "…(28 files: 20 and 8); the one CodeQL alert … is fixed (1 rename)".
- runs:113-134 (round 8) has no G5 entry, though round 4's hand edit got one (`:67-69`).
- The pass's docstring (:29-30) says only "one edited by the CodeQL fixer".
- h1025:60-61: "It refused 70 archived probes … The rewrite is reversible and recorded."
- PR draft:45: "its G5 rewrite (70 probes, reversible)".

**Evidence.**
- Files that open with the rewrite's marker: 70 at `33d3605e`, 76 at `76d5f2c7` (p06).
- The six new ones are `2026-10-26_phase16_r8_b_{p02,p03,p04,p05,p06,p09}_*.py`. Between them they hold 7 rewritten assignments (5 `Path` form, 2 `str` form), 1 added import and 6 markers (p10).
- `reverse()` gives each one's lane source under its round-8 header exactly (p05).

**Fix.**
- ledger:14615, after "(1 rename).", insert:
  > " Six of lane `b`'s (`p02` to `p06` and `p09`), whose scratch path is under the home directory from this round, failed gate G5 and are rewritten by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (7 assignments; `--reverse` restores each as archived)."
- runs, after :133, add:
  > "- **Rewritten for G5:** 6 of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), 7 home-directory path assignments (5 `Path` form, 2 string form) and one added `from pathlib import Path`, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`; each carries the marker line, and `--reverse` restores it as archived."
- h1025:60 → "It refused 76 archived probes, 70 of the 2026-10-10 rounds' and 6 of round 8's, which are now rewritten…".
- PR draft:45 → "its G5 rewrite (76 probes: 70 of 2026-10-10 and 6 of round 8; reversible)".
- ledger's Instruments paragraph (:14201-14213), which describes the rewrite over the 70 2026-10-10 probes only, append:
  > "In round 8 it also rewrote 7 assignments in six of that round's lane `b` probes."

### MINOR 1: "after Phase 16's freeze" is false in the freeze that carries it
**Claim.** ledger:14743 ("after this phase's freeze"), h1025:146-147, parent:509-510 and PR draft:19 ("after the freeze").

**Evidence.**
- `33d3605e` was committed at 10:34:30Z and `76d5f2c7` at 20:51:04Z.
- The guards' modification times are 19:26:55Z.
- So the guards came after round 7's freeze but before round 8's, the freeze that contains these words, and before the landing's freeze too.

**Fix.** In all four places → "after round 7's freeze (`33d3605e`)". In the PR draft → "during the review's round 8".

### MINOR 2: the owed restart of a leg leaves out the demo legs' launch settings
**Claim.** ledger:14758-14759 and h1025:157-158: "restart a leg from its worktree with `CANOPY_VERIFY_RUN_DIR` under the experiment root".

**Evidence.**
- Live, `:8058` and `:8059` run with demo flag 1 and data URL `:9`; `:8052` and `:8053` run with 0 and `:8101` (p11; ledger:13523 records "in demo mode, both service URLs pointed at nothing").
- The launcher's defaults are demo 0 (`:97`), cascor `:8202` (`:77`) and data `:8101` (`:78`).
- So a restart as written brings `:8058` and `:8059` up as service legs pointed at the trio.

**Fix.** In both places, after "under the experiment root", insert:
> "and its own launch settings (`:8058` and `:8059` with `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs pointed at nothing, as on 2026-10-10; the launcher's defaults, `:77-78` and `:97`, start a service leg on the trio)"

### MINOR 3: A1 still recommends the `/tmp` wrapper without the caveat round 8 put on item 35
**Claim.** parent:224-225: "use a wrapper that refuses defaults (e.g. `util/ad-hoc/2026-09-23_a_n2_stack.bash`)".

**Evidence.** That wrapper's `:42` and `:49` put the run directory in a `/tmp` scratchpad. Item 35 now says "so not as it stands" (ledger:14791-14792, h1025:217-220), but A1, which those lines cite, is unchanged.

**Fix.** After the example, add:
> ", but with `JUNIPER_E2E_RUN_DIR` a fixed directory under the experiment root: its own run directory is a `/tmp` scratchpad (`:42`, `:49`), which the owner's directive of 2026-10-26 forbids and the reaper never reads"

### MINOR 4: the helper's reason for `git add -A` is wrong
**Claim.** helper:20-21: "pre-commit's `--files` skips untracked files."

**Evidence.**
- In pre-commit 4.5.1, `_all_filenames` returns `args.files` unchanged (`run.py:264-265`), and `Classifier` keeps every path that exists (`:74-75`).
- Only `--all-files` reads `git ls-files` (`git.py:154-155`).

**Fix.**
> "after `git add -A`: a plain `git diff` lists no untracked file, and the gitleaks hook scans only the staged diff (`--files` checks paths as given; `--all-files` reads `git ls-files`)."

### NITs
1. **r8h's banner (:3-8) lacks the note round 8 gave r6h.** Its O13 question (:109-111) still offers "an `x` tmpfiles line plus restored pid files … Until then: reaper only with `--dry-run`". Append:
   > "> Its owner questions are overtaken: the parent's O2 asks the first; guard pid files were written on 2026-10-26, and the owner's directive rules out an `x` line or a pid file under `/tmp`."
2. **r6h:8 says "the parent's O2 and O13 ask them".** O13 (parent:503-517) no longer asks r6h's second question (:120-121); it rules it out. Replace with:
   > "the parent's O2 asks the first; the second is moot, since guard pid files were written on 2026-10-26 and O13 rules out a pid file under `/tmp`."
3. **"tmpfs" is left in places the header change didn't reach.** The archiver's docstring (:11, :13-14), ledger:14217 and runs:4-5 still say tmpfs. `stat -f` gives `tmpfs` for `/tmp` but `ext2/ext3` for this worktree's `tmp/`. Replace with "the lanes' scratch (tmpfs to round 7)".
4. **Item 35's data-note attribution omits Lane 16P-R8A.** At ledger:14831-14832 and h1025:210, "(rounds 7 and 8, Lanes 16P-R7B and 16P-R8B)" leaves out the lane the pass's own comments (:122, :381) credit. → "Lanes 16P-R7B, 16P-R8A and 16P-R8B".
5. **"Unset" isn't quite enough.** At ledger:14749, h1025:153 and :175 and parent:511, "whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root" also needs `HOME` set (reaper `:88`: `${HOME:-}`). → "names that root, or is unset with `HOME` set".
6. **h1025:264's `head -qn1` prints seven bare pids with no file names.** → `head -n1`.

## What I checked and found correct
- **The pass.**
  - `--check` reports 32 substitutions (10/14/3/1/3/1) and writes nothing.
  - Run on `33d3605e`'s six files, the output equals all six of `76d5f2c7`'s byte for byte. A second run refuses with exit 1.
  - Every lane attribution in its comments matches round 8's reports.
  - The ledger's round-8 tallies (3/2/4 and 2/5/7) and "Not taken: none" are right.
- **The figures.**
  - All seven guards are 8-byte, single-pid files written at 19:26:55.32–.95Z. Each equals its port's `ss -ltnpH` pid and the recorded pid, with working directories as mapped.
  - The guard script checks the interpreter for all seven and the working directory for all but the data service (`:52`); the artifact claims the cwd match only for the legs.
  - Reaper `:88`/`:89` and `:161` are as cited. The soak unit's `:61` is the only assignment of `JUNIPER_EXP_RUN_ROOT` outside `tests/`; `experiment_stack.bash:192` only reads it.
  - Launcher `:53`, `:64`, `:78`, `:113`, `:114`; stack `:115`, `:378`, `:380`, `:412`, `:522`, `:599-602` (ports 8051/8211/8202/8101), `:604-608`; f037 `:27`, `:84`; A1 wrapper `:42`, `:49`; fixer `:278` (`mktemp -d`); the round-6 handoff's `:119-120` and `:129-134` at `33d3605e`. All as cited.
  - Canopy's procedure at `afed03f0`: Step 2 pushes (`:58`), Step 3 fetches (`:70`), Step 4 adds a worktree and branch (`:78`), Step 8b checks out and pulls in the primary (`:131-133`).
  - The eligible canopy worktree's HEAD reflog has one entry, `3a6dea95`, which canopy `main` contains.
  - `agile-napping-popcorn` is at `0174c3dd`, an ancestor of `f694a450`.
  - `tmp.conf` line 11 reads `q /tmp 1777 root root 10d` (`od -c`), born and changed 2026-09-07 17:06:50 -0500, with no override in `/etc` or `/run`. Ledger `:7700` quotes `Q`.
  - The cascor log is 505,887,257 bytes at 21:03:55Z. The venv holds 0 files in 4 directories, and no pid file remains under `/tmp/juniper-e2e`.
  - The ledger was 791,576 bytes at `f7567621`, where "~791 KB" was written, and is 1,272,843 bytes now ("~1.3 MB").
  - The SessionStart hook exports `TMPDIR=<repo primary>/tmp`.
  - The "which no guard stops" list of killers is complete for `util/` outside `ad-hoc/`.
- **The probes.** All 286 compile, and the prescreen reports 0 on round 8's 28 and on rounds 1 to 7's 258. All 28 rebuild exactly; the fixer's one alert was an `unused-local` rename of `meta` in lane a's `p08`.
- **The archiver.** Rounds 1 to 7's 258 headers are byte-identical from both copies and equal the archived headers; round 8 and later get "scratch path".
- **The helper.** Its path list (`r8_pr_paths.txt`) equals `git diff --name-only f694a450 76d5f2c7`: 641 paths, 633 added and 8 modified.
- **The archive.**
  - Counts are 28 / 0 / 291 of 319, and 284 / 6 / 1; no file is unaccounted for.
  - All 11 juniper-ml listings regenerate byte for byte, and every one of the 284 copies is recognised by a juniper-ml listing.
- **Shape.** 100 tables and 692 rows; the only mismatch is the pre-existing ledger:3584. The longest added line is 454 characters.
- **Triage.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.

## Housekeeping
- **Scripts I wrote**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9A/`:
  - `p01_show_lines.py`, `p02_guards_vs_listeners.py`, `p03_untar_probes.py`, `p04_compile_prescreen.py`, `p05_rebuild_and_census_r8.py`;
  - `p06_g5_marked_count.py`, `p07_archiver_headers.py`, `p08_shape.py`, `p09_settings_two_keys.py`;
  - `p10_g5_r8_assignments.py`, `p11_legs_two_vars.py`, `p12_listings_and_copies.py`, `p13_nonpy_copies.py`.
  - None holds a home-path literal, an email shape or a whole key marker. The prescreen predicts 2 `unused-local` alerts in my own probes, for the fixer: `p02:69` (`nlines`) and `p08:36` (`cur`).
- **Leave out of any archive** (each under that directory):
  - `replay/`, `frozen/`, `before33/`, `frozen_probes/` (286), `tools/`, `arch33/`, `arch76/`: copies;
  - `ext76/`, `extf694/`, `ext_tar/`: extractions and git archives;
  - `mylistings/`: 11 regenerated listings;
  - `rebuild_stage_r8/`: 28 reconstructions, `p08`'s in its pre-fixer form;
  - `triage/`;
  - the root `pass_r8.py`, and every root `*.txt` and `*.md`.
  - These hold 27 `.md` copies, which the link-check hook will walk (MAJOR 1).
- **Read beyond the listed sources:**
  - pre-commit 4.5.1's installed `run.py` and `git.py`;
  - `stat`/`od` of `tmp.conf`, `ls` of `/etc/tmpfiles.d` and `/run/tmpfiles.d`, `stat -f` of `/tmp` and this worktree's `tmp/`;
  - `/proc/<pid>/exe`, as a deleted boolean only;
  - in juniper-ml: `git ls-tree`, `git grep`, `git archive -o`, `git log -S`, `git cat-file -s`, `git check-ignore -v`;
  - in canopy: `git -C … log -g worktrees/<id>/HEAD`;
  - round 8's `r8_pr_paths.txt`.
- **Side effects.** Nothing was written under `/tmp`. My `ls`/`stat`/`find` refreshed directory access times under `/tmp/juniper-e2e`. `TMPDIR` was set for Python runs only.
- **Could not check:**
  - the 55 / 1,651 link-check figures (running the checker reads the working tree);
  - juniper-data's default storage path (not a permitted source);
  - the helper's claim about rounds 5 to 7's scripts;
  - the demo legs' cascor URL (not a permitted variable);
  - the reaper's dry run (forbidden).
- **Refused by the shell guard:** one loop running `sed -n "${n}p"`, replaced by `p01_show_lines.py`.

---

## Lane 16P-R9B — adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing

*agent `a46ab252209b68ddd` · round 1 · last-assistant-text (not resumed) · 29088 chars*

VERDICT: SOUND-WITH-FIXES

Round 8's pass replays byte for byte, and every round-8 finding was taken, all but one in full. Lane 16P-R8A's MAJOR 1 was taken in part. Four of round 8's corrections, or facts that arrived after the freeze, change owed actions:

- the leg restart round 8 added;
- what "ends the `/tmp` writes";
- the check that now ends the reaper rule;
- the landing, now that juniper-ml#2360 (gate G-TMP) is open.

There is no BLOCKER. Every number in the ledger's triage stands.

**Names** (lines at `76d5f2c7`; code at `f694a450` unless stated):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **r8h**: `…/HANDOFF_2026-10-26_canopy-phase16-round8-next.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **archive record**: `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
- **legs README**: `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`
- **pass**: `util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **stack**: `util/isolated_stack.bash`
- **reaper**: `util/reap_pytest_orphans.bash`
- **round-8 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round8.md`

## Findings

### MAJOR 1 — The owed leg restart, as written, brings back different legs or none, and item 35 does not say what a restart changes (introduced by round 8)

**Claim.**
- ledger :14757-14759: "a leg's is to restart it from its worktree with `CANOPY_VERIFY_RUN_DIR` under the experiment root before item 35 uses it, or to stop it once its drives are done". h1025 :156-158 and PR draft :20 say the same.
- h1025 :201-202: "For a comparison, use the merge and its parent (the four 2026-10-10 legs)".

**Evidence.**
- **The launcher fills the leg's mode and backends from the caller's environment.** The cascor URL defaults to `:8202` (`:77`), the data URL to `:8101` (`:78`), and demo mode to 0 (`:97`).
  - The legs README (:25-26) records `:8058` and `:8059` as "demo mode; both service URLs pointed at nothing (`:9`)".
  - Live (probe p03): `:8058` and `:8059` have a data URL ending `:9` and demo flag 1; `:8052` and `:8053` read `:8101` with flag 0.
  - So a restart that sets only `CANOPY_VERIFY_RUN_DIR` brings `:8058` and `:8059` back as service legs, on the trio's `:8202` and on the data service whose venv is empty.
- **A restart can silently not happen.**
  - `up` prints "already up" and exits 0 while its pid file's pid is alive (`:67-70`). An `up` into the guard directory without a `down` restarts nothing.
  - An `up` into any other directory cannot bind the port, yet its health loop (`:122-127`) reads the old leg's 200 and prints "healthy". It also leaves a pid file naming a process that has died.
- **What a restart changes is stated nowhere.** The new process:
  - loads `JuniperCanopy1` as installed at the restart (the 2026-10-10 pages ran dash 4.2.0, ledger :14818);
  - starts its in-process state afresh;
  - stamps a new build date (`:109`).
  Item 35 still calls them "the four 2026-10-10 legs".
- **The in-tree restarter will not do as it stands.** `util/ad-hoc/restart_leg_preserving_env.py` keeps argv, cwd and env, but writes no pid file, so no guard (`:140-150`). It also reuses the launch-time `TMPDIR` verbatim (`:61-67`).
- **"Or stop it once its drives are done"** keeps the leg's log under `/tmp` for as long as item 35 takes. No owner question covers that; O13 covers the trio only.

**Fix.**
- **ledger :14758-14759.** Replace "a leg's is to restart it from its worktree with `CANOPY_VERIFY_RUN_DIR` under the experiment root before item 35 uses it, or to stop it once its drives are done." with:
  > "a leg's is a restart before item 35 uses it, from its worktree: first its `down` with `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10` (an `up` exits 0 as "already up" while the guard's pid lives, `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`), then its `up` in that directory with the environment it was launched with, which the launcher otherwise fills with the trio's backends (`:77-78`, `:97`): for `:8058` and `:8059`, `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs at `http://127.0.0.1:9` (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:25-26`). Stopping a leg only once its drives are done keeps its log under `/tmp` while they run, which needs the owner's leave (round 9, Lane 16P-R9B)."
- **h1025 :156-158.** Make the same change.
- **After ledger :14784.** Append:
  > "A leg restarted from its worktree (item 29) serves the same tree if the worktree is still clean and detached at its commit, but it is not the 2026-10-10 process: it loads `JuniperCanopy1` as installed at the restart (those pages ran dash 4.2.0), starts its in-process state afresh, and re-stamps its build date (the launcher's `:109`). Record each leg's start time and dash version beside each drive."
- **h1025 :202.** Replace "(the four 2026-10-10 legs)" with "(the four 2026-10-10 legs' worktrees; a restarted leg is a new process, item 29)".

### MAJOR 2 — Gate G-TMP (juniper-ml#2360, open and green, not merged) fails Phase 16's landing in one merge order; h1025's landing recipe has no step for it

**Evidence.**
- **Scope.** #2360's `util/tmp_path_literal_check.py` (head `3286ad6a`) covers every tracked `.bash/.sh/.py/.yml/.yaml/.toml/.service/.timer` under `util/`, `scripts/`, `tests/`, `conf/` and `.claude/`.
- **Rule.** A file `conf/tmp_path_literal_baseline.json` does not list may hold no line matching `PATTERN` (`:98`) unless the line carries the pragma (`:99`).
- **Reconciled count.** The author's "159 lines in 75 files" is this branch at `33d3605e`, exactly. At the freeze it is **222 lines in 84 files, all under `util/ad-hoc/`** (probe p08). By group:
  - the round passes: 123 lines in 7 files;
  - Phase 16's round probes: 58 lines in 48 files;
  - the 2026-10-10 lane probes: 36 lines in 27 files;
  - two tools: 5 lines.
  Round 8 alone added 63 lines in 9 files, 52 of them in its own pass. #2360's baseline lists 314 files and none of these. This lane's own probes add 7 more if archived (p02, p03, p04).
- **Required checks.**
  - #2360 puts the whole-scope check as a step in the `pre-commit` job, right after G5's at ci.yml :167. Its contexts "Pre-commit (Python 3.12/3.13/3.14)" are required.
  - `test_the_committed_baseline_matches_this_checkout` (`tests/test_tmp_path_literal_check.py:502-506`) requires exit 0 on the whole checkout. It runs in the required "Regression Tests" jobs.
  - The ruleset on `main` is strict: `strict: true`, 17 required contexts.
- **Order A: #2360 merges first.** This is likely: it is green now, and the owner's sweeper arms open PRs (parent :184). It is not armed yet (`BLOCKED`, no auto-merge).
  - After h1025's `update-branch`, both required job families fail on the 84 or more files.
  - The round gates will not warn: they run the branch's `.pre-commit-config.yaml` from `f694a450`.
  - A `# tmp-path-literal: allow` pragma cannot go on a pass's lines. They sit inside the strings the pass substitutes, so it would stop replaying and would write the comment into the ledger.
- **Order B: Phase 16 merges first.** Phase 16 lands clean. #2360, made to update by the strict rule, then fails the same two checks until its author reruns `--update-baseline`. That is one command, and it edits no archived evidence. Strictness keeps `main` green either way.
- **A statement #2360 makes false.** Once it merges, the reaper always reads `/tmp/juniper-e2e` (`LEGACY_E2E_RUN_DIRS`). So h1025 :176's present-tense "A file under `/tmp/juniper-e2e` protects only a run whose run directory resolves there (`:89`)" becomes false. #2360 shares no path with this branch.

**Fix.**
- **h1025, a sub-bullet of Remaining step 1, before "If no PR exists".** Insert:
  > "**Gate G-TMP.** juniper-ml#2360 (open on 2026-10-26) adds `util/tmp_path_literal_check.py` to pre-commit and to the required Pre-commit and Regression Tests jobs: a tracked `.py`, `.bash` or `.yml` file under `util/`, `scripts/`, `tests/`, `conf/` or `.claude/` that `conf/tmp_path_literal_baseline.json` does not list may hold no line with a system temp-directory path. Its baseline lists none of this branch's files, which at `76d5f2c7` hold 222 such lines in 84 files under `util/ad-hoc/` (round 8's input `33d3605e`: 159 in 75), 123 of them inside the round passes' substitution strings; each round's probes add more. Before the push, read its state (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt`).
  > - If it has not merged, land first and tell the owner that #2360 must then regenerate its baseline (`python3 util/tmp_path_literal_check.py --update-baseline`), or its whole-scope step and baseline test fail on these files.
  > - If it has merged, this PR's checks fail after `update-branch`. Never append the allow pragma inside a pass's strings: the pass would no longer replay, and the ledger would carry the comment. Ask the owner whether to list these files in the baseline in this PR (a file #2360 adds, so rebuild it from `origin/main` as for any shared file, then rerun `--update-baseline`) or to rewrite their literals reversibly as G5's were. Record the choice in Phase 16's Consensus record."
- **h1025 Key context.** After the G5 bullet (:245-246), add: "**Gate G-TMP** (juniper-ml#2360, open): see Remaining step 1."
- **h1025 :176.** Replace "protects only a run whose run directory resolves there (`:89`)" with "protects, at `f694a450`, only a run whose run directory resolves there (`:89`; juniper-ml#2360, open, makes every run read it)".

### MAJOR 3 — "Only a stop, or a restart with its run directory outside `/tmp`, ends those writes": the stop half is true, the restart half is not

**Claim.** parent O13 :508-509, ledger :14757-14758, PR draft :20.

**Evidence.**
- **What holds each log open: the server itself.** The launch redirects stdout and stderr (stack `:379`, `:411`, `:509-521`; launcher `:113`).
  - Truncating leaves the inode in `/tmp`, and renaming within `/tmp` keeps it there.
  - Deleting leaves an unlinked inode on `/tmp`'s filesystem. That is happening now: `/tmp/juniper-e2e/logs/juniper-data.log` is gone (p03, FileNotFoundError), while pid 2856834 still listens on `:8101`.
  - So no truncation or rotation ends a write. The stop half holds.
- **A restarted server writes its temporary files under `TMPDIR`, and no instruction sets it.**
  - Python's `tempfile` tries `TMPDIR`, `TEMP` and `TMP`, then `/tmp` (`tempfile.py:163-174`, JuniperCascor1's 3.14).
  - The stack's `--up` runs `pip install` (`:368`), which builds in that directory.
  - Cascor's forkserver is 3.14's Linux default (`multiprocessing/context.py:332`). It binds socket files in `gettempdir()/pymp-*/` (`connection.py:82-83`, `util.py:217`). It falls back to `/tmp` whatever `TMPDIR` says when `len(TMPDIR)+28 ≥ 108` (`util.py:138-139`, `:171-184`). This worktree's `tmp/` is 101 characters and would fall back; `juniper-ml/tmp` (55) and an experiment-root directory (66) would not.
  - The owner restarting the trio (O13) from a terminal gets no `TMPDIR` from the SessionStart hook.
- **The rule this claim answers to.** `Juniper/AGENTS.md:144` (unversioned) requires run directories and pid files "at a fixed path … never at one derived from `TMPDIR`". "Outside `/tmp`" admits a derived one.

**Fix.**
- **O13, ledger :14757-14758, PR draft :20.** Replace "only a stop, or a restart with its run directory outside `/tmp`, ends those writes" (each place's wording) with:
  > "only a stop, or a restart whose run directory is a fixed one under the experiment root and whose `TMPDIR` is outside `/tmp` and under 80 characters (else cascor's forkserver sockets fall back to `/tmp`), ends those writes: truncating or deleting a log ends nothing, since each server writes through the descriptor its launch opened (the data service's `logs/juniper-data.log` is gone while it still serves)"

### MAJOR 4 — The check that ends the reaper rule reads the same in all four places, but it is not sufficient (Lane 16P-R8A's MAJOR 1 taken in part)

**Claim.**
- ledger :14760-14763 and h1025 :179-180: "…`--dry-run` prints PROTECT for the cascor and each leg".
- O13 :513-514 and PR draft :19: "…shows the cascor and the four legs protected".

**Evidence.**
- **(a) Environment.** The reaper takes its roots from `JUNIPER_EXP_RUN_ROOT`, `HOME`, `JUNIPER_E2E_RUN_DIR` and `TMPDIR` (`:88-89`), and its dry run prints none of them. A PROTECT verdict therefore transfers only to a run made in the same environment. `HOME` unset also empties the default root (Lane 16P-R8B's MINOR 1 raised this; no one took it or recorded it as not taken).
- **(b) A process no guard names.** Lane 16P-R8A's MAJOR 1 asked that every process item 35 starts be added to the rule in item 29, h1025 and O13. It reached ledger item 35 (:14792-14797) and h1025 :186-187 only. So the check in item 29, O13 and the PR draft still names only today's five processes, and "the cascor" becomes ambiguous once item 35 runs its own.
- **(c) A caller that reaps repeatedly.** `util/ad-hoc/2026-08-10_ea_finish_cells.bash` reaps for real before each cell (`:50-52`, `| tail -1`), for hours. One check covers only its first pass.
- **(d) A reused pid.** The `ss` comparison catches one at check time. But the launcher's `down` kills whatever holds the pid (`:143-149`), and its `up` treats a live reused pid as "already up" (`:67-70`). The stop instruction requires the check; the restart instruction did not (MAJOR 1).

**Fix.** In all four places, replace the check with:
> "check, in the environment the run will have (the reaper's roots come from `JUNIPER_EXP_RUN_ROOT`, `HOME`, `JUNIPER_E2E_RUN_DIR` and `TMPDIR`, `:88-89`, and its dry run prints none), that each guard's first line is the pid `ss -ltnpH` shows for its port, and that `--dry-run` prints PROTECT for every Juniper server then up whose command line the filter matches (`:161`), the trio's cascor, each leg and each process item 35 has started, and WOULD REAP for none of them; repeat it before each pass of a caller that reaps more than once (`util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`)."

### MINOR 1 — Round 8's records omit two things done outside its pass, and two counts are stale

**Evidence.**
- **Six of lane `b`'s archived probes were rewritten for G5.** These are `b_p02`, `p03`, `p04`, `p05`, `p06` and `p09`. Each body differs from its source in one `Path.home()` line, and each header says "Rewritten … for gate G5" (p01).
  - The archive record's round 8 (:113-134) says only "Fixed: 1 predicted alert in 1 file".
  - The ledger :14614-14615 says only "the one CodeQL alert … (1 rename)".
  - The pass's docstring (:29-31) says "round 8's 28 archived probes, one edited by the CodeQL fixer".
- **A fifth gate helper is named nowhere.** `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py` is absent from the pass's "Not part of this pass" list and from ledger :14642-14644. Yet h1025 :315-316 and PR draft :45 say "four gate helpers". There are five.
- **The G5 count.** PR draft :45 says "its G5 rewrite (70 probes, reversible)", and h1025 :60 says "It refused 70 archived probes". The tool has now rewritten 76. h1025 :309's "70 rewritten for G5" is about the 2026-10-10 probes and stands.

**Fix.**
- **The archive record's round 8.** Add:
  > "**Rewritten for G5:** six of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), whose scratch path, now under the home directory, failed gate G5, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (its marker line says so; `--reverse` restores the archived text)."
- **ledger :14615.** After "(1 rename)", add "; six of lane `b`'s were rewritten for gate G5 by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`".
- **ledger :14642.** Add "a fifth gate helper, `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`".
- **h1025 :315 and PR draft :45.** Change "four" to "five".
- **PR draft :45.** Change "(70 probes, reversible)" to "(76 probes, 70 of 2026-10-10 and 6 of round 8, reversible)".
- **h1025 :60.** Change "It refused 70 archived probes" to "It refused 70 archived probes, and 6 of round 8's".

### MINOR 2 — Item 35's own processes are guardable as written only with three conditions it does not state; and the parent's A1 still recommends the `/tmp` wrapper

**Evidence.**
- **No usable wrapper exists.** A1's example, `util/ad-hoc/2026-09-23_a_n2_stack.bash`:
  - hard-sets both `JUNIPER_E2E_RUN_DIR` and `JUNIPER_E2E_PROJECT_DIR` under a `/tmp` scratchpad (`:42`, `:49-50`), overriding any value the caller sets;
  - has a `FORBIDDEN_PORTS` list (`:62`) that predates the legs and lacks 8052, 8053, 8058 and 8059.
  - The parent's A1 (:224-225) still says "e.g. `util/ad-hoc/2026-09-23_a_n2_stack.bash`" with no caveat.
- **Ports and the run directory.** The stack's `--down` kills by port (`:599-602`) and runs `rm -f "${RUN_DIR}"/*.pid` (`:608`). The trio's guards carry the stack's own names. So a run directory equal to `e2e-trio-2026-09-22` deletes the trio's guards, and a port equal to a leg's kills that leg.
- **A data service of its own is a whole stack.** `--up` always launches data, cascor and canopy (`:567-570`).
- **A dash 4.4.1 or wheel leg's pid file.** Nothing writes it. A venv under the experiment root is protected by its own command line instead (reaper `:113-117`).

**Fix.**
- **ledger :14787 and h1025 :219.** After "a fixed directory under the experiment root", add:
  > "of its own, never `e2e-trio-2026-09-22` or `e2e-legs-2026-10-10` (its `--down` deletes `*.pid` there, `util/isolated_stack.bash:608`), and with ports clear of the trio's and the legs' (8051–8053, 8058, 8059, 8101, 8202), since `--down` and a failed `--up` kill by port; it also starts its own data service and canopy"
- **ledger :14796.** After "needs a launch of its own", add "(write its pid to a file under the experiment root, or run it from a venv there, whose command line the reaper protects, `:113-117`)".
- **parent A1 (:224-225).** Replace "(e.g. `util/ad-hoc/2026-09-23_a_n2_stack.bash`)" with:
  > "(`util/ad-hoc/2026-09-23_a_n2_stack.bash` refuses them, but hard-sets its run and project directories under a `/tmp` scratchpad, `:42`, `:49-50`, which the owner's 2026-10-26 directive forbids: copy it with both under `~/.local/state/juniper-experiments/<dir>`)"

### MINOR 3 — The list of what "no guard stops" is incomplete

**Evidence.** I grepped the tree for `fuser -k`, `pkill`, `killall`, `kill $(ss …)` and pid-file kills.
- **`util/isolated_stack.bash --up` on its default ports.** It pre-checks only 8211 (`:557-560`). A failed bring-up runs `do_down`, which kills by port (`:572-576`). Its health gates would also pass against the trio's own listeners.
- **`util/ad-hoc/e2e_canopy_leg_restart.bash`.** It SIGTERMs, then SIGKILLs, the `:8051` listener by default, after checking only that the process is the user's and runs `main.py` (`:36`, `:50-70`). It then relaunches under `${TMPDIR:-/tmp}` (`:38`).
- **Pid-file kills.** `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` (`:41-43`, `:53-60`) and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` (`:37`, `:60-68`) kill the pid in `<RUN_DIR>/juniper-{cascor,canopy}.pid`. Those are the names the trio's guards carry.

**Fix.** Ledger :14764-14767, h1025 :183-186 and O13: after `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (…), add:
> ", `util/isolated_stack.bash --up` on its default ports (it pre-checks only 8211, and a failed bring-up runs `--down`, `:557-576`), `util/ad-hoc/e2e_canopy_leg_restart.bash` (stops the `:8051` listener by default, `:36`, `:50-70`); and point no stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find"

### MINOR 4 — r8h still asks the old O13 and states the old rule

**Evidence.**
- r8h :109-111 offers "an `x` tmpfiles line plus restored pid files, or leave it. Until then: reaper only with `--dry-run`".
- r8h :88 says "which every run reads".
- Round 8 added "Its owner questions are overtaken…" to r6h's banner (:8), following Lane 16P-R8B's NIT 3. r8h's banner (:3-8), written outside the pass, has no such line.

**Fix.** Append to r8h's banner:
> "Its owner questions are overtaken: the parent's O2 and O13 ask them, and guard pid files were written on 2026-10-26."

### MINOR 5 — O13 asks "who", not which choice, and omits what a restart costs

**Evidence.**
- The directive forces a choice: stop the trio, restart it, or keep it writing. O13 (:503-517) lists neither the choices nor their cost.
- The parent's own Lane A traps (:366-367, marked UNVERIFIED) say the trio's cascor holds the "2/68/2" network, and "a resumed snapshot has NO metrics history".
- Stopping the trio also ends the cascor primary's freeze (parent P6, :202-203).

**Fix.** Append to O13:
> "The choices: stop the trio; restart it so (a stop or restart loses the cascor's in-memory network, "2/68/2" by the Lane A traps, which a resumed snapshot restores without its metrics history); or let it write under `/tmp` until a named date or item. Stopping it also ends the cascor primary's freeze (Dependencies, P6)."

### MINOR 6 — How a further round is run: h1025's recipe points at r6h's steps, not the ones round 8 ran

**Evidence.**
- h1025 :67-70 sends each round to r6h's steps 1 to 3. Those list 17 blob listings ending at `78e5fd8f` (r6h :40-43) and call the archiver directly.
- Round 8 ran r8h's steps instead (:39-48): 19 listings, the archive wrapper, `…_excluded_by_content.py` and the marker grep.
- Since round 8 put the lanes' scratch in this worktree's `tmp/`, the doc-link hook walks it and fails. The brief records 55 broken links, and round 8's recorded run shows that hook Skipped (`tmp/phase16-round8/r8_precommit.txt:21`). The recipe says nothing about either.

**Fix.** h1025 :69: replace "`HANDOFF_2026-10-25_canopy-phase16-round6-next.md`'s steps 1 to 3 describe" with:
> "`HANDOFF_2026-10-26_canopy-phase16-round8-next.md`'s steps 1 to 3 describe (blob listings: the archive record's latest round's, plus the latest freeze); run pre-commit with `SKIP=juniper-check-doc-links` and the link checker separately with `--exclude tmp`, since the hook walks the tree and the lanes' scratch is under `tmp/`"

### NITs

1. The archiver's docstring (`util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py:11`, `:14`) and the archive record's intro (:4-5, :12-13) still say the probes are copied "out of tmpfs" and that the listings are made "in the session's scratch directory".
2. h1025's verification block (:263-264) cannot show what its comment claims. `ss -ltnH` prints no pid, and `head -qn1` drops the file names. Write `ss -ltnpH …` and `grep -H . <the seven files>`.
3. h1025 :119 runs item 29 "per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`", but every bullet below it removes by `git worktree remove` alone or by `git branch -D`. Write "by the commands below, never through a cleanup procedure (the parent's A9)".
4. h1021's RENUMBERED note (:8) gives the next item number (38) but not the next finding id. Only h1025 (:46, :250) says F-CANOPY-074. Add "and new ids from F-CANOPY-074".

## Round 8, finding by finding (round-8 archive)

**Lane 16P-R8A.**
- **MAJOR 1:** taken in part. The wrapper text went into ledger item 35 and h1025's cascor bullet. The rule addition reached only ledger item 35 and h1025's rule, not item 29, O13 or the PR draft (MAJOR 4). The data note was taken in Lane 16P-R8B's MINOR 4 form.
- **MAJORs 2 and 3:** taken, merged with Lane 16P-R8B's text. The merged texts agree across the ledger, h1025, O13 and the PR draft.
- **MINOR 1:** taken outside the pass, by keeping "tmpfs" for rounds ≤ 7 (archiver `:79`). This is correct: rounds 1 to 7's headers rebuild, and no round-8 header says "tmpfs" (p01). The docstring and the archive record's intro were left (NIT 1).
- **MINOR 2:** taken, more precisely.
- **NITs 1 to 4:** taken. NIT 4's qualification omits `HOME` (MAJOR 4).

**Lane 16P-R8B.**
- **MAJOR 1:** taken. Its `cwd` re-check before a stop was dropped; that is harmless.
- **MAJOR 2:** taken. Its appended leg restart is the new error in MAJOR 1.
- **MINOR 1:** taken in the live statements, with round 7's record keeping its phrase. That is right for a record. `HOME` unset was not addressed.
- **MINOR 2:** taken; the list is still incomplete (MINOR 3).
- **MINOR 3:** taken. A9 is verified: the worktree's HEAD reflog is the one entry `3a6dea95`, and canopy `main` contains it.
- **MINOR 4:** taken in both places.
- **MINOR 5:** taken.
- **NITs:**
  - 1, 2 and 4 to 6: taken. NIT 5 holds: `0174c3dd` is an ancestor of `f694a450`.
  - 3: taken for r6h, not r8h (MINOR 4).
  - 7: taken. The ledger is 1,272,843 bytes.

## What I checked and found correct

- **The pass.** It replays from `33d3605e`'s six files: `--check` reports 32 substitutions (10/14/3/1/3/1), and all six outputs equal `76d5f2c7`.
- **Round 8's 28 probes.** 21 equal their sources below the header. One differs by the CodeQL rename (`a_p08`), and six by the G5 rewrite.
- **The live servers.** All seven listeners match their guards, with ppid 13362. The legs' working directories and their two variables match the legs README.
- **The logs still grow.** The cascor log is 506,008,355 bytes at 21:12:40Z, and the `:8052` and `:8053` logs changed at 21:12Z.
- **`main`.** It is at `a829804b`: 38 commits and 135 files, sharing no path with the branch. G-TMP is not on it.
- **The other `/tmp` PRs.** All ten listed ones are OPEN. None is in juniper-ml, and none touches canopy's cleanup procedure or `src/`, which the artifact cites.
- **juniper-ml#2360.** It shares no path with the branch. Its edit to juniper-ml's cleanup procedure is in the sweep section only, so Step 3 and Phase 7 stand.
- **The Changed lists.** h1025's and the PR draft's group counts hold against all 641 paths (633 added, 8 modified), except the helper count.
- **The cleanup routes.**
  - A9 and item 29 agree.
  - juniper-ml's Phase 7 and `util/worktree_cleanup.bash` act on juniper-ml's primary only.
  - No juniper-ml package is installed editable in `JuniperCascor1` or `JuniperCanopy1`, so no listed cleanup pulls code the trio runs.
- **The SessionStart hook.** It writes `TMPDIR`, `TMP` and `TEMP` to `$CLAUDE_ENV_FILE` as the primary's `tmp/`. h1025 :195-196 holds.
- **Cited lines.** The ledger's `:7700` "Q" quote is right, and the A1 wrapper's `:42` and `:49` are as cited.

## Housekeeping

- **Scripts.** All are in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B/`:
  - `p01_r8_probe_vs_source.py`, `p02_crossdoc_sweep.py`, `p03_listeners_guards_legs.py`, `p04_settings_and_rule_texts.py`;
  - `p05_pr2360_patches.py`, `p06_gtmp_exposure.py`, `p07_changed_list_census.py`, `p08_gtmp_reconcile.py`.
  - p02, p03 and p04 hold 7 G-TMP literal lines between them.
- **Leave out of any archive** (each under `…/lane16PR9B/`):
  - `ext76/`, `ext76_all/`, `ext_f694/` and `replay/`: extractions and the pass's replay;
  - `dl_pr2360/`: #2360's checker, baseline and test, downloaded, read and not executed;
  - the root-level copies (`pass_r8.py`, `archiver_76d.py`, `consensus_proc.md`, `r8_reports.md`, every `*_76d.md`, `ledger_33d.md`, `pml_readme.md`, `precommit_f694.yaml`, `ci_f694.yml`) and every root-level `*.txt`, `*.json`, `b.s` and `m.s`.
- **Read beyond the listed sources, read-only:**
  - stdlib `tempfile.py` and `multiprocessing/{context,connection,util}.py` in `JuniperCascor1`, and `/usr/lib/python3.9/tempfile.py`;
  - the `direct_url.json` files of both conda environments (paths only);
  - the round-8 orchestrator's outputs;
  - #2360's files and `main`'s ruleset, by `gh` GETs;
  - `stat` of the `/tmp/juniper-e2e` logs (no reads);
  - canopy worktree HEAD reflogs, by `git -C … log -g`.
- **Side effects.** `TMPDIR` was set for every Python run, but not for the `git` and `gh` reads. Nothing was written under `/tmp`.
- **Could not check:**
  - `JuniperCanopy1`'s current dash version (the environment is not a permitted source);
  - whether the data service still holds its deleted log open (`/proc/<pid>/fd` is not permitted);
  - whether the trio's cascor created `/tmp/pymp-*` (listing `/tmp` is not permitted);
  - whether the verify worktrees are clean;
  - turing's state.
- **Refused by the shell guard:** one command that ran `sed` and `grep` on a variable path (`P=…`). I re-ran it with literal paths.

---
