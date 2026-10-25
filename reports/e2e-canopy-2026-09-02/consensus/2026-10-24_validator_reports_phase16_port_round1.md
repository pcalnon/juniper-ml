<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 1 — validator reports (verbatim)

Three lanes reviewed the frozen local commit 3050eaec (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16): Phase 16 of notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, the port of the Linux host's 2026-10-10 checks on canopy#731's merge, with its eight edits earlier in the ledger and the 296 paths it lands. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16P_common_brief.md and lane16P{A,B,C}_phase16_port_brief.md. Each report below is the lane's final message, verbatim.

## Lane 16P-A — replay and re-derivation

*agent `a69619e2fad0f28ff` · round 1 · last-assistant-text (not resumed) · 18475 chars*

VERDICT: SOUND-WITH-FIXES

Every measurement and count I re-derived matches. The renumbering is clean. The problems are in the new text and in what lands with it: two MAJOR findings, both about an action that is owed but not done, and ten MINOR ones. No cited canopy line is wrong.

## Findings

### MAJOR 1: the handoff banners are claimed but missing, and the landed evidence README uses the old numbering against this ledger
- **Claim.** "Who, and from what", line 13411: "This phase's PR lands all of it unchanged, apart from the banners on the two handoffs."
- **The handoffs have no banners.**
  - `git diff --stat 1c38266a 3050eaec -- …round11-next.md …round8-next.md` prints nothing.
  - All 289 restored paths are byte-identical to `1c38266a` (`p16_restored_check.py`: 0 differ).
  - At the freeze, the round-11 handoff opens "…Then land the PR, and items 25 and 26." It has no banner. Its line 78 still says `gh api -X POST …git/refs -f ref=refs/heads/docs/canopy-e2e-phase12`. That is the name juniper-ml#2263 used (`headRefName docs/canopy-e2e-phase12`, merged 2026-10-19).
  - The round-8 handoff's only banner is its own 2026-10-10 "SUPERSEDED … by round11-next", which sends a reader to the unbannered one.
  - The local branch `docs/canopy-e2e-phase12` still contains `a0c731e2` (`git branch -a --contains a0c731e2`).
- **The evidence README lands unchanged.** Phase 16 cites it as the evidence's index (`pacer-merged-live/README.md`). Against the ledger it now lands beside:
  - Line 7 says "They are the ledger's Phase 12 evidence". This ledger's Phase 12 is the 2026-10-19 one.
  - Line 270 says "The ledger files the merge's cost as F-CANOPY-069". This ledger's F-CANOPY-069 is the fixed dash 3.x P0.
  - Line 267 (`-071`), line 273 (`-070`) and line 274 (`-072`) are each one off.
- **Fix.**
  - Add a dated banner to both handoffs and to the evidence README: "> **2026-10-23:** ported onto `main` as Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`. Here F-CANOPY-069 to -072 are that ledger's F-CANOPY-070 to -073, and items 27, 28 and 29 are done (canopy 0.9.0), item 35 and item 36. Do not run round 11, land this Phase 12, or create `docs/canopy-e2e-phase12` (juniper-ml#2263's name)."
  - Add the local branch `docs/canopy-e2e-phase12` to item 29.
  - Alternatively, delete "apart from the banners on the two handoffs", but that leaves the hazard in place.

### MAJOR 2: "Phase 16" and O18 collide with `main`'s live handoff, and "Phase 17" points at nothing
- **Claims.**
  - Line 14138: "canopy#763 fixed it on 2026-10-21, and Phase 17 records that."
  - Line 14147: "F-CANOPY-065 (fixed in code; Phase 17)".
  - Line 13812: "Owner questions (O18)", and line 14163.
