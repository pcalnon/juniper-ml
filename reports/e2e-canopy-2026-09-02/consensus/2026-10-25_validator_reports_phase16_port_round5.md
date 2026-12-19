<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 5 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 11966d19 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 4's pass and what came with it: the 37 substitutions of util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py, among them the parent's three new § Context A6 rows, its gc note, O2 and A2, item 29's legs and the new handoff's landing recipe; the CodeQL fixer's docstring; round 4's 46 archived probes, one edited by hand for the detect-private-key hook; the round-4 handoff with its SUPERSEDED banner; Phase 16's PR body draft; and the two local provenance refs holding Phases 10 and 11's freezes. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR5_common_brief.md and lane16PR5{A,B}_phase16_port_brief.md.

## Lane 16P-R5A — replay and re-derivation of round 4's pass, records and probes

*agent `a390c3a1be9356dd0` · round 1 · last-assistant-text (not resumed) · 14536 chars*

VERDICT: SOUND-WITH-FIXES

Round 4's pass replays byte for byte, and every figure, date and count it adds re-derives. The 46 probes rebuild from their lane sources except by the three recorded edits, and the archive replays exactly. I found three MINORs and six NITs. None changes a number, a disposition or an owed action, so this lane gives no reason for a round 6.

## Findings

### MINOR 1: the new handoff's Legs bullet still stops the legs before item 35 uses them
- **Claim.** `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md:105-111`, inside "Remaining, in order" step 2 (item 29): "Before item 35 uses them, write each listener's pid back … Then stop a leg with `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`…".
- **Evidence.**
  - Item 35 is step 3 of the same list (`:113`).
  - Three other places put the legs after item 35: the same handoff's goal statement (`:26-27`, "except the two canopy verify worktrees and their four legs … remove those once its drives on them are done"), its verify-worktrees bullet (`:91`) and the ledger's item 29 (`JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md:14531-14532`).
  - Only the Legs bullet has no condition, so read in order, step 2 writes the pids back and then stops the legs. This is left over from Lane 16P-R4B's MINOR 4.
- **Fix.** In that handoff, replace "Then stop a leg with" with "Once item 35's drives on a leg are done, stop it with".

### MINOR 2: the archive record calls 20 staging copies "the fixer's self-test files"
- **Claim.** `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md:64`: "20 under its `tmp/` (the fixer's self-test files)".
- **Evidence.**
  - `self_test()` in `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py` (`:207-247` at `11966d19`) only calls `fix_open_line` on strings. It writes no file.
  - The 20 files are `2026-10-24_phase16_tv{0,1,2}_t.py` and `2026-10-25_phase16_tf00…tf11_t.py`, under `lane16PR4A/tmp/tmp.*/`. They are Lane A's fixer test forms (the originals are in `work/fixer_forms*/` and `work/fixer_v2/`), as staged by the fixer's `main()` in its `mktemp -d` check (`:276-281`).
- **Fix.** "20 under its `tmp/` (the fixer's staged copies of those test forms, from the check it runs before writing; `--self-test` writes no file)".

