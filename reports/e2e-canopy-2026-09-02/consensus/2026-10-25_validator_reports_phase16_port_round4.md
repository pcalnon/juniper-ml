<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 4 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 45f3281f (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 3's pass and what came with it: the 42 substitutions and 51 probe-header substitutions of util/ad-hoc/2026-10-25_phase16_ledger_round3_corrections.py, the CodeQL fixer's third refusal, self-test and dropped-import lines, the G5 rewrite's and the relocator's docstrings, round 3's 40 archived probes and their archive record, the parent's three new § Context A6 rows and O2, and the handoff chain and its landing recipe. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR4_common_brief.md and lane16PR4{A,B}_phase16_port_brief.md.

## Lane 16P-R4A — replay and re-derivation of round 3's pass and tools

*agent `a54436806866d3136` · round 1 · last-assistant-text (not resumed) · 16814 chars*

VERDICT: SOUND-WITH-FIXES

Round 3's pass replays byte for byte, every figure it adds re-derives, and the tools do what they now say. I found three MINORs and six NITs. Each is a wrong or incomplete statement, and none changes a number, a disposition or an owed action. So by §4 of the consensus procedure (`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`), this lane gives no reason for a round 5. One of the MINORs was introduced by the pass itself: it split a table row in the port README (`reports/e2e-canopy-2026-09-02/phase16-port/README.md`).

## Findings

### MINOR 1: the pass split a row of the port README's file table
- **The claim.** In the port README at `45f3281f`, `:12-13` hold the relocation JSONL row and the new `probe_archive_runs.md` row. The pass entry that wrote them is commented "Lane 16P-R3B NIT 8 and MINOR 9, Lane 16P-R3A NITs 1 and 8".
- **Evidence.**
  - The substitution's old string ends at the `|` after the relocation row's *second* cell. The new row was therefore spliced into the middle of that row:
    - `:12` now has 2 cells against the header's 3, and has lost its "made by" command;
    - `:13` has 4 cells, the fourth being that command (`util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff … --text …`).
  - My cell counter (`p02`) finds 0 mismatched rows at `5b6fdb57` and 2 at `45f3281f`. No other table in the 58 files changed shape.
  - I ran the pinned markdownlint (markdownlint-cli v0.42.0, which bundles markdownlint 0.35.0, from the pre-commit cache) on scratch copies, without `--fix`. On `45f3281f`'s copy it reports `12:532 MD056 … Expected: 3; Actual: 2` and `13:231 MD056 … Expected: 3; Actual: 4`. `5b6fdb57`'s copy has no MD056 error.
  - Rendered on GitHub, the JSONL row shows an empty "made by" cell, and the extra cell holding the command is dropped.
  - No gate sees this:
    - `reports/.*` is in `.pre-commit-config.yaml`'s global exclude (`:51`);
    - `util/markdown_structure_delta.py` counts only unbalanced fences, swallowed H2s and tables with no separator row.
- **Fix.** Make `:12-13` read:
  ```
  | `relocation_25c5c887_to_afed03f0.jsonl` | …; it was re-run each time. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |
  | `probe_archive_runs.md` | Each review round's lane-probe archive run: its lanes, blob listings, excludes and printed counts, and what the left-out files were (round 3, Lane 16P-R3A). | written from each run's command and output |
  ```
  The next pass should check table shape on its targets, for example with MD056.

### MINOR 2: "which no blob listing can recognise" is false for nearly every excluded file
- **The claims.**
  - Ledger (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`) `:14232-14233`: "The archiver gained `--exclude`, for a lane's extractions, reconstructions and controls, which no blob listing can recognise."
  - `probe_archive_runs.md:6-7`: "…every file under a lane's extractions, reconstructions and controls, which no listing can recognise."
- **Evidence.**
  - At `5b6fdb57` the ledger read "…for a lane's reconstructions of other files and its extractions of commits no blob listing covers". That matched the archiver's own docstring (`2026-10-24_archive_phase16_lane_probes.py:24-26`). Round 3's pass dropped the qualifier.
  - I checked blob ids against each round's own recorded listings (`p14`):
    - **Round 2:** 15,243 of its 15,294 excluded files are copies those listings recognise.
    - **Round 3:** 18,365 of its 18,463 are. The other 98 are 41 + 48 + 9 files the lane generated.
  - In round 3 the blob check caught 0 files: the globs removed every copy before it ran.
- **Fix.**
  - Ledger: "The archiver gained `--exclude`, for a lane's reconstructions and controls and its extractions of commits no blob listing covers. The runs also used it on whole extraction trees of listed commits, so most excluded files are copies the listings would have recognised: 15,243 of round 2's 15,294 and 18,365 of round 3's 18,463 (round 4, Lane 16P-R4A)."
  - `probe_archive_runs.md`: "…and, with `--exclude`, every file under the lane directories it names: reconstructions and controls, which no listing can recognise, and extraction trees, most of whose files the listings would also have recognised (15,243 of round 2's 15,294 excluded, 18,365 of round 3's 18,463)."

### MINOR 3: `probe_archive_runs.md` does not record round 1's listings, and says each round ran "once"
- **The claims.**
  - Ledger `:14233-14234`: the file "records each round's run: its lanes, listings, excludes and counts".
  - `probe_archive_runs.md:4`: each round "ran … once".
  - Its Round 1 section has no "Blob listings" line, and its heading says round 1 was archived on 2026-10-24 "and again on 2026-10-25".
- **Evidence.** I replayed the archiver over lanes 16PA, 16PB and 16PC with no excludes (`p12`).
  - Round 2's listing set, with or without `486e05ba`, prints `archive=55 left-out-copies=2250`, the recorded figures.
  - Without canopy's `v0.6.0`–`v0.8.1` it prints 63 / 2,242.
  - So round 1's counts depend on a listing set the file never states. The file's own purpose, accounting for left-out files "after the lanes' scratch is gone", then fails for round 1.
- **Fix.**
  - Round 1: add "- **Blob listings:** not recorded at the time; round 2's set (with or without juniper-ml `486e05ba`) reproduces the printed counts, and without canopy `v0.6.0`–`v0.8.1` the run prints 63 / 2,242 (round 4, Lane 16P-R4A)."
  - `:4`: "once" → "once (round 1 twice)".

### NITs
1. **Parent's A6 row** (`HANDOFF_2026-10-03_canopy-consolidated.md:299`).
   - "the handoff commit `cb8f792c`" names one of the two handoff commits; the ledger says `cb8f792c` and `1c38266a`.
   - The row lists `docs/canopy-e2e-phase12` as a holder, but ledger item 29 (`:14489`) and the new handoff delete that branch before O2. No commit is lost: its reflog's 13 commits are all ancestors of `1c38266a`, and its base `2a69b817` is on `origin/main`. But A6 will then name a deleted ref.
   - Fix: "…and the handoff commits `cb8f792c` and `1c38266a`; `docs/canopy-e2e-phase12` is a duplicate that item 29 deletes".
2. **Landing snapshot.** New handoff (`HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`) `:68`: "on 2026-10-25, 5 commits and 31 paths".
   - True at `d64ffcec` (09:08Z). At the freeze (10:46Z, `b8338d23`) it was 7 commits and 44 paths. Now (`3ebf0689`) it is 10 and 64. None of those paths is shared with the branch's 466.
   - Fix: "at 09:08Z on 2026-10-25 (`d64ffcec`), 5 commits and 31 paths, none shared".
3. **Re-flow.**
   - Ledger `:13499-13505` has two short lines in one paragraph. `:13500` (76 chars) is the line Lane 16P-R3A's NIT 8 named (as `:13498`), and it was not re-flowed. Sub 4's insertion left "throughout, beside" (18 chars) on `:13504`.
   - The pass's "NIT 8: re-flow" entry re-flowed `:13484` instead, which NIT 8 did not name.
   - The parent's `:468` grew to 184 characters, where its paragraph's other lines are ≤158.
   - Fix (ledger): "…the two runs the / review added ran at 08:32–09:04 (below). Each run's `uptime` was read before and after it; for the merge's checks / those 1-minute load averages ranged 2.1–5.6, and the review's parent census read 6.61 after (below). Two readings / taken by hand during census run 1, at about 06:12 while the demo legs trained, were 6.14 and 6.45 / (`reports/…/README.md`). A virus scan (`clamscan`) ran throughout, beside / other sessions' work."
4. **New handoff `:112`.** "dash 4.4.1, a second browser, and the 0.9.0 wheel … each in a venv of its own" puts a browser in a venv. The ledger's Environments bullet (`:14525`) names only dash 4.4.1 and the wheel.
   - Fix: "dash 4.4.1 and the 0.9.0 wheel itself installed with its lock, each in a venv of its own, never `JuniperCanopy1`, which the four 2026-10-10 legs serve from; and a second browser."
5. **CodeQL fixer docstring** (`util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py:40-42`): "the line it was dropped from … so the file's text … can be rebuilt".
   - For an import alone on its line, which the fixer deletes, the header records the line's text but not its position. Round 3's own `g5_check` is an example: "re (from `import re`)".
   - All 10 such drops in rounds 1–3 sat in alphabetically sorted blocks, so the ledger's "p02 alone" holds. But round 4's probes go through this tool too.
   - p02's new parenthetical puts commas inside a comma-separated list. My own parser miscounted round 1's imports as 7, not 6, because of it.
   - Fix: `dropped.append(f"{mod} (from \`{original}\`, line {n})")`.
6. **Round 3's record** (ledger `:14366-14393`).
   - It has no "Not taken" line; round 1's has one at `:14330`.
   - The pass set aside four proposals:
     - Lane 16P-R3B's MINOR 11 "replay's sampling medians", rightly: round 1's Lane 16P-A re-ran the replay (round-1 archive `:128`);
     - Lane 16P-R3A's NIT 8 for `:13498`;
     - Lane 16P-R3A's NIT 7;
     - Lane 16P-R3A's MINOR 5 marker rewording.
   - "the new handoff's drive list … (Lane 16P-R3B)" omits Lane 16P-R3A's MINOR 3, which the pass's own comment credits.

## What I checked and found correct
- **1, the replay.**
  - The pass turns `5b6fdb57`'s 58 files into `45f3281f`'s byte for byte.
  - `--check` reports 93 matches (21 / 11 / 2 / 3 / 1 / 3 / 1, plus 51) and writes nothing.
  - A second run refuses and writes nothing.
  - Synthetic tests refuse an overlap at its own turn, a doubled old string before the pass, and an empty glob.
  - The docstring is accurate.
- **2, the figures.**
  - **Watchdog gaps.**
    - Run 2's parent: gaps 22.828, 37.512 and 40.473 s; fires at 20.538, 35.094 and 38.157 s; next requests 2.29, 2.418 and 2.316 s after each fire.
    - Run 1: 7.145 s, with no shim and no `fires_s` key.
  - **Hand readings:** in the evidence README at `:127-129`, which places them "in the orchestrating session's transcript".
  - **G5 rewrite.**
    - 74 + 3 assignments, all 77 value- and type-equal on this host.
    - 48 imports.
    - The marker "Rewritten 2026-10-24" is on 70 files: line 1 in 50, line 2 in 20.
    - Headers 53 / 17.
    - `--reverse` and the rewrite round-trip 70 of 70 against `3050eaec`.
    - Gate G5 passes the whole scope at the freeze, and a planted literal fails it.
  - **Dissent figures.**
    - 5 / 14, 6 / 13 and 8 / 11 are at round-1 archive `:371-375`.
    - 7 / 12 appears only at round-2 archive `:261`.
    - F-CANOPY-072's reason is Lane 16P-B's wording.
  - **Round 2's archive.** The recorded listings and globs reproduce 51 / 31 / 15,294 of 15,376 exactly. By content the left-out files are 15,276 copies, 47 reconstructions (26 + 20 + 1) and 2 controls, written by `r2_b_p06` and `r2_b_p12`.
  - **Refs and commits.**
    - 13 local commits from `9d514232` to `1c38266a`.
    - Phase 15's freezes are cited at `:13234`, `:13267` and `:13296`, and are not objects on this host.
    - The cleanup procedure's Step 2 is `git push`, and its Step 10 is `branch -d` then `-D`.
  - **dash 4.2.0 renderer** (the installed copy, which matches its wheel's `RECORD` hash):
    - `:925-937` is `completeJob`, which dispatches the `runningOff` release; it is called at `:966`, `:970`, `:979` and `:983`.
    - `handleError` (`:987-998`) and `:1363-1449` dispatch no release.
    - `:1038` and `:1113` are the WebSocket transport's releases, and no leg's callback uses that transport.
  - **Round-3 record.** Seven MINORs for Lane 16P-R3A; one MAJOR and ten MINORs for Lane 16P-R3B; 40 = 26 + 14 probes; 3 alerts in 2 files. The archived reports' character counts match.
  - **Round-2 headers.** Exactly the header line changed in all 51, and nothing else.
  - **Source lines and quotes.**
    - T-apply read MISSED at 06:15:18, before the 06:20 predictions.
    - `main.py:3960` and the design note's `:212-213` are quoted exactly.
    - Phase 14 kept "one dash each" in its venvs.
    - The legs read the trio's cascor `:8202` "writing neither".
    - `:8052` serves 39 clientside callbacks.
  - **The handoffs.**
    - #2263's head is `docs/canopy-e2e-phase12`.
    - No Phase 16 PR exists yet.
    - The six changed parent sites are the six the new handoff lists.
    - All ten of item 35's drives are in the new handoff.
  - **The relocator.** Its first and second versions both miss the three hidden references, and the third writes them. All four versions reproduce their commit's JSONL. Its self-test passes 10 of 10.
  - **The landing tool.** It refuses a dirty tree, uploads the ledger alone and last, and its `push_signed_commit` interface matches. The branch has no deletions or renames.
- **3, the fixer.**
  - `--self-test` passes 16 of 16, and every known answer is right.
  - Run end to end, 12 claimed forms behave identically after fixing. The three iterated forms, plus `enumerate(…).readlines()`, a space before the attribute, a subscript and a kept handle, are each refused by the `open()` rule with nothing written.
  - `5b6fdb57`'s fixer turned the three iterated forms into an `AttributeError` with its gates passing.
  - No `_p16_lines(…)` in the 146 probes is followed by `.` or `[`.
  - p02's header matches the lane source's line 3. All 11 dropped imports are located in their sources.
  - 146 of 146 probes compile, and the prescreen reports 0 alerts on them while a canary draws alerts.
- **4, round 3's archive.**
  - The archiver's classification replays as 40 / 0 / 18,463 / 0.
  - Rebuilt from source and re-fixed with the freeze's fixer, 40 of 40 equal the freeze byte for byte.
  - No file is unaccounted for, and every script both lanes' Housekeeping names is archived.
  - Rounds 1 (55 of 55) and 2 (51 of 51) also rebuild from their lanes' scratch with `5b6fdb57`'s fixer.
- **5, the counts.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.

## Housekeeping
- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/probes/`:
  - `p01_pass_turn_guard.py`, `p02_table_cells.py`, `p03_fi_shape.py`, `p04_fi_gaps_fires.py`, `p05_unpack_trees.py`, `p06_g5_forms.py`, `p07_g5_headers.py`;
  - `p08_g5_gate_on_freeze.py`, `p09_fixer_forms.py`, `p09b_fixer_forms_with_import.py`, `p10_compile_prescreen.py`, `p11_r3_archive_census.py`;
  - `p12_r1_r2_archive_census.py`, `p13_r2_header_change.py`, `p14_clientside_and_misc.py`, `p15_relocator_versions.py`, `p16_subs_shape.py`;
  - `p17_fixer_v2_and_forms_in_probes.py`, `p18_fix_header_tallies.py`, `p19_report_archive_chars.py`, `p20_g5_values.py`.
- **Notes on those scripts.**
  - `p09` was superseded by `p09b`: its cases had no top-level import, so the fixer refused them for that reason, not the `open()` rule.
  - `p15`'s matcher bug was fixed in place, and the file says so.
  - After their first runs I removed unused imports from `p02`, `p08`, `p11`, `p13` and `p16`, and commented `p15`'s bare `except`. I re-ran all six with the same output, saved in `…/lane16PR4A/outputs/`.
  - All 21 scripts have 0 prescreen alerts, no home-path literal, and no secret or email shapes.
- **Leave out of any archive:** `…/lane16PR4A/{objs,trees,replay,evidence,extract_dash,blobs,work,outputs,tmp}/*`. These hold extractions, copies, rebuilt probes and generated files, including:
  - `work/g5plant/planted.py`, which holds a planted home-path literal;
  - `work/prescreen_canary/`, `work/fixer_forms*/` and `work/fixer_v2/`, which are deliberately CodeQL-unclean;
  - `work/r3census/` and `work/rebuild_r{1,2}/`, the rebuilt probes.
- **Read outside the listed sources (read-only):**
  - dash 4.2.0's `dash_renderer.dev.js` and its `RECORD` in `JuniperCanopy1`, as round 1's Lane 16P-B did;
  - the pre-commit cache's markdownlint, run on scratch copies only;
  - `git reflog`, `git for-each-ref` and `git merge-base` in this repository;
  - `gh` GETs: three compares, `pr view 2263` and `pr list`.
- **Could not check.**
  - Whether the 1.24 MB ledger uploads as one signed group. The push tool's own docstring records 499 / 502 responses near 330 KB, and testing it would need a push.
  - Whether the reports are verbatim; I matched only their character counts.
  - The hand readings' primary record, which is a transcript.
  - dash 4.4.1's renderer, which is not installed.
  - The working tree, for example the ignored files `git worktree remove` would delete.
  - turing's refs.
- **Refused by the shell guard:**
  - `mkdir` with `{git,…}` in a brace expansion;
  - a `for … tar $c` loop;
  - `sed "$(ls …)"`;
  - a `git grep … util/*.py >` redirect;
  - a command whose grep pattern was "hash".

  Each was re-run as plain separate commands or as a saved script.

---

## Lane 16P-R4B — adversarial on round 3's changes, the provenance refs and the landing

*agent `a0fad70849ad49613` · round 1 · last-assistant-text (not resumed) · 24554 chars*

The four repaired instruments only add functions (`push_order_*`) and remove none, so the symbol-loss screen has nothing to flag. I have what I need; here is my report.

VERDICT: SOUND-WITH-FIXES

Round 3 was answered. Its pass replays byte for byte: 93 substitutions turn `5b6fdb57` into `45f3281f` in all 58 files, and a second run refuses. Every round-3 MAJOR, MINOR and NIT was taken, in full or in part, except one NIT left as a record. Every figure round 3 added re-derives. No count, rating or finding disposition moves, but two owed actions do:
- **MAJOR 1:** A6 and O2 now name Phases 9, 15 and 16 and the 2026-10-10 review, and leave out Phases 10–14's 20 cited freezes. On this host, Phase 10's and 11's eleven survive only in reflogs, which gc may prune from 2026-11-03.
- **MAJOR 2:** item 29's leg-stop command cannot stop the legs, because their pid files have aged out of `/tmp`.

Round 3's own edits introduced two errors: a broken table in the port README (MINOR 1), and an O2 list that leaves out Phases 10–14 (part of MAJOR 1).

Names used below, all at `45f3281f`:
- `ledger` = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- `h1025` = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- `h1021` = `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- `parent` = `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- `INDEX` = `…/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`
- `h1008p11` = `…/HANDOFF_2026-10-08_canopy-phase11-landed-f058-live-f068-filed-redesign-next.md`
- `port README` = `reports/e2e-canopy-2026-09-02/phase16-port/README.md`
- `archive runs` = `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
- `evidence README` = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`
- `launcher` = `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- `r1`/`r3 archive` = `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md` / `…/2026-10-25_validator_reports_phase16_port_round3.md`

## Findings

### MAJOR 1 — A6 and O2 leave out Phases 10–14's cited freezes; Phases 10 and 11's are reflog-only and on gc's clock; A6 says gc is no threat

**The claims**
- `parent:468`: "O2 A6 provenance refs, Phases 9, 15 and 16 and the 2026-10-10 review (urgent before any cleanup)."
- `parent:284`: A6 is "Provenance for local-only commits the ledger cites".
- `parent:303`: "**The threat is cleanup, not `gc`**: gc config is default".
- `ledger:14379-14380` and `:14487-14488` ("beside Phase 9's freezes and Phase 15's").

**The evidence**
- **The ledger cites 20 more freezes.**
  - Phase 10: `0737d573` `2134ca2a` `0d3c337b` `b5cb675d` `b2375a51` (`ledger:10666`, `:10713`, `:10762`, `:10811`, `:10848`).
  - Phase 11: `1b7cf44b` `b3c54692` `7af6a381` `adcba49f` `684d70bc` `da08f639` (`:11278`–`:11538`).
  - Phase 12: `c626e847` `190c896c`. Phase 13: `566cb72a` `c741351c` `10194b8c` `369863cf`. Phase 14: `a77c1c54` `68278cf9` `f5ebf4e7`.
  - None is in A6 (`p01_cited_freezes.py`).
- **Phases 10 and 11 on this host.**
  - All 11 objects exist (`git cat-file --batch-check`). None is in `git rev-list --all`. All 11 are in `git rev-list --reflog` (`p25` lists exactly these 11 as reflog-only among all ledger-cited commits).
  - They are held only by the reflogs of `docs/canopy-e2e-phase10` and `-phase11`, and the HEAD reflogs of worktrees `clever-juggling-spring` and `dreamy-fluttering-kite`.
  - Both branches were rebased off them: `git log -g` shows "rebase (finish): refs/heads/docs/canopy-e2e-phase10 onto a0a120d5…" and "…phase11 onto d3971e10…". `h1008p11:125` says the same: "rebased onto `main` `d3971e10` before the signed upload".
  - GitHub does not have them: `gh api …/commits/<full sha>` returns 422 "No commit found" for `0737d573` and `da08f639`.
- **Phases 12–14** are not on this host (objects missing). The ledger names Phase 12's writer worktree, `squishy-growing-breeze` (`:11687`), and Phase 13's, `federated-stargazing-blanket` (`:12208`). Neither appears in the parent, the INDEX, h1021 or h1025.
- **gc is a threat.** The installed git 2.53 man pages say:
  - `git-gc(1)`: `gc.reflogExpireUnreachable` "removes reflog entries older than this time and are not reachable from the current tip; defaults to 30 days".
  - `git-gc(1)`, `--auto`: "all other housekeeping tasks (e.g. rerere, working trees, reflog...) will be performed as well".
  - `git-reflog(1)`: with `--all`, "reflogs from all working trees are processed".
  - `git config --get-regexp '^(gc|maintenance)\.'` prints nothing, so the defaults apply.
  - Phase 10's entries are dated 2026-10-04 16:04 to 10-05 06:19 -0500, so they become prunable from 2026-11-03 21:04Z. Phase 11's are dated 10-05 16:44 to 10-08 06:48, so from 2026-11-04 21:44Z to 2026-11-07 11:48Z.
  - Auto-gc is not imminent: 3,896 of 6,700 loose objects and 27 of 50 packs.
  - A6's own canopy reflog-only commits (`78c057e2`, `26bf27b3`, `96e7b105`, `b07943d6`, committed 2026-09-23/24) still exist today, but their entries are likely past 30 days already.
- **The failure path.** An owner answering O2 from A6 never sees these holders. O2's list now reads as excluding them. A6 tells the owner gc is harmless. And A9's hold list (`parent:331-334`) protects neither worktree.

**The fix**
- After `parent:300`, add three rows:
  > `| juniper-ml | **reflog only** of local `docs/canopy-e2e-phase10` and worktree `clever-juggling-spring`'s HEAD (the Linux host; rebased off them 2026-10-05, tip now `2ef8be61`) | Phase 10's freezes `0737d573`, `2134ca2a`, `0d3c337b`, `b5cb675d`, `b2375a51` (`b2375a51` holds the other four) |`
  > `| juniper-ml | **reflog only** of local `docs/canopy-e2e-phase11` and worktree `dreamy-fluttering-kite`'s HEAD (the Linux host; rebased onto `d3971e10` 2026-10-08, tip now `786e8198`) | Phase 11's freezes `1b7cf44b`, `b3c54692`, `7af6a381`, `adcba49f`, `684d70bc`, `da08f639` (`da08f639` holds the other five) |`
  > `| juniper-ml | turing: worktrees `squishy-growing-breeze` (Phase 12), `federated-stargazing-blanket` (Phase 13) and Phase 14's, which the ledger does not name (not verified from the Linux host) | Phase 12's `c626e847`, `190c896c`; Phase 13's `566cb72a`, `c741351c`, `10194b8c`, `369863cf`; Phase 14's `a77c1c54`, `68278cf9`, `f5ebf4e7` |`
- At `parent:303`, write:
  > "**The threat is cleanup, and `gc` for every REFLOG-ONLY row**: gc config is default, so any `git gc`, `--auto` included, drops reflog entries unreachable from their tip once 30 days old (`gc.reflogExpireUnreachable`), in every worktree, then prunes the commits. Phase 10's reach 30 days from 2026-11-03, Phase 11's by 2026-11-07; canopy's reflog-only rows are older. Removing a worktree…"
- At `parent:468`, write:
  > "O2 A6 provenance refs, Phases 9 to 16 and the 2026-10-10 review (urgent before any cleanup or gc; Phases 10 and 11's expire from 2026-11-03)."
- At `ledger:14487-14488`, write "beside the freezes of Phases 9 to 15".
- Interim hold, for the owner or the next session (it loses nothing): `git branch provenance/canopy-e2e-phase10-freezes b2375a51` and `git branch provenance/canopy-e2e-phase11-freezes da08f639`. Each of those commits holds its phase's earlier freezes: `git rev-list` contains 5 of 5 and 6 of 6.

### MAJOR 2 — item 29's leg-stop command cannot stop the legs, and the legs have lost their reaper protection

**The claims**
- `h1025:96-97`: "Stop them unless item 35 runs next: `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`."
- `ledger:14482-14483` (the legs' cleanup).

**The evidence**
- **The launcher.** `up` writes `$RUN_DIR/canopy-$PORT.pid` beside the log (`launcher:113-114`, `nohup …/JuniperCanopy1/bin/python main.py`). `down` without that file prints "no pid file at $PIDFILE — nothing to stop" and runs `exit 0` (`launcher:136-138`).
- **The state.** `ls -la /tmp/juniper-e2e/` shows the four `canopy-80{52,53,58,59}.log` files, written as late as 16:16 today, and no `*.pid` at all. `ss -ltnH` (no `-p`) shows `:8052`, `:8053`, `:8058` and `:8059` listening.
- **The cause.** `/usr/lib/tmpfiles.d/tmp.conf` reads `Q /tmp 1777 root root 10d`, and `systemd-tmpfiles-clean.timer` runs daily (last run 2026-10-24 23:28 CDT). The pid files were written on 2026-10-10 and never touched again, so they aged out; the logs survive because they are still written.
- **So:**
  - the documented stop exits 0 while all four legs keep serving and holding their ports, and a later `up` on those ports would collide;
  - the launcher's REAPER NOTE (`:24-28`) names the pid file as the legs' reaper protection key. Their command line, `python main.py`, names no run root, so the other key does not apply either. Item 35 plans to use these legs.
  - The same directory holds no trio pid file either. I did not establish where the trio's lived.

**The fix**
- Replace `h1025:96-97` with:
  > "**Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` are still up (2026-10-25), but their pid files are gone (`/tmp` is aged at 10 days, `/usr/lib/tmpfiles.d/tmp.conf`). So the launcher's `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving, and the reaper's pid-file protection no longer covers them. Before item 35 uses them, write each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid`, after confirming its working directory is the matching verify worktree's `src/`. To stop one, kill that pid, never by port, then check `ss -ltnH`."
- Append to `ledger:14483`: "(their pid files aged out of `/tmp`, so the launcher's `down` cannot stop them, and the reaper's pid-file key no longer protects them)".

### MINOR 1 — round 3's pass broke the port README's table (new error)

- **The claim.** `port README:12-13`, the new `probe_archive_runs.md` row.
- **The evidence.**
  - At `5b6fdb57`, row 12 ended "…re-run each time. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |".
  - The substitution (`2026-10-25_phase16_ledger_round3_corrections.py:434-436`) matched up to "re-run each time. |" and inserted the new row there.
  - Row 12 now has 2 cells and row 13 has 4, against a 3-cell header (`p19_table_cells.py`).
  - GFM pads short rows and drops excess cells, so the relocation JSONL renders with no "made by", and the relocator command renders nowhere.
- **The fix.** Row 12 ends "…; it was re-run each time. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |". Row 13 is "| `probe_archive_runs.md` | Each review round's lane-probe archive run: … (round 3, Lane 16P-R3A). | written from each run's command and output |".

### MINOR 2 — h1021's item 9 still deletes Phase 15's branch; only the note overrides it

- **The claim.** `h1021:119-121`: "remove it through `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`".
- **The evidence.** The procedure's Step 10 runs `git branch -d`, then `-D`. Only the RENUMBERED note (`:11-14`) says to keep the branch, so a session resuming at item 9 deletes it.
- **The fix.** "…never push its branch; remove the worktree with `git worktree remove` alone and keep its branch until O2 (the RENUMBERED note above)."

### MINOR 3 — the parent's A2 still prescribes the rebase that orphaned Phases 10 and 11's freezes

- **The claim.** `parent:228-230`: "rebase onto live `main` immediately before upload", and the remote branch created at `<main sha>`.
- **The evidence.**
  - That rebase is the reflog-recorded step in MAJOR 1.
  - h1025's recipe avoids it (`--base f694a450` plus server-side `update-branch`), but says nothing against it, and h1025:21 sends the reader to the parent "in full".
  - Applied to Phase 16, it would move `docs/canopy-e2e-phase16` off its freezes, which A6 says that branch holds.
  - The procedure's Step 14 is `--ff-only`, so it is safe.
- **The fix.**
  - At `parent:229`: "never rebase a branch whose freezes the ledger cites (Phases 10 and 11's became reflog-only so); create the remote branch at the local branch's base and update the PR server-side (`update-branch`)."
  - At `:230`: `-f sha=<the branch's base sha>`.
  - Add to h1025's landing: "Never rebase or reset `docs/canopy-e2e-phase16`."

### MINOR 4 — h1025 orders item 29 before item 35, so the verify worktrees go before their legs are used

- **The claims.** The goal statement: "2. Do item 29's housekeeping … 3. Run item 35's drives on legs here" (`h1025:25-26`). Item 29 removes both canopy verify worktrees (`:82-84`), and item 35 compares on "the four 2026-10-10 legs" (`:101-102`).
- **The evidence.** The legs run from those worktrees' `src/` ("each launched from a clean, detached canopy worktree", `ledger:13520-13521`). `ledger:14481-14483` conditions only the legs on item 35, not the worktrees.
- **The fix.**
  - In h1025's item 2, add: "except the two canopy verify worktrees and their legs, which item 35 uses; remove them once its drives on them are done".
  - At `ledger:14481`, write "the two canopy verify worktrees of 2026-10-10 …, which their legs serve from, and those legs …, once item 35's drives…".

### MINOR 5 — the session h1025 addresses cannot remove this worktree as written

- **The claim.** `h1025:90-91`: "with `git worktree remove` alone, run from the main checkout, not from inside it".
- **The evidence.** `parent:214`: "A worktree-isolated session refuses git against any sibling worktree of its own repo". This session's guard refused git aimed outside the worktree in exactly that way.
- **The fix.** "…run from the main checkout by a session started there (one isolated in this worktree cannot), or by the owner."

### MINOR 6 — the new "2026-10-10 lanes' own re-runs" bullet leaves out one of them

- **The claim.** `ledger:14267-14270` lists the hashes, the route's 12–686 ms and 0.7–2.1 s, and item 25's T-apply check.
- **The evidence.**
  - "none of the merge's 80 requests or the parent's 55 disagrees" (`ledger:13748-13749`) is Lane 12-R2A's re-run (`evidence README:300`; `2026-10-10_validator_reports_phase12_round2.md:29`).
  - No Phase 16 round repeated it (`p20_rerun_coverage.py`), and the demo legs' 9.5 s and 13.4 s rest on it.
  - Leaving out R3B's "replay medians" was right: `r1 archive:128` re-derived them.
- **The fix.** After "0.7–2.1 s," insert "the demo legs' full-history classification against canopy's handler gate (0 of 80 and 0 of 55 disagree; Lane 12-R2A),".

### MINOR 7 — the parent still names Phase 9's Still owed, items 0–17, as Lane A's authoritative queue

- **The claims.**
  - `parent:34-35`: "(its Phase 9 "Still owed after this phase", items 0–17, is authoritative for Lane A)".
  - `parent:46-47`: "queue = ledger …, Phase 9 "Still owed", items 0–17".
- **The evidence.** Phase 16's list is "Phase 15's list stands, items 0 to 34, with these changes" plus items 35–37 (`ledger:14425`, `:14495-14568`). This predates the branch, but the branch edits the same goal statement (`:59`).
- **The fix.** "(the latest phase's "Still owed after this phase" is authoritative for Lane A: Phase 16's, items 0–37, at 2026-10-25)", and the same at `:47`.

### NITs

1. **The G5 marker gloss.** `ledger:14210-14211` says "the marker carries the script's date", but all 70 markers read "# Rewritten 2026-10-24 for gate G5 …", over text written on 2026-10-25. The form (a gloss, not re-marking) is sound, because `reverse()` matches the exact `MARKER` (rewrite `:53-54`, `:110`). Write: "the marker reads "Rewritten 2026-10-24", the script's date; the text it marks is the second version's, of 2026-10-25".
2. **`docs/canopy-e2e-phase12` in A6.** `parent:299` lists it as a holder, while item 29 and `h1025:87-89` delete it before O2. Nothing is lost: all 13 cited commits are behind `1c38266a`, and its reflog holds nothing else. Add to A6 "(`docs/canopy-e2e-phase12`: a duplicate, deleted by item 29)".
3. **Re-flow.** Round 3's insertion left `ledger:13504` as "throughout, beside", and `:13500` and `:14211` short.
4. **"Another renderer's source"** (`:14263-14266`) leaves out `:966`, `:970`, `:979`, `:983` and `:1038`, `:1113`, which The cost cites from the same file (`:13686-13689`).
5. **archive runs.** Round 1 records no blob listings, and round 3 gives no total (18,503 by sum). The README row and `ledger:14233-14234` say each round's listings are recorded.
6. **The landing recipe** has no `gh pr create --base main --head docs/canopy-e2e-phase16`. It does not say whether the untracked `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` is committed or moved, and "message turing's Phase 17 session" names no channel.
7. **`h1025:68`'s "5 commits and 31 paths"** now reads 10 commits and 64 paths, still none shared. Give the time of the reading.
8. **Item 35's lead.** It reads "legs serving canopy `main` (0.9.0 or later)" but then offers the merge legs, which serve no `main` (`ledger:14496-14497`; h1025 `:100-102`). Write "legs serving the merge or canopy `main`".
9. **Item 35's cascor venue** names no recipe. The trap that matters, `util/isolated_stack.bash`'s defaults being the trio's ports, is only in the parent's A1.
10. **`h1025:196-197`** says the memory was "updated after round 2's freeze and again at landing". The MEMORY.md line already reads "3 rounds done, round 4 next".

## Round 3, finding by finding (r3 archive)

**Lane 16P-R3A**
- **MINOR 1: taken.**
  - The fixer's condition (`:124`) was added, with `--self-test` covering 7 fixed and 9 refused forms; it passes 16 of 16 here.
  - The ledger text is at `:14223-14227`.
- **MINOR 2: taken.** It re-derives from `2026-10-10_failure_injection_run2_shim.json`:
  - gaps of 22.828, 37.512 and 40.473 s follow fires at 20.538, 35.094 and 38.157 s, by 2.29–2.42 s;
  - run 1's 7.145 s gap has no `fires_s`.
- **MINOR 3: taken.**
- **MINOR 4: taken**, as proposed.
- **MINOR 5: taken in two forms.**
  - All 51 round-2 headers were re-marked.
  - The G5 marker was answered in text, which is sound (NIT 1).
- **MINOR 6: taken in a different, sound form.**
  - From round 3 on, the fixer records the dropped line, e.g. "re (from `import re`)".
  - The p02 header names its line. Its source, the lane's scratch, is not readable here.
- **MINOR 7: taken.**
- **NITs**
  - **NIT 1:** taken in part (NIT 5).
  - **NIT 2:** taken in part (NIT 4).
  - **NITs 3–6:** taken.
  - **NIT 7:** left; round 2's pass is a record.
  - **NIT 8:** taken in part (NIT 3).

**Lane 16P-R3B**
- **MAJOR 1: taken in part** (MAJOR 1 above and MINOR 2).
- **MINORs 2–10: taken.**
- **MINOR 11: taken in part.** Leaving out the replay medians was rightly done; the classification check was never listed (MINOR 6).
- **NITs 1–12: taken.** NIT 11's figures re-derive: 70 markers, 48 imports, and 74 + 3 = 77 assignments.

**New errors from round 3:** MINOR 1, NIT 3, and O2's incomplete list (MAJOR 1).

## The chain, question by question (after landing, and after Phase 17)

- **Phase and landing order.** Phase 17 records items 34 and 20, everywhere. Only h1021's note gives the order (16 first), and nothing contradicts it.
- **The next item.** 38 (h1021's note; h1025:41). h1025 asks the Linux host to coordinate before filing.
- **The triage.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2, from the freeze's triage on the freeze's ledger. After Phase 17, 86 / 65 / 1 / 2 / 18, with 4 open P1 and 14 open P2 (`p14_sim_phase17.py`).
- **O18.** Item 3's reach comes first, then ACCEPT or a faster recovery, then F-CANOPY-019's two arms. The order is the same in the ledger (`:13874-13882`, `:14435-14437`), the parent (`:486-493`) and h1025 (`:119-123`).
- **Current handoffs.** h1025 on the Linux host and h1021 on turing (parent `:145-146`, the INDEX, both PORTED banners). After Phase 17, h1025's pointer to h1021 goes stale by design.
- **Cleanup.** The ledger and h1025 agree, apart from MAJOR 2, MINORs 2, 4 and 5, and NIT 2. No instruction deletes `docs/canopy-e2e-phase16` or the provenance branch outright. Step 10 and `util/worktree_cleanup.bash` are excluded by name, Step 14 is `--ff-only`, and ExitWorktree's branch-deleting "remove" applies only to a worktree its own session created (description read; I did not call it).

## What I checked and found correct

- **The replay.** `p22_replay_pass.py` passes `--check` with 93 substitutions, and its 58 outputs equal `45f3281f` byte for byte. The relocator's `--self-test` passes 10 of 10 and the rewrite's 6 of 6.
- **Round 3's probes.**
  - 26 / 14 by lane, and 3 alerts fixed in 2 files.
  - The prescreen predicts 0 alerts on the 40, and 2 on a deliberately unclean canary.
- **The archive arithmetic.** 51 + 31 + 15,294 = 15,376, and 15,276 + 47 + 2 = 15,325.
- **The new A6 row** has its 13 local commits, `2a69b817..1c38266a`, and all 13 cited ones are among them. This worktree's HEAD reflog and `docs/canopy-e2e-phase12`'s reflog hold nothing that no ref holds.
- **The evidence README** gives the hand readings 6.14 and 6.45.
- **The landing.**
  - The create-ref call matches the API.
  - The push tool's arguments and refusals match the branch, which is 458 A + 8 M with no deletions or renames.
  - Its packing simulates to 18 groups, the largest 249,379 bytes, with the ledger alone at 1,242,366 bytes.
  - `push_signed_commit.main`, `update-branch`, `wait_for_checks --pr` and `safe_merge --pr --execute` match their tools.
- **Pre-commit on the PR's files.**
  - `reports/` and `prompts/` are globally excluded, and the Python linters are scoped to `scripts/` and `tests/`.
  - The 367 in-scope files pass trailing-whitespace, end-of-file, ast, debug, private-key and case checks.
  - The 6 `.bash` files pass shellcheck 0.10.0.
  - There are no broken relative links, no LFS files, and no removed definitions in the four repaired instruments.
- **"Changed by this session"** covers 466 of 466 paths, with every count right.
- **`main` since `f694a450`:** 10 commits and 64 paths, none shared. The only statement of this arc's numbers is the consolidated plan's P2 row, "Phase 12 is owed", which the plan itself labels a 2026-10-10 snapshot. No Phase 17 PR is open, and neither a PR nor a remote branch exists for this branch.

## Housekeeping

- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4B/`:
  - `p01_cited_freezes.py`, `p02_landing_sim.py`, `p03_main_overlap.py`, `p04_main_numbers.py`, `p05_plan_p2.py`
  - `p06_md_line_lengths.py`, `p07_new_long_lines.py`, `p08_reports_md_long.py`, `p09_extract_md.py`, `p10_precommit_generic.py`
  - `p11_extract_bash.py`, `p12_md_links.py`, `p13_changed_by_session.py`, `p14_sim_phase17.py`, `p15_reflog_only.py`
  - `p16_g5_forms.py`, `p17_fi_shape.py`, `p18_fi_fires.py`, `p19_table_cells.py`, `p20_rerun_coverage.py`
  - `p21_handler_check_origin.py`, `p22_replay_pass.py`, `p23_extract_r3_probes.py`, `p24_ledger_hashes.py`, `p25_ledger_unreachable.py`
- **A deliberately CodeQL-unclean control:** `canary/canary_prescreen_r4b.py`.
- **Leave out of any archive** (extractions, copies or generated files), all in that directory:
  - `freeze/`: `git show`, `git archive` and `gh` outputs;
  - `fixer/`, `mdl/`, `sc/`, `r3probes/`: copies;
  - `replay/`, `sim/`: generated;
  - `canary/`: the control.
- **Read beyond git objects, read-only:**
  - `ls /tmp/juniper-e2e/`, `ss -ltnH` (no `-p`, no connection), `/usr/lib/tmpfiles.d/tmp.conf`, `systemctl list-timers`;
  - `git count-objects`, `git config --get-regexp`, `git log -g`, `git worktree list --porcelain` (juniper-ml), and git's man pages;
  - the pre-commit cache's markdownlint 0.48.0 and shellcheck 0.10.0, run on scratch copies;
  - canopy only through `git -C … log -1` on A6's four commits;
  - `gh api` GETs only.
- **Could not check:**
  - turing's refs and worktrees, so whether Phases 12–15's holders still exist;
  - canopy's reflog entry dates;
  - the verify worktrees' detached state;
  - round 1's lane scratch;
  - the legs' parent process (no `/proc` read);
  - the markdownlint version CI runs (moot, since `reports/` and `prompts/` are excluded);
  - the owner's rulings.
- **Refused by the shell guard**, each re-run in plain form:
  - a `git show` chain built on a shell variable;
  - a `for` loop over shellcheck binaries;
  - a `grep` whose pattern contained "hash", which the guard read as the builtin.

---