- **Evidence.**
  - There is no Phase 17 at the freeze.
  - `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` is on `main` and unchanged by the freeze. It says "First record Phase 16 … item 34 (canopy#762) and item 20 (canopy#763, F-CANOPY-065)" and "the owner batch O1–O17 carry over".
  - That handoff's checks expect "80 / 63 / 1 / 2 / 14 until Phase 16" (line 138) and "80 / 64 / 1 / 2 / 13 with 3 open P1" after F-CANOPY-065 is recorded fixed (lines 72–73). After this lands, the triage prints 86 / 64 / 1 / 2 / 19.
  - The owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md` ("Owner batch … O1–O17") has no O18. O17 was registered there when Phase 11 created it.
- **Fix.**
  - Banner the 2026-10-21 handoff: "> **2026-10-23:** the owner ruled the port Phase 16. Record items 34 and 20 as **Phase 17**. O18 is taken (F-CANOPY-070's ACCEPT). The triage baseline is 86 / 64 / 1 / 2 / 19 with 5 open P1; with F-CANOPY-065 FIXED it is 86 / 65 / 1 / 2 / 18 with 4."
  - Add O18 to the parent handoff's owner batch.
  - In the ledger, replace "and Phase 17 records that" with "and its record is owed (item 20; `HANDOFF_2026-10-21_…phase16-owed.md` calls it Phase 16, now Phase 17)".

### MINOR 1: the relocation's tallies, and "every canopy line … was mapped", are wrong
- **Claim.** Lines 13434–13438: "every canopy line the 2026-10-10 text cites for current behaviour was mapped … Of 121 references, 60 are unchanged, 41 moved and 20 were read at another commit or in the renderer". The phase16-port README's list of "Known misattributions" has 5 rows.
- **Evidence.**
  - When a bare `:N` reference has no file named earlier in its paragraph, the relocator's scan skips it without writing a row (the `else: continue` branch). `p24` finds 12 canopy references dropped this way.
    - 7 are current-behaviour references at the merge: `:588` and `:2893-2900` in The cost, and the manual's `:175`, `:176`, `:321` (twice) and `:168`.
    - 5 were read elsewhere: `:474`, `:2491` and `:4762` at `4f69524b`, and the 0.8.1 manual's `:171-172` and `:276`.
  - 4 rows the tool counts as UNCHANGED, attributed to `metrics_panel.py` (`:474`, `:2500`, `:4747-4750`, `:4761`), are the parent's `dashboard_manager.py`. The README does not list them.
  - Reclassified (`p25`), the 121 rows are 36 moved and 56 unchanged at the merge, 14 read at another commit or tag, and 15 in the renderer.
  - Counting the dropped references, the text cites 133: 99 at the merge (37 moved, 62 unchanged), 19 elsewhere, 15 in the renderer. "None lies in a changed hunk" still holds. I read each of the 7 dropped merge-commit references at both commits: unchanged, or moved +2 for `:2893-2900`.
  - `--self-test` covers only the hunk arithmetic, so the scan itself is untested.
- **Fix.** "The relocator emitted 121 rows. By hand, 9 of them are lines of the parent or a tag that its heuristic attributed to another file, and it writes no row for a bare reference whose paragraph names no file before it (12 here). The text's 133 canopy references are: 99 at the merge, 37 moved and 62 unchanged; 19 read at another commit or tag; 15 in the renderer. None lies in a changed hunk." Add the same to the README.

### MINOR 2: canopy#762 did not move the manual
- **Claim.** Line 13442: "the manual's by +4 past line 500 (canopy#761, #762)".
- **Evidence.** `git log 25c5c887..afed03f0 -- docs/USER_MANUAL.md src/frontend/dashboard_manager.py` lists only `fbf01dff` (#760) and `aeeaf29b` (#761). `git show --stat 11e8de90` (#762) shows CHANGELOG, `network_editor_panel.py` and tests only. The manual's single hunk is `@@ -500 +500,5 @@`, which is #761's change.
- **Fix.** "(canopy#761)".

### MINOR 3: E5 drops the regression's scope and a "by the source"
- **Claim.** Line 9471: "is no limit of the fix but a regression, F-CANOPY-073: …", and later "on a page with one, it drops the view's history…".
- **Source.** The port source has "a regression on a page whose round trips are under the parent's 1 s tick" and "on a page with a live metrics stream, by the source, it drops…". F-CANOPY-073's own entry scopes the breach to where the parent "would have refilled the view within 16 s".
- **Fix.** "…but, on a page whose round trips are under the parent's 1 s tick, a regression, F-CANOPY-073: …; on a page with one, by the source, it drops…".

### MINOR 4: "0.8.1 and earlier" goes beyond the three tags checked
- **Claims.** E3, line 335; line 14046; line 14130.
- **Evidence.** The body checks only `v0.7.0`, `v0.8.0` and `v0.8.1`, and I verified those three. At `v0.6.0` the switch is written by the separate `gate_live_switch_button` (`dashboard_manager.py:4885-4890`), and `update_unified_status_bar(n_intervals)` has no switch Output.
- **Fix.** "canopy 0.7.0 to 0.8.1, whose status-bar feeder is the parent's, leave the switch disabled (0.6.0 and earlier never enable it, F-CANOPY-025)". Use "0.7.0 to 0.8.1" in the other two places as well.

### MINOR 5: "with their metrics stream live, under three of the checks"
- **Claim.** Line 14006.
- **Evidence.** Phase 16's own section says the liveness was read "on a fresh page … The census pages did not record the flag". The probe ran at 07:11–07:12. The allow arm (06:36–06:42), the census (06:48–07:11) and the cadence pair (08:32–08:39) recorded nothing about the stream. E5 keeps the qualifier.
- **Fix.** "The demo legs trained under three of the checks…; their stream read live on fresh pages at 07:11–07:12, not on those pages."

### MINOR 6: Phase 13 states no "manual rule"
- **Claim.** Line 13835: "Its manual rule files a finding only if a wrong sentence ships unfixed".
- **Evidence.** Phase 13 (lines 12063–12623 at `f694a450`) re-rates open findings against the manual and states no such rule. The wording first appears in Phase 15's item 34 and in the 2026-10-21 handoff's line 70. The manual's sentences in question were already in `v0.6.0`'s manual (`:163`, `:248`).
- **Fix.** "…filed nothing on them: it re-rated open findings and filed none. The sentences have shipped in every release since 0.6.0."

### MINOR 7: the Phase 12 statement that F-CANOPY-073 contradicts is never pointed at
- **Evidence.**
  - `main`'s Phase 12, "The design, as merged", says the model-switch initial call is "each costing at most one response and no chain … Neither is filed as a finding".
  - Line 13461 sends readers to that section for the design.
  - Neither "What this phase adds" nor E8 mentions the contradiction. E8's list also leaves out "a run that trained" and the 5–10 s figure, both of which the section corrects.
- **Fix.**
  - Add a bullet to "What this phase adds": "**'each costing at most one response … Neither is filed'** ('The design, as merged'): by the source, a selection made while a metrics request is unacknowledged costs the rest of the bound; that is F-CANOPY-073, pending item 35."
  - Extend E8's list to match.

### MINOR 8: E3 calls the 2026-09-23 procedure "this entry's"
- **Evidence.** F-CANOPY-025's entry (lines 329–336) has no 2026-09-23 procedure. The drive is recorded in Phase 9 (line 9201).
- **Fix.** "which imports the procedure and verdict rule of Phase 9's 2026-09-23 drive (`2026-09-23_f055_f025_allow_arm_demo_drive.py`)".

### MINOR 9: the Summary drops "by the source" for F-CANOPY-019
- **Claim.** Line 13387: "its two arms stand at `afed03f0`".
- **Fix.** "by the source both arms stand at `afed03f0`; neither has been driven since segment 10."

### MINOR 10: "Every claim is re-derived against main's ledger and canopy afed03f0" (line 13349)
- **Evidence.** The 15 `dash_renderer.dev.js` references are dash 4.2.0's, not canopy's. The injector-hold figures (12–686 ms, 0.7–2.1 s) come only from Lane 12-A3's run (`2026-10-10_validator_reports_phase12_round1.md`:167).
- **Fix.** Add: "the renderer's lines and the 10-10 lanes' own re-runs are carried as recorded."

### NITs
1. Line 13406: the glob `phase12_r*_*.py` matches 183 files, because it also catches `phase12_round1_claim_checks.py`. Use `phase12_r[0-9]*_*.py`.
2. Line 13993: "eight days". It is nine calendar days; juniper-ml#2263 was created 2026-10-19T08:38Z.
3. Line 13872: the sentence dropped "pending a drive". Write "rated as a behaviour instead, pending a drive".
4. Summary, F-CANOPY-072 and -073 bullets: "a model selection" should be "a successful model selection".
5. E4 lists its figures in an order that suggests wrong pairs. The abort was 36.9 s to the next request and 42.0 s to the tick; the 500 was 37.1 s and 41.8 s.
6. E7: add "(medians)".
7. E8: "nine injected failures" should be "nine on the merge and nine on the parent".
8. Line 13354: `pyproject.toml` also changes its version, and so does `juniper_canopy/__init__.py`.
9. "moved by canopy#760's hunks between them": each F-CANOPY-019 site also moved +4 through #761's hunks.
10. "Who": "each run's predicted outcome, written before the run" drops "except census run 1's".
11. Line 14180: "both commits being able to reach the paced bar" — the parent's bar is not paced. Write "both commits' bars apply there".
12. Line 13451: "All ran … 06:01 and 07:38", but two runs were at 08:32–09:04. This is inherited from the source.

## What I checked and found correct
- **The port source.** It equals `a0c731e2`'s Phase 12 lines 1–631 and 1286–1453, followed by exactly the 75 lines its passes added before Phase 12. Round 10's pass replays `80b059b7` to `a0c731e2` byte for byte.
- **Number trace.** Of the 220 numeric tokens in Phase 16 and the edits, 210 trace to the port source, 10 to `main`'s ledger, and none to nothing.
- **Measurements.** Every figure re-derives:
  - **Census totals.** Matching `census_totals_rerun.jsonl` exactly; branch 912 / 0 / 845.
  - **Release trace on the control.** 284 requests; 275 releases (255 own, 20 late, 0 unassigned); 285 episodes with median 2893 ms; 7 fires, each with the lane enabled 13.055–14.824 s of the 30 s before it; runs of 2, 6, 4 and 8; push-order walk 571 changes.
  - **Self-test and walks.** The trace's self-test gives 7/7 on the control and both 2026-10-05 runs, 5/7 on the parent's demo leg, and 3/7 on the pacer runs. The walk counts 617 / 610 / 713 / 571 / 3.
  - **Replay.** Median 8 aligned and 1 jittered, with no fire in 90 of the jittered.
  - **F-055 census.** 31/31 requests and 32/31 watched/executed; all 19 changes are to the latency readout, which read 4–8 ms.
  - **Allow arm, injection table and cadence table.** Every cell.
  - **Other figures.** Answers that wrote the store: 1 of 304, 1 of 303 and 1 of 263. Requests 139 and 250 at the clamp edge, and the timings of 109 and 110. Liveness 17/17 and 16/16. Loads 2.08–5.63, with the control at 4.53 / 6.61. 192 and 212 epochs.
  - **Wiring.** 181 / 180 callbacks, 39 clientside, 3 removed and 4 added; the demo captures are byte-identical to their twins.
- **Relocation.**
  - The self-test passes 9/9. Its output on the archived inputs is byte-identical to the archived JSONL. The archived diff equals `git diff -U0 25c5c887 afed03f0 -- src docs CHANGELOG.md`.
  - I read 22 MOVED rows at both commits, including every `dashboard_manager.py` site in an "At `afed03f0`" line, and all are identical in content.
  - Every `afed03f0` citation points at the code described: E2, E4, F-CANOPY-070 to -073, the full-history section, items 11 and 36, and CHANGELOG `:90`, `:314-316` (quote exact) and `:332`.
  - The parent and tag sites check out, as does the merge against `v0.9.0`.
- **Counts.** Triage on a copy of the frozen ledger gives 86 / 64 / 1 / 2 / 19, with 5 open P1 (F-CANOPY-019, -064, -065, F-CASCOR-001, -002) and 14 open P2. F-CANOPY-016 reads FIXED P1 and F-CANOPY-019 OPEN P1. The parent ledger gives 80 / 63 / 1 / 2 / 14, so the change is +6.
- **Renumbering.** All 105 occurrences, plus 2 split across lines, carry the new meaning unless explicitly cited as the 10-10 records':
  - **F-CANOPY-069.** Main's dash 3.x finding at 13592 and 13987. Cited as the 10-10 id in the table (13423) and in F-CANOPY-070's header (13723).
  - **F-CANOPY-070, the cost.** 8550, 11615, 13341, 13366, 13645, 13723, 13872, 14140, 14157, 14163, 14202, 14216. As the 10-10 id: 13424 and 13821.
  - **F-CANOPY-071, the manual.** 13341, 13379, 13795, 13821, 14142, 14162, 14222, 14232. As the 10-10 id: 13425 and 13880.
  - **F-CANOPY-072, a selection with a live stream.** 9477, 13381, 13385, 13672, 13746, 13880, 13952, 14140, 14214, 14247. As the 10-10 id: 13426 and 13927.
  - **F-CANOPY-073, a selection during a fetch.** 9471, 11615, 13341, 13383, 13385, 13426, 13668, 13790, 13927, 14044, 14120, 14139, 14140, 14161, 14202, 14210, 14243.
  - **Item 27, main's allow arm.** 335, 8549, 11616, 13371, 13374, 13584, 13592, 14028, 14175. The 10-10 item 27 at 13427, labelled.
  - **Item 28, main's first live run.** 13357, 13369, 13600, 14005, 14182. The 10-10 item 28 at 13428 and 14203, labelled.
  - **Item 29, main's housekeeping.** 14192. The 10-10 item 29 at 13429 and 14226, labelled.
  - **Items 30 to 34.** Only in "items 0 to 34" (14152).
  - **Item 35.** 8553, the end of E4, 9468, 9470, 13428, 13602, 13796, 13811, 13864, 13865, 13909, 13957, 14007, 14195, 14202, 14243.
  - **Item 36.** 13429, 13713, 13878, 13951, 14162–14163, 14226.
  - **Item 37.** 4837, 14145, 14248.
- **Other checks.**
  - File counts: 38 evidence files, 25 briefs plus 1 PR draft, 10 reports, 10 passes, 182 probes, 13 instruments, 4 review tools.
  - The instruments self-test gives 28/28, and the push-order known answers pass.
  - Commit and release ids: canopy#658 is `9fbd697a`, #670 is `48074653`, #763 is `e30010c9`; `v0.9.0` was published 2026-10-17T19:45Z.
  - The §5.6.1 point 4 ruling, and Phase 7's 32.4 s.
  - "freshness guarantee" never appears in canopy's docs history (pickaxe search, with a positive control). "Standby" never appears in canopy's `src` history.

## Housekeeping
- **Scripts I wrote.** All in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PA/probes/`:
  - `p01_extract_sections.py`, `p02_port_source_check.py`, `p03_extract_main_phases.py`, `p04_f055_census.py`, `p05_struct.py`
  - `p06_allow_arm.py`, `p07_allow_arm_figures.py`, `p08_injection_dump.py`, `p09_injection_figures.py`, `p10_injection_shim.py`
  - `p11_full_cadence.py`, `p12_reloc_summary.py`, `p13_show_lines.py`, `p14_number_trace.py`, `p15_restored_paths.py`
  - `p16_restored_check.py`, `p17_census_details.py`, `p18_census_props_clamp.py`, `p19_latency_values.py`, `p20_clientside_count.py`
  - `p21_run_known_answers.py`, `p22_renumber_census.py`, `p23_sentence_align.py`, `p24_relocator_silent_skips.py`, `p25_reloc_reclassify.py`, `p26_replay_round10.py`
  - The archived readers were copied unchanged into `…/lane16PA/run/`. Outputs are `…/lane16PA/out_*`.
