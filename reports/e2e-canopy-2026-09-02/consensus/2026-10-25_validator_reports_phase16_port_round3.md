<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 3 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 5b6fdb57 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 2's pass and what came with it: the 43 substitutions of util/ad-hoc/2026-10-25_phase16_ledger_round2_corrections.py, the relocator's double-backtick fix and regenerated output, the G5 rewrite's second version over the 70 archived probes, the CodeQL fixer's refusals and unused-local rule, round 1's 55 probes archived and fixed again, round 2's 51 archived probes, and the handoff chain. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR3_common_brief.md and lane16PR3{A,B}_phase16_port_brief.md.

## Lane 16P-R3A — replay and re-derivation of round 2's pass and tools

*agent `a8045d04b98e64f0f` · round 1 · last-assistant-text (not resumed) · 17077 chars*

VERDICT: SOUND-WITH-FIXES

Round 2's pass replays byte for byte and nearly every figure it adds re-derives. Two statements go beyond their sources: a watchdog fire is stated for a gap whose fire was never recorded, and a dissent figure is credited to a lane whose table does not hold it. The tools do what they say, with one exception: the CodeQL fixer still rewrites one `open()` form it claims to refuse, into code that crashes. No finding changes a count, a rating or an owed action, so this lane finds nothing that blocks §4's stop.

## Findings

### MINOR 1 — The CodeQL fixer rewrites, instead of refusing, an `open()` followed by a method inside a `for`
- **The claims.**
  - Ledger `:14214-14215`: "it now refuses an `open()` that is not read, written, json-loaded or iterated".
  - Fixer docstring, `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py:25-29`: only an `open(A)` "that is iterated" becomes `_p16_lines(A)`, and "any other form is refused".
- **Evidence.** The iterated branch (`:121`) checks only the text before the call (`" in"` or `enumerate(`), never what follows it. I drove the fixer on scratch copies (`cq/refusal_tests.py`):
  - **Refused, as claimed:** all six forms Lane 16P-R2A's MINOR 3 listed:
    - `f = open(A)` then `f.read()`;
    - `open(A).readline()` and `open(A).readlines()`;
    - `next(open(A))`;
    - `json.load(open(A), object_hook=dict)`;
    - `json.dump({}, open(A, "w"))`.
  - **Fixed faithfully** (same exit code, stdout and stderr as the original): `.read()`, `json.load(open(A))`, `.write(B)`, a `for` loop, a comprehension, `enumerate(…)` with and without a start, a generator inside `sum(…)`, and `x in open(A)`.
  - **Rewritten, not refused:** `for line in open(A).readlines():` becomes `_p16_lines(A).readlines()`, and likewise `.read(5)` and `.readline()`.
    - Each original exits 0. Each "fixed" probe exits 1 with `AttributeError: 'list' object has no attribute 'readlines'` (or `'read'`, `'readline'`).
    - The fixer's own gates still pass: the file compiles and the prescreen is silent.
    - This is R2A's own listed `.readlines()` form, placed inside a `for`.
  - **No archived probe is affected.** All 19 real `_p16_lines` call sites in the 106 probes are plain iteration.
- **Fix, in the tool** (`:121`):
  ```python
  elif (before.rstrip().endswith(" in") or before.endswith("enumerate(")) and not after.lstrip().startswith((".", "[")):
  ```
  Add `for x in open(A).readlines():` as a refusal known answer. The ledger's and docstring's text is then accurate as written.

### MINOR 2 — "each gap ending at a watchdog fire" is recorded for only three of the four gaps
- **The claims, all added by the pass:**
  - F-CANOPY-070, ledger `:13858-13859`: "was 7.1–40.5 s on the parent, each gap ending at a watchdog fire; the two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost)".
  - What this phase adds, `:14109-14110`: the same sentence.
  - What this phase cannot support, `:14238-14239`.
- **Evidence** (`fi/fi_fires.py`, on the two failure-injection JSONs in `pacer-merged-live/`):
  - **Run 2, which had the shim.** The parent's three aborts gave gaps of 22.828, 37.512 and 40.473 s. Fires were recorded at 20.538, 35.094 and 38.157 s, and each next request followed its fire by 2.29, 2.42 and 2.32 s.
  - **Run 1, which had no shim.** Its 7.145 s gap carries no `fires_s` and no `lane_changes`. The ledger's own The cost section (`:13694-13695`) says "its fire unrecorded".
  - **This was flagged once before.** The 10-10 review's round 1 raised the same overstatement (`2026-10-10_validator_reports_phase12_round1.md:138`, `:202`, `:399`).
  - **Wording.** A gap ends at the next request, 2.3–2.4 s after the fire, not at the fire.
- **Fix.**
  - `:13858-13859`: "…was 7.1–40.5 s on the parent: run 2's three gaps each ended 2.3–2.4 s after a recorded watchdog fire, and run 1's 7.1 s, whose fire went unrecorded, fits one; the two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost)."
  - `:14109-14110`: "…was 7.1–40.5 s on the parent, run 2's three gaps each ending 2.3–2.4 s after a recorded watchdog fire (run 1's went unrecorded); the two under 30 s fit a clock started before the failure (deduced, not recorded; The cost)."
  - `:14238-14239`: "**When the parent's watchdog clock started, and run 1's fire.** No transcript records a clock start (Instruments), and run 1 ran without the shim. The fire behind run 1's 7.1 s gap, the early clock behind the 7.1 s and 22.8 s gaps, and each fire's attribution to F-CANOPY-068's predicate are deduced from the source and the 30 s threshold."

### MINOR 3 — The new handoff's item-35 list leaves out the wheel run this round added to item 35
- **The claim.** `HANDOFF_2026-10-25_…:89-96`, "What to drive", seven bullets.
- **Evidence.** The ledger's item 35 (`:14441-14464`) has ten. Two are missing from the handoff:
  - "**The 0.9.0 wheel itself**" (`:14463-14464`). This pass added it to answer R2B's MINOR 8, that the wheel run was owed nowhere.
  - F-CANOPY-071's cadence (`:14459-14460`), missing since round 1.
