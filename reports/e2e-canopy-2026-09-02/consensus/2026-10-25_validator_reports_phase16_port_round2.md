<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 2 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 486e05ba (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 1's pass and what came with it: the 63 substitutions of util/ad-hoc/2026-10-25_phase16_ledger_round1_corrections.py, the new Linux-host handoff, the handoff chain, the G5 rewrite of 70 archived probes, round 1's 55 archived probes and their CodeQL fixes, and the relocator's NOFILE and PORT rows. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR2_common_brief.md and lane16PR2{A,B}_phase16_port_brief.md. Each report below is the lane's final message, verbatim.

## Lane 16P-R2A — replay and re-derivation of round 1's pass

*agent `a157a427680d1a0e3` · round 1 · last-assistant-text (not resumed) · 16515 chars*

VERDICT: SOUND-WITH-FIXES

The pass replays exactly, and nearly every figure it adds re-derives. Two relocation tallies are wrong by the brief's rule, though neither changes a cited line, a disposition or an owed action. The six MINORs are wrong statements in the probes' provenance, the CodeQL fixer, the NOFILE definition, the load range and the port README.

## Findings

### MAJOR 1: the relocator still drops three references
- **The claims, at `486e05ba`.**
  - Ledger `:13476-13481`: "the canopy lines the 2026-10-10 text cites were mapped to `afed03f0` …"; "The relocator emits 133 rows for canopy line references".
  - `phase16-port/README.md`: "One line per canopy line reference in the port source".
  - The relocator's comment: "reported, never dropped".
- **Evidence.**
  - Port source `:136-141` has a double backtick, "continuously ``True``". The span pattern `` `([^`]+)` `` then pairs prose as code spans for the rest of that paragraph.
  - My `span_parity.py` checks every paragraph the way the relocator splits them. Only this one is affected: 1 reference sits inside the relocator's spans, against 4 in the true spans. The total inside the spans is 148, which is exactly the number of rows emitted.
  - The JSONL has no row for `test_poll_gating.py:228-230`, `dashboard_manager.py:2645` or `CHANGELOG.md:244-252`.
  - All three are lines of the merge, identical in content at `afed03f0` (`range_compare.py`): `228-230` unchanged, `2645`→`2647`, `244-252`→`333-341`. Phase 16 cites none of them.
- **Fix, in the tool.** In `scan()`, add `para = re.sub(r"``([^`]+)``", r"`\1`", para)` before pairing spans. Add a double-backtick case to `--self-test` and re-run.
  - The fork's re-run gives 151 rows. The README tally becomes "43 MOVED, 61 UNCHANGED, 20 SKIPPED, 12 NOFILE and 15 PORT, and 0 TOUCHED", and the ledger's figure becomes "136 rows".
- **Fix, text only.** After "Its first version wrote no row for a NOFILE reference (round 1, Lane 16P-A)." add:
  > It still writes none for three references in one paragraph, where a double-backticked span (``True``) shifts its span pairing: `test_poll_gating.py:228-230` (unchanged), `dashboard_manager.py:2645` (now `:2647`) and `CHANGELOG.md:244-252` (now `:333-341`), all lines of the merge and none cited here (round 2, Lane 16P-R2A).

### MAJOR 2: the hand reading counts `canopy_constants.py:476-491` at the merge, while the same pass lists it as a misattribution
- **The claim.** Ledger `:13482-13484`: "the 133 are 99 at the merge (37 moved, 62 unchanged), 19 read at another commit or tag, and 15 in the renderer".
- **Evidence.**
  - The same pass's README lists it under "Known misattributions": "F-CANOPY-067's Phase 10 citation, made before canopy#731".
  - At `4f69524b`, lines 476-491 are the "27–37 s" block plus `FULL_HISTORY_POLL_TICK_MODULUS`. At `25c5c887`, line 476 is blank and line 491 is a bare `#`.
  - The cause: round 1's Lane 16P-A reclassified 9 rows and kept this one at the merge, while Lane 16P-C listed it as pre-#731 (`r1_reports.md`, MINOR 1 and m2). The pass took both.
  - Recounted from the rows with the README's own list (`hand_tally.py`): 98 at the merge (37 moved, 61 unchanged), 20 elsewhere, 15 renderer.
- **Fix, combined with MAJOR 1:**
  > By that reading the text's 136 references are 101 at the merge (39 moved, 62 unchanged), 20 read at another commit or tag (among them F-CANOPY-067's `canopy_constants.py:476-491`, a Phase 10 citation made before canopy#731), and 15 in the renderer, and none lies in a changed hunk.
- **Fix, alone:** 99→98, "62 unchanged"→"61 unchanged", "19 read"→"20 read".

### MINOR 1: "On this host every rewritten constant keeps its value" is false for 2 of the 77
- **Where:** ledger `:14191`, and the rewrite's docstring `:23-24`.
- **Evidence.**
  - `2026-10-10_phase12_r8_a_pair_r7.py:33-34`: `OLD_T` and `NEW_T` were literals ending `…/subagents/`.
  - `str(Path.home() / "…/subagents/")` drops the trailing `/` (`trailing_slash.py`: equal False). Their one use is `text.replace(OLD_T, NEW_T)` at `:58`.
  - `--self-test` has no trailing-slash case, which is why nothing caught it.
- **Fix, ledger:**
  > On this host every rewritten constant keeps its value but two, `OLD_T` and `NEW_T` in `2026-10-10_phase12_r8_a_pair_r7.py`, which lose their trailing `/` (pathlib drops it).