- **Not checked.**
  - The `dash_renderer.dev.js` line numbers: dash's renderer is not among the permitted sources.
  - "`:8051` has still not been restarted on 0.9.0": checking it would mean contacting a service.
  - The owner's 2026-10-23 ruling: no record of it in the artifacts.
  - "turing cannot reach the Linux host": a statement about another host.
  - The 39 clientside hashes matching the merge's tree: that needs a built canopy app. I confirmed only the count.
  - Phase 7's M-CANDIDATES-07 detail: carried from the source, not re-derived.
- **Commands the shell guard refused.**
  - `cd <scratch> && python3 -c "…"` ("too complex to verify").
  - `export TMPDIR=…; python3 -I $TMPDIR/run/…` ("computed argument").
  - Both were rerun as plain commands with absolute paths.
  - Separately, `git diff --pathspec-from-file` failed because git does not support that option for diff; I used directory pathspecs and filtered the output in Python.

---

## Lane 16P-B — adversarial: what the port adds, and how it fits main

*agent `ad44308e7bbb58c74` · round 1 · last-assistant-text (not resumed) · 25064 chars*

VERDICT: SOUND-WITH-FIXES

The port's measurements, mechanisms and counts hold. I reproduced every figure I re-derived. The defects are in how Phase 16 records where it overturns `main`'s Phases 12–15, where it collides with `main`'s handoff chain, and in how item 37 frames the owner's ruling it cites. The four MAJORs change owed actions or recorded dispositions. No count moves.

## Findings

### MAJOR 1: the port doesn't fit `main`'s handoff chain, which had reserved "Phase 16" for items 34 and 20, and the ledger still lists those items as owed

**Claim.** "Still owed after this phase": "Phase 15's list stands, items 0 to 34, with these changes:" (ledger `:14152`). "Matrix effect and counts": "canopy#763 fixed it on 2026-10-21, and Phase 17 records that" (`:14137`) and "F-CANOPY-065 (fixed in code; Phase 17)" (`:14147`).

**Evidence.**
- `main` carries `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` (`git log f694a450 -- <file>` → `783539d8 … Phase 16 owed (#2308)`).
  - Its line 18: "First record Phase 16 of `notes/…E2E-VALIDATION-EVIDENCE.md`: item 34 (canopy#762) and item 20 (canopy#763, F-CANOPY-065)".
  - Lines 66–75 predict "FIXED moves triage to 80 / 64 / 1 / 2 / 13 with 3 open P1".
  - Line 138 expects `80 / 63 / 1 / 2 / 14 until Phase 16; open P1 4; open P2 10`.
  - Line 8 says "the owner batch O1–O17 carry over".
- Item 20's live record is on `main`: `reports/e2e-canopy-2026-09-02/item20-turing/`, 8 files.
- Phase 16 never names item 34, item 20, juniper-ml#2308 or that handoff.
- `git diff --name-status f694a450 3050eaec` modifies only the ledger and four `util/ad-hoc/` instruments. No handoff is touched.
- What happens after landing:
  - The head handoff tells the next session to write a second "Phase 16".
  - Its check prints 86/64/1/2/19 (5 P1, 14 P2) where it expects 80/63/1/2/14.
  - Its predicted post-FIXED count becomes 86/65/1/2/18 with 4 open P1.
  - O18 is in no owner batch.

**Fix.**
- **(a) Still owed.** Replace the sentence with: "Phase 15's list stands, items 0 to 34, with these changes. Items 34 and 20 are done in canopy since Phase 15, and juniper-ml#2308 records them (`HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`): item 34 by canopy#762 (`11e8de90`), item 20 by canopy#763 (`e30010c9`, F-CANOPY-065), verified live on turing (`reports/e2e-canopy-2026-09-02/item20-turing/`). That handoff owed them as "Phase 16". This phase took the number (owner ruling, 2026-10-23), so they are Phase 17's to record:"
- **(b) Matrix effect and counts.**
  - Replace "canopy#763 fixed it on 2026-10-21, and Phase 17 records that." with: "canopy#763 (`e30010c9`, 2026-10-21) is its fix, verified live on turing that day (juniper-ml#2308). Phase 17 records it; FIXED there reads 86 / 65 / 1 / 2 / 18, 4 open P1."
  - Make the exit-criterion bullet: "F-CANOPY-065 (item 20: fixed by canopy#763 and verified live, juniper-ml#2308; Phase 17; P1 only by O17's first limb);".