### MINOR 3: the pass's docstring list of what lies outside it is incomplete
- **Claim.** `util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py:27-31`, "Not part of this pass: …".
- **Evidence.** `git diff --name-status 45f3281f 11966d19` adds four files the list never names:
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR4_common_brief.md`;
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR4A_phase16_port_brief.md`;
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR4B_phase16_port_brief.md`;
  - `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`.

  Two smaller inaccuracies:
  - The round-4 handoff is listed only by "the SUPERSEDED banner", but the whole file is new to the tree.
  - "The lane that raised each change is named beside it" is false for SUBS[9] (the Supersedes line), whose comment cites round 3's handoff, not a lane.
- **Fix.** Either amend the docstring, as round 4 did for the fixer's, or record it in round 5's record: "…round 4's archived probes and report archive (…), the round-4 briefs (`reports/e2e-canopy-2026-09-02/drafts/lane16PR4_common_brief.md` and `lane16PR4{A,B}_phase16_port_brief.md`), Phase 16's PR body draft (`reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`), the round-4 handoff `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` with its SUPERSEDED banner (a file `45f3281f` does not hold)…".

### NIT 1: the `gc` note says `--auto` always drops entries
- **Claim.** `HANDOFF_2026-10-03_canopy-consolidated.md:311`: "any `git gc`, `--auto` included, drops a reflog entry … once the entry is 30 days old".
- **Evidence.**
  - The installed git is 2.53.0. Its git-gc(1) says `--auto` "checks whether any housekeeping is required; if not, it exits without performing any work". Reflog expiry runs only "once housekeeping is triggered by exceeding the limits" of `gc.auto` (6,700 loose objects) and `gc.autoPackLimit` (50 packs).
  - git-maintenance(1) says only `maintenance.gc.enabled` is on by default, so `maintenance run --auto` inherits the same limits.
  - juniper-ml now has 4,099 loose objects and 27 packs.
- **Fix.** "any `git gc` that runs, including one `--auto` starts once `gc.auto`'s 6,700 loose objects or `gc.autoPackLimit`'s 50 packs are exceeded, drops…".

### NIT 2: "reached them" is a future date in the past tense
- **Claim.** `JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md:14424`: "git's default 30-day expiry reached them from 2026-11-03".
- **Evidence.** The dates are future, and the range runs to 2026-11-07. `phase16_pr_body_draft.md:18` says "which git's default gc would have pruned from 2026-11-03", but gc first expires their entries and only then prunes.
- **Fix.**
  - Ledger: "would have reached them from 2026-11-03 (the last on 2026-11-07)".
  - Draft: "whose reflog entries git's default gc would have expired from 2026-11-03 to 2026-11-07, and then pruned".

### NIT 3: the memory line was not updated after round 4's freeze
- **Claim.** `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md:215-216` says the `MEMORY.md` line is "updated after each round's freeze from round 2 on".
- **Evidence.** The `MEMORY.md` index loaded into this lane at its start (about 16:59, after the 16:56 freeze) still reads "3 rounds done, round 4 next". I did not read the memory file itself.
- **Fix.** Update the line to "4 rounds done, round 5 running".

### NIT 4: the fixer's docstring still names round 1's file prefix
- **Claim.** `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py:16` names `util/ad-hoc/2026-10-24_phase16_r<round>_*.py`.
- **Evidence.** The code has globbed `2026-10-2[0-9]_phase16_{round}_*.py` (`:261`) since round 3 (`45f3281f`), and rounds 3 and 4 are archived as `2026-10-25_…`. Round 4 edited this same docstring and left the line.
- **Fix.** "(``util/ad-hoc/2026-10-2x_phase16_r<round>_*.py``: rounds 1 and 2 under ``2026-10-24_``, later rounds under their own day; archived by …".

### NIT 5: the one added line over 512 characters
- **Claim.** `reports/e2e-canopy-2026-09-02/phase16-port/README.md:12`, the re-joined relocation row, is 674 characters.
- **Evidence.**
  - `.markdownlint.yaml` sets `line_length: 512`, and tables count by default.
  - Rows `:10` (617) and `:14` (521) were already over.
  - `reports/.*` is in the pre-commit global exclude, so no gate sees it.
  - It is the only line, of the 192 the pass adds, over 512.
- **Fix.** None is needed for a gate. If the rule should hold, move the "made by" command into a note under the table.

### NIT 6 (not round 4's): a row with an extra cell
- **Claim.** `JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md:3584` has 3 cells against its header's 2.
- **Evidence.** The `|` in `grep -iE 'oom|killed process'` splits the cell under GFM. The row is already on `main` (`f694a450:3571`).
- **Fix.** `oom\|killed process`.

## What I checked and found correct
- **The pass.**
  - All 37 substitutions (9 / 16 / 1 / 7 / 1 / 3) apply.
  - `--check` exits 0 and writes nothing (blob ids unchanged).
  - The real run makes all 6 files byte-identical to `11966d19`, and a second run refuses.
  - The docstring's matching rules and `--check` text are accurate.
- **The twenty freezes.**
  - Phases 10 and 11's 11 exist on this host; Phases 12 to 14's 9 do not, and neither do Phase 15's 3.
  - Before the new refs, `rev-list --all` (worktree HEADs included) reaches 0 of the 11 and `--reflog` reaches all 11. After them, all 11 are reachable.
  - The refs hold exactly Phase 10's five and Phase 11's six, plus three commits nothing cites: `a20241c9`, `3f822f2a` and `5689fedd`.
  - GitHub answers 422 for all twenty; the control `f694a450` resolves.
- **Rebases and expiry.**
  - Phase 10's branch was rebased 2026-10-05 06:49:03 CDT onto `a0a120d5`, and Phase 11's 2026-10-08 07:23:25 CDT onto `d3971e10`; both targets are on `main`.
  - Each freeze is named only by its branch's reflog and its worktree's HEAD reflog.
  - From each freeze's last mention, the 30-day expiry falls on 11-03 (3 freezes), 11-04 (4) and 11-07 (4).
- **canopy's four commits.**
  - Last named 2026-09-23 15:08 (`78c057e2`) and 2026-09-24 01:50 to 04:43 (`b07943d6`, `26bf27b3`, `96e7b105`), each in a branch reflog and its worktree HEAD's.
  - No ref reaches any of them, and all four are past 30 days.
- **gc configuration.** Neither repository sets a `gc.*` or `maintenance.*` key at any scope. git-reflog(1) says `--all` processes every worktree's reflogs.
- **Archive counts.**
  - Round 1: 55 / 2,250 (with or without `486e05ba`), and 63 / 2,242 without canopy `v0.6.0`–`v0.8.1`.
  - Round 2: 51 / 31 / 15,294 of 15,376, with 15,243 recognised. Round 3's "15,276" adds two `dm_*.py` exact copies of canopy files at commits no listing covers.
  - Round 3: 40 / 0 / 18,463 of 18,503, with 18,365 recognised and 89 / 9 not.
  - Round 4: 46 / 0 / 11,068 of 11,114, with 10,963 recognised and 84 / 20 / 1 not.
  - The seven juniper-ml listings regenerate identically.
- **The round-4 record.** The lane tallies (3 MINORs and 6 NITs; 2 MAJORs, 7 MINORs and 10 NITs), the 40/40 rebuild, "one NIT left as a record", 21 + 25 probes and the reports' character counts all match the report archive.
- **Lane 12-R2A.** "0 of 80 / 0 of 55" is in Lane 12-R2A's section of the 10-10 round-2 report (`:29`) and in the evidence README (`:298-300`). No Phase 16 round re-ran it.
- **Renderer lines.**
  - dash 4.2.0's renderer matches its RECORD hash. `completeJob` (`:925-937`) is called only at `:966`, `:970`, `:979` and `:983`.
  - `:1038` and `:1113` are the websocket transport's releases.
  - canopy never enables that transport: neither commit's `Dash(...)` sets it, and `log -S` finds no commit adding it (the control string finds 26).
- **`main`'s commits since `f694a450`.** 5 commits and 31 paths at `d64ffcec` (09:08:38Z), and 11 commits and 67 paths at `f823b0b7` (21:18:16Z), with 0 of the branch's 519 paths shared. Since then, `fc65c2d7` and `c86a5e5e` touch 5 paths, none shared.
- **Round 4's probes.**
  - All 192 compile. The prescreen is silent on the 46 and on rounds 1–3's 146, and its known answer passes.
  - 43 of 46 rebuild byte for byte. Rerunning the frozen fixer with `--round r4` on the pre-fix copies reproduces all 46.
  - The hand edit holds: `KEYS` has the same 10 values in the hook's order, the lane's source held all 10 markers whole, the archived file holds none, and only its `KEYS` lines and one header line differ.
  - Renaming `pat` and dropping `re` are safe, since neither name is read.
  - The fixer's new docstring matches `:156`, `:161`, `:163`, `:185` and `:198-199`.
- **Step 4.** Every `.py` file in both lane directories is archived, excluded or (none) a copy. Both lanes' Housekeeping lists equal the recorded excludes.
- **Table shape.** No mismatched row in any table the pass touched: the README went from 2 mismatched rows to 0, and the parent's tables have 49 rows.
- **Triage.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
- **Other spot checks.**
  - The A6 rows, hosts and turing worktrees are right, and Phase 14 names no worktree.
  - The 13 commits and both handoff commits in the 2026-10-10 row are right.
  - The launcher's pid file, `down` and `cd "$SRC_DIR"`; `/tmp` at 10 days; the run directory holding logs and no pid files; and `isolated_stack.bash`'s 8101 / 8202 / 8051 are as stated.
  - So are Steps 2 and 10 of the cleanup procedure, the banners, round 3's Not taken items, the G5 marker's text (last changed at `5b6fdb57`, 2026-10-25), and the round-1 report's `:128` sitting in Lane 16P-A's section.
  - Phase 6's contrary reading of `:1038` (`:7268-7270`) is already corrected at `:7417`.

Changed: no file in either repository.

## Housekeeping
- **Scripts I wrote**, in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR5A/probes/`: `p01_blob_compare.py`, `p02_consensus_shas.py`, `p03_ctx.py`, `p04_reach.py`, `p05_reflog_mentions.py`, `p06_renderer_lines.py`, `p07_archive_replay.py`, `p08_compile.py`, `p09_rebuild.py`, `p10_keys_check.py`, `p11_table_shape.py`, `p12_section_of.py`, `p13_subs_words.py` and `p14_fixrun.py`.
  - `p02` was edited in place to take a `P02_MIN` variable. `p05` was fixed for the prescreen after its first run, and its re-run output is identical.
  - All 14 have 0 prescreen alerts, no whole marker, no home path and no e-mail shape.
