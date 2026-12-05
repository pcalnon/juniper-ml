<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 4 — validator reports (verbatim)

Round 4 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 5996ef22 (round 3's pass applied to 3a929ce9), 2026-10-10. Two lanes, briefed on round 3's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R4{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round4_corrections.py.

## Lane 12-R4A (measurement re-creation, on round 3's corrections)

*agent `a28fed3413d4c6223` · round 1 · last-assistant-text (not resumed) · 11767 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 3's pass replays byte for byte, and every number, line, quote and count it added re-derives. My own reading of dash 4.2.0's renderer agrees with round 3: rebuilding the tab container does not recover the metrics lane, and a selection made during a fetch costs the full bound. I found four NITs. None changes a number, a disposition or an action, so by §4 this round alone does not require another.

Key: L = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `5996ef22`. R = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`. R1, R2 and R3 = `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round{1,2,3}.md`. P = `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`. js = dash 4.2.0 `dash_renderer.dev.js`. dm, mp, main and cc = canopy `dashboard_manager.py`, `metrics_panel.py`, `main.py` and `canopy_constants.py` at `25c5c887` unless another pin is given. My scratch directory S = `…/scratchpad/lane12R4A.B86lgL`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of `…round3_corrections.py` on `3a929ce9`'s two files | `--check`: "all 30 substitutions match once, in order". Applied: 28 in L, 2 in R. Both outputs match `5996ef22` (sha256 `7f0da3b1…`, `6626cc5a…`) | MATCH | `cmp`; a count of the pass's substitutions per file: {L: 28, R: 2} |
| Does rebuilding the tab container recover a lane whose request is unanswered and younger than the bound? | **No.** See the trace below this table. | MATCH | js lines as cited; dm:2105-2106, 2690, 4915, 588-590; mp:642, 751 |
| A selection during a fetch costs the full bound | The rebuilt feeder's initial call evicts the request in flight (js:3027), then is dropped (js:3113-3136). dm:494-498 says that path "costs at most one response". | MATCH | js; dm |
| Duplicate initial call dropped (js:2992-2996); one execution group per chunk (js:1707-1713); layout-chunk collection (js:6966-6995) | As cited | MATCH | js |
| Request/ack stores outside the tabs; display-mode and metrics stores inside; pacer `prevent_initial_call=True`, feeder `False`; type switch refused while training (main:4185-4190) | Tabs are at dm:2025-2032, and the metrics panel is tab 1 (dm:2716-2720). A same-type selection, including re-selecting the live model, returns at main:4180-4183, before the training check, and still rebuilds the tabs. | MATCH | dm; mp; main |
| Plan §6.3's wording | "P1 (breaks a documented behaviour) / P2 (cosmetic or drift)" | MATCH | P:359-360 |
| Manual `:175` and `:321` | `**Fast Updates** (1 second): Status indicators, training metrics` and `Store updated every second` | MATCH | `docs/USER_MANUAL.md` at `25c5c887` |
| The manual is unchanged by canopy#731, and 0.8.1 has the same text | `git diff --stat 4f69524b 25c5c887 -- docs/USER_MANUAL.md` prints nothing. v0.8.1 has the text at `:171` and `:276`. | MATCH | canopy object store |
| The poll Intervals are 1 s "on both commits" (`:370`, `:412`) | 1000 ms on both commits. On `4f69524b`, though, the metrics Interval is at `:410`, not `:412`. | MATCH (value), NIT 3 (line) | cc at both pins |
| F-056 and F-057 were rated P1 on the manual; item 26 "already counts" it; F-065 and F-068 rated conditionally; disclosure `:504-506`; `[Unreleased]` CHANGELOG entry; no ruling makes the manual's cadence "nominal" | All as stated | MATCH | L:9086-9089, :9141-9144, :11278, :10126, :10756; dm:504-506; canopy `CHANGELOG.md` :10 and :255-258; `grep -i nominal L` |
| Parent's guarded metrics lane fails "about 30–35 s into a request" | The watchdog runs on the 5 s slow lane (cc :371). It starts its clock at the first sample that finds the lane disabled and fires at the first sample at least 30000 ms later (cc :425). That is 30–35 s into a request, sooner if the clock was already running. | MATCH | `4f69524b` dm:2533-2561 |
| F-055's census on `:8053`, 0 of 118; "on this leg" | Census JSON: base `:8053`, 118 watched, 0 executed, read at 11:32:10Z. Injection run 1 put the parent on `:8053` (11:35:54–11:45:50Z), and it holds both status-bar injections. Same leg. | MATCH | both JSONs; R's timeline :104-111 |
| Item 24's self-test results | Both 2026-10-05 runs and the control pass 7/7 (exit 0). Parent demo leg: (b) and (e) cannot run, the other five pass, FAIL (exit 1). All seven pacer transcripts: (a) reads False (no late release), (c)–(e) cannot run, (b), (f) and (g) pass, FAIL (exit 1). | MATCH | `--self-test` on all 11 transcripts |
| Item 4's loads | Trio pair: one invocation, 07:01:53–07:08:41, load 4.68 before and 5.43 after, nothing between the legs. Demo pair: 2.53→5.36 against 5.25→5.00. | MATCH | the three cadence logs |
| canopy#613's cost and F-055's first fix "replaced lanes that applied nothing" | Before #613: "52 pre-control… none applied". Before F-055's first fix: "on this page, it never updated". | MATCH | L:6976, L:8908-8909 |
| "~5 s" applied cadence on the trio's page | 150.8 s / 31 executed = 4.86 s | MATCH | merge F-055 census JSON |
| Counts | 80 / 56 / 1 / 2 / 21; 5 open P1; 16 open P2; F-CANOPY-069 OPEN P1. Conditional counts 4/17 and 3/18 are arithmetically right. (Interpretive note: a "promise" ruling would also file item 29's ~5 s shortfall, which the conditional counts do not carry.) | MATCH | `e2e_finding_triage.py --note S/after/…` |
| The 16 round-3 probes are the lanes' own files, and the 10 CodeQL alerts | Archiver `--round 3`, run in S, writes 16 files. Prescreen on the verbatim copies: "10 predicted alert(s) in 16 file(s)", all open-not-closed. `--round r3`: "10 edits in 10 files". 16 of 16 byte-identical to the committed probes. | MATCH | `S/bin/rebuild_r3.py` |
| The CodeQL edits leave what each probe computes unchanged | Each edit only wraps `json.load(open(x))` in a `with` block. All 10 verbatim/fixed pairs, run on the evidence files, give identical stdout, stderr and exit. | MATCH | `S/bin/pair_run.py` |
| Nothing was left out of the archive | Every other `.py` in both lanes' scratch is a byte copy of a repo or canopy blob, or a pre-edit copy of a round-2 probe. R3B's six `bin/` copies equal the `3a929ce9` blobs. Round 2's 17 probes also still rebuild identically. | MATCH | `S/bin/unarchived.py`; `S/bin/r3b_copies.py`; `S/bin/rebuild_r2.py` |
| Prescreen on every changed `.py` | "0 predicted alert(s) in 90 file(s)" (copies taken at `5996ef22`) | MATCH | `git diff --name-only 2a69b817 5996ef22` |
| Round 3's record against R3 | Verdicts, the two MAJORs, attributions, slips (R3B: no TMPDIR; R3A: none), the two fixes taken in another form, the refutation of R3B's finding 2 (its own "no_update followed by the feeder's ack"), 16 files, 10 alerts, 28+2 substitutions all match. Each report's length equals its declared length (11603 and 12092 chars). | MATCH (NIT 4) | R3 |
| Corrections to round 1's record | B2-8 reads "every released canopy" (R1:418). "2.4 s later": A2 and B2 (R1:137, :434). "7–41 s": A2, A3 and B1 (R1:138, :200, :308). | MATCH | R1 |
| Corrections to round 2's record | R2A mutated transcripts (R2:34); R2B finding 5 (R2:168); R2A finding 7 (R2:71) | MATCH (NIT 2) | R2 |
| The revert is complete | No recovery claim survives outside the record | MATCH | grep L and R |

**How the rebuild fails, read from the source.**

1. Any successful model selection writes `model-class-store` (dm:3638-3640). The renderer requests the dependents of every prop in a response, whether or not it changed (js:2511), so `suppress_cascade_tabs` rebuilds the tab container.
2. The rebuilt chunk brings in two callbacks:
   - the feeder, found by its output (mp:751 is inside the chunk; js:6976-6978);
   - the pacer, found by its input (mp:642 is inside, its output is outside). This path never checks `prevent_initial_call` (js:6986-6994).
3. Both callbacks share one execution group (js:1710-1713).
4. The feeder waits for the pacer, because the pacer is pending and outputs the feeder's only input (js:1633-1665, js:3827).
5. The pacer returns `no_update` (dm:588-590). The renderer records that as a result with nothing in it, `{"metrics-store-request": {}}` (js:651-666, js:1270), and stores it with `allProps = [request.data]` and `updatedProps = []` (js:2589-2602).
6. That stored record survives while the group still has a pending callback (js:3198-3219). So when the feeder becomes ready, the pruning drops its initial call (js:3113-3136).
7. Nothing else writes the pacer's inputs: only mp:1354 writes the display-mode store, and that callback has `prevent_initial_call=True`.

**FINDINGS**

1. **NIT. A missed instance of a correction round 3 accepted.**
   - Text, L:11557-11558: "though on these pages its bar applied nothing anyway (F-CANOPY-055's census)".
   - Round 3 corrected the same overstatement in F-069's bullet (L:11583-11584) and lists it as changed. This instance in the cost section was missed. The injector records no apply on its pages.
   - Fix: "though on this leg its bar applied nothing (F-CANOPY-055's census on `:8053`)".
   - Changes a number, disposition or action: no.
2. **NIT. "The last two" points at the wrong items.**
   - Text, L:11874: "…and three items it mis-stated (Lane 12-R2B). The last two were left out of this record until round 3".
   - "The last two" reads as the round-1-record items listed just before it. Those were already in the record at `3a929ce9`. The two items round 3 added are R2B finding 5 ("as they apply to it") and R2A finding 7 (3.1–3.9 s).
   - Fix: name those two.
   - Changes a number, disposition or action: no.
3. **NIT. A line reference that holds on one commit only.**
   - Text, L:11597: "the poll Intervals, which are 1 s on both commits (`canopy_constants.py:370`, `:412`)".
   - At `4f69524b`, `:412` is a comment; `METRICS_STORE_POLL_INTERVAL_MS` is at `:410`.
   - Fix: pin the lines to `25c5c887`, or add ":410 at `4f69524b`".
   - Changes a number, disposition or action: no.
4. **NIT. One round-2 lane cited no renderer line.**
   - Text, L:11944-11945: "Round 2's lanes read the path the same way, citing only the renderer's collection of the feeder by its output (`:6967-6981`…)".
   - Only R2B cited js:6967-6981 (R2:127). R2A cited canopy's comment and lines only (R2:61). The record follows R3A's report, but R3A's report is wrong here about round 2.
   - Fix: say which lane cited what.
   - Changes a number, disposition or action: no.

**WHAT YOU COULD NOT CHECK**

- Nothing was driven. The model-selection result and the during-fetch limit rest on dash 4.2.0's source and canopy at `25c5c887`. Nothing was read on dash 4.4.1.
- Whether the lanes' scratch files are the files they ran (modification times 09:57–10:21).
- Whether R3 holds the agents' actual final messages; only their declared lengths match.
- The orchestrator's "re-derived before applying" as a process. I could check only that the lines and figures it lists are right.
- R3B's claim that none of its scripts wrote temporary files.
- The prescreen is a predictor, not CodeQL, and I did not run its `--known-answer`.
- I did not replay round 1's or round 2's pass.

**SECRETS/PII:** No slips. I printed, requested or sent no environment variables, tokens, credentials or e-mail fields, and did not fetch PyPI or call any GitHub API. Git ran only as `show <rev>:<path>`, `diff --stat`, `diff <a> <b> -- <paths>`, `diff --name-only`, `log --format='%h %s'`, `status`, `rev-parse`, `ls-tree` and `grep <rev>`. Canopy was read only from its object store, the renderer read-only, and the primary juniper-ml checkout never touched. `TMPDIR` was exported to S in every shell and passed to every subprocess, and every run used `-B`. **Changed:** nothing in any repo; the worktree's `git status` is unchanged, and `find -newer` finds no new file in it.

---

## Lane 12-R4B (analysis review, adversarial, on round 3's corrections)

*agent `a792fde7d479e4a35` · round 1 · last-assistant-text (not resumed) · 13180 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 3's pass replays byte for byte, and its central reversal survives my own reading of the source: a model selection does not recover the lane. Two MAJORs remain. The first is F-CANOPY-069's conditional rating, which rests on a false analogy and produces counts that belong to neither branch. The second is that canopy#731 ships text that the new limit contradicts, and nothing owes its resolution. There is one MINOR, on the limit's reach and effect, and five NITs. L is the ledger at `5996ef22`, dm is canopy `src/frontend/dashboard_manager.py` and mp is `src/frontend/components/metrics_panel.py` (both at `25c5c887` unless pinned), and js is dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Pass replays on `3a929ce9`; "28 substitutions in the ledger and 2 in the evidence README" | 30 substitutions (28 in the ledger, 2 in the README); both outputs identical to `5996ef22` | MATCH | `--check`, then the pass applied in scratch; `filecmp` |
| 80 / 56 / 1 / 2 / 21; 5 open P1 and 16 open P2; F-069 counted like F-065 | Same. F-069 counts as P1 because the triage reads the first P-token. Round 2 gave 4 and 17 | MATCH | `e2e_finding_triage.py` on both ledgers |
| The rebuild requests the feeder (by its output) and the pacer (by its input, with no `prevent_initial_call` check) in one execution group | Same | MATCH | js `:6967-6996`, `:1707-1713`; dm `:2680-2690`, `:4908-4915`, `:2105-2106`; mp `:642`, `:751` |
| While the pacer answers `no_update`, the feeder's initial call is dropped | The clientside `no_update` is stored as `{id:{}}`, so `updatedProps` is empty and `allProps` holds the request. Step 5 then drops the feeder once it is ready | MATCH | js `:650-666`, `:1250-1273`, `:2586-2602`, `:3113-3143` |
| "only the bound or a reload recovers it" | Nothing else writes the request store, the ack store or the Interval. Nothing writes the display-mode control. A re-selection or a second selection behaves the same; a selection after the bound recovers no sooner than the next tick | MATCH | `git grep` at `25c5c887`; mp `:1352-1362` |
| A selection during a fetch evicts the request in flight and leaves the lane to wait out the bound | Evicted at `:3027`, and its response is discarded at `:2697-2704`. The wait is the bound less the evicted request's age, so "a full bound" is approximate | MATCH | js |
| "the model switch refused during training (`main.py:4185-4190`)" | True only for a change of backend type; a same-type selection returns earlier, at `:4180-4183` | MISMATCH | Finding 3 |
| "A model selection … rebuilds"; "does not help it" | Only a successful selection rebuilds, and the rebuild empties the metrics store | MISMATCH | Finding 3 |
| canopy's own text on the rebuild path | Said at `:494-498`, and also at `:4895-4898` and in the shipping CHANGELOG at `:225-227` | MATCH, but incomplete | Finding 2 |
| The parent's guarded lane fails "about 30–35 s into a request (sooner by F-CANOPY-068's early clock)" | The watchdog fires 30–35 s after a request that started with its clock clear. The evicting re-request came 2.3–2.4 s after each fire in run 2 | MATCH (about) | `4f69524b` dm `:2533-2561`; constants `:371`, `:425`; L:11548-11549 |
| "about as bad as the parent", on both lanes | Above the bound, both lanes fail on both commits. At the merge's 30 s floor there is a ~30–37 s band where the parent can still apply | MATCH | same |
| Manual `:175` and `:321`; unchanged by #731; the same text in 0.8.1 | The file is identical at `4f69524b` and `25c5c887`; in 0.8.1 the lines are `:171` and `:276` | MATCH | `git show` |
| The poll Intervals are "1 s on both commits (`:370`, `:412`)" | The values are right, but the parent's line is `:410`, not `:412` | MISMATCH (ref) | Finding 8 |
| F-056 and F-057 were rated P1 on the manual | Yes | MATCH | L:9086-9089, :9141-9146 |
| "as it rates F-CANOPY-065 and -068" | Those two wait on whether a CHANGELOG or design plan counts as documented. The manual's standing needs no ruling | MISMATCH | Finding 1 |
| "a cadence no commit here applies on the trio's page (~5 s)" | No commit applies 1 s there. The ~5 s is the merge's; the parent's bar applied nothing | MATCH | L:11300-11301 |
| Item 24: the seven pacer transcripts FAIL; (b), (f) and (g) pass; the parent demo leg cannot build (b) or (e) | Same on all 11 transcripts, including 7 of 7 on both 10-05 runs and the control | MATCH | `--self-test` run on each |
| "those fixes replaced lanes that applied nothing" | True only on the pages measured | MISMATCH | Finding 5 |
| 16 probes; 10 predicted CodeQL alerts | 10 on the lanes' copies, 0 on the archived ones | MATCH | prescreen |
| Round 1's record: B2-8 quote; "2.4 s later"; "7–41 s" attributions | Same | MATCH | round-1 reports :137-138, :200, :308, :418, :434 |
| "The last two were left out…" | Points at the wrong two items | MISMATCH | Finding 4 |
| "Two fixes were taken in another form" | There is a third | MISMATCH | Finding 6 |

**FINDINGS**

1. **MAJOR. F-069's conditional rating rests on a false analogy, and the counts it produces match neither branch.**
   - **Text:**
     - "the ledger rates an open documentation question conditionally, as it rates F-CANOPY-065 and -068" (L:11599-11600; again at L:11903-11904).
     - "F-CANOPY-069 only if canopy's manual promises its 1 s update cadence; with one of them P2, 4 open P1 and 17 open P2" (L:11962-11964).
     - Item 29: "unless the owner rules them a promise, which makes F-CANOPY-069 P1 and that shortfall a finding to file" (L:12060-12061).
   - **Why the analogy fails:**
     - F-065's and F-068's conditions are about the standing of a CHANGELOG or a design plan (headers at L:10126 and L:10756).
     - The manual's standing needs no ruling. Item 26 says so (L:11277-11278), and so do "every open finding against canopy's manual first, which needs no ruling" (L:11246) and "may make it P1 without any ruling" (L:11116).
     - The ledger has always read the manual itself. F-056 and F-057 were rated P1 that way, and item 15 asked the owner only to confirm those ratings (L:9822-9824).
     - `:321` reads "Store updated every second". That describes the store, not an Interval.
   - **Why the counts are wrong:**
     - The triage counts F-069 as P1. That is the branch in which item 29 files the steady-state shortfall.
     - No count includes that finding. So "21 open, 5 P1" is the count under neither reading: the promise reading gives 22 open, and the Interval reading gives 4 P1 and 17 P2.
   - **Fix:**
     - Read the manual under item 26, as F-056 and F-057 were read. On that reading `:321` makes F-069 P1, and the shortfall (the merge's ~5 s on the trio's page) is filed now. That gives 22 open, and 6 open P1 if the shortfall rates P1. Item 15 then asks the owner to confirm or downgrade.
     - If the owner's question is kept instead, drop the F-065/-068 analogy, file the shortfall under the same condition, and give the count rows with it included.
   - **Changes a number, disposition or action:** yes.

2. **MAJOR. canopy ships text that the new limit contradicts, and nothing owes its resolution.**
   - **Text:** "where canopy#731's comment says that path costs at most one response (`dashboard_manager.py:494-498`…)" (F-058's Status, L:9166-9170; item 28, L:12046-12048).
   - **Evidence:**
     - The same claim appears in dm `:4895-4898`.
     - It also appears in the `[Unreleased]` CHANGELOG entry at `CHANGELOG.md:225-227`, which ships with the next release: "each costing at most one response with no chain: the renderer's initial call after a live/one-shot model switch…".
     - Lane 12-R3B's finding 2 cited CHANGELOG `:226`. The pass widened the ledger's own wording and dropped that pointer without saying why.
     - Item 29 owes this same entry's "~5–10 s" a correction "Before the next canopy release" (L:12052-12056). Item 28 has no deadline.
   - **Fix:**
     - Drive item 28's model-selection regime before the release that ships canopy#731 (item 27).
     - If the drive confirms the source reading, owe in item 29 the correction of `CHANGELOG.md:225-227`, `:494-498` and `:4895-4898`: the trigger is any successful selection, and the cost is the rest of the bound with an emptied view, not one response.
   - **Changes a number, disposition or action:** yes (an owed action).

3. **MINOR. The model-selection limit reaches further and does more than the text says.**
   - **Text:**
     - "the model switch refused during training (`main.py:4185-4190`)" (L:11936).
     - "A model selection, live/one-shot or a re-selection of the live model, rebuilds" (L:11565).
     - "does not help it" (L:11324; README:264).
     - "so the lane waits out the bound" (L:9166-9170).
   - **Evidence:**
     - (a) **It reaches training pages.** A selection that keeps the backend type, including the re-selection the text names, returns `swapped=False` at `main.py:4180-4183`, before the training check. The Select buttons are disabled only for incompatible models (dm `:3933-3935`, `:4001`). So the stall can happen mid-training, which is where F-058's loss can show.
     - (b) **Only a successful selection rebuilds.** A failed one returns four `no_update`s (dm `:3638-3644`).
     - (c) **The view goes empty, not stale.** The rebuild re-creates `metrics-panel-metrics-store` with `data=[]` (mp `:751`, via dm `:2715-2720`). `update_metrics_display` (`prevent_initial_call=False`, mp `:958-981`) renders from it. With the feeder's initial call dropped, the Training Metrics view stays empty until the bound.
   - **Fix:**
     - Say "a successful selection; one that changes the backend type is refused during training, and a same-backend one is accepted (`:4180-4183`)".
     - Replace "does not help it" with "empties the Training Metrics view until the bound".
     - Add training pages to item 28's regime.
   - **Changes a number, disposition or action:** no (a limit's and a regime's scope).

4. **NIT. "The last two were left out of this record until round 3" (L:11874) points at the wrong items.**
   - **Evidence:** The two items listed last were already in `3a929ce9`'s record. The two that round 3 added (Lane 12-R2B's finding 5 and Lane 12-R2A's finding 7) sit mid-list.
   - **Fix:** Name the two added items.
   - **Changes a number, disposition or action:** no.

5. **NIT. "where those fixes replaced lanes that applied nothing" (L:11604) is too broad.**
   - **Evidence:** It holds only on the pages those costs were measured on. On Phase 9's demo parent leg the old bar applied (L:8918, :8921), as L:11558-11559 itself says.
   - **Fix:** Qualify it to the pages measured.
   - **Changes a number, disposition or action:** no.

6. **NIT. The record understates how the manual's correction was taken.**
   - **Text:** "Item 29 now owes the manual's correction" (L:11906-11907); "Two fixes were taken in another form" (L:11922).
   - **Evidence:** Item 29 owes the correction only "unless the owner rules them a promise". Lane 12-R3B's finding 1 owed it unconditionally. That is a third fix taken in another form, and it is not listed.
   - **Fix:** List it.
   - **Changes a number, disposition or action:** no.

7. **NIT. The Summary's "Not verified live … (item 28)" list (L:11333-11338) is incomplete.**
   - **Evidence:** It omits the model-selection regime that round 3 added to item 28 and to F-058's Status.
   - **Fix:** Add it.
   - **Changes a number, disposition or action:** no.

8. **NIT. "1 s on both commits (`canopy_constants.py:370`, `:412`)" (L:11597) has a wrong reference.**
   - **Evidence:** `:412` is the line at `25c5c887`. At `4f69524b` the metrics constant is at `:410`.
   - **Fix:** Pin the commit or give both lines.
   - **Changes a number, disposition or action:** no.

**WHAT YOU COULD NOT CHECK**
- Any drive, which the brief forbids. Every model-selection conclusion, mine included, comes from dash 4.2.0's renderer and canopy's source only.
- dash 4.4.1, which canopy's lock ships. It is not installed on this host, so I could not see whether its prune (`:3113-3136`) and layout collection (`:6966-6995`) are the same.
- How finding 3(c) plays out during training with a live WS stream. The WS appender writes into the emptied store, and the poll is skipped while the stream is live.
- Whether the 16 archived probes are byte-identical to what the lanes ran. I compared prescreen counts on their scratch copies, not the bytes.

**SECRETS/PII:** One slip: two read-only git commands against canopy's object store ran without `export TMPDIR` (a `rev-parse --verify` and one `git grep <rev>`). Neither writes temporary files. Otherwise:
- I printed, requested or sent no environment variables, tokens, credentials or email fields, and did not fetch PyPI or call the GitHub API.
- Git was used only as `log --format='%h %s'`, `diff --stat`, `diff <a> <b> -- <path>`, `show <rev>:<path>`, `ls-tree`, `rev-parse --verify` and `grep <rev>`. Canopy was read only from its object store.
- All writes went under `/tmp/tmp.ejIeInSlRr`, and I read the lanes' scratch directories without changing them.
- **Changed:** nothing in any repo.

---