- **(c) At landing, banner the 2026-10-21 handoff:** "> **RENUMBERED 2026-10-23.** The ledger's Phase 16 is the port of the Linux host's 2026-10-10 checks of canopy#731's merge (owner ruling). Read "Phase 16" below as **Phase 17**. After Phase 16 the triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14); item 20 recorded FIXED makes it 86 / 65 / 1 / 2 / 18 (open P1 4). The owner batch gains O18."
- **(d)** Add O18 to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, which currently reads "O1–O17".

### MAJOR 2: "What this phase adds to Phase 12's record" and the E8 note leave out the two Phase 12 dispositions this phase reverses

**Claim.** The section and E8 list four corrections: no run on the merged tree, no injected failure, item 24 dropped, item 27 cannot discriminate. The Summary says "Every claim is re-derived against `main`'s ledger (Phases 12–15)".

**Evidence.**
- **The initial-call path.** Phase 12, "The design, as merged" (`:11706-11712`): "Two paths still re-request a feeder, each costing at most one response and no chain … the renderer's initial call when `suppress_cascade_tabs` rebuilds the tab container … Neither is filed as a finding: one lost response, replaced by the initial call's own answer, with no chain, sits below plan §6.3's drift".
  - F-CANOPY-073 says the opposite: that initial call is dropped, and the lane waits out the bound.
  - The entry cites canopy's comments and CHANGELOG but never Phase 12's disposition, and nothing points readers of `:11709` to it. I grepped F-CANOPY-073 (`:13927-13960`) and the section (`:13990-14034`).
- **The cost.** Phase 12's cost bullet (`:11644-11652`) recorded the cost beside the fix, unfiled. It also says `main` "recovered from a network failure by the watchdog's 30 s".
  - Phase 16 files the cost as F-CANOPY-070 and measured that recovery at 7.1–40.5 s on the parent.
  - F-CANOPY-070's "Why it is filed rather than recorded beside the fix" cites only canopy#613's and F-CANOPY-055's precedents, not this one.

**Fix.**
- Add before "F-CANOPY-058 on the parent, the same day":
  - "- **"Neither is filed as a finding: one lost response, replaced by the initial call's own answer, with no chain"** (The design, as merged), of the renderer's initial call after a live/one-shot model switch. On the pacer that call is dropped while the pacer answers `no_update` (`dash_renderer.dev.js:3113-3136`, dash 4.2.0), so a selection made during a fetch costs the rest of the stale bound: filed as F-CANOPY-073, from the source. Phase 12's second path, a pacer write during that call, is not re-examined."
  - "- **The cost** (Summary), recorded beside the fix and not filed, is filed as F-CANOPY-070 on its measurement. Its "recovered from a network failure by the watchdog's 30 s" was 7.1–40.5 s on the parent, the watchdog's clock having started before the failure."
- In E8, replace "or that item 27's demo drive cannot discriminate, read" with "that item 27's demo drive cannot discriminate, that the model-switch initial call costs one response and is not filed, or how the cost compares with `main`'s, read".

### MAJOR 3: item 37 calls the owner's ruling a "neighbouring rule", but the ruling rests on the property F-CANOPY-019 breaks, and by the source it breaks for the swap too

**Claim.** Item 37 (`:14254-14256`): "Its point 4 (2026-09-22) deliberately kept this dialog's dataset fallback, a neighbouring rule its code comment says not to "reconcile" without reading."

**Evidence.**
- §5.6.1 point 4 of the design doc at `3050eaec` (`:215`) justifies keeping the swap: "Confirm re-stages exactly what the modal displays, and refuses `⊥`."
- At canopy `afed03f0`:
  - the opener swaps a stranded type (`dashboard_manager.py:6639-6640`);
  - it then builds `dataset_vals` and copies the baseline from them (`:6641`, `:6643`);
  - Confirm re-stages only on a difference from that baseline (`:6864`);
  - the restart posts `{"start_fresh", "reset"}`, i.e. "start(staged)" (`:6881-6882`).
- So an untouched Confirm re-stages nothing, neither the sidebar's values (F-CANOPY-019's first arm) nor the swapped value point 4 protects. The restart starts the staged dataset, whatever the modal shows. 25c5c887 has the same lines (`:6631`, `:6634`, `:6855`).
- canopy's guardrail test (`test_a_dataset_the_selected_model_cannot_use_is_swapped_within_that_model_s_list`) pins only the displayed value.
- The code comment does say "Do not "reconcile"…", so item 37 is accurate in letter.
- What it misses changes the owed action:
  - the owner ruled on a premise the code does not meet;
  - accepting F-CANOPY-019 would withdraw point 4's reason;
  - the fix must move the baseline.

**Fix.** Replace the "Read first" bullet with: "**Read first:** §5.6.1 of `notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`. Its point 4 (owner ruling, 2026-09-22) kept the dialog's swap of a stranded dataset because "Confirm re-stages exactly what the modal displays". That is the property this finding breaks, and by the source at `afed03f0` it fails for the swap too: the Confirm-time baseline is copied after the swap (`dashboard_manager.py:6640`, `:6643`), so an untouched Confirm re-stages nothing (`:6864`) and the restart starts the staged dataset (`:6881-6882`). A fix must take that baseline from what an untouched Confirm would apply. An owner ruling that accepts this finding withdraws point 4's stated reason, so put both to the owner together. The code comment above the swap says not to "reconcile" the two sites without reading point 4. Not driven."

### MAJOR 4: the two 2026-10-10 handoffs land without the banners the phase says they carry

**Claim.** "This phase's PR lands all of it unchanged, apart from the banners on the two handoffs." (`:13411`)

**Evidence.**
- `git diff --stat 1c38266a 3050eaec -- <both handoffs>` lists neither file, so both are byte-identical to the provenance tip.
- `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` at the freeze:
  - opens "…round 11 is briefed, not launched. Then land the PR";
  - carries no new banner;
  - uses F-CANOPY-069 to -072 eleven times (lines 34, 41, 81, 88, 95…) where `main`'s F-CANOPY-069 is Phase 14's dash 3.x finding.
- The round-8 handoff carries only its 2026-10-10 banner.
- Phase 15's review rated "true only at landing" statements MINOR. This one is raised because an unbannered handoff on `main` carries colliding finding numbers.

**Fix.** At landing, head both files with: "> **PORTED 2026-10-23.** Never landed as written. Its Phase 12 is the ledger's **Phase 16**, and the numbering moved: F-CANOPY-069 to -072 here are F-CANOPY-070 to -073 there (`main`'s F-CANOPY-069 is a different finding, Phase 14), and items 28 and 29 here are items 35 and 36. Do not act on this file."

### MINOR 5 (task 1): "ran … the model-selection path that 0.9.0 ships", and the merge-to-0.9.0 comparison is incomplete

**Evidence.**
- **The model-selection path was never run.** The pacer and the feeders' code are byte-identical between the merge and the tag (`git diff --stat 25c5c887 bd001153`: 16 files, `src/` only the two version strings). But no check made a selection: the instruments contain no `model-class` or selection call, and the README lists none.
- **What the comparison omits:**
  - `juniper_canopy/__init__.py`, a third version string;
  - `requirements.lock`, 13 pins: fastapi 0.143.3, starlette 1.8.0, pydantic 2.14.1, juniper-service-core 0.7.1, juniper-observability 0.4.1, juniper-data-client 0.6.0, and others. `dash==4.4.1` is unchanged.
- **No page-facing change.** No asset or packaged data changed. The `conf/requirements_ci.txt` floors are test tooling (contourpy, email-validator, filelock, iniconfig, pluggy).
- **The legs' environment.** The legs reported `"version":"0.6.0"` (`2026-10-10_leg8052_health_25c5c887.json`), the stale editable install. Today `JuniperCanopy1` holds `juniper_service_core-0.5.0` and `juniper_observability-0.4.0`, below 0.9.0's floors (`>=0.7.1`, `>=0.4.1`). None of this touches dash or the paced lanes.