- **Leave out of any archive** (each under `…/lane16PR5A/`):
  - `after/`, `replay/` and the root `pass_r4.py`: copies;
  - `t1196/`: the export of `util/ad-hoc/` and the handoffs at `11966d19`, 2,180 `.py` files;
  - `fixrun/`: the fixer re-run, with copies and rebuilds;
  - `out/`, `mylistings/` and `triage/`: extractions, regenerated listings and a ledger copy;
  - `__pycache__/`.
- **Read beyond the listed sources, read-only:**
  - `git -C juniper-canopy config --get-regexp '^(gc|maintenance)\.'`, because my brief asks for both repositories' gc configuration;
  - rounds 1–3's lane scratch in session `b153cc3a-46db-4512-b6c0-d953d1375d00`'s scratchpad, to replay their counts;
  - dash 4.2.0's renderer, `dash.py`, `_callback.py` and RECORD in `JuniperCanopy1`;
  - `/usr/lib/tmpfiles.d/tmp.conf`, and listings of `/etc/tmpfiles.d/` and `/tmp/juniper-e2e/`;
  - git's man pages;
  - in juniper-ml, `git ls-tree`, `git archive` (to a tar file in scratch) and plain `git log`;
  - `gh api` GETs only.
- **Could not check:**
  - canopy's object counts, since `count-objects` is not among canopy's allowed commands;
  - reflog entries' old shas, which I inferred from each reflog's chain;
  - round 4's dry-run output;
  - whether the reports are verbatim, beyond character counts;
  - turing's refs;
  - the current `MEMORY.md`;
  - dash 4.4.1's renderer, which is not installed.
- **Refused by the shell guard**, each re-run as plain commands or a saved script:
  - a `for` loop running `gh api` on a variable;
  - `man -w; which git; ls $(which git)`;
  - `git ls-tree` chained with a `for … cmp` loop;
  - a `$(for … printf …)` argument builder;
  - a `for … sed $f` loop;
  - an `awk` program with `END{}`.

---

## Lane 16P-R5B — adversarial on round 4's changes, the provenance refs and the landing

*agent `a774c740ce43f1b09` · round 1 · last-assistant-text (not resumed) · 31702 chars*

VERDICT: SOUND-WITH-FIXES

Round 4 was answered, but three owed actions are still wrong, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires a round 6. The round-4 pass replays byte for byte: 37 substitutions (9 / 16 / 1 / 7 / 1 / 3) turn `45f3281f`'s six files into `11966d19`'s, and a second run refuses. Every round-4 MAJOR, MINOR and NIT was taken. Three were taken in a different form or only in part. No count, rating or finding disposition moves. The three owed actions, two of them left by round 4's own corrections:

- **MAJOR 1.** The `/tmp` aging that removed the legs' pid files removed the trio's too, and the trio's cascor is now reapable. Lane 16P-R4B's own evidence noticed the missing trio files; the pass took up only the legs.
- **MAJOR 2.** A6 still misses three local-only canopy commits the ledger cites. One of them is held only by reflogs and is already past git's expiry, so "canopy's four reflog-only commits" is five.
- **MAJOR 3.** Marking the round-4 handoff superseded dropped two of its planned messages to turing. Meanwhile `main`'s copy of h1021, which is what turing reads, still deletes the only holder of Phase 15's freezes.