- The handoff does defer to the ledger for the full text, so the owed action survives there.
- **Fix.** After `:96` add:
  - "     - F-CANOPY-071's cadence: the window view during training, and the 5 s Slow Updates;"
  - "     - the 0.9.0 wheel itself, installed with its lock on a demo leg."

### MINOR 4 — "7 open P1 and 12 open P2" is credited to Lane 16P-B, whose table does not contain it
- **The claim.** Ledger `:14333-14335`: "giving 7 open P1 and 12 open P2 (round 1, Lane 16P-B); … giving 8 and 11."
- **Evidence.**
  - Lane 16P-B's table (round-1 archive `:371-375`) gives 5 / 14 as written, 6 / 13 under the literal reach rule, and 8 / 11 with the F-CANOPY-056 standard added.
  - No 7 / 12 appears anywhere in round 1's reports. It is R2B's own arithmetic (round-2 archive `:261`), and the arithmetic is correct.
  - Phase 13's dissent is quoted correctly (`:12474-12476`).
- **Fix.** "…giving 7 open P1 and 12 open P2 (F-CANOPY-072 stays P2: whether its charts redraw is unknown); with Phase 13's reach rule read literally, F-CANOPY-071 too, giving 8 and 11 (round 1, Lane 16P-B, whose table gives 6 and 13 for the literal reading alone)."

### MINOR 5 — Round 2's archived probes say "Archived 2026-10-24", but round 2 ran on 2026-10-25
- **The claim.** Line 2 of all 51 `util/ad-hoc/2026-10-24_phase16_r2_*.py` reads "# Archived 2026-10-24: Phase 16 review, round 2". The ledger dates the round "Round 2 (2026-10-25)" (`:14310`).
- **Evidence.**
  - `486e05ba` was committed 2026-10-25 03:26 -0500.
  - The lanes' sources were written 03:39–04:09 that day: `p01_categorize_changed.py` at 03:39:53, `p13_reloc_misattrib.py` at 04:09:09.
  - `5b6fdb57` was committed at 04:33.
  - The date looks like the archiver's `--date` default, kept because the fixer globs `2026-10-24_phase16_{round}_*.py` (`:206`).
  - The G5 marker "Rewritten 2026-10-24" (rewrite `:53`) likewise sits on text rewritten a second time on 2026-10-25.
- **Fix.**
  - Keep the file names, and write "# Archived 2026-10-25" in the 51 headers (give the archiver a header date separate from `--date`).
  - Add to the round-2 record: "(named with round 1's date prefix, which the fixer's glob requires; archived on 2026-10-25)".
  - Marker: "Rewritten 2026-10-24, and again 2026-10-25, …".

### MINOR 6 — The fixer's header line does not make every fixed probe's text rebuildable
- **The claim.** Fixer docstring `:38-40`: the header line names "each dropped import and renamed global, so the file's text before the fixes can be rebuilt from the freeze".
- **Evidence** (`cq/invert_fix.py`, `cq/rebuild_all.py`).
  - **The names are complete.** I rebuilt all 41 fixed probes from the freeze alone. Re-applying the fixer reproduces the freeze's file in 41 of 41. The prescreen's alerts on each rebuild match its header line: 45 in round 1, 18 in round 2.
  - **Round 2 rebuilds exactly.** All 15 round-2 rebuilds equal the lanes' originals byte for byte.
  - **A dropped import's position is not recorded.** In round 1's `…_r1_a_probes_p02_port_source_check.py`, `re` was dropped and `import sys, pathlib` survives. `re` on its own line, or in any of three places inside that line, gives the same fixed file, so the original cannot be recovered.
  - **It renames locals too**, not only globals (`:175-176`).
- **Fix.** "…naming each dropped import and renamed name. A dropped import's line is not recorded: it is inferable from import order except in `…_r1_a_probes_p02_port_source_check.py`, whose `import sys, pathlib` lost `re`." Better still, record the dropped line itself.

### MINOR 7 — The G5 rewrite's docstring puts its own marker in the wrong place
- **The claim.** `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:28-29`: "every rewritten file gains one marker line after its first line".
- **Evidence.** The code (`:100`) puts the marker after a shebang, otherwise on line 1. Of the 70 probes, 20 have it after a shebang and 50 as their first line. All 70 have it above the 2026-10-10 header, as the ledger says (`:14201`).
- **Fix.** "…gains one marker line, as its first line or, after a shebang, its second, saying so."

### NITs
1. **Archive completeness (check 5).** Of round 2's 15,376 scratch `.py` files:
   - 51 are archived, and every one rebuilds exactly from its source through the freeze's fixer;
   - 15,276 are blob copies of juniper-ml or canopy files;
   - 47 are reconstructions (`g5cq/orig/*`, their 20 pair-run copies, and `pair/orig_reloc_tally.py`);
   - 2 are R2B's controls: `plant_root/util/ad-hoc/2026-10-10_phase12_r1_a1_deps_diff.py` and `prescreen_canary/canary_2026-10-04_f058_census_v2_live.py`.

   The two controls fit neither category the record names (`:14217-14218`). The archiver's own rule says a lane's modified copy "is copied". Nothing is lost: the archived `r2_b_p06` and `r2_b_p12` write them at run time. The record gives no globs, and no left-out count like round 1's "2,250". Fix: add "files its archived probes write (Lane 16P-R2B's planted G5 copy and CodeQL canary)", and record the globs.