**Fix.** Replace the sentence with: "…differ in dependency pins, and `requirements.lock` moves 13 server-side pins, dash staying 4.4.1; `juniper_canopy/__init__.py` holds a third version string; no asset or packaged data changed. So the pacer and the feeders these checks exercised, and the model-selection path F-CANOPY-072 and -073 read from the source (no check made a selection), are the lines 0.9.0 ships. The legs served that source from `JuniperCanopy1`, whose stale editable install reported `version` `0.6.0`."

### MINOR 6: "canopy 0.8.1 and earlier, whose status-bar feeder is the parent's" (E3 `:335`; "The statuses" `:14046`; "Matrix effect" `:14130`)

**Evidence.**
- canopy#514 (`5f2e905`) is contained only in v0.7.0, v0.8.0, v0.8.1 and v0.9.0.
- At v0.6.0 the switch is written by a separate `gate_live_switch_button` (`dashboard_manager.py:4885-4890`), and that release's `update_unified_status_bar(n_intervals)` has no switch Output.
- Phase 16's own body scopes this correctly to 0.7.0–0.8.1 (`:13587-13590`).
- Also, the claim that 0.9.0 does not leave the switch disabled holds only under dash 4.x. 0.9.0's floor is `dash>=3.0.0`, and under dash 3.x canopy is inert (F-CANOPY-069).

**Fix.** "canopy 0.7.0 to 0.8.1, whose status-bar feeder is the parent's (releases before 0.7.0 carry F-CANOPY-025's own gate defect)". Append "under dash 4.x (F-CANOPY-069)" to the 0.9.0 clause.

### MINOR 7: "The demo legs trained, with their metrics stream live, under three of the checks" (`:14006`)

**Evidence.** Only the separate probe pages recorded `metrics_live`, at 07:11–07:12. A grep of the evidence finds the flag only in the `ws_liveness_*` files and the wiring captures. The README says "The census pages themselves did not record the flag." E5 already says this correctly.

**Fix.** "The demo legs trained under three of the checks: the census, the full-history cadence and the allow arm. Their metrics stream was read live on a fresh page on each leg (07:11–07:12), not on those checks' pages."

### MINOR 8 (task 7): F-CANOPY-071 misstates both rule sources it rates on

**Claim and evidence.**
- **"Its manual rule files a finding only if a wrong sentence ships unfixed" (`:13835`).** Phase 13 contains no such rule.
  - The phrase comes from Phase 15's item 34, "If it ships unfixed, file it (Phase 13's manual rule)" (`:13339`), which is a sufficient condition.
  - The 2026-10-21 handoff's line 70 turned it into "only if".
  - Phase 13's actual manual rule is a rating rule: "Reached means the manual states, as the product's behaviour, the thing the finding measured to be otherwise" (`:12197`). Under it these sentences are reached.
- **"Plan §11 makes the code the truth, and a manual that differs from it is drift" (`:13868`).** This omits §11's decisive clause: "a *documentation* finding unless the code behaviour is itself wrong" (plan `:699-700`). F-CANOPY-070's "a behaviour the code itself gets wrong" depends on exactly that clause.

**Fix.**
- **"Phase 13's reading":** "Phase 13's manual sweep read § Status Indicators and § Update Intervals (`:155-176`) for F-CANOPY-049's reach and filed nothing on them. By its reach rule these sentences are reached here. Its five P1s were all code that was itself wrong, which plan §11 excepts from drift. This code is not wrong, so §11 rates it."
- **"The rule":** "Plan §11: "code is truth. A control that behaves differently from the manual is a *documentation* finding unless the code behaviour is itself wrong", drift being P2 unless it would mislead an operator into a destructive action. The cadence is canopy#731's self-clocked design, which the owner's contract leaves without a freshness guarantee during a run and which applied on these legs where the parent's bar applied nothing. The dot is coloured by latency by design."

### MINOR 9: F-CANOPY-019's P1 is carried without the manual check Phase 13 applied to every open finding (it passes)

Phase 13's item-26 sweep never saw this finding, because it had no header. The check passes: step 5 of "A wider dataset needs Start fresh" says "Confirm … starts on the staged dataset" (`docs/USER_MANUAL.md:235` at `afed03f0`), and the second arm breaks that.

**Fix.** Add to the E2 header: "Checked against canopy's manual as Phase 13 checked every open finding: Confirm "starts on the staged dataset" (`docs/USER_MANUAL.md:235` at `afed03f0`), which the second arm breaks, so the P1 stands on the manual."

### MINOR 10: items 27 and 28

**Item 27.** "A demo leg whose round trips are under 1 s still serves it, both commits being able to reach the paced bar there" (`:14179-14180`). The parent has no paced bar, and the click-through needs only `main` at `aeeaf29b` or later.
- Fix: "It needs no latency emulation: on a fast demo leg canopy `main`'s paced bar enables the switch, which is all the click-through needs; the leg serves `aeeaf29b` or later, as Phase 15 says."

**Item 28.** Phase 12's item 28 accepted "any leg serving the merged tree" (`:12102-12104`), so the census half was done on Phase 12's own terms.
- The new "same checks on the trio's canopy … or on a leg serving the 0.9.0 wheel and its dash 4.4.1" widens the venue without saying so.
- It duplicates item 35's dash 4.4.1 bullet.
- Dash 4.4.1 is the lock's version, not the wheel's: the wheel's floor `dash>=3.0.0` admits an inert dash 3.x.
- Item 28 asked for "the first applied answer". The routed failures bracket it between the re-issue (30.1–37.1 s) and the next tick (34.9–42.0 s); they do not measure it. Say so.

### MINOR 11: item 35

- Comparison legs of a pre-#731 tree (floor `dash>=3.0.0`) must run dash 4.x, per F-CANOPY-069 and Phase 14's "Every leg runs dash 4.x".
- The slow-page regime should say what a positive result does. Under Phase 12's rule (`:11892-11894`), a response evicted by the mechanism an entry describes reopens that entry: here, F-CANOPY-055.

### MINOR 12: F-CANOPY-070's first-harm P1 branch and item 36 work against each other

The first harm's "P1 on canopy's manual" rests on `:175`. Item 36 asks canopy to replace `:173-176` with the contract. Once that lands, the branch rests only on item 3, the owner's question.
- Fix: add to "What is owed": "Item 36's correction of `:173-176` removes the sentence the first harm's P1 branch rests on. Drive the bar harm (item 35) first, or rate it on the contract and item 3 afterwards."

### NITs

13. "+4 past line 500 (canopy#761, #762)" (`:13441`): only canopy#761 touched the manual.
14. "shipped in every release since 0.7.0": the same sentences are in v0.5.0 and v0.6.0.
15. The glob `2026-10-10_phase12_r*_*.py` matches 183 files; the 183rd is `…round1_claim_checks.py`. Use `r{1..10}_*`.
16. "Phase 12's control row" for F-058 is a sentence, not a row ("against 29 of 611 on `main` in Phase 11").
17. F-CANOPY-016 is a second entry for F-CANOPY-048's defect. Say the +1 to the total is a re-count, not a new defect.
18. Overlaps to cross-reference:
    - item 36 overlaps Phase 9's item 13 (the manual's `update_interval_ms: 2000`, now `:1494-1500`);
    - item 37 shares the restart dialog with item 27's restart-confirm click-through.
19. Item 36's "These shipped in canopy 0.9.0" is true of canopy#731's texts only. The manual's sentences predate 0.9.0.

## Task 7: ratings against `main`'s later rules