Names used below, all at `11966d19` unless stated:
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1025**: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **r4h**: `…/HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **INDEX**: `…/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **r4 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round4.md`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **reaper**: `util/reap_pytest_orphans.bash`
- **stack**: `util/isolated_stack.bash`
- **procedure**: `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`
- **push tool**: `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py`

**Changed:** no repository file; I wrote only in my scratch directory.

## Findings

### MAJOR 1 — the trio's pid files aged out of /tmp too, and its cascor is now reapable

**The claims**
- h1025:105-108: "The four legs … were still up on 2026-10-25, but their pid files are gone … and the reaper's pid-file protection no longer covers them."
- h1025:112: "**Never touch the trio** (`:8051`, `:8101`, `:8202`)."
- ledger:14533-14535 says the same of the legs, and nothing anywhere covers the trio's own pid files.
- r4 archive:275, in Lane 16P-R4B's MAJOR 2 evidence: "The same directory holds no trio pid file either. I did not establish where the trio's lived." The pass never followed this up.

**The evidence**
- **Where the trio's pid files were.**
  - stack:115 sets the run directory to `${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}`, and :117 puts the logs under `${RUN_DIR}/logs`.
  - stack:380, :412 and :522 write `juniper-data.pid`, `juniper-cascor.pid` and `juniper-canopy.pid` at the top of that directory.
  - The trio's logs are `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log`, both written at 17:36–17:37 today. So the trio's run directory is `/tmp/juniper-e2e`.
- **They are gone.** `find /tmp/juniper-e2e -maxdepth 3 -name '*.pid'` returns 0 files, and depth 3 is how deep the reaper itself looks (reaper:93-104). The trio started on 2026-09-22 (parent:185-186), and `/tmp` deletes files untouched for 10 days (h1025:106).
- **The cascor is a reaper candidate.** stack:411 starts it as `nohup uvicorn api.app:create_app --factory …` inside the activated `JuniperCascor1` env, so its command line begins with that env's Python. reaper:161 selects any process whose command line matches `/python/` and `/JuniperC[a-z0-9]+/`.
- **The cascor has no protection left.** The reaper protects a process in two ways (reaper:88-117): its pid is in a `*.pid` file under the run directory, or its command line contains the run directory. The pid file is gone, and the command line names no run directory. Once reparented, as the launcher's REAPER NOTE (launcher:24-28) says nohup'd services are, it meets reaper:208-210. So a reaper run without `--dry-run` would kill the trio's cascor and the in-memory network it holds.
- **The other two trio processes are not candidates.** canopy (`nohup env … python main.py`, stack:509-521) and data (:379) run as plain `python`, which names no Juniper env.
- Not verified against the live process table: I read neither `ps` nor `/proc`, because the brief's source list does not include them.

**The fix**
- After h1025:112, add:
  > "  - **The trio's pid files are gone too.** `util/isolated_stack.bash` wrote `/tmp/juniper-e2e/juniper-{data,cascor,canopy}.pid` (`:380`, `:412`, `:522`) when it launched the trio on 2026-09-22, and `/tmp`'s 10-day age removed them with the legs'. Its cascor (`:8202`), started as `uvicorn` in `JuniperCascor1`, matches `util/reap_pytest_orphans.bash`'s candidate filter (`:161`) and now holds neither protection key, so a run of the reaper would kill it. Run the reaper only with `--dry-run` until the owner (O13) has those pid files restored or rules on the trio."
- Append one sentence saying the same to the legs' bullet in the ledger's item 29 (ledger:14536).
- Extend the parent's O13 (parent:485-486) with: "…, and whether to restore the trio's pid files, which `/tmp` aged out (its cascor is reapable until then)".

### MAJOR 2 — A6, O2 and the gc note still miss three local-only canopy commits the ledger cites

**The claims**
- parent:288 introduces A6 as "Provenance for local-only commits the ledger cites".
- parent:297: "| canopy | branch `fix/f054-replay-block-clientside` | `723ee812` (two branches hold it) |".
- parent:312-313, the gc note: "canopy's four reflog-only commits above are past that (their last entries are of 2026-09-23/24) and have no hold".
- parent:479-480, O2: "Phases 9 to 16 and the 2026-10-10 review".
- parent:577: "HELD by A6 (branch holds `723ee812`)".
- ledger:14426 and PR draft:18 both say "canopy's four reflog-only commits".

**The evidence** (probes `p01` to `p03`)
- **Method.** I took every hex token in the ledger and four handoffs. I resolved each in juniper-ml with `git cat-file`, and in canopy against `git log --all` and `--reflog`. I then checked what remotes and tags reach, and asked GitHub with `gh api …/commits/<full sha>`.
- **juniper-ml is complete.** Every local-only commit the ledger cites is held by a ref and appears in an A6 row or range. None is held by a reflog alone. The Phase 9 range `e624c281…b0eb4ac1` is exactly ten commits on `docs/canopy-e2e-phase9`'s first-parent line. So for Phases 9 to 16 and the review, A6 is complete on this host's evidence.
- **canopy has three more cited commits that A6 does not list:**
  - **`eab7cf43`.** The ledger cites it at :7157 ("`:8053` at **`eab7cf43`** launched from the fix worktree"), :7285, :7473, :7631 and :7635 (Phase 6). GitHub returns 422 "No commit found". It is absent from `log --all` and present only in `--reflog`.
    - Its reflog entries are `fix/f035-metrics-store-running-guard@{2026-09-10T05:12:57-05:00}` "commit" and then `@{…05:23:10-05:00}` "commit (amend)", which moved the branch to `6f04da6e`. The same pair is in the HEAD reflog of worktree `juniper-canopy--fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac`.
    - So its last entry passed git's 30-day expiry for unreachable entries on 2026-10-10 at 10:23Z. The next `git gc` in canopy, including an automatic one, can prune it.
  - **`85415f3c` (v2) and `a967a5bd` (v3).**
    - ledger:8519-8520 calls `85415f3c` "frozen for round 2 as the local commit", and :8543 calls `a967a5bd` "v3 is frozen as the local commit". ledger:8743-8746 puts M-METRICS-13's verdict "@ `85415f3c`".
    - The click-by-click matrix, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-CLICK-BY-CLICK-TEST-MATRIX.md`, cites these commits in seven rows (lines 428-435).
    - GitHub returns 422 for both.
    - Excluding `fix/f054-replay-block-clientside`, `git log --source --exclude=refs/heads/fix/f054-replay-block-clientside --all` reaches them only through that branch's worktree HEAD. So the branch and its worktree are their only holders, while A6 tells the owner the branch holds only `723ee812`, which a second branch also holds.