2. **"Another renderer's source"** (`:14244-14246`) omits dash 4.2.0's `:925-937`, `:987-998` and `:1363-1449` (`:13681-13685`). The parent's watchdog-only recovery, and so the 7.1 s deduction, rests on those lines.
3. **"The order of rules and runs"** (`:14240-14241`) says every prediction preceded its run, then names one that did not. Write: "Each verdict rule, and each prediction but census run 1's (written 17 minutes into it), preceded its run…". The 17 minutes itself holds: run 1 began 06:03:08, and the README's predictions are timed 06:20.
4. **Item 28's trio label is stale.** INDEX `:26` reads "25 and 28 (the trio)", and `HANDOFF_2026-10-21…:105` reads "against the trio". Item 28's trio venue is now "no longer owed by it" (`:14415-14417`). Write "(the Linux host's verify legs)".
5. **The RENUMBERED note.** `HANDOFF_2026-10-21…:4` says to read "Phase 16" "below" as Phase 17, but the title above it says "Phase 16" twice. Write "in this file's title and below".
6. **`HANDOFF_2026-10-25…:53`** says "13 instruments", where `:169` says "instruments and run wrappers (13)".
7. **Two of the pass's comments are mislabelled.**
   - The "Outside the repo" substitution is filed under R2B's MINOR 13, but answers R2B's NIT 1.
   - "its body uses no item numbers" is not quite true: the README's `:152` uses Phase 11's item 24. That number needs no mapping, so the change itself is right.
8. **Re-flow:** ledger `:14217` (144 characters), `:13498` and `:14505`, and the port README's NOFILE bullet.

## Checked and found correct
- **1, the replay.** The pass on `486e05ba`'s seven files gives `5b6fdb57`'s copies byte for byte.
  - `--check` reports 43 matches in order (20/12/1/2/1/1/6) and writes nothing.
  - A second run exits 1 and writes nothing.
  - The docstring's mechanics are accurate. Its "every figure … re-derived" is contradicted only by MINORs 2 and 4.
- **2, the figures.**
  - **Relocation.** 136 rows (43 / 61 / 20 / 12) plus 15 PORT. My own row-by-row reading gives 101 at the merge (39 moved, 62 unchanged), 20 elsewhere and 15 in the renderer. All 101 are content-identical at their mapped lines, and none is touched.
  - **The three new references** read as stated at `afed03f0`, and Phase 16 cites none of them.
  - **NOFILE rows.** The three `rev` rows (40, 63, 64) are as listed, and their lines hold at `4f69524b` and in 0.8.1's manual.
  - **Probe headers:** 53 / 17.
  - **Loads.** The merge's checks read 2.08–5.63; the parent census read 4.53 before, 6.61 after.
  - **Source lines and quotes.** `main.py:3960` and the point-4 question are quoted correctly. The status-bar census ran `--seconds 150` against item 28's 60 s, for the census's 10-response floor.
  - **Route and liveness.** 12–686 ms and 0.708–2.089 s come from Lane 12-A3's re-run. Liveness ran 07:11:13–07:12:42.
  - **Injection brackets.** Stale re-issues at 30.071–37.076 s, next ticks at 34.856–41.961 s.
  - **Handoff counts.** 13 / 10 / 182 / 4 hold, and the 25 briefs are blob-identical to `1c38266a`.
  - **Phase 15 and tags.** Phase 15's quote is at `:13366`, and no canopy tag contains `aeeaf29b` or `fbf01dff`.
  - **dash floor.** `>=3.0.0` at the merge, its parent and `v0.3.0`–`v0.9.0`; `>=4.0.0` at `fbf01dff` and `afed03f0`.
  - **Merge against v0.9.0.** `pyproject.toml` changes its version, two floors and a ceiling; the lock moves 12 pins and keeps dash at 4.4.1.
  - **Round-2 record:** R2A 2 MAJOR / 6 MINOR, R2B 1 / 13; 51 probes (38 + 13); 18 alerts.
  - **The freeze commits.** Only `docs/canopy-e2e-phase16` holds them; none is on a remote, and all are unsigned. Step 10 and `util/worktree_cleanup.bash` both delete the branch, and A6 / O2 say what the text says.
  - **Post-Phase-17 triage** simulates to 86 / 65 / 1 / 2 / 18 (4 open P1, 14 open P2).
- **3, the G5 rewrite.**
  - `--reverse` reproduces `3050eaec` for 70 of 70, and `3050eaec` equals `a0c731e2` for 70 of 70.
  - All 77 values are equal on this host. `OLD_T` and `NEW_T` are the only two trailing-slash constants.
  - Only the marker, the import (48 files) and the assignments change.
  - `--self-test` passes 6 of 6.
  - The home-path gate passes over 2,441 in-scope files at 651 literal lines, and fails on a planted literal.
- **4, the probes.**
  - All 106 compile, and the prescreen finds nothing.
  - Round 1's 26 fixed probes differ from `486e05ba` only in the header line, with consistent counts; the other 29 are identical.
  - I read every rewritten line (45 + 18).
  - Seven pair runs against rebuilt originals are identical, including both round-2 unused-local probes.
- **6, the relocator.**
  - `--self-test` passes 10 of 10.
  - The re-run equals the archived JSONL byte for byte, and the archived diff equals a fresh one.
  - The new scan case fails on round 1's relocator, so it is not vacuous.
  - The NOFILE and misattribution bullets hold row by row.
- **7, the counts:** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
- **Hygiene.** Round 2's added lines carry no secret or e-mail shapes.