**The rule I apply.**
- Plan §6.3 sets the scale: P1 "breaks a documented behaviour", P2 "cosmetic or drift".
- canopy's manual counts as documentation (Phase 13 Summary, `:12119-12121`), and a finding is "reached" when the manual states what the finding measured otherwise (`:12197`).
- That reach is bounded by plan §11's exception: a manual-versus-code difference is drift unless the code behaviour is itself wrong. All five of Phase 13's P1s, and the F-CANOPY-056/-057 precedents, were wrong or missing code.
- Where only the source shows the harm, Phase 13's practice keeps "P2 pending a live drive", with the drive settling the rating "under the F-CANOPY-056 standard". Sources: Phase 13's Still owed on item 18 (`:12643-12645`) and its F-CANOPY-067 dissent (`:12447-12452`).

**F-CANOPY-070, first harm.** It stands as P2 pending a drive. Phase 13 does not make it P1 now: the harm's defining condition, a page where the parent's bar applied, was never observed. The measured hold came where the parent applied nothing, which is F-CANOPY-067's posture. Under the recorded dissent's F-CANOPY-056 standard it would be P1 now.

**F-CANOPY-071.** It survives as drift, but only through §11's exception, which its text omits (MINOR 8). Read literally, Phase 13's reach rule makes it P1 now.

**F-CANOPY-072 and -073.** "P2 pending a drive" is consistent with Phase 13's F-CANOPY-067 handling and with Phase 15's practice of filing a shipped, source-read defect (item 34). Both findings have shipped. Under the F-CANOPY-056 standard, -073 would be P1 now (its 16 s breach is arithmetic from the source); -072 stays P2 because whether its charts redraw is unknown.

**F-CANOPY-019.** P1 under Phase 13's check (MINOR 9).

**Counts under each reading.**

| Reading | Open P1 | Open P2 | Exit criterion waits on |
|---|---|---|---|
| As written | 5 | 14 | 5 P1s |
| Literal reach rule (F-CANOPY-071 → P1) | 6 | 13 | 6 P1s |
| Plus the F-CANOPY-056 standard (F-CANOPY-070 and -073 → P1) | 8 | 11 | 8 P1s |

## What I checked and found correct

- **Triage.** Re-ran on the frozen ledger: 86 / 64 / 1 / 2 / 19, no open P0, 5 open P1 (F-CANOPY-019, -064, -065, F-CASCOR-001, -002), 14 open P2. That is Phase 15's 80/63/14 plus 6, plus 1 fixed and plus 5 open. "Waits on five P1s" holds.
- **Injections.** 4 + 5 per leg in both JSON files.
  - Merge gaps 30.07–37.08 s; next tick 34.86–41.96 s; status bar 41.83 and 41.96 s; bounds 34.0, 36.4 and 30.0 s.
  - Parent gaps 0.91–40.47 s.
- **Item 24.** Ran the archived release trace on all eleven transcripts. The walk equals the selection: 617, 610, 713, 571, and 3 for each of the seven pacer transcripts. The self-test results reproduce exactly: 7/7 on three transcripts, (b) and (e) fail on the parent's demo leg, (a) and (c)–(e) fail on the pacer transcripts.
- **Census totals.** Re-ran on the five 2026-10-10 transcripts: 304/0/1, 303/0/0, 263/20/1 with 7 fires, 381/0, 356/1. Cycles and in-flight times match.
- **canopy at `afed03f0`.** Unchanged except where noted:
  - pacer `:526-597`, bound `:587-588`, `maxRtt` rising only on an ack `:585`;
  - disclosure comment `:504-506`; item 11's text at `:446`;
  - bar colouring `:7438`, `:7720-7728`; `suppress_cascade_tabs` `:2895-2902`;
  - `model-class-store` written on every successful selection (`:2954`, `:3642`);
  - the feeder's only Input `:4913`, with `prevent_initial_call=False`; the request and ack stores sit outside the tab container (`:2101-2108`);
  - WS append `:4945-4954`, `:8052-8054`; REST skip `:8114-8115`; `metrics_panel.py:751`, `:642`;
  - constants `:500-506`, `:522`, `:526`; manual `:39`, `:157-162`, `:175-176`, `:321`, `:1449`; CHANGELOG `:314-316`, `:332`;
  - no canopy doc states F-CANOPY-004's contract.
- **dash 4.2.0 renderer.**
  - `:3027` evicts a watched duplicate.
  - `:3113-3136` drops a group member whose only input was not updated.
  - Callbacks added through a layout chunk's inputs are not subject to `prevent_initial_call`, so the pacer joins the rebuild's group. F-CANOPY-073's mechanism holds.
- **canopy#760 to #763** touch none of these sites. The dash 4.0.0 floor doesn't change them.
- **F-CANOPY-069** doesn't affect the 2026-10-10 evidence: the legs ran dash 4.2.0 and no check exercised the colliding pairs.
- **E1.** canopy#658 = `9fbd697a` (F-048) and canopy#670 = `48074653` (F-054). M-METRICS-11/-12/-14/-15/-16/-18 PASS in Phase 7; M-METRICS-13 PASS in Phase 8.
- **E2.** Both arms of F-CANOPY-019 stand at `:6420-6428`, `:6599-6644`, `:6864`; the header is placed correctly.
- **Phase 12 quotes.** The quotes in "What this phase adds" are exact (`:11631-11632`, `:11652`, `:11880-11884`, `:11922-11926`, `:12097-12100`, `:11715`).
- **Items.** Items 27 and 28 "done in part" is defensible.
- **Inventory.**
  - 289 + 5 + 1 files plus the ledger; 38 evidence files; 25 briefs plus the PR body draft; 10 reports; 10 passes; 182 lane probes; 13 instruments; 4 review tools.
  - The provenance commits exist on `2a69b817`; relocator tally 121 = 60 / 41 / 20.
  - juniper-ml#2263 landed from turing.

## Housekeeping

**Scripts I wrote,** in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PB/`:
- `probe_fi_structure.py`
- `probe_fi_count.py`
- `probe_fi_next.py`
- `probe_fi_bounds.py`
- `probe_landing_census.py`
- `probe_run_trace.py`
- `probe_relocation_tally.py`
- one unsaved `python3 -I -c` one-liner that formatted the census-totals output from stdin (no git in it).

**Archived readers copied from `3050eaec`:** `e2e_finding_triage.py`, `2026-10-05_f058_census_v2_release_trace.py`, `2026-10-10_pacer_census_totals.py`, `2026-10-04_f058_census_v2_shim.py`. Exported transcripts are in `tx/`.

**Not checked:**
- Whether the trio's `:8051` has been restarted on 0.9.0: that would mean inspecting the live trio.
- The owner's 2026-10-23 ruling: no readable artifact records it.
- `JuniperCanopy1`'s dependency versions on 2026-10-10: I read today's dist-info. Only `version 0.6.0` is archived.
- dash 4.4.1's renderer: not installed here.

**Read outside the listed sources (read-only):** the installed dash 4.2.0 `dash_renderer.dev.js` and the dist-info names in `JuniperCanopy1`'s site-packages, plus `gh pr view 2263`.

**Commands the shell guard refused:**
1. `cd …/lane16PB && export TMPDIR=$PWD && python3 -I …`: TMPDIR set from a variable. Re-run with a literal path.
2. `sed -n "$(grep -n … | cut -d: -f1),+75p" dm_afed.py`: sed driven by a computed value. Split into a grep and a literal sed.
3. A `for t in …; do git -C … show "$t:docs/USER_MANUAL.md" …; done` loop: git inside a loop. Split into four plain `git show` commands.

---

## Lane 16P-C — records, consistency, conventions and hygiene

*agent `aa242bd5853a6851d` · round 1 · last-assistant-text (not resumed) · 16016 chars*

VERDICT: SOUND-WITH-FIXES

The port's records hold up byte for byte, and the figures that recur in Phase 16 agree with each other. One CI hygiene problem would block the PR, and several owed actions are not recorded. Where a fix changes a number, I say so in the finding, under the brief's rule.

## Findings

### BLOCKER

**B1. 70 restored probes fail the required G-PATH gate.**
- **What fails.** Seventy archived lane probes (`util/ad-hoc/2026-10-10_phase12_r{1..9}_*.py`) contain 77 lines that hard-code the owner's Linux home path. All 77 are path assignments, for example `W = "…/juniper-ml/.claude/worktrees/distributed-giggling-clarke"`. None of the 70 files is listed in `conf/home_path_literal_baseline.json`, and the checker treats an unlisted file as allowing none.
- **Evidence.**
  - I ran the freeze's own `util/home_path_literal_check.py` in file mode over the 214 changed files in its scope. It printed `summary: FAIL -- 70 of 214 files over their baseline (the named files; 77 literal lines)` and exited 1.
  - `ci.yml:162-167` runs that check over the whole scope inside the `Pre-commit (Python 3.1x)` job, which `ci.yml:119-121` names as a required context.
  - The `home-path-literal` pre-commit hook also covers `util/`.
  - The gate landed on 2026-10-20, ten days after these files were written.
- **Fix (the owner chooses, since D12 is the owner's decision):**
  - **(a) Baseline the 70 files.** This keeps them byte-identical, and it is how the gate already treats 54 archived Phase 10 and 11 probes, each at count 1. Run `python3 util/home_path_literal_check.py --update-baseline` after committing, ship `conf/home_path_literal_baseline.json` with the PR, and add a bullet to Phase 16's Instruments: "**G-PATH.** Seventy archived probes (rounds 1–9) hard-code this worktree's path, 77 lines; they predate the gate and land unchanged, so `conf/home_path_literal_baseline.json` lists them, as it lists Phases 10 and 11's probes."
  - **(b) Add a pragma**, `# home-path-literal: allow`, to each line.
  - **(c) Derive the paths from `$HOME`**, as D12 does.
  - (b) and (c) both break "restored unchanged".