- **The four A6 does list are past expiry, as the gc note says.** Their last entries run from 2026-09-23 15:33:38 to 2026-09-24 04:43:57 -0500. With `eab7cf43` that makes five unheld commits. Round 4 created holds for Phases 10 and 11, which had until 2026-11-03 at the earliest, and none for these five, which are already past expiry.

**The fix**
- Add an A6 row:
  > "| canopy | **reflog only** of `fix/f035-metrics-store-running-guard` (+ its worktree HEAD, `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac`; amended to `6f04da6e` 2026-09-10) | `eab7cf43` (Phase 6's `:8053` leg) |"
- Change parent:297 to:
  > "| canopy | branch `fix/f054-replay-block-clientside` (+ its worktree HEAD) | `723ee812` (two branches hold it), and alone Phase 8's frozen local commits `85415f3c` (v2) and `a967a5bd` (v3), which the matrix's M-METRICS-11 to -16 and -18 rows cite |"
- In the gc note (parent:312-313), write: "canopy's five reflog-only commits above are past that (their last entries are of 2026-09-10 and 2026-09-23/24)".
- In O2 (parent:479-480), write "Phases 6 to 16 … canopy's five reflog-only rows", and change "four" to "five" at ledger:14426 and PR draft:18.
- At parent:577, write: "(branch holds `723ee812`, and alone `85415f3c` and `a967a5bd`)".
- Make interim holds now, as round 4 did for Phases 10 and 11; they lose nothing. In canopy, by the owner or a session allowed to write there:
  - Run `git branch provenance/canopy-e2e-<sha8> <full sha>` for each of `eab7cf43c7e1b1ce85d48e55ac77e2c4b5118b18`, `78c057e23b09149add0b23ebfc4c0f852fe8f602`, `26bf27b3c0e191d43002f2efaf332fa5d1a72b8e`, `96e7b1050cfb2b21e4724cc96fc4a54383ece6ea` and `b07943d63bef8d9cb68a9e714e11efcc4dacb130`.
  - Then record them in A6.

### MAJOR 3 — superseding r4h dropped two of its messages to turing, and main's h1021 still deletes Phase 15's only holder

**The claims**
- r4h:3-6, its banner: "SUPERSEDED 2026-10-25 by … h1025 … The landing and the work after it are h1025's."
- r4h:81-86 planned a post-merge message to turing that included "Phase 17 lands only after Phase 16, built from `origin/main` after the merge" and "h1021's item 9 now keeps `sequential-coalescing-boot`'s branch (Phase 15's freezes) until O2".
- h1025:80 sends turing only "the PR number".
- h1025:86-87 sends "the PR number, the merge sha, the highest item (37), the triage line, this file's name, and O18".

**The evidence**
- **h1021 on `main`.** `main`'s copy is `f694a450`'s blob; nothing on `main` has touched it since (`p05`). It has no RENUMBERED note. Its item 9 (`:106-107`) reads "remove it through `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`". That procedure's Step 10 (procedure:214-224) runs `git branch -d` and then `-D`, which deletes the only holder A6 names for Phase 15's freezes (parent:304).
- **The parent on `main`.** Its A2 still says "rebase onto live `main` immediately before upload". That is the step that left Phases 10 and 11's freezes held only by reflogs.
- **The fixes have not reached turing.** The corrected texts (h1021:3-15, h1021:117-123 and parent:231-232) reach `main` only with this PR, and nothing tells turing to re-read them.
- **A message is not proof of delivery.** SendMessage's own description says a cross-session send "means the message reached that session, not that its Claude read it", and that the receiver may hold it for its user's approval.
- **If Phase 17 lands first instead.** Both PRs upload whole copies of the ledger, the parent and the INDEX. h1025:69-72 would detect the overlap but says nothing of what to do then.

**The fix**
- Replace h1025:80 with:
  > "- message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it, and with three things `main`'s copies do not yet say: Phase 17 lands only after this PR merges, its ledger, parent and INDEX built from `origin/main` after that merge (h1021's RENUMBERED note); h1021's item 9 now removes `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch, the only holder of Phase 15's freezes, until O2; and the parent's A2 now forbids rebasing a branch whose freezes the ledger cites. Ask for an acknowledgement: an unanswered send is not agreement;"
- At the end of h1025:86-87's list, add: "…, O18, and that h1021's RENUMBERED note and item 9 and the parent's A2 are now on `main`".
- At h1025:72, after "check again just before the push", add:
  > "If a shared path appears (Phase 17 landed first), stop: rebuild each shared file from `origin/main` by replaying Phase 16's edits, as `util/ad-hoc/2026-10-20_phase15_rebuild_shared_files_for_landing.py` did, never by a rebase."

### MINOR 1 — h1025's landing lost r4h's PR-body, gate and stop steps

**The claims**
- h1025:77-79: "open the PR, with its body made from `…/phase16_pr_body_draft.md`, which lands with the branch: `gh pr create … --body-file <body>`".
- h1025:65: "**Land the PR** if it has not merged."

**The evidence**
- PR draft:19 still reads "- **Consensus**: _ROUNDS_.", and its attribution lines (:51-53) name this session.
- r4h carried steps h1025 does not:
  - :69-72 said to fill the Consensus line, re-check the counts and end with the landing session's attribution lines;
  - :56-61 ran the gates over every staged path;
  - :87 updated the memory;
  - :62-63 repeated review rounds until one changed nothing.
- ledger:14442-14443 says round 5 is required. A session starting from h1025, which parent:147 and the INDEX name as the current Linux-host handoff, would land the PR without further rounds, with `_ROUNDS_` in its body.