- **Fix, tool:** refuse a `rest` ending in `/`, and add that case to `--self-test`.

### MINOR 2: the 70 rewritten probes' provenance statements are now wrong
- **Their in-file headers.** I batch-read all 70 at `486e05ba` (`g5_headers.py`).
  - 53 still say "the lane's file, unmodified", and 17 say "modified 2026-10-10 only for CodeQL".
  - 22 of the 70 carry no in-file mark of the rewrite at all.
- **`--reverse`.** The ledger says it "prints each probe as the lane ran it" (`:13451`, `:14191-14192`; the rewrite's docstring `:30`). For the 17, it prints the text as archived, which includes that day's CodeQL edits; those edits are recorded in `2026-10-10_phase12_probes_codeql_fixes.py`.
- **Fix.** Write "as archived on 2026-10-10 (17 of the 70 carry that day's CodeQL edits, recorded in `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py`)". Add to Instruments: "their headers still read 'unmodified' (53) or 'modified 2026-10-10 only for CodeQL' (17); 22 carry no in-file mark of the rewrite." Alternatively, have the rewrite add a header line that `--reverse` drops.

### MINOR 3: the CodeQL fixer's rule can change behaviour, and its docstring overstates its refusals
- **The claim.** `2026-10-24_phase16_probes_codeql_fixes.py:31-32`: "a flagged form outside these, is refused".
- **What the code does.** The final `else` of `fix_open_line` turns any other single-line `open(A)` into `_p16_lines(A)` unchecked. That breaks:
  - `f = open(A)` followed by `f.read()`;
  - `.readline()` or `.readlines()` on the call, and `next(open(A))`;
  - `json.load(open(A), **kw)`;
  - `open(A, "w")` passed as a file object, which truncates A and then raises.
- **Two smaller changes:** `_p16_write(B, A)` evaluates B before truncating A, and dropping an import removes its side effects.
- **Round 1 is unaffected.**
  - All 35 call sites and 4 renames were read. The 18 `_p16_lines` sites are plain iteration over regular files, and `encoding`, `errors` and `"rb"` pass through.
  - 20 pair runs (19 probes) against originals rebuilt by inverting the rule were identical in exit code, stdout, stderr and written files. My own extra pair (the relocation-tally probe, on two inputs) was identical too.
- **On `_p16_lines` reading the whole file:** no output differs on these inputs. In general the costs are memory, a decode error raised before any output, and a pipe or FIFO read to EOF instead of streamed.
- **Fix.** Refuse unless the call is the iterable of a `for`, a comprehension or `enumerate`. Docstring: "…any other single-line open(A) becomes _p16_lines(A), safe only where the file is iterated."

### MINOR 4: the NOFILE definition is wrong for 5 of the 12 rows
- **The claim:** "a bare reference whose paragraph names no file before it". It appears at ledger `:13479` and `:14186-14187`, in the README's NOFILE bullet, and in the relocator's comment.
- **Evidence.** Port source `:404` names `docs/USER_MANUAL.md` before JSONL lines 60–64 (`:171-172`, `:276`, `:175`, `:176`, `:321`). The scan inherits a file only from a `file:line` span.
- **Fix:** "a bare reference with no `file:line` reference before it in its paragraph". The README's attribution bullet likewise: "inherits the last file named in a `file:line` reference".

### MINOR 5: the load range now covers runs it does not fit
- **The claim.** Ledger `:13495-13497`. After the pass rescoped the paragraph to include "the two runs the review added", it says "Each run's `uptime` … ranged 2.1–5.6".
- **Evidence.** The parent's control census log reads 4.53 before and 6.61 after, and the ledger's own bullet at `:13503-13505` says so. The cadence runs read 2.53–5.36. The evidence README's timeline has the same inconsistency, inherited.
- **Fix:**
  > Each run's `uptime` was read before and after it; for the merge's checks those 1-minute load averages ranged 2.1–5.6, and the review's parent census read 6.61 after (below).

### MINOR 6: round 1's merge-vs-0.9.0 correction was not carried to the port README
- **The claim.** `phase16-port/README.md`, last bullet, still says only "`src/` differs in two version strings, and `pyproject.toml` and `conf/requirements_ci.txt` differ in pins". It omits `juniper_canopy/__init__.py` and `requirements.lock`.
- **Also stale.** Its "What Phase 16 read by hand" lacks round 1's readings: manual `:235`, the dialog's `:6639-6643` and `:6881-6882`, the manual at `v0.5.0` to `v0.9.0`, the lock, and canopy#514's tags.
- **Fix:**
  > `src/` differs in two version strings, and `juniper_canopy/__init__.py` holds a third; `pyproject.toml` differs in its version and dependency bounds, `conf/requirements_ci.txt` in test tooling, and `requirements.lock` in 12 server-side pins, dash staying at 4.4.1.

  Then add the round-1 readings to the "read by hand" list.

### NITs
1. **Item 36** (`:14411-14412`) still quotes `:1449` as "<100ms latency". It reads "<100ms for metric updates"; round 1 fixed this in F-CANOPY-071 only.
2. **`pyproject.toml`'s change** is "its version and dependency floors" (`:13382`), but it also raises a ceiling (juniper-data-client `<0.6.0`→`<0.7.0`). Write "its version, two floors and a ceiling".
3. **The pass's own output and comments.**
   - `--check` names two files only as "README.md".
   - The INDEX's two substitutions name no lane, against the docstring's "named beside it".
4. **The rewrite's docstring** (`:14`) still has the glob `phase12_r*_*.py`, which matches 183 files; it should be `r[0-9]*`.
5. **The six imports the fixer dropped** are not named in their headers, so those six files' pre-fix text cannot be rebuilt from the freeze.
6. **The relocator and its README.**
   - The docstring's `--self-test` line omits the scan case.
   - "One line per canopy line reference" also covers the PORT rows.
   - "A file the diff does not name is unchanged" holds only within the diff's scope.
   - JSONL lines 37, 60 and 61 carry `rev` `25c5c887` for lines read at `4f69524b` or in 0.8.1. The NOFILE paragraph places them correctly, but "Known misattributions" does not list them.
7. **The parent's O18** drops the ledger's order (item 3 first, then ACCEPT).
8. **The evidence README's banner** maps "its items 27, 28 and 29", which the README's body never uses.
9. **"The route adds 12–686 ms"** (`:14217`) is a 10-10 lane's re-run, not the evidence runs.
10. **The RENUMBERED banner** says to read "Phase 16" below as Phase 17. That turns the handoff's "80 / 63 / 1 / 2 / 14 until Phase 16" (`:65`, `:143`) false; the banner's own figures do correct it.
11. **The new handoff.**
    - "the 2026-10-10 briefs and PR body draft (bannered)" reads as if the briefs were bannered.
    - Its "Git state" describes the landing in the past tense, but `gh pr list --head docs/canopy-e2e-phase16` returns `[]`.

## What I checked and found correct
- **Part 1, the replay.** All 9 files are byte-identical to `486e05ba` after the pass (ledger sha256 `38169823…`).
  - `--check` reports "all 63 substitutions match once, in order", and is accurate.
  - Re-run on the corrected tree, the pass exits 1 and writes nothing.
  - The docstring's mechanics are accurate. Its "every figure … re-derived" is contradicted by MAJOR 2 and MINOR 1.
- **Part 2, the figures.**
  - **The lock and versions.** The lock moves exactly 12 pins and keeps dash at 4.4.1. `juniper_canopy/__init__.py` holds a third version string. The changed-file list is CI workflows, `AGENTS.md`, CHANGELOG, `conf/requirements_ci.txt`, `pyproject.toml`, the lock and three version files.
  - **F-CANOPY-019's sites** move +16 / +9 / +9: #760 gives +12 / +5 / +5, and #761 gives +4 each from its hunks at `5227` and `5245`. All 5 cited ranges are identical in content.
  - **Quotes.** Manual `:235`, §5.6.1 point 4 (`selection_design.md:215`), plan §11, Phase 13's reach rule, every Phase 12 quote, item 28's venue and Phase 12's reopen rule all match.
  - **The dialog.** `:6639-6643` copies the baseline after the swap, `:6864` is the re-stage test and `:6881-6882` starts the staged dataset.
  - **canopy#514 and the floors.** canopy#514 is first contained in `v0.7.0`. The status-bar feeder is identical at `v0.7.0`, `v0.8.0`, `v0.8.1` and `4f69524b`, and differs at `v0.6.0`. `v0.5.0` and `v0.6.0` carry the switch with the separate gate. The floor is `dash>=3.0.0` at the merge, the parent and 0.9.0, and `>=4.0.0` from #760. The dash-3 openers are present at the parent.
  - **Times and ranges.** Liveness ran 07:11:13–07:11:54 and 07:12:00–07:12:42; "nine days" holds. The merge's 500s took 31.07–37.08 s, all its failures 30.07–37.08 s, and its next ticks came at 34.86–41.96 s. The parent's metrics aborts took 7.15–40.47 s, and E4's pairing is right.
  - **The manual sentences** are present from `v0.3.0`.
  - **The round-1 record.** The lane tallies match the archive (2 / 10; 4 / 8; 1 / 4 / 6), as do 220 / 210 / 10, the 26 / 7 / 22 split and the 45 alerts (35 + 6 + 4).
  - **The landing.** Of the 289 restored paths, exactly 74 differ from `1c38266a`: the 70 probes and the 4 bannered files. The new glob matches 182 files.
  - **Refs, PRs and disks.** Both local branches are at `1c38266a`. #2263's head is `docs/canopy-e2e-phase12`, merged 2026-10-19. #2308 merged 2026-10-21. `e30010c9` is dated 2026-10-21. Item 29's worktrees are as stated on disk, and the trio's pids keep their 2026-09-22 start times.
  - **The INDEX and parent figures** are right.
- **Part 3.** 70 files hold 77 assignments. `--reverse` gives 70 of 70 byte-identical (my own check: 1 of 1). Only the assignment and import lines change, and the ASTs match. `--self-test` passes 5 of 5, and the gate passes on `util/` (648 literal lines) and on the whole scope (651, equal to the baseline).
- **Part 4.** All 55 compile, and the prescreen reports 0 alerts on them.
- **Part 5.** `--self-test` passes 10 of 10. The re-run reproduces the JSONL byte for byte, and the archived diff equals a fresh `git diff -U0`.
  - The NOFILE paragraph checks out row by row.
  - The 15 PORT rows are 8052 ×4, 8053 ×6, 8058 ×2, and 8059, 8101 and 8202 once each.
  - All 8 misattribution bullets are real.
- **Part 6.** 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.

## Housekeeping
- **Scripts I wrote.**
  - In `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/`: `sub_worddiff.py`, `fi_shape.py`, `fi_injections.py`, `fi_ranges.py`, `range_compare.py`, `feeder_compare.py`, `manual_sentences.py`, `landing_check.py`, `span_parity.py`, `hand_tally.py`, `trailing_slash.py`, `g5_list.py`, `g5_headers.py`, `pair/unfix.py`.
  - The forks' scripts in `…/lane16PR2A/reloc/`: `dump_rows.py`, `show_lines.py`, `check_rows.py`, `hand_reading.py`, `scan_missed.py` (superseded), `scan_paragraphs.py`, `dropped_three.py`, `fixed_scan_tally.py`.
  - The forks' scripts in `…/lane16PR2A/g5cq/`: `check_g5.py`, `ast_g5.py`, `run_rewrite_check.py`, `run_gate.py`, `run_gate_3050.py`, `headers_g5.py`, `headers_split.py`, `baseline_p10_p11.py`, `g5_textual_uses.py`, `edits1010_vs_g5.py`, `cq_inventory.py`, `run_prescreen55.py`, `reconstruct.py`, `diff_refix.py`, `show_inputs.py`, `pair_runs.py`.
  - `replay/`, `before/`, `after/` and `after_rerun/` hold the replay trees.
- **Could not check.**
  - "left out 2,250 copies": the freeze holds no archiver output, and the lanes' tmpfs directories are not a permitted source.
  - The owner's 2026-10-23 rulings, and the merge approval.
  - Whether the reports are verbatim against the transcripts.
  - That the rewrite was made before 16P-C reported.
  - The `dash_renderer.dev.js` lines, which are not in canopy.
  - Whether the legs were up on 2026-10-23.
  - The gate was run by a fork of this lane, not by me directly.
- **Read beyond git objects, all read-only.** `ps -o pid=,lstart=` for three trio pids (no cmdline, no port contacted); directory listings for item 29; `gh pr view` and `gh pr list`; one `python3 -I -c` with no git in it, to format `gh` JSON.
- **Refused by the shell guard, each then split into plain commands.**
  - `cd … && TMPDIR=… python3 …` using a shell variable.
  - A `for v in fixed orig` loop of python runs.
  - (A fork) a `for f …; do sed …` loop.

---

## Lane 16P-R2B — adversarial on round 1's changes, the handoff chain and the landing

*agent `abd0f5f026f2cb9d1` · round 1 · last-assistant-text (not resumed) · 23863 chars*

VERDICT: SOUND-WITH-FIXES

Round 1 was answered. The pass took every BLOCKER, MAJOR and MINOR in substance. It also replays exactly: `3050eaec` plus its 63 substitutions gives `486e05ba`, byte for byte, in all nine files.

I found one new MAJOR. The new handoff's cleanup step, and the ledger's item 29, would delete the only ref that holds Phase 16's own freeze commits. The remaining findings are MINORs: places where a correction created a new inconsistency, or stopped one file short. No count moves. MAJOR 1 changes an owed action, so §4 of the consensus procedure calls for a round 3 briefed on this round's corrections.

**Names used below** (all at `486e05ba`):
- `ledger` = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- `h1025` = `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- `h1021` = `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- `parent` = `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- `INDEX` = `…/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`
- `procedure` = `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`
- `r1 archive` = `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`

## Findings

### MAJOR 1: item 29's cleanup would delete the only ref holding Phase 16's freeze commits
- **Claim.**
  - `h1025:67-75`: "Item 29, on this host, per [`procedure`] … Branch: the local branch `docs/canopy-e2e-phase12`. Keep `provenance/canopy-e2e-phase12-local-2026-10-10`. This worktree, after the merge."
  - `ledger:14369-14370`: "this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, keeping the local provenance branch".
- **Evidence.**
  - **Only one ref holds them.** `git branch -a --contains 3050eaec` prints only `docs/canopy-e2e-phase16`. The 2026-10-10 freezes are on the provenance branch; Phase 16's are not.
  - **The landing never pushes them.** `gh api …/branches/docs%2Fcanopy-e2e-phase16` returns 404, and the PR list is empty. `h1025:132-134` lands the work "through the API … on a branch of the same name created at `main`'s sha".
  - **They are cited and needed.** The Consensus record cites "the frozen local commit `3050eaec`" (`ledger:14242`). The pass's docstring says it is "replayable from the frozen commit `3050eaec`". Round 2's record will cite `486e05ba`.
  - **The procedure deletes the branch.** Its Step 10 runs `git branch -d`, then `-D` when the branch is unmerged, which an API-landed branch is. Its `phase_4_cleanup` "always removes the old worktree and deletes the **local** branch".
  - **The parent already gates this.** `parent` § Context A6 holds Phase 9's ten frozen commits as provenance: "The threat is cleanup, not `gc` … `branch -d/-D` deletes the branch reflog. Options for the owner: push to a provenance ref …, keep a local ref, or accept loss". A9 is "gated on A6", and item 7 reads "AG after O2".
- **Fix.**
  - `h1025:75` → "   - **This worktree,** after the merge, with `git worktree remove` alone. Keep its branch `docs/canopy-e2e-phase16`: its local freeze commits (`3050eaec`, `486e05ba` and each later round's) are on no remote, Phase 16's Consensus record cites them, and each round's pass replays from them. Do not run the procedure's Step 10 or `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2, as the parent's § Context A6 holds Phase 9's freezes."
  - `ledger:14369-14370` → "this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, keeping the local provenance branch and the local branch `docs/canopy-e2e-phase16`, whose freeze commits this phase's Consensus record cites (their removal is O2's);"

### MINOR 2: O18 asks different things in different places
- **Claim.**
  - `ledger:13865-13872`, "Owner questions (O18)", asks two things: item 3's reach, then ACCEPT or a faster recovery.
  - `ledger:14329-14330`: "O18 … asks this with F-CANOPY-070's ACCEPT".
  - `ledger:14438`, item 37: "so both go to the owner together (O18)".
- **Evidence.**
  - `parent:483-488` defines O18 with all three questions.
  - `h1025:96-98` lists F-CANOPY-019 and the ACCEPT, but not item 3's question.
  - So a reader of the ledger's own O18 definition misses F-CANOPY-019. The pass added "(O18)" to item 37 without amending the definition.
- **Fix.**
  - `ledger:14329-14330` → "O18, added to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with F-CANOPY-070's ACCEPT, and F-CANOPY-019's disposition (item 37)."
  - Add to "Owner questions (O18)": "- **Also in O18**, apart from this finding: F-CANOPY-019's disposition (item 37)."
  - `h1025:98` → "   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery."
  - Alternatively, number F-CANOPY-019's question O19 everywhere.

### MINOR 3: the RENUMBERED note's blanket rule makes `h1021`'s triage lines false
- **Claim.** `h1021:4`: 'Read "Phase 16" below as **Phase 17**.'
- **Evidence.**
  - Under that rule, `:65` ("80 / 63 / 1 / 2 / 14 until Phase 16") and `:143` ("80 / 63 / 1 / 2 / 14 until Phase 16; open P1 4; open P2 10") read "until Phase 17". That is false once Phase 16 lands: the freeze's triage prints 86 / 64 / 1 / 2 / 19.
  - `:77-78` ("80 / 64 / 1 / 2 / 13 with 3 open P1 (F-CANOPY-064, F-CASCOR-001, -002)") omits F-CANOPY-019.
  - `:73`'s lower-case `…_phase16_ledger_round<R>_corrections.py` falls outside the capitalised rule.
- **Fix.** Replace the sentence with: 'Read "Phase 16" below, and `phase16` in step 2's pass name, as **Phase 17**, except in the triage figures. Below, "80 / 63 / 1 / 2 / 14 until Phase 16" and "80 / 64 / 1 / 2 / 13 with 3 open P1" are pre-Phase-16; these replace them:'. After "(open P1 4)", add "(the fourth is F-CANOPY-019)".

### MINOR 4: `h1025`'s triage expectation has no post-Phase-17 value
- **Claim.** `h1025:123`: "# 86 / 64 / 1 / 2 / 19; open P1 5; open P2 14". The very next line says "1 until Phase 17 lands".
- **Evidence.** I gave F-CANOPY-065's header FIXED on a copy of the frozen ledger and re-ran the triage. It prints 86 / 65 / 1 / 2 / 18, open P1 4, open P2 14, matching the ledger's Matrix effect and `h1021`'s note.
- **Fix.** "# 86 / 64 / 1 / 2 / 19, open P1 5, open P2 14; after Phase 17 records item 20, 86 / 65 / 1 / 2 / 18, open P1 4, open P2 14".

### MINOR 5: "in its order" contradicts item 35's order
- **Claim.** `h1025:26-27`: "Run item 35's drives on legs here, in its order. The first are F-CANOPY-073's and F-CANOPY-070's harms".
- **Evidence.** Item 35 (`ledger:14376-14401`) opens with cascor training, a growing history and a slow page. F-CANOPY-073's drive is its 4th bullet and F-CANOPY-070's harms its 6th.
- **Fix.** "Run item 35's drives on legs here, F-CANOPY-073's and F-CANOPY-070's harms first (F-CANOPY-070's "What is owed" puts the bar harm before item 36's manual correction), then the rest of item 35's list. Fix each drive's measure and threshold before its run."

### MINOR 6: `parent`'s goal statement still says O1–O17
- **Claim.** `parent:59`: "put ONE owner message containing every owner-gated item below (O1–O17)".
- **Evidence.** The pass changed the section header (`:463`) to O1–O18 and left this line.
- **Fix.** "(O1–O18)".

### MINOR 7: `INDEX`'s "Next" omits items 35 to 37
- **Claim.** `INDEX:26`: "Next: Phase 17 (items 34 and 20), … 25 and 28 (the trio), 29 (the Linux host), 26's second step (O17), 33 …".
- **Evidence.** `h1025`'s next work is items 29 and 35, then 25, 28, 36 and 37. None of 35 to 37 is in this list.
- **Fix.** After "29 (the Linux host)", insert ", 35 to 37 (the Linux host: the pacer's drives, canopy's text, F-CANOPY-019 with the owner)".

### MINOR 8: item 28's new sentence credits item 35 with runs it does not owe, and the wheel run is now owed nowhere
- **Claim.** `ledger:14358-14360`: "a run on the trio's canopy once restarted on 0.9.0 (O13), or under dash 4.4.1, adds a renderer, which item 35 owes."
- **Evidence.**
  - Item 35 owes dash 4.4.1 and a second browser. It owes no trio run and no wheel run.
  - Round 1's text owed "a leg serving the 0.9.0 wheel"; the pass dropped it.
  - "What this phase adds" (`:14064`) keeps "The wheel was not run. A wheel can differ from its tree (canopy#631 is the precedent)".
  - Main's item 28 (`:12133-12138`) never owed the wheel, so this restores main's state, but without saying so.
  - "Venue is met" itself is true: main's item 28 accepts "or on any leg serving the merged tree".
- **Fix.** "Item 28's venue, "any leg serving the merged tree", is met, so its other venue, the trio's canopy once restarted on 0.9.0 (O13), is no longer owed by it. A run under dash 4.4.1 adds a renderer, which item 35 owes. No item owes a run of the 0.9.0 wheel itself, which can differ from its tree (canopy#631)." Alternatively, add "**The 0.9.0 wheel**, installed with its lock, on a demo leg" to item 35.

### MINOR 9: the pass states the watchdog's early clock as fact, and as covering the whole range
- **Claim.** `ledger:13855-13856` and `:14105-14106`: "was 7.1–40.5 s on the parent, the watchdog's clock having started before the failure (The cost)." The wording is Lane 16P-B's proposed text.
- **Evidence.**
  - The cost records fires at 20.5, 35.1 and 38.2 s after run 2's aborts. It deduces an early clock only for the 20.5 s fire ("deduced, not recorded").
  - Instruments: "no clock start is recorded anywhere".
  - The 37.5 s and 40.5 s gaps fit a clock that started at or after the failure.
- **Fix.** "…was 7.1–40.5 s on the parent, each gap ending at a watchdog fire; the two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost)."

### MINOR 10: no unresolved-dissent line, and the reason given for not taking Lane 16P-B's readings drops a standing dissent
- **Claim.** `ledger:14278-14279`: "Not taken: … Lane 16P-B's alternative readings of the ratings, which its own analysis leaves as written."
- **Evidence.**
  - The reason is true of Lane 16P-B's verdict. But Phase 16 rates F-CANOPY-070, -072 and -073 "as F-CANOPY-067 was rated", and Phase 13's dissent on that rating still stands (`:12474-12476`; `:12620`: "F-CANOPY-067 (one lane P1 by source)").
  - By that standard F-CANOPY-070 and -073 are P1 now, giving 7 open P1 and 12 open P2. With the literal reach rule as well, it is 8 and 11 (`r1 archive`, Lane 16P-B's table).
  - After line 13100 the ledger contains no "dissent" at all. §7 asks for one, and Phases 13 and 14 carry one.
- **Fix.** Add after "Not taken": "- **Unresolved dissent.** None among this phase's lanes on a count, rating or disposition. The standing F-CANOPY-067 dissent (Phase 13, Lane 13-B: P1 on source, by F-CANOPY-056's precedent) reaches the three findings this phase rates as F-CANOPY-067 was rated: by it F-CANOPY-070 and -073 are P1 now, 7 open P1 and 12 open P2 (round 1, Lane 16P-B); with Phase 13's reach rule read literally, F-CANOPY-071 too, 8 and 11."

### MINOR 11: the "manual rule" correction stops at the ledger, and `h1021` carries it into Phase 17
- **Claim.** `h1021:75`: "Phase 13's manual rule files a finding only if it ships unfixed, so none is filed."
- **Evidence.**
  - Lane 16P-A's MINOR 6 and Lane 16P-B's MINOR 8 were taken in the ledger only.
  - Phase 13 (`ledger:12142-12702`) has no such rule; a grep for "unfixed" or "files a" finds nothing.
  - The RENUMBERED note now points Phase 17 at `h1021`. The disposition is unaffected: no canopy tag contains `aeeaf29b`.
- **Fix.** Append to the note: "Phase 13 states no rule that files a finding only if it ships unfixed (Phase 16, F-CANOPY-071, "Phase 13's reading"); record item 34 on Phase 15's own condition, "If it ships unfixed, file it". canopy#761's sentence never shipped."

### MINOR 12: "What this phase cannot support" leaves out four limits the phase relies on, and overstates one figure
- **Omissions.** Add these bullets:
  - "**When the parent's watchdog clock started.** No transcript records one (Instruments). The early clock behind 7.1 s and 22.8 s, and each fire's attribution to F-CANOPY-068's predicate, are deduced from the 30 s threshold."
  - "**The order of rules and runs.** Each verdict rule and prediction preceded its run on that session's record alone: one commit holds them all, and census run 1's prediction was written 17 minutes in."
  - "**A live stream on the checked pages.** `metrics_live` was read on fresh pages (07:11–07:12), not on the census, cadence or allow-arm pages."
  - "**Another renderer's source.** F-CANOPY-073's mechanism, and F-CANOPY-070's model-selection case, rest on dash 4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`. The renderer of dash 4.4.1, which canopy's lock ships, was not read."
- **Overstatement.** `:14216-14217` says "The route adds 12–686 ms to each request it holds". Instruments gives that figure for "a re-run by the 10-10 review". Fix: "In a re-run by the 10-10 review the route held each request 12–686 ms, and a failure reached the page 0.7–2.1 s after the route acted".

### MINOR 13: `h1025`'s "Changed by this session" omits four files
- **Claim.**
  - `h1025:161`: "the 2026-10-10 instruments, passes and probes (70 probes rewritten for G5)".
  - `h1025:158`: "the 2026-10-10 briefs and PR body draft (bannered)".
- **Evidence.**
  - Every one of the 364 paths in `git diff --name-only f694a450 486e05ba` fits a listed category, except four 2026-10-10 review tools: `…_archive_phase12_lane_probes.py`, `…_phase12_probes_codeql_fixes.py`, `…_phase12_round1_claim_checks.py` and `…_push_order_repair_known_answers.py`.
  - Only the PR body draft is bannered. The 25 briefs are blob-identical to `1c38266a`.
- **Fix.**
  - `:161` → "the 2026-10-10 instruments and run wrappers (13), passes (10), lane probes (182, 70 rewritten for G5) and review tools (4: the probe archiver, its CodeQL fixer, round 1's claim checks, the push-order known answers);".
  - `:158` → "drafts: the 2026-10-10 briefs (25), the PR body draft (bannered), and the `lane16P*_…` briefs;".

### MINOR 14: the "Two Lane A chains" trap omits finding ids
- **Claim.** `h1025:113-114`: "Agree phase numbers and item numbers before filing".
- **Evidence.** `h1025:38-40` says turing will "file new ids from F-CANOPY-074". The collision being repaired was also a finding id: main's F-CANOPY-069 is Phase 14's finding (the ledger's mapping table).
- **Fix.** "Agree phase numbers, item numbers and finding ids before filing (turing files from F-CANOPY-074); Phase 12's collision happened because two hosts each wrote one, and F-CANOPY-069 collided the same way."

### NITs
1. **Statements true only at landing.**
   - `h1025:133-134` ("It was landed through the API…"), `:151` ("both landed") and `:167` (the auto-memory update).
   - The freeze was committed at 03:26:17 -0500 and no remote branch or PR exists yet.
   - Both memory files were modified at 03:28:43 and 03:28:57, after the freeze. The MEMORY.md line loaded at the start of round 2 still read "round 11 next".
   - Both files are now updated and use the ledger's numbering, so the claim is true at landing but was not at the freeze. Add "(at landing)".
2. **Item 37, "from what an untouched Confirm would apply".** Replace with "from the staged dataset, which an untouched Confirm restarts (`main.py:3960` at `afed03f0`: "Start consumes the staged dataset")".
3. **Item 37's owner question.** Add: "A fix leaves point 4's ruling standing. An acceptance re-opens point 4's own question, whether model-primary-by-clearing binds the modal, since its swap would then show a value Confirm does not apply."
4. **Item 35's floor parenthetical.** The merge and 0.9.0 also have `dash>=3.0.0` (`pyproject.toml:56` at `bd001153`); canopy main's floor is 4.0.0. Write "any tree before canopy#760, the merge and 0.9.0 included". Also, `h1025:80-82` drops "the merge and its parent" as a comparison pair, while its item 29 keeps those legs "unless item 35 runs next".
5. **Summary, `pyproject.toml` "(its version and dependency floors)".** It also raises juniper-data-client's ceiling, <0.6.0 → <0.7.0. Write "(its version, two floors and a ceiling)".
6. **`h1025:103`, "refuses compound git commands".** Two `;`-joined `git log` commands, and `cd … && git log`, both ran this round. What the guard refused was a `sed` range computed at runtime.
7. **Item 28's census half.** The status-bar census ran with a 150 s window, where item 28 asked for 60 s. Say so.

## Round 1, finding by finding (`r1 archive`)

**Lane 16P-A.**
- **MAJORs.** MAJOR 1: taken. MAJOR 2: taken, but it introduced MINOR 3; MINOR 2 and MINOR 6 are left over from it.
- **MINORs.**
  - MINOR 1: taken. I re-ran the relocator: self-test 10 of 10, output byte-identical, 41 / 60 / 20 / 12 NOFILE / 15 PORT.
  - MINOR 6: taken in part (MINOR 11).
  - MINOR 10: taken, but see MINOR 12's 12–686 ms.
  - MINORs 2 to 5 and 7 to 9: taken.
- **NITs 1 to 12:** taken.

**Lane 16P-B.**
- **MAJORs.**
  - MAJOR 1: taken.
  - MAJOR 2: taken, introducing MINOR 9.
  - MAJOR 3: taken, adding the O18 mismatch (MINOR 2).
  - MAJOR 4: taken.
- **MINORs.**
  - MINOR 5: taken with **12** lock pins. That is correct: exactly 12 pins move, and dash stays 4.4.1. Lane 16P-B's 13 and Lane 16P-C's 16 were diff-line counts.
  - MINOR 10: taken, introducing MINOR 8.
  - MINORs 6 to 9, 11 and 12: taken.
- **NITs 13 to 19:** taken.
- **Task-7 readings:** not taken; the recorded reason is incomplete (MINOR 10).

**Lane 16P-C.**
- **B1:** taken by option (c). Option (a) was declined, for a reason that is sound (Gate G5, below).
- **MAJORs.** M1, M2 and M4: taken. M3: taken, with `parent:59` left over (MINOR 6).
- **MINORs m1 to m6:** taken. Every misattribution m2 named is in the regenerated JSONL and README.
- **NITs:** taken. The memory-index update was made after the freeze.

## Item 37 and §5.6.1 point 4
- **The claim is true.** At canopy `afed03f0`:
  - the swap is at `:6639-6640`, and the baseline is copied after it (`:6641`, `:6643`);
  - `_restart_dataset_changed` (`:6714-6718`) gates the re-stage at `:6864`;
  - the restart is `{"start_fresh", "reset"}` (`:6882`), and the server "consumes the staged dataset" (`main.py:3960`).
  - So after a swap, an untouched Confirm restarts the staged dataset, not the one the modal shows.
- **It is fair to the ruling.** It quotes the design note's stated reason accurately. canopy's own comment (`:6634-6635`) records a weaker reason, "shows the operator the swapped value before Confirm re-stages anything", which still holds.
- **Putting it to the owner is adequate,** apart from MINOR 2 and NITs 2 and 3. The item says "Not driven".

## Gate G5: the declined baseline
The recorded reason is true to the gate's design:
- **The docstring.** The gate says it "stops a *new* literal from landing while the existing ones are rewritten". The baseline records counts "when the gate landed". "A file the baseline does not list allows none". The only re-baseline remedy offered is for a moved file.
- **D12.** Its recommendation is "gated by G-PATH so no *new* literal lands".
- **The baseline is the landing snapshot.** It is byte-identical from `a5311979` (#2272, merged 2026-10-20T00:44Z) to `486e05ba`, at 436 files and 651 lines. Phases 10 and 11's probes are in it; no 2026-10-10 or Phase 16 file is.
- **The freeze passes.** The gate passes on all 273 in-scope changed files with 0 literal lines, and a planted literal fails it.
- **The rewrite is exactly reversible.** `--reverse` reproduces all 70 originals byte for byte, 77 lines in all.

## What I checked and found correct
- **The pass.** It replays exactly, as stated above.
- **Restored files.** 215 of the 2026-10-10 paths are identical to `1c38266a`. The 76 that differ are the ledger, HANDOFF_2026-10-08 (main keeps its own copy), the four bannered files and the 70 rewritten probes, exactly as "Who" states.
- **CodeQL prescreen.** 0 predicted alerts in 267 `.py` files; a canary draws 2.
- **Triage and counts.**
  - The triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14), and `tail -7` shows exactly those lines. The heading grep counts 1.
  - The corrected glob matches 182 probes, where the old one matched 183. The round-1 probes are 26 / 7 / 22.
- **canopy.**
  - Item 36's citations hold at `afed03f0`.
  - Every F-CANOPY-071 sentence is in each release from v0.5.0.
  - `:235` step 5 says Confirm "starts on the staged dataset".
  - Sixteen files differ between the merge and `v0.9.0`, matching the Summary.
  - No tag contains `fbf01dff` or `aeeaf29b`.
  - Phase 12's quotes, Phase 13's reach quote and plan §11's quote are exact. Phase 12's reopen rule includes "a lane stalls".
- **The handoff chain.**
  - Phase 17 for items 34 and 20, item 38 next, and which handoff is current on which host are consistent across all six files.
  - The 86 / 65 / 1 / 2 / 18 figure holds; I re-derived it.
- **`h1025`'s paths, commands and branches.**
  - Every cited path exists.
  - `wait_for_checks.py --pr` and `safe_merge.py --pr … --execute` match their CLIs, as does `--round rN` on the CodeQL fixer.
  - The leg-stop command's `down <port>` matches, and it stops by pid. The pid files are recorded at `/tmp/juniper-e2e`.
  - The subagent-transcript path exists.
  - Both local branches are at `1c38266a`.
  - #2263's head is `docs/canopy-e2e-phase12`, merged 2026-10-19. #2308 is items 34 and 20. canopy#762 is `11e8de90` and #763 is `e30010c9`.
- **Item 29 on disk.** The fix worktree is gone from disk. The two verify worktrees and `agile-napping-popcorn` remain.
- **The trio.** `:8051` is pid 2858037, started 2026-09-22, so it has not been restarted on 0.9.0.

**Changed:** no file in either repository.

## Housekeeping
- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2B/`:
  - `p01_categorize_changed.py`, `p02_handoff_paths.py`, `p03_simulate_phase17.py`, `p04_manual_sentences.py`
  - `p05_run_g5_gate.py`, `p06_g5_control_and_baseline.py`, `p07_rewrite_roundtrip.py`, `p08_counts_and_reloc.py`
  - `p09_memory_context.py`, `p10_restored_unchanged.py`, `p11_phase_mentions.py`, `p12_codeql_prescreen.py`, `p13_reloc_misattrib.py`
  - `p13`'s first version misread the `old` field. The listing I relied on came from an unsaved `python3 -I -c` one-liner with no git in it.
- **Copies in that directory.** The `git archive` extractions are `tree486/`, `tree305/`, `tree1c38/`, `p16port/` and `target_root/`. `replay_root/` is where I ran the round-1 pass; `plant_root/` and `prescreen_canary/` hold the controls.
- **Read outside the listed sources, read-only.**
  - The two auto-memory files: their mtimes, and their Phase 16 and 17 context, with emails masked (none were present).
  - `ss -ltnpH 'sport = :8051'` and `ps -o lstart= -p 2858037`. Nothing was sent to the port, and no command line was printed.
  - Existence checks on four worktree paths.
  - juniper-ml ref listings.
  - gh GETs: `pr view` 2263, 2308 and 2272, plus the branch and PR-list API calls.
- **Not checked.**
  - canopy's `git worktree list`, because the brief limits canopy to `show`/`diff`/`log`/`tag`. So item 29's "gone … from `git worktree list`" and `h1025`'s "Both are detached; their `logs/` is gitignored" are unverified; only absence from disk is checked.
  - The owner's 2026-10-23 rulings, and turing's agreement to Phase 17, item 38 and F-CANOPY-074: no artifact records them.
  - That the legs were up on 2026-10-23.
  - Measurement re-derivations such as the census totals (Lane A's entry point).
  - dash 4.4.1's renderer.
- **Refused by the shell guard.** `sed -n "$((11635+457)),$((11635+520))p" …/ledger_486.md` ("sed with a program computed at runtime"). I reran it with literal line numbers.

---