### MAJOR

**M1. "Who, and from what" says "This phase's PR lands all of it unchanged, apart from the banners on the two handoffs." No banners were added.**
- **Evidence.**
  - Both 2026-10-10 handoffs are blob-identical to `1c38266a`.
  - `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` has no banner, and it reads as current:
    - Remaining 1 says to launch round 11.
    - Remaining 2, "Land the PR", says to create `refs/heads/docs/canopy-e2e-phase12` on GitHub. That is the head branch of juniper-ml#2263, merged 2026-10-19 (`gh pr view 2263`). The PR title it gives names F-CANOPY-069 to -072.
    - Its verification line still reads "85 / 57 / 1 / 2 / 25".
  - `HANDOFF_2026-10-10_canopy-phase12-round8-next.md` has only its own 2026-10-10 banner, which points to the round-11 handoff as its successor.
  - The local branch `docs/canopy-e2e-phase12` still exists at `1c38266a`.
- **Fix.**
  - Add this banner under the round-11 handoff's title: "> **SUPERSEDED 2026-10-23** by the ledger's Phase 16 (owner ruling 2026-10-23: ported onto `main` as Phase 16) and by `<the port's handoff>`. Do not launch round 11 (Phase 16's rounds replace it) and do not run "Land the PR": `docs/canopy-e2e-phase12` is juniper-ml#2263's head, merged 2026-10-19. This file's F-CANOPY-069 to -072 are F-CANOPY-070 to -073, and its items 27/28/29 are done/35/36 (Phase 16, "The local names, mapped")."
  - Append to the round-8 banner: "Both are superseded 2026-10-23 by the ledger's Phase 16."
  - Add to item 29: "the local branch `docs/canopy-e2e-phase12` (at `1c38266a`, the same commit as the provenance branch, and named like juniper-ml#2263's head)."
  - After merge, the memory index line "round 11 next" is stale and needs updating.

**M2. The port takes "Phase 16", but `main`'s current Lane A handoff still owes a Phase 16.**
- **Evidence.**
  - `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` says: "First record Phase 16 of `notes/…EVIDENCE.md`: item 34 (canopy#762) and item 20 (canopy#763, F-CANOPY-065)". Its verification line reads "80 / 63 / 1 / 2 / 14 until Phase 16".
  - The INDEX's P2 row names that file as "Lane A's current one", and nothing in the freeze changes it.
  - Phase 16 twice says "Phase 17 records that" (Matrix effect, and the five-P1 list), but no Phase 17 exists.
  - Result: after the merge, the next session would write a second `## Phase 16`, and its verification command would fail.
- **Fix.**
  - Add to Still owed: "**The phase `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` owes** (items 34 and 20, canopy#762 and #763) **is Phase 17**, this phase having taken 16 (owner ruling 2026-10-23); after this phase the triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14)."
  - Put a matching dated note on that handoff, or supersede it and update the INDEX row.

**M3. O18 is defined only in the ledger.**
- **Evidence.**
  - The ledger introduces "Owner questions (O18)" under F-CANOPY-070, and item 3 says "O18 asks this with F-CANOPY-070's ACCEPT".
  - The owner batch is defined in `HANDOFF_2026-10-03_canopy-consolidated.md` under "Owner batch (one message) — O1–O17". It is unchanged, and every later handoff carries "the owner batch O1–O17".
  - Precedent: O17 was added to that batch when Phase 11 introduced it ("O17 (added 2026-10-08, ledger Phase 11's …)").
- **Fix.** Extend that section to O1–O18 with: "O18 (added 2026-10-23, ledger Phase 16's F-CANOPY-070): after item 3's ruling on F-CANOPY-004's contract, ACCEPT canopy#731's failure hold as the design's price, or ask canopy for a faster recovery from a failed request." Record that in Still owed.

**M4. A restated range has the wrong lower bound (trivial, but by the rule it changes a number).**
- **Claim.** The Cost section says: "**Non-OK reply:** the merge waits 30–37 s".
- **Evidence.** The merge's non-OK gaps are 31.1, 31.7 and 34.1 s on the metrics store and 37.1 s on the status bar. In the evidence, `2026-10-10_failure_injection.json` holds 34.072 and 37.076.
- **Fix.** Change it to "31–37 s".

### MINOR

**m1. The relocation tally is presented as a fact about the references.**
- **Claim.** "Of 121 references, 60 are unchanged, 41 moved and 20 were read at another commit or in the renderer".
- **Evidence.** Nine of the 101 rows classed MOVED or UNCHANGED were also read at another commit: JSONL rows 80–83, 89–90 and 118–120. Row 121 is a citation made before canopy#731.
- **Fix.** "The relocator classed 60 UNCHANGED, 41 MOVED and 20 SKIPPED, and none TOUCHED. Its file attribution is heuristic: nine of the 101 it kept or moved were read at the parent or a tag, and were checked by hand."

**m2. The phase16-port README's list of "Known misattributions" is incomplete.** It also misses:
- rows 80–83: the parent's `:4761`, `:474`, `:2500` and `:4747-4750`, attributed to `metrics_panel.py` and read UNCHANGED;
- row 117: `:4761` at `4f69524b`, attributed to `CHANGELOG.md`;
- row 36: the manual's `:175`, attributed to `dashboard_manager.py`;
- row 43: the manual's `:157-162`, attributed to `DEMO_MODE_QUICK_START.md`;
- row 121: `canopy_constants.py:476-491`, F-CANOPY-067's Phase 10 citation, made before canopy#731;
- row 12: it records `rev` ":966", because the qualifier regex read "called at `:966`" as a revision.

None of these moves a line Phase 16 cites; the text cites each correctly.

**m3. canopy#762 is credited with moving the manual's lines.**
- **Claim.** "the manual's by +4 past line 500 (canopy#761, #762)".
- **Evidence.** `git show --stat 11e8de90` (canopy#762) touches no `docs/USER_MANUAL.md`. The manual's only hunk (`@@ -500 +500,5 @@`) is canopy#761's (`aeeaf29b`).
- **Fix.** "(canopy#761)".

**m4. The restored evidence README is now wrong about the ledger.**
- **Evidence.** `pacer-merged-live/README.md` says the files "are the ledger's Phase 12 evidence" and "The ledger files the merge's cost as F-CANOPY-069…070…071…072". At `3050eaec` this evidence is Phase 16, and F-CANOPY-069 is Phase 14's dash 3.x finding. `phase12_pr_body_draft.md` uses the same old numbers.
- **Fix.** Add a dated banner that points to Phase 16's mapping table.

**m5. Phase 16 has no "### What this phase cannot support" section.** Phases 13, 14 and 15 each have one, and §7 of the consensus procedure requires the record to say what the evidence cannot support. The limits are in Phase 16, but scattered.

**m6. Two statements about the predictions disagree.** "Who" says the evidence README "holds each run's predicted outcome, written before the run". Instruments says "except census run 1's". Fix: add "except census run 1's (Instruments)" to the first.

### NIT

- **Line length.** Seven added ledger lines exceed 512 characters.
  - The four new headers (F-CANOPY-070 to -073) follow the ledger's practice; 13 of `main`'s headers are over 512.
  - E1 (1034 characters) and E2 (877) put prose after the header's closing `**`, which no recent header does. E3's paragraph is 1129 characters.
  - Fix: break E1 and E2 after the closing `**`, and reflow E7's orphan line "run as well, so its store".
- **The probe glob.** `util/ad-hoc/2026-10-10_phase12_r*_*.py` matches 183 files, because it also matches `…_phase12_round1_claim_checks.py`. Use `…_phase12_r[0-9]*_*.py`.
- **Abbreviated or unnamed files.**
  - Write `reports/e2e-canopy-2026-09-02/pacer-live/README.md` in full instead of `…/pacer-live/README.md`.
  - E3 ("this entry's 2026-09-23 procedure") and line 217 should name `util/ad-hoc/2026-09-23_f055_f025_allow_arm_demo_drive.py`. F-CANOPY-025's entry holds no 2026-09-23 procedure.
- **The README's census command.** The archived file records repo-root paths, so the command form `../pacer-merged-live/f058-census-*.json` differs at byte 11. Run from the root as `reports/e2e-canopy-2026-09-02/pacer-merged-live/f058-census-*.json`, it reproduces the file exactly. The `.jsonl` also ends with a non-JSON `TOTAL` line.
- **E4's pairing.** E4 lists "36.9 s and 37.1 s … 41.8 s and 42.0 s". Read in order these pair wrongly: the abort went 36.853 → 41.961 s and the 500 went 37.076 → 41.828 s.
- **"Eight days before it was written".** From the first run (10-10, 11:01Z) to #2263's creation (10-19, 08:38Z) is 8 days 21.6 hours; by calendar date it is nine days.
- **"An open P1 until canopy#658 and a fix after it".** The header says FIXED by #658 and #670; reword to match.
- **The "<100ms latency" quote.** Line `:1449` reads "<100ms for metric updates", not "<100ms latency".
- **The mapping table's lead-in.** "this phase cites them by it" is ambiguous; the phase uses the ledger's numbering.
- **Merge vs v0.9.0.** `requirements.lock` (16 pins) and `juniper_canopy/__init__.py` also differ between the merge and `v0.9.0`. No dash pin moves, so the conclusion stands.
- **Item 29's other worktree.** `main`'s item 29 asks for the canopy worktree `…request-ack-pacer--20261008-1713--3029d07d` to be removed. It is already gone from disk and from `git worktree list`, but no record says so.

## What I checked and found correct

- **Landing.**
  - The 289 restored paths are the 291 changed paths between `2a69b817` and `1c38266a`, minus the ledger and HANDOFF_2026-10-08. All 289 have the same mode and blob at `3050eaec` as at `1c38266a`.
  - The four census instruments were unchanged on `main` between `2a69b817` and `f694a450`, and are identical between the freeze and `1c38266a`.
  - The 296 changed paths are exactly the 289, the ledger, five phase16-port files and the relocator. There are no deletions, no collisions with `main` and no case conflicts.
  - Leaving out HANDOFF_2026-10-08 is right: `main` keeps its own SUPERSEDED banner on that file.
- **Edits E1–E8.**
  - Placement: each new Status bullet comes first, ahead of the older ones. E2 sits at the end of segment 10's account, before "### F-CANOPY-005's trigger…". E8 sits under Phase 12's heading.
  - The triage parses F-CANOPY-016 as FIXED (the token at offset 18 of its last 170 characters, P1), F-CANOPY-019 as OPEN P1, and F-CANOPY-070 to -073 as OPEN P2.
  - Tables, the blockquote and lists in the changed regions are intact; the only structural problems in the whole file already exist on `main`.
- **Consistency.** Every figure that recurs in Phase 16, its Status bullets, the F-CANOPY-025 paragraph, the counts and the items agrees, apart from M4. The mapping table matches how the text uses each id and item, and every cross-referenced section exists, apart from Phase 17.
- **Conventions.**
  - The heading has the same form as Phases 12–15.
  - Every juniper-ml path cited exists at `3050eaec`, and every canopy commit resolves (`25c5c887^1` is `4f69524b`; `v0.9.0` is `bd001153`).
  - The triage on the frozen ledger prints 86 / 64 / 1 / 2 / 19, with open P1 5 and open P2 14.
  - The relocated line numbers in the text match the relocator's output, and the cited content is identical at both commits for all 55 `dashboard_manager.py` rows.
- **Records.**
  - The canopy diff re-created with the README's command is byte-identical (sha256 `2457ad56…`).
  - The relocator's `--self-test` passes 9 of 9, and re-running it reproduces the archived JSONL byte for byte (41 / 60 / 20 / 0).
  - The census totals re-run is byte-identical when run from the repo root.
  - `port_source_2026-10-10_text.md` is exactly lines 1–631 and 1286–1453 of `a0c731e2`'s Phase 12, plus the 74 lines its passes added before Phase 12.
  - The instruments' self-test passes 28 of 28.
- **Hygiene.**
  - gitleaks, run with the repo's config, found 0 secrets in all 296 paths; a planted test token showed the scan is live.
  - My regex scan found 0 tokens and 0 email addresses. It made four false matches in the canopy diff, all pytest decorators.
  - The CodeQL prescreen reports 0 predicted alerts in the 208 `.py` files; a planted test file drew 4, so it is working.
  - shellcheck passes all six `.bash` scripts. End-of-file, whitespace, AST and debug-statement checks are clean, and no symbol is lost from the four modified instruments.

## Housekeeping

- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PC/`: `check1_landing.py`, `check1_categories.py`, `check2_headers.py`, `check2_markdown.py`, `check3_figures.py`, `check3_census_windows.py`, `check4_linelen.py`, `check4_overlong_by_phase.py`, `check4_refs.py`, `check5_port_source.py`, `check5_reloc_rows.py`, `check5_reloc_content.py`, `check6_secrets.py`, `check6_email_context.py`, `check6_home_path.py`, `check6_basic_hooks.py`, `check6_md_links.py`, `check6_symbol_loss.py`, `extract_changed.py`, `run_prescreen.py`, `run_home_path_checker.py`, `show.py`.
- **Other files in that directory.** The other `.py` files there are copies of repo or canopy files, not scripts I wrote. `changed/` holds the 296 extracted files (blob-verified). `repro/`, `p16port/` and `selftest_run/` hold copies used for the re-runs. `gl_canary/`, `prescreen_canary/` and `mainfiles/` are empty.
- **Not checked.**
  - Measurement re-creation beyond the census totals and run 1 of the failure-injection evidence, including the release trace's `--self-test` (Lane A's entry point).
  - Canopy source claims beyond spot checks.
  - The trio's live state, since no services were allowed.
  - markdownlint, because `notes/`, `reports/` and `prompts/` are excluded from it.
- **Commands the shell guard refused**, each split into plain commands afterwards:
  - `export TMPDIR=…; git -C … log … > f; cat f`
  - a `for … sed -n "${r}p"` loop
  - `mapfile -t PYS < list && python3 … "${PYS[@]}"`
- **Process notes.**
  - Because the `export` was refused, I set `TMPDIR` inline for each Python run rather than exporting it per shell.
  - Early on I printed the freeze commit object to my own console. Its author lines carry an email address, which I have not reproduced here.

---