**The fix**
- Replace h1025:65 with:
  > "1. **Land the PR** if it has not merged, once the last round in Phase 16's Consensus record changed no number, disposition or owed action (§4); until then run the next round as `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`'s items 1 to 3 describe."
- Replace h1025:77-79 with:
  > "open the PR with a copy of `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` as its body (the draft itself lands with the branch), its `**Consensus**` line filled from Phase 16's Consensus record, its counts re-checked against the triage and `git diff --name-only f694a450 HEAD`, and its attribution lines the landing session's: `gh pr create … --body-file <that copy>`"
- After h1025:87, add: "Then update the auto-memory arc entry and its `MEMORY.md` line."

### MINOR 2 — the legs' pid-file restore only applies if item 35 uses them, has no leg-to-worktree map, and will age out again

**The claims**
- h1025:108-111: "Before item 35 uses them, write each listener's pid back … after confirming its working directory is its verify worktree's `src/`. Then stop a leg with … `down <port>`." ledger:14533-14536 says the same.
- ledger:14531-14533 allows item 35's drives to be "moved elsewhere".

**The evidence**
- If item 35 runs elsewhere, no restore is prescribed. Then launcher:136-138 again exits 0 with the leg still serving, which is the failure round 4's MAJOR 2 found.
- "its verify worktree" is defined only at ledger:13521-13523: `:8052` and `:8058` serve the merge, `:8053` and `:8059` the parent. h1025 has no such map.
- A restored pid file is as untouched as the originals were, so `/tmp`'s 10-day age removes it again.

**What holds**
- The restore identifies a leg by its listener and its working directory, never by port alone.
- It names only the four leg ports, so it touches no trio process.
- `/tmp/juniper-e2e/canopy-<port>.pid`, at the top of the directory, is the run directory the legs used (their logs are there). That is where the REAPER NOTE (launcher:24-36) and the reaper (reaper:89, :103) put the protection.
- canopy runs `uvicorn.run(app, …)` in its own process (`25c5c887:src/main.py:5056`), so the listener's pid is the `$!` that launcher:113-114 recorded.

**The fix**
- Replace h1025:108-110, and the same text at ledger:14534-14535, with:
  > "Before item 35 uses them, or before stopping them, write each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and write it only if `readlink /proc/<pid>/cwd` is the leg's verify worktree's `src/` (`:8052` and `:8058` the merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`; `:8053` and `:8059` the parent's, `…control--pre-731-main--20261010-0600--4f69524b`). `/tmp` ages these files at 10 days too, so write them within ten days of their use."

### MINOR 3 — A9 leaves the status of the only holder of `ada8e50c` unclear

**The claim.** parent:344-345, right after A9's hold list: "Also `bubbly-meandering-pie` (…) and `lively-humming-pixel`, `partitioned-twirling-stream` (earlier Phase 7/8 sessions; the latter holds `ada8e50c`)."

**The evidence**
- `ada8e50c` (ledger:8936, :10168) is local-only: GitHub returns 422.
- Its only holder is the branch `worktree-partitioned-twirling-stream` (parent:301), which the procedure's Step 10 would delete.
- The sentence can be read as "also eligible now" as easily as "also held".

**The fix.** Write: "Also hold until A6 is answered: `bubbly-meandering-pie` (…), and `lively-humming-pixel` and `partitioned-twirling-stream` (earlier Phase 7/8 sessions; the latter's branch is the only holder of `ada8e50c`, which GitHub does not have)."

### NITs

1. **"the provenance branch" is singular.** ledger:14538 ("keep the local provenance branch"), h1025:97 ("Keep the provenance branch") and r4h:88-89 all use the singular, but three `provenance/*` refs now exist. Write "every `provenance/*` ref (A6 lists three)".
2. **ledger:14424, tense and date.** "git's default 30-day expiry reached them from 2026-11-03" should read "would have reached them from 2026-11-03". That date is only the earliest entry's. The last entries protecting the commits are the rebase entries, which expire on 2026-11-04 11:49Z for Phase 10 and 2026-11-07 12:23Z for Phase 11. parent:314 has the tense right.
3. **The push tool advises a rebase.** push tool:96 prints "REFUSED: --base … is not an ancestor of HEAD; rebase onto it first", against A2's new "Never rebase…" (parent:231). Add to h1025's landing: "If the push tool says to rebase, the `--base` is wrong: use `f694a450`'s full sha; never rebase."
4. **h1025:83, "query `reviewThreads(isResolved:false)`".** GitHub's `PullRequest.reviewThreads` takes only after, before, first and last; `isResolved` is a field to filter on, not an argument. I did not check this against the API, because a GraphQL call is a POST. Give the real query: `gh api graphql -f query='query{repository(owner:"pcalnon",name:"juniper-ml"){pullRequest(number:N){reviewThreads(first:100){nodes{isResolved path}}}}}' --jq '[.data.repository.pullRequest.reviewThreads.nodes[]|select(.isResolved|not)]'`.
5. **PR draft's Files list (:36-43).**
   - It omits the 2026-10-10 review's four tools and its PR body draft (`phase12_pr_body_draft.md`).
   - Its repairs parenthetical omits the shim's docstring.
   - :32's "PORTED banners on the two 2026-10-10 handoffs" describes two files that are new to `main`.
6. **Round 4's record is incomplete.** Its "What round 4 changed" list (ledger:14420-14437) does not say that r4h lands bannered SUPERSEDED, that h1025's Supersedes line now names it (which changes which handoff is current), or that the PR draft was added.
7. **r4h disagrees with its own banner.** r4h:12-13 says h1025 "supersedes this file once it merges", while its banner (:3) says "SUPERSEDED 2026-10-25". The banner's "and the rounds after it" (:4-5) also describes rounds that had not run when it was frozen.
8. **The parent's triage expectation is stale.** parent:513 still expects "70 / 48 / 1 / 2 / 19; P0 1; P1 6; P2 12" with `tail -8`, while parent:145 gives 86/64/1/2/19. Mark the comment "on 2026-10-03".
9. **One part of round 4's NIT 5 was left.** The fixer header still puts "(from `…`)" inside a comma-separated list, which Lane 16P-R4A's own parser miscounted.