## Housekeeping
- **Scripts I wrote**, all under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR3A/`:
  - top level: `cmp_trees.py`, `blobcheck.py`, `landing_sets.py`, `wrap_check.py`, `hygiene_scan.py`;
  - `triage/`: `sim_phase17.py`;
  - `reloc/`: `dump_rows.py`, `hand_check.py`, `scan_case_nonvacuous.py`;
  - `g5/`: `g5_check.py`, `run_gate.py`, `cq1010_vs_headers.py`;
  - `arch/`: `classify_r2_scratch.py`, `controls_diff.py`;
  - `cq/`: `compile_prescreen.py`, `r1_header_compare.py`, `r2_fix_diffs.py`, `invert_fix.py`, `rebuild_all.py`, `r1_rewritten_lines.py`, `refusal_tests.py`;
  - `pairs/`: `run_pairs.py`;
  - `fi/`: `fi_shape.py`, `fi_gaps.py`, `fi_fires.py`, `fi_bracket.py`.
- **Leave out of any archive** (extractions, copies or generated files):
  - `replay/`, `want/`, `src/`, `t5b6f/`, `t3050/`, `ta0c7/`, `t486e/`, `gate_tree/`, `canopy/`, `blobs/`;
  - `reloc/relocator_486e.py`, `arch/fixer_work/`, `pairs/*/`, `triage/*.md`;
  - `cq/rebuilt/` (reconstructions);
  - `cq/refusal_work/`, written by `refusal_tests.py` and deliberately CodeQL-unclean.
- **Could not check.**
  - dash 4.2.0's `dash_renderer.dev.js` itself: not a permitted source. I checked only that F-CANOPY-070 and -073 cite those lines.
  - Round 1's true originals: round 1's scratch is outside my sources, so those probes were rebuilt by inversion only.
  - The exact `--exclude` globs, which are recorded nowhere.
  - The auto-memory updates, whether the reports are verbatim against the transcripts, the owner's rulings, the future landing, the legs' state, and canopy's `git worktree list`.
- **Refused by the shell guard:** one compound command (`S=…; cp … && cd $S/replay && TMPDIR=… python3 … --check; md5sum $(find …)`). I re-ran it as plain separate commands with literal paths.

---

## Lane 16P-R3B — adversarial on round 2's changes, the handoff chain and the landing

*agent `afd796014ca425a1c` · round 1 · last-assistant-text (not resumed) · 28044 chars*

VERDICT: SOUND-WITH-FIXES

Round 2 was answered. Its pass replays byte for byte: 43 substitutions in 7 files turn `486e05ba` into `5b6fdb57`. Every round-2 MAJOR and MINOR was taken at least in part, and every number round 2 added re-derives.

- **One MAJOR.** The ledger and the new handoff hold this phase's freeze commits, and the 2026-10-10 ones, "until O2". O2's table (A6 in the parent handoff) lists neither. Separately, the 2026-10-21 handoff still deletes the only ref holding Phase 15's cited freezes.
- **Ten MINORs.**
  - Four are new errors that the corrections introduced: MINORs 2, 3, 9 and 10.
  - Two are corrections that stopped one file short: MINORs 4 and 6.
- **No count, rating or disposition moves.**

Names used below, all at `5b6fdb57`:
- `ledger` = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- `h1025` = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- `h1021` = `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- `parent` = `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- `INDEX` = `…/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`
- `h1010_r11` = `…/HANDOFF_2026-10-10_canopy-phase12-round11-next.md`
- `port README` = `reports/e2e-canopy-2026-09-02/phase16-port/README.md`
- `evidence README` = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`
- `procedure` = `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`
- `r1 archive` / `r2 archive` = the round-1 and round-2 report archives under `reports/e2e-canopy-2026-09-02/consensus/`

## Findings

### MAJOR 1: the freeze commits the ledger cites are held "until O2", but O2's table holds none of them, and h1021 still deletes Phase 15's

**The claims**
- `ledger:14427-14430` (item 29): keep "the local branch `docs/canopy-e2e-phase16`, the only ref holding this phase's freeze commits … Their removal waits on O2, as the parent's § Context A6 holds Phase 9's freezes."
- `ledger:13452-13455`: the 2026-10-10 freezes are kept reachable by `provenance/canopy-e2e-phase12-local-2026-10-10`, "and nothing pushes them (O2's provenance question stands)".
- `h1025:79-80`: "Deleting it, or moving it under a `provenance/` ref, waits on O2".
- `h1021:114-116`, item 9, on turing: "`sequential-coalescing-boot` still holds three local unsigned freeze commits: never push its branch; remove it through `procedure`."

**The evidence**
- **O2 is A6's table.** `parent:465` reads "O2 A6 provenance refs (urgent before any cleanup)". A6 (`parent:284-298`) is a table verified on 2026-10-03, and it lists only holders from Phase 9 and earlier.
- **The parent and the INDEX never name these refs.** A grep for `distributed-giggling`, `canopy-e2e-phase1[26]`, `3050eaec`, `a0c731e2` and `1c38266a` finds nothing in either. A9's hold list (`parent:326-332`) does not name this worktree.
- **These branches are the only holders.**
  - `git for-each-ref --contains 3050eaec` returns only `refs/heads/docs/canopy-e2e-phase16`.
  - `--contains a0c731e2` returns only `docs/canopy-e2e-phase12` and the provenance branch, both at `1c38266a`.
  - The freezes are unsigned (`%G?` = `N`), and the remote branch returns 404.
- **The failure path.** The owner answers O2 from A6's table and never sees these refs. The ledger's "waits on O2" then reads as satisfied. If the answer is "accept loss", one of A6's three options, the text permits deleting both branches.
- **h1021's item 9.** The procedure's Step 10 runs `git branch -d`, then `-D` (`procedure:214-224`). That deletes the branch holding Phase 15's freezes `6f933d07`, `f65541a5` and `71417d33`, which Phase 15's Consensus record cites (`ledger:13234`, `:13266`, `:13296`). This is the class of round 2's MAJOR, on the other host. It predates this branch (juniper-ml#2308), but the RENUMBERED note now points turing's next session at this file.

**The fix**
- In the parent's A6 table, after the `worktree-partitioned-twirling-stream` row, add:
  > `| juniper-ml | local `docs/canopy-e2e-phase16` (worktree `distributed-giggling-clarke`, the Linux host) | Phase 16's freezes `3050eaec`, `486e05ba`, `5b6fdb57` and each later round's (added 2026-10-25) |`
  > `| juniper-ml | local `provenance/canopy-e2e-phase12-local-2026-10-10` (and `docs/canopy-e2e-phase12`, both at `1c38266a`, the Linux host) | the 2026-10-10 freezes `9d514232` … `a0c731e2`, handoff commits `cb8f792c`, `1c38266a` (added 2026-10-25) |`
  > `| juniper-ml | turing: the branch of worktree `sequential-coalescing-boot` | Phase 15's freezes `6f933d07`, `f65541a5`, `71417d33` (added 2026-10-25) |`
- `parent:465` → "O2 A6 provenance refs, Phases 9, 15 and 16 and the 2026-10-10 review (urgent before any cleanup)."
- Append to h1021's note: "Item 9: remove `sequential-coalescing-boot` with `git worktree remove` alone and keep its branch, the only ref holding Phase 15's freezes (`6f933d07`, `f65541a5`, `71417d33`), which Phase 15's Consensus record cites. Their removal waits on O2 (Phase 16, item 29)."

### MINOR 2: "each gap ending at a watchdog fire" states as recorded something that is not (introduced by round 2)

**The claim.** `ledger:13857-13859`, and the same wording at `:14108-14110`: "7.1–40.5 s on the parent, each gap ending at a watchdog fire".

**The evidence**
- The cost (`ledger:13688-13695`) says run 2's fires came 20.5, 35.1 and 38.2 s after the aborts, and "the next request followed each fire by 2.3–2.4 s". It also says "Run 1's 7.1 s fits the same reading, its fire unrecorded".
- The evidence README agrees: run 1's next request was `n_intervals` 35 (`:221`), and run 2's came "2.3 s after the fire" (`:249`).
- So no fire is recorded for the 7.1 s gap, and no gap ends at a fire. Round 2 took Lane 16P-R2B's MINOR 9 text verbatim.

**The fix, in both places.** "…was 7.1–40.5 s on the parent: run 2's three gaps (22.8, 37.5 and 40.5 s) ended 2.3–2.4 s after a recorded watchdog fire, and run 1's 7.1 s fits the same reading, its fire unrecorded; the two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost)."

### MINOR 3: "The order of rules and runs" contradicts itself (introduced by round 2)

**The claim.** `ledger:14240-14241`: "Each verdict rule and prediction preceded its run on that session's record alone: one commit holds them all, and census run 1's prediction was written 17 minutes in."

**The evidence.** The bullet says every prediction preceded its run, then offers a counterexample as if it were support. Instruments (`:14134-14137`) states the exception correctly. The text is Lane 16P-R2B's MINOR 12, taken verbatim.

**The fix.** "- **The order of rules and runs.** That each verdict rule preceded its run rests on that session's record alone, one commit holding them all. Each prediction did too, except census run 1's, written 17 minutes into the run, after its T-apply had read MISSED (Instruments)."

### MINOR 4: h1025's list of item 35's drives omits the 0.9.0 wheel and F-CANOPY-071's cadence

**The claim.** `h1025:84-96`, "What to drive", ends with "dash 4.4.1 and a second browser."

**The evidence**
- The ledger's item 35 also owes F-CANOPY-071's cadence (`:14459-14460`).
- Round 2's pass added "The 0.9.0 wheel itself" to item 35 (`:14463-14464`), and item 28 now says "item 35 owes both" (`:14418`).
- The handoff's list was not touched (`diff` of the handoff between `486e05ba` and `5b6fdb57`).

**The fix.** Replace `h1025:96` with:
> "- F-CANOPY-071's cadence: the window view's update cadence during training, on the store and the charts, and the manual's 5 s Slow Updates;
> - dash 4.4.1, a second browser, and the 0.9.0 wheel itself installed with its lock, each in an environment of its own (MINOR 5)."

### MINOR 5: item 35 names no environment for its new installs, and no cascor for cascor training

**The claims.** `ledger:14441`: "**cascor training**"; `:14462-14464`: dash 4.4.1, and "the 0.9.0 wheel itself, installed with its lock on a demo leg".

**The evidence**
- The comparison legs serve from `JuniperCanopy1` (`ledger:13388`, `:14224`; `h1025:86-88`). Installing the wheel with its lock would change that environment's dash (4.2.0 to 4.4.1) and its server-side pins (`:13383-13385`) under the running legs.
- Phase 14 kept each dash in a venv of its own (`:12766`).
- The trio's cascor `:8202` is read-only to every leg ("writing neither", `:13518-13519`), and `h1025:83` says never to touch the trio. So cascor training on this host has no named venue.

**The fix.**
- `:14462-14464`: append "Install dash 4.4.1 or the wheel into a venv of its own, never `JuniperCanopy1`, which the four 2026-10-10 legs serve from."
- `:14441` → "- **cascor training**, with cascor's live stream, on a cascor leg of its own (the trio's `:8202` is read-only to every leg; only demo training has been run)."

### MINOR 6: O18's F-CANOPY-019 half in the parent and in h1025 lags round 2's item 37

**The claims.**
- `parent:486-488`: O18 "also asks F-CANOPY-019's disposition (item 37): a canopy fix, or a ruling that accepts the restart dialog's behaviour, which withdraws §5.6.1 point 4's stated reason".
- `h1025:102-104`.

**The evidence**
- Round 2 amended item 37 (`ledger:14500-14506`): a fix "leaves point 4's ruling standing", while an acceptance also "re-opens point 4's own question, 'does model-primary-by-clearing bind this site too?' … So both go to the owner together (O18)".
- The quote is verbatim from `notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md:212-213`.
- The parent's O18, which the owner message is built from, omits the re-opened question.
- h1025's item 6 omits it and the second arm, and lists F-CANOPY-019 before F-CANOPY-070, where the ledger and the parent put F-CANOPY-070 first.

**The fix**
- `parent:486-488` → "It also asks F-CANOPY-019's disposition (item 37): a canopy fix, which leaves §5.6.1 point 4's ruling standing, or a ruling that accepts the restart dialog's behaviour, which withdraws point 4's stated reason and re-opens its question, "does model-primary-by-clearing bind this site too?" (`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`)."
- `h1025:103-104` → "- F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery. - F-CANOPY-019: the dialog shows one dataset and Confirm applies the staged one, even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset; a fix leaves point 4's ruling standing, and an acceptance re-opens point 4's question."

### MINOR 7: the landing has no recipe in h1025, and the push tool's preconditions are unstated

**The claims.** `h1025:61`: "**Land the PR** if it has not merged." `h1025:140-142`: "…created at its base, `f694a450`, and the PR is then brought up to date with `main` server-side."

**The evidence**
- **No PR yet.** `gh pr list --head docs/canopy-e2e-phase16 --state all` returns `[]`, and the remote branch returns 404.
- **The base is right.** `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py` refuses unless `--base` is an ancestor of HEAD (`:95-97`) and the remote branch sits at `--base` (`:108-110`). So round 1's "created at `main`'s sha" would have been refused.
- **No recipe in the live chain.** h1025 names neither the tool nor any command. The only recipes in the chain are under h1010_r11's "Do not act on this file" banner (`:82-86`) and in the parent's Phase 9 mechanics (`parent:231`).
- **Preconditions the next session would trip on:**
  - the tool refuses a dirty tree (`:92-94`), and the session's starting `git status` lists three untracked round-3 briefs;
  - `--base` must be a full sha (`:83`);
  - `--subject` defaults to "docs(canopy-e2e): Phase 9 ledger PR" (`:88`), which a squash carries into the merged commit's body.
- **A dropped check.** h1010_r11's pre-landing check of `main`'s new commits is gone. Today `main` has 5 commits since `f694a450`, touching 31 paths, none of them among this branch's 420. update-branch would merge cleanly now, but the INDEX row and the ledger's tail are shared files.

**The fix.** After `h1025:61` insert:
> "- **If no PR exists**, land it first. Commit or move every untracked file (the push refuses a dirty tree). Check that `main`'s commits since `f694a450` touch none of this branch's paths (`gh api repos/pcalnon/juniper-ml/compare/f694a450...main --jq '.files[].filename'` against `git diff --name-only f694a450 HEAD`; on 2026-10-25, 5 commits and 31 paths, none shared). Then run `gh api -X POST repos/pcalnon/juniper-ml/git/refs -f ref=refs/heads/docs/canopy-e2e-phase16 -f sha=<full f694a450 sha>` and `python3 util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <full f694a450 sha> --branch docs/canopy-e2e-phase16 --subject "docs(canopy-e2e): ledger Phase 16"`, open the PR, and run `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`."

### MINOR 8: nothing makes turing land Phase 17 after Phase 16

**The claim.** h1021's RENUMBERED note (`:3-10`) gives the post-Phase-16 figures and numbering, but no landing order. `h1025:66-67` says turing "asked for the open and the merge".

**The evidence**
- Phase 16 runs from `ledger:13368` to the end of the file (`:14506`).
- A Phase 17 built before Phase 16 merges would append at the same place, and would edit the parent's Lane A pointer (`:139-147`) and the INDEX's P2 row (`:26`). This branch changes all three.
- The second PR to land would conflict, and a whole-file upload built from a stale base would revert the other PR's text.
- A new turing session that reads h1021 cold has no instruction to wait.

**The fix.** Append to h1021's note: "Land Phase 17 only after Phase 16 has merged, and build the ledger, the parent and the INDEX from `origin/main` after that merge: both PRs change all three."

### MINOR 9: the port README files `src/main.py:3960` under round 1's readings (introduced by round 2)

**The claim.** `port README:52-55`: "**Read in round 1's pass**: … `:6881-6882` at `afed03f0`) and `src/main.py:3960`".

**The evidence.** `3960` appears in neither `3050eaec`'s nor `486e05ba`'s ledger. It enters at `5b6fdb57` (`ledger:14500`), from round 2's pass. `:6881-6882` did enter in round 1's pass.

**The fix.** Remove `and src/main.py:3960` from that bullet, and add "**In round 2's pass**: `src/main.py:3960` at `afed03f0` ('Start consumes the staged dataset'), and the merge's `pyproject.toml` against `v0.9.0`."

### MINOR 10: the rewrite's docstring misplaces the marker for 50 of the 70 probes (introduced by round 2)

**The claim.** `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:28-29`: "every rewritten file gains one marker line after its first line".

**The evidence**
- The code inserts the marker at index 1 only after a shebang, and at index 0 otherwise.
- 20 of the 70 probes have a shebang, so their marker is line 2. The other 50 have none, so their marker is line 1.
- The ledger's "above its 2026-10-10 header" holds for all 70.
- `:27`'s "two constants … they were restored and rewritten again" understates what was done: all 70 probes were restored and rewritten.

**The fix.** "…every rewritten file gains one marker line saying so, as its first line or, after a shebang, its second", and "…; all 70 probes were restored and rewritten again."

### MINOR 11: "What this phase cannot support" omits the 2026-10-10 review's re-runs, carried as recorded

**The claim.** The section at `ledger:14220-14255`, against the Summary (`:13377-13378`): "the 2026-10-10 lanes' own re-runs are carried as recorded".

**The evidence.** Four carried re-runs bear weight:
- the clientside-function hashes, the only check that sees inside a pacer (`:13527-13529`);
- the route's 12–686 ms (`:14148`);
- the replay's sampling medians behind the fires' attribution (`:13571-13572`);
- the scratch-app T-apply check in item 25 (`:14395-14397`).

The section lists none of them.

**The fix.** Add "- **The 2026-10-10 lanes' own re-runs.** The clientside-function hashes behind `:8052`'s pacer identity, the route's 12–686 ms, the replay's sampling medians and the scratch-app T-apply check are carried as the 10-10 review recorded them; this phase's rounds did not re-run them."

### NITs

1. **Lane 16P-R2A's MINOR 5 was taken in part.** `evidence README:127-129` still says the before/after loads "ranged 2.1–5.6" for every run, the parent census included (its table at `:140` reads 4.53 / 6.61). The README also records hand readings of 6.14 and 6.45 during census run 1, which the ledger omits. The README lands unchanged by policy, so add to the ledger's sentence: "…; two hand readings during census run 1, about 06:12, were 6.14 and 6.45 (evidence README)."
2. **Item 3's "O18 … asks this"** (`ledger:14384-14386`) sits under "The docs", so it reads as if O18 asks about canopy's docs. Move it to the end of "Its reach".
3. **`h1025:26-27`.** The parenthetical justifies only F-CANOPY-070's priority. Add "and item 36's model-selection correction waits on F-CANOPY-073's drive".
4. **Unresolved dissent** (`ledger:14331-14335`).
   - It "reaches the three … (F-CANOPY-070, -072 and -073)", then makes only F-CANOPY-070 and -073 P1. Add "(-072 stays P2: whether its charts redraw is unknown; round 1, Lane 16P-B)".
   - "7 and 12" is derived: Lane 16P-B's table (`r1 archive:371-375`) shows 6/13 and 8/11.
   - Placing the line in round 2's record follows Phase 13's practice of one line per round (`ledger:12537`, `:12583`, `:12620`). The form is sound, but round 3's record needs its own line.
5. **Round 2's record.** `:14313-14314` says "every other figure it adds re-derives", where Lane 16P-R2A wrote "nearly every". `:14336-14337` lists item 29's cleanup and two tallies as what changed, but omits item 35's wheel, O18's scope and item 37's owner question.
6. **h1025's header and opening.**
   - `:6-7` "in round 2's scope" should read "rounds 2 and 3" at landing.
   - `:5` "as its PR was opened" is true only at landing.
   - `:36-37` "under this branch's name" should read "under the 2026-10-10 branch's name, `docs/canopy-e2e-phase12`".
7. **`h1025:161`** does not name the parent's goal-statement change to O1–O18 (`parent:59`).
8. **The relocator.**
   - Its docstring (`:26-27`) still says "A file the diff does not name is UNCHANGED". The README now adds "within the diff's scope".
   - "its second none for three references" (`ledger:13481-13482`, `port README:12`): the first version missed them too. Write "its first two versions".
9. **The CodeQL fixer.**
   - `:39` "renamed global" should read "renamed name", since it renames locals too since round 2.
   - `:121` tests only the text before the call, so `for x in open(A).readlines()` would become `_p16_lines(A).readlines()` and raise. No such site exists in rounds 1–2.
10. **`INDEX:26` "25 and 28 (the trio)".** Round 2 made item 28's trio venue "no longer owed" (`ledger:14416-14417`).
11. **The two recorded exceptions in "Who, and from what"** (`ledger:13447-13451`) omit the marker line, in all 70 probes, and the added import, in 48. `:14199-14201` "rewritten again as `str(Path.home()) + "/REST"`" covers 74 of 77 assignments; the other 3 are `Path.home() / "REST"`.
12. **Item 29.**
    - `h1025:76` "with `git worktree remove` alone" should say from where: not from inside this worktree, because removing the session's own working directory is why the procedure has a Phase 2 (`procedure:9-11`).
    - For `docs/canopy-e2e-phase12` (`:75`), the procedure's Step 2 would push the branch, which `:123` forbids. Write "delete it with `git branch -D`, after checking it equals the provenance branch's `1c38266a`".

## Round 2, finding by finding (`r2 archive`)

**Lane 16P-R2A**
- **MAJOR 1: taken.**
  - The tool fix is in, and the scan's known answer now tests it. Without the fix, that case drops its row.
  - The JSONL was regenerated: 151 rows, byte-identical on my re-run.
  - The ledger and README tallies follow.
- **MAJOR 2: taken in the combined form**, and it re-derives.
- **MINOR 1: taken in a stronger form**: a string form that keeps the `/`, all 70 probes re-done, and a self-test case. It introduced MINOR 10.
- **MINOR 2: taken in both proposed forms**, the wording and the marker line.
- **MINOR 3: taken as a refusal**, a sound form. The remaining edge is NIT 9.
- **MINOR 4: taken** in the ledger, the README and the tool.
- **MINOR 5: taken in part** (NIT 1).
- **MINOR 6: taken.** It introduced MINOR 9.
- **NITs**
  - Taken: 1, 2, 4, 5, 7, 8, 9 and 10.
  - **NIT 3:** left in round 1's pass, which is a record; not repeated in round 2's.
  - **NIT 6:** taken, except the tool docstring (NIT 8).
  - **NIT 11:** taken, except `h1025:5`.

**Lane 16P-R2B**
- **MAJOR 1: taken.** It left MAJOR 1 above.
- **MINOR 2: taken.** Round 2's own item 37 change then outran it (MINOR 6).
- **MINORs 3, 4, 6, 7, 11, 13 and 14: taken.** The figures re-derive.
- **MINOR 5: taken verbatim** (NIT 3).
- **MINOR 8: taken in both forms.** It did not reach h1025 (MINOR 4).
- **MINOR 9: taken verbatim.** That introduced MINOR 2.
- **MINOR 10: taken, in round 2's record.** That placement is sound (NIT 4).
- **MINOR 12: taken verbatim.** That introduced MINOR 3.
- **NITs 1 to 7: taken.**

**Not proposed by either lane.** The landing line moved from "created at `main`'s sha" to "at its base, `f694a450`". That change is correct (MINOR 7).

## The handoff chain, question by question

- **Which phase records items 34 and 20.** Phase 17 in every file: `ledger:13379`, `:14373`, `:14353`; `h1025:12`, `:39-40`; h1021's note; `parent:139`; `INDEX:26`.
- **Which item number comes next.** 38: h1021's note, `h1025:40` and `:67`.
- **What the triage prints.** 86/64/1/2/19, with 5 open P1 and 14 open P2, everywhere. After Phase 17 records item 20 it is 86/65/1/2/18, with 4 open P1 and 14 open P2 (`ledger:14354`, `h1025:131`, h1021's note); I re-derived this by simulation.
- **What O18 asks, and in what order.** Within F-CANOPY-070, item 3 comes first and ACCEPT second, everywhere. The F-CANOPY-019 half differs between files (MINOR 6), and item 3's wording is ambiguous (NIT 2).
- **Which handoff is current on which host.** h1025 on the Linux host and h1021 on turing (`parent:145-146`, `INDEX:26`, the PORTED banners). Landing order is MINOR 8.
- **What the cleanup removes and what it keeps.** Item 29 in the ledger and in h1025 agree. The gaps are MAJOR 1 and NIT 12.
- **Does anything still delete `docs/canopy-e2e-phase16` or the provenance branch?** No instruction does it outright.
  - `util/safe_merge.py:1086-1098` merges with `--repo` and no `--delete-branch`.
  - `util/cleanup_open_worktrees.bash` touches only `worktree-*` branches and deletes none.
  - Step 10 and `util/worktree_cleanup.bash` are excluded by name.
  - The remaining paths to loss are MAJOR 1's: an O2 answer that never saw these refs, and turing's item 9 for Phase 15.

## What I checked and found correct

- **The pass.** It replays from `486e05ba` to `5b6fdb57` byte for byte, in all 7 files: 20 / 12 / 1 / 2 / 1 / 1 / 6 substitutions.
- **The relocator.**
  - `--self-test` passes 10 of 10.
  - Its re-run is byte-identical: 43 MOVED, 61 UNCHANGED, 20 SKIPPED, 12 NOFILE, 15 PORT.
  - The 3 added rows are exactly Lane 16P-R2A's; no earlier row changed.
  - No port is attributed to a file, and the port source has no code fence.
  - The hand reading of 101 (39 / 62), 20 and 15 re-derives from the JSONL and the README's own lists.
- **The G5 rewrite.**
  - 70 of the 182 probes carry the marker, once each, above the header.
  - `reverse()` gives back `3050eaec`'s and `1c38266a`'s blob for all 70.
  - All 77 values are equal on this host.
  - The first version changed exactly `OLD_T` and `NEW_T`.
  - The headers split 53 / 17. `--self-test` passes 6 of 6, and passed 5 of 5 at `486e05ba`.
- **The gates.**
  - The G5 gate passes all 325 in-scope files with 0 literal lines, and a planted literal fails it.
  - The CodeQL prescreen predicts 0 alerts in 319 `.py` files, and a canary draws 2.
- **Round 1's re-fixed probes.** 26 differ from `486e05ba` only in their header line, which now names the dropped imports: 45 = 35 + 6 + 4.
- **Round 2's probes.** 18 alerts = 12 + 4 + 2, the 2 being `typ -> _typ`. The split is 38 / 13.
- **canopy.**
  - Between the merge and 0.9.0, `pyproject.toml` changes its version, two floors and one ceiling; the ceiling is in the `juniper-data` extra.
  - The floor is `dash>=3.0.0` at v0.5.0–v0.9.0, the merge and its parent, and `>=4.0.0` at `fbf01dff`.
  - The colliding openers are present from v0.5.0 (the Live Switch) and from v0.6.0 (the restart).
  - Manual `:39`, `:1449`, `:235` and `:173-176`, the demo quick start's `:59`, `main.py:3960` and the dialog's `:6639-6643` / `:6864` / `:6881-6882` all hold.
  - canopy `main` is still `afed03f0`, and its latest release is v0.9.0.
- **GitHub.**
  - #2263's head is `docs/canopy-e2e-phase12`, merged 2026-10-19; #2308 merged 2026-10-21.
  - No PR or remote branch exists for either phase branch, and no Phase 17 PR is open.
  - Nothing that landed since `f694a450` states a phase, item, finding id or triage of this arc. Consolidated plan v1.14.0's P2 row is a 2026-10-10 snapshot.
- **"Changed by this session"** covers all 420 paths, and its counts are right: 38, 25, 13, 10, 182 and 4.
- **The 2026-10-10 work.** 215 of its 291 paths are identical at `5b6fdb57`. The 76 that differ are exactly as "Who, and from what" says, plus `HANDOFF_2026-10-08`, which is `main`'s own copy.
- **Earlier phases.** Phase 13 has no "ships unfixed" rule. Phase 15's item 34 condition and Phase 13's F-CANOPY-067 dissent are quoted correctly.
- **h1025.** Every repository path it names exists. The `down` command stops a leg by its pid file.
- **Item 29 on disk.** The fix worktree is gone. The two verify worktrees remain, and so does `agile-napping-popcorn`, on `worktree-agile-napping-popcorn` at #2196's merge `0174c3dd`.

## Housekeeping

- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR3B/`:
  - `p01_replay_setup.py`, `p02_overlap.py`, `p03_extract_trees.py`, `p04_g5_check.py`, `p05_g5_headers.py`
  - `p06_codeql_probes.py`, `p07_reloc_rows.py`, `p08_simulate_phase17.py`, `p09_changed_by_session.py`, `p10_g5_gate.py`
  - `p11_codeql_prescreen.py`, `p12_restored_unchanged.py`, `p13_hand_tally.py`, `p14_handoff_paths.py`
  - None holds the home-path literal, and the prescreen predicts 0 alerts on them.
  - Also one unsaved `python3 -I -c` recount of the 53 / 17 header split, with no git in it.
- **What else is in that directory.**
  - `out/` holds the `git show` and `git archive` extractions and the `gh` outputs.
  - `tree_{5b6f,486e,3050,1c38}/` hold `util/ad-hoc` at each commit; I copied the gate and its baseline into `tree_5b6f/`.
  - `replay/` holds the pass's replay.
- **Read beyond git objects, all read-only.**
  - `gh api` GETs: `main`'s commits; the compare from `f694a450`; two files on `main`; two branch lookups (404); `pr list` and `pr view` for 2263 and 2308; canopy's commits and releases.
  - `git for-each-ref`, `git worktree list --porcelain` (juniper-ml only), `git ls-tree`, and `git log %G?`.
  - `ls -d` on four worktree paths, and the ExitWorktree tool's description (loaded, not called).
- **What I could not check.**
  - The owner's 2026-10-23 rulings, the merge approval, and turing's agreement.
  - canopy's `git worktree list`, so the "detached" state is unchecked; the brief limits canopy to `show`, `diff`, `log` and `tag`.
  - Which environment the trio's canopy runs from; I read no `/proc` entries.
  - Whether the legs are up; no port was touched.
  - Whether the reports are verbatim, and the 2,250 left-out copies.
  - dash 4.4.1's renderer.
- **Refused by the shell guard.** My first extraction set a shell variable and chained four `git show` redirections with `&&`. I re-ran it as one `git show` per command.

---