## Round 4, finding by finding (r4 archive)

**Lane 16P-R4A**
- **MINOR 1: taken.** Probe `p07` finds 0 mismatched rows in 101 tables across 9 files.
- **MINORs 2 and 3: taken** (ledger:14232-14239; `…/phase16-port/probe_archive_runs.md`).
- **NITs 1–4 and 6: taken.** NIT 2's new reading re-derives: comparing `f694a450...f823b0b7` gives 11 commits and 67 paths.
- **NIT 5: taken in a different, sound form.**
  - The fixer's docstring no longer claims a file can be rebuilt where the dropped line's position cannot be inferred.
  - ledger:14230-14231 records round 4's one such line.
  - That probe's remaining imports, `import sys` then `from pathlib import Path`, are consistent with `import re` having been first.
  - The comma-parsing point is left (NIT 9).

**Lane 16P-R4B**
- **MAJOR 1: taken for juniper-ml, in a different and stronger form.** Two refs now hold the commits, and their reflogs date them 2026-10-25 16:36:37/38 -0500. Probe `p02` finds no ledger-cited juniper-ml commit held by a reflog alone. A6 still records the earlier reflog-only state. It was left undone for canopy, and the A6 list is still incomplete (MAJOR 2).
- **MAJOR 2: taken in part.** The failed stop and the lost protection are now stated. Deferring the restore to item 35 is acceptable, because the legs are cheap to relaunch. But the restore only applies if item 35 uses them (MINOR 2), and the trio, which this lane's own evidence named, was left out (MAJOR 1).
- **MINOR 1: taken.**
- **MINOR 2: taken** (h1021:117-123), but `main`'s copy still governs turing (MAJOR 3).
- **MINOR 3: taken** (parent:231-235, h1025:67-69). The push tool still advises a rebase (NIT 3).
- **MINORs 4–7: taken.** MINOR 6's figures, 0 of 80 and 0 of 55, match the evidence README at `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:299-300`. They also match `…/consensus/2026-10-10_validator_reports_phase12_round2.md:29`, which sits under that file's Lane 12-R2A heading (:7).
- **NITs 1–5 and 7–10: taken.** NIT 4's renderer lines match the installed dash 4.2.0 renderer, whose releases are at :1038 and :1113, and the ledger's "The cost" section (ledger:13684-13688).
- **NIT 6: taken in part** (MINOR 1).

**New errors from round 4's corrections:**
- the count of four where there are five, and O2's "Phases 9 to 16" scope (MAJOR 2);
- the dropped messages and landing steps (MAJOR 3, MINOR 1);
- the restore that only applies if item 35 uses the legs (MINOR 2);
- NITs 2, 6 and 7.

## The chain and the landing, question by question

- **Which phase records items 34 and 20, and the landing order.** Phase 17, in every document: ledger:13379 and :14479, parent:141, the INDEX's P2 row, h1025:13 and h1021:4. Only h1021's note (:14-15) and the superseded r4h:85 give the landing order, and h1025's messages do not carry it (MAJOR 3).
- **The next item.** Item 38 (h1021:8, h1025:43). The next finding id is F-CANOPY-074 (h1025:44, :155); h1021's note does not mention it.
- **What the triage prints.** I re-ran the freeze's triage script on the freeze's ledger and got 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2. With F-CANOPY-065's header marked FIXED (probe `p06`), it prints 86 / 65 / 1 / 2 / 18, with 4 open P1 and 14 open P2. That matches h1025:165, h1021:6-7 and ledger:14459-14460. The parent's verification block disagrees (NIT 8).
- **What O18 asks, and in what order.** Item 3's reach first, then ACCEPT or a faster recovery, then F-CANOPY-019's fix or acceptance. It reads the same at ledger:14482-14487 and :14606-14621, parent:498-504 and h1025:134-138.
- **Which handoff is current where.** h1025 on the Linux host and h1021 on turing (parent:147-148, the INDEX). h1025:10-12 names r4h as superseded, and r4h's banner names h1025. r4h:12-13 still disagrees with its own banner (NIT 7).
- **Lane A's queue.** "its latest phase's 'Still owed' …: on 2026-10-25 Phase 16's, items 0–37" (parent:34-36, :48-49). That wording still holds after Phase 17 lands.
- **The cleanup.**
  - The ledger's item 29 and h1025's item 2 agree on what is removed, how (`git worktree remove` alone, and `git branch -D` for the duplicate branch), from where and by whom.
  - "What it keeps" says "the provenance branch" in the singular (NIT 1).
  - A9 is unclear about `partitioned-twirling-stream` (MINOR 3).
  - On turing, `main`'s item 9 still deletes Phase 15's freezes (MAJOR 3).
- **The landing commands.**
  - Creating the remote branch matches the API (`POST /repos/{owner}/{repo}/git/refs`).
  - The push tool has `--base` (it requires a full sha), `--branch` and `--subject`, and it refuses a dirty tree.
  - The push tool's final check works for the ledger above 1 MB: the contents API returns `f963be31` for `main`'s 1,126,985-byte ledger. The branch has no LFS-type file.
  - `gh pr create` with `--repo`, `--base`, `--head`, `--title` and `--body-file`, and `update-branch` with `-f expected_head_sha`, match gh and the API.
  - `wait_for_checks.py --pr` and `safe_merge.py --pr --execute` default to `pcalnon/juniper-ml`, and `safe_merge.py` prints a `MERGED #N at …` line.
  - The overlap check works with the short sha as written.
  - Messaging by a `ListAgents` name matches SendMessage's documented addressing.
- **"Changed by this session."** It covers all 519 changed paths (511 added, 8 modified). Its counts re-derive: 13, 10, 182, 4, 25, 38, and 192 = 55 + 51 + 40 + 46. Its ledger items outside Phase 16 are exactly the diff's eight hunks.
- **What has landed on `main` since `f694a450`.** At 22:20Z, 14 commits and 75 paths, with head `2f96a051`, and none of those paths is on this branch.
  - No Phase 17 PR is open, and no `docs/canopy-e2e-phase1*` remote branch exists.
  - The consolidated plan (`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`) changed on `main` (v1.14.0 and v1.15.0). Its P2 rows are still a snapshot it labels as of 2026-10-05 ("Phase 12 is owed", "23 open, 7 P1"). It states none of this branch's numbers.
- **The PR draft.** Its counts match the ledger's Summary. Its "four" is MAJOR 2, its `_ROUNDS_` placeholder is MINOR 1, and its Files list gaps are NIT 5.

## What I checked and found correct

- **The gc note's mechanism and dates.** It is true for git 2.53.0's defaults on this host:
  - `git config --get-regexp` over every scope prints only `core.logallrefupdates`.
  - The installed man pages give 30 days for unreachable reflog entries; `gc --auto`, once triggered, runs all housekeeping; `reflog expire --all` covers every worktree; and scheduled maintenance's default strategy is none.
  - juniper-ml is at 4,099 of 6,700 loose objects and 27 of 50 packs, so its automatic gc is not near.
  - The dates hold: Phase 10's first entry is 2026-10-04 16:04:43 -0500, and canopy's four last entries are 2026-09-23/24. Only the count is wrong (MAJOR 2).
- **Commits on GitHub, not local-only.** `fb9b382a`, the one cited juniper-ml object that no ref or reflog holds (Phase 8's ledger upload), is on GitHub. So are canopy's reflog-only `683372b5` and `96aa3bec`.
- **No instruction deletes or rebases a cited holder on this host,** apart from NIT 3, MINOR 3 and MAJOR 3:
  - The only A6 ref any instruction deletes is the duplicate `docs/canopy-e2e-phase12`.
  - The procedure's "Parent Branch Has Diverged" rebase (procedure:560-568) is never reached by "`git worktree remove` alone".
  - The Phase 15 rebuild tool only reads `git show origin/main:<path>`.
- **Item 35 can use the 2026-10-10 legs.** A model selection on a leg that reads the trio posts to canopy's `/api/model/select` (`25c5c887:src/main.py:4210`). That route only swaps canopy's own backend object, and does nothing for a same-backend choice, so it writes nothing to the trio's cascor.
- **The amended "What this phase cannot support" is true and, as far as I found, complete.**
  - The renderer lines match the installed renderer.
  - canopy's `dash.Dash(…)` call (`dashboard_manager.py:758-765` at `25c5c887`) enables no websocket transport.
  - The Lane 12-R2A figures match their source.
- **Round 4's record matches its archive.** It counts 3 MINORs and 6 NITs for Lane 16P-R4A, and 2 MAJORs, 7 MINORs and 10 NITs for Lane 16P-R4B. Its 46 probes split 21 + 25. Two were fixed by the fixer (a rename and an import), and one was edited by hand, with ten split markers matching the `detect-private-key` hook's list.

## Housekeeping

- **Scripts I wrote,** all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR5B/probes/`:
  - `p01_cited_hex_tokens.py`, `p02_holder_census.py`, `p03_local_only_candidates.py`, `p04_changed_by_session.py`;
  - `p05_main_since_base.py`, `p06_sim_phase17_triage.py`, `p07_table_cells.py`.
  - After its first run I removed a constant conditional from `p02`; the re-run gave identical output. None of the seven holds a home-path literal.
- **Leave out of any archive,** all under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR5B/`:
  - `ext/*`: `git show` extractions, including copies of `.py` tools and canopy's `dashboard_manager.py` and `main.py` at `25c5c887`;
  - `ext45/*`: h1021 at `f694a450`;
  - `replay/*`: `45f3281f`'s six files rewritten by the round-4 pass, and a copy of `e2e_finding_triage.py`;
  - `sim/*`: a deliberately modified ledger copy, the control;
  - the top-level `*.txt`, `*.json`, `*.tsv` and `*.md` files: git, gh and man-page outputs.
- **Read beyond git objects, read-only:**
  - `ss -ltnH` without `-p`, and no connection to any port;
  - `ls` and `find` of `/tmp/juniper-e2e`, writing nothing there;
  - the empty `.git/worktrees/distributed-giggling-clarke/refs` directory, behind `count-objects`' garbage warning;
  - the git-gc, git-maintenance and git-reflog man pages;
  - dash 4.2.0's `dash_renderer.dev.js`;
  - SendMessage's schema, loaded with no message sent;
  - `gh api` GETs only: 13 commit lookups, 3 compares, 2 contents reads, the open-PR list and matching refs.
- **Could not check:**
  - turing: its refs and worktrees, whether its item 9 already ran, and Phases 12–15's holders;
  - canopy's local git config and object counts, because the brief allows only show, diff, log and `tag --contains` there; so I cannot say how near canopy's automatic gc is;
  - the live process table: the trio cascor's actual command line and parent, and the legs' working directories;
  - the round-4 lanes' scratch, which is not a listed source: the archive record's 10,963 / 105 counts, and that the hand edit changed no other line;
  - the `reviewThreads` schema point, because a GraphQL call is a POST;
  - whether a cross-host message actually reaches turing;
  - dash 4.4.1's renderer, which is not installed;
  - the working tree;
  - Lane 12-R2A's handler-gate classification, which I did not re-derive.
- **Refused by the shell guard,** each re-run as plain separate commands:
  - a `for` loop running `gh api` on a variable;
  - a command that named git twice (`man -w git-gc …; man git-gc | grep`);
  - a quoted `gh api` contents URL inside a pipeline using `${PIPESTATUS}`.

---
