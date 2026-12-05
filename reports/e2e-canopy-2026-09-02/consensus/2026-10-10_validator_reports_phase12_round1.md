<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 1 — validator reports (verbatim)

Round 1 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 9d514232, 2026-10-10. Five lanes, each from its own brief in reports/e2e-canopy-2026-09-02/drafts/lane12{A1,A2,A3,B1,B2}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round1_corrections.py.

## Lane 12-A1 (measurement re-creation, source-first)

*agent `afa220fa76cdd16fe` · round 1 · last-assistant-text (not resumed) · 11211 chars*

**VERDICT: SOUND-WITH-FIXES.** Every number, pin, date, status and line reference in the brief's eight claims re-derives. Three statements are false as written: one universal phrase search, one PR attribution and one renderer citation. None of them changes a number, disposition or action.

Documents referenced: the ledger, `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `9d514232` (cited below as `…E2E-VALIDATION-EVIDENCE.md`), and the evidence README, `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` (cited as `pacer-merged-live/README.md`). Canopy files were read as `git show <pin>:<path>`.

**TABLE**

| # | Claim | Re-derived | Result | Evidence |
|---|---|---|---|---|
| 1a | `_setup_poll_pacers`, two pacers, inputs and State | `dashboard_manager.py@25c5c887:2657-2701`. Metrics pacer Inputs are the lane's `n_intervals` and `metrics-panel-display-mode-store.data`; status-bar pacer Input is the lane's `n_intervals`. Request and ack stores are State. Lanes come from `lane_of = dict(_PACED_POLLS)` (:2678). | MATCH | read at the pin |
| 1b | Feeders: only Input is the request store, ack on every path, no `running=` | `:4268`/`:4911` are the only Inputs. `except Exception` paths still return the ack (`:4288-4291`, `:4930-4933`). No `running=` in either decorator. `git grep -E '\brunning='` over non-test `src` finds comments only. | MATCH | |
| 1c | `poll_pacer_js` :526-597; stale bound; `Math.max` only; `performance.now()` | `:587` is `Math.min(120000, Math.max(30000, 3*maxRtt))`, with `POLL_PACER_STALE_MS=30000` at `canopy_constants.py:433`. `maxRtt` is written only at `:585`, by `Math.max` (initialised at :577). `performance.now()` at :573, with a `Date.now()` fallback. | MATCH | |
| 1d | `_PACED_POLLS` :520-523; cost comment :464-506 | Both as stated; the one disclosed cost is at :504-506. The census counts from it at `test_poller_budget.py:110`. | MATCH | |
| 1e | Gate is the only writer of `metrics-store-interval.disabled` | `git grep 'metrics-store-interval\|_METRICS_STORE_INTERVAL' 25c5c887 -- src ':!src/tests'` finds one Output: the gate (`:2637`, via `_GATED_POLL_INTERVALS` :610). No JS asset references the interval. The served `:8052` capture has 1 writer and 0 `running`; the `:8053` capture has 2 writers and 1 `running`. | MATCH | |
| 1f | `METRICS_STORE_STRAND_TIMEOUT_MS` gone | Defined at `4f69524b` `canopy_constants.py:425`, absent as a definition at `25c5c887`. It is still named in a comment at `:416`. | MATCH (as a constant) | |
| 2a | Squash merge `25c5c887` at 02:27:27Z, first parent `4f69524b` (#734) | `gh api pulls/731` gives `merged_at` 2026-10-09T02:27:27Z and `merge_commit_sha` `25c5c887…`. `git log` shows one parent, `4f69524b` (#734). | MATCH | |
| 2b | Five signed commits, then three merges | GraphQL `signature.isValid` is true for all 8. The 8-char prefixes match the full oids. Head ref is `fix/f055-f058-f068-request-ack-pacer`. | MATCH | |
| 2c | The merges brought canopy#730, #732, #733, #734 | `7aed1f2b`'s parent is `be9085e7`, which is canopy#730, so #730 is the branch's base. The merges' second parents are `394bb6f7` (#732), `85900074` (#733) and `4f69524b` (#734). | **MISMATCH** | F2 |
| 2d | `diff 65ead946 25c5c887` over the ten files | Touches `CHANGELOG.md` (+111, pure additions) and `dashboard_manager.py` (+21 −3). The hunks are #733's preview and #732's version line and `Unknown` status. Attribution confirmed with `diff be9085e7 394bb6f7` and `diff 394bb6f7 85900074`. `Unknown` sits in `_build_unified_status_bar_content`, which the handler calls at :7486. | MATCH | |
| 2e | Pacer unchanged since `2689a207` | `canopy_constants.py` shows no diff. `dashboard_manager.py` changed only in commit 5's `lane_of` wiring plus the #732/#733 hunks. sha256 of `poll_pacer_js(…, 30000)` at `25c5c887` gives `f7849b5e…` and `4f7651cb…`, the same `function_name`s served on the `2689a207` leg and on `:8052`. | MATCH | |
| 2f | CI on `13834945`; review thread | 31 check runs under both `filter=latest` and `filter=all`: 25 success, 5 neutral (Cursor automations), 1 skipped (Publish manifest), no failure. One review thread, CodeQL's "Unused global variable" on `_PACED_POLLS` (:520), resolved. | MATCH | |
| 3a | "the harmless window" and "Self-healing, bounded to one cycle" occur nowhere | 0 hits in both files, using a whitespace- and comment-normalised, case-insensitive search. The search finds both phrases in the parent's file (`4f69524b` :473, :4749), so it can return a hit. | MATCH | |
| 3b | "the apply clamp alone" occurs nowhere | 1 hit: `test_poll_gating.py@25c5c887:254-256`, inside the docstring's retraction. The parent's assertion was at `:313`. | **MISMATCH** | F1 |
| 3c | `:228-230` assert, `:2645` note, `CHANGELOG.md:244-252` | All as stated. The `[0.8.0]` text being corrected is at `:1522-1525`. Phase 11's other listed texts ("continuously ``True``", the watchdog comment, the old `canopy_constants.py:412-424` block) are absent at the merge. | MATCH | |
| 4 | Where dash 4.2.0 releases a `running=` guard | `completeJob` :925-937 releases at :931-932 and is called at :966, :970, :979, :983. `handleError` (:987-998) never calls it, and `executeCallback`'s error path (:1363-1449) releases nothing. A whole-bundle grep finds `runningOff` only at :815/:820/:931-932 (HTTP path) and :1016/:1026/:1038-1039/:1113-1114 (`_handleWebsocketCallback`). The other `sideUpdate` dispatches are running-on (:819, :1025), progress (:935, :958, :1303) and server set_props (:955, :1073). Canopy sets no `websocket_callbacks`/`websocket=True` at either pin, and no captured callback has a websocket flag. | MATCH with the brief. The ledger's citation is a **MISMATCH** | F3 |
| 5 | Watchdog logic and the 10–15 s inference | `4f69524b` `dashboard_manager.py:2533-2561`: the clock resets on `!disabled \|\| applyInFlight`, starts at the first disabled sample, and fires once `now−since ≥ 30000`. Samples are 5000 ms apart. A fire 20.5 s after the abort therefore came from a clock started 9.5–14.5 s before it (at regular sampling); the ledger says "about 10–15 s". | MATCH (approx.) | |
| 6 | Full-history expectation and gate | `canopy_constants.py:500-506` ("roughly every 5-10 s … Not measured"); `CHANGELOG.md:243`; modulus 5 at :506. The gate at dm:8113 skips when `full_fetch && trigger.startswith(lane) && n && n%5`. The trigger map is dm:8059-8064: tick/stale go to the interval, extra to the mode store. | MATCH | |
| 7 | Release state | GitHub latest is v0.8.1, published 2026-09-18T00:38Z, and the newest tag is v0.8.1. PyPI `info.version` is 0.8.1, uploaded 2026-09-18T08:48Z. The v0.8.1 tag still has the watchdog (:2523) and the guard (:4376). | MATCH | |
| 8 | `:446` wording | "the lowest-priority callbacks" | MATCH | |
| extra | Lockfile, Playwright, captures, current `main` | `requirements.lock:32` pins `dash==4.4.1`. Playwright is 1.59.0. Captures are 180 → 181 callbacks, −3/+4 exactly as stated, and `2689a207` → merge is +2, both #733's. canopy `main` is still `25c5c887`. | MATCH | |

**FINDINGS**

1. **MINOR.** `…E2E-VALIDATION-EVIDENCE.md:11336-11338` says "the apply clamp alone" occurs "nowhere in `dashboard_manager.py` or `test_poll_gating.py`".
   - Evidence: `test_poll_gating.py@25c5c887:254-256` reads "(An earlier docstring here said it shared ``disabled`` with the apply clamp alone. It also shared it with the gate's tab Input and with the strand watchdog.)"
   - The correction itself is real; only the "occurs nowhere" claim is false.
   - Fix: "…no longer asserted: the first two occur nowhere, and 'the apply clamp alone' survives only in `test_poll_gating.py:254-256`'s retraction of it."
   - Changes a number/disposition/action: no.
2. **MINOR.** `…E2E-VALIDATION-EVIDENCE.md:11319-11320` says the three merges "brought in canopy#730, #732, #733 and #734".
   - Evidence: canopy#730 (`be9085e7`) is the parent of the PR's first commit `7aed1f2b`. The merges brought #732 (`394bb6f7`), #733 (`85900074`) and #734 (`4f69524b`).
   - Fix: "…which brought in canopy#732, #733 and #734 (canopy#730 was the branch's base)."
   - Changes a number/disposition/action: no.
3. **MINOR.** `…E2E-VALIDATION-EVIDENCE.md:11438-11440` says "releases a `running=` guard only from `completeJob()` (`dash_renderer.dev.js:931`, `:1038`, `:1113`), which a rejected `fetch` never reaches".
   - Evidence: `:1038` and `:1113` are in `_handleWebsocketCallback`, not `completeJob()`, and `:1113` releases the guard on that transport's **error** path.
   - The conclusion still holds, because canopy takes the HTTP transport: no `websocket_callbacks` at either pin, and no captured callback has a websocket flag.
   - This is the same conflation canopy's `[0.8.0]` CHANGELOG pinned on #613 (`CHANGELOG.md:1520-1521`). The injector's docstring repeats it (`util/ad-hoc/2026-10-10_pacer_failure_injection.py:74-75` at `9d514232`), and `pacer-merged-live/README.md:201-202` defers to that docstring.
   - Fix: "On the HTTP transport canopy uses, dash 4.2.0 releases the guard only from `completeJob()` (`:925-937`; called at `:966`/`:970`/`:979`/`:983`) … (`:1038`/`:1113` are the websocket transport's releases, which canopy never takes)."
   - Changes a number/disposition/action: no.
4. **NIT.** `…E2E-VALIDATION-EVIDENCE.md:8257-8258` (F-055 Status) says the pacer "writes only once the feeder's ack has echoed the last request".
   - Evidence: the stale re-issue also writes, at `poll_pacer_js:588-595`. The bullet's own last sentence implies this.
   - Fix: add "or once that request is past its stale bound".
   - Changes a number/disposition/action: no.
5. **NIT.** `…E2E-VALIDATION-EVIDENCE.md:11438` and `pacer-merged-live/README.md:200` say a network failure on the parent is "recovered only by the watchdog".
   - Evidence: the parent's gate (`4f69524b` :2495, with `(_METRICS_STORE_INTERVAL, None)` at :474) writes `false` on any tab switch or clamp release. Canopy's `CHANGELOG.md:1519-1520` says the same.
   - The statement is true on the injection pages, where no one switched tabs or applied.
   - Fix: "…on a page left alone, only by the watchdog".
   - Changes a number/disposition/action: no.

**WHAT YOU COULD NOT CHECK**
- The published container image's contents: GHCR package listing returned 403 (`read:packages` scope).
- That `:8052`/`:8053` "equal the merge's/parent's tree": I did not instantiate the app. I did confirm the pacer hashes against the source and the −3/+4 callback difference from the captures.
- All live measurements (census counts, gaps, cadence, fire times): this lane started from source and GitHub, so they are UNTRACEABLE from here.
- The `e2e_finding_triage.py` counts: not run.

**SECRETS/PII:** No environment variable, token or credential was printed. GitHub email fields were never requested: I used GraphQL `signature{isValid}`, plus REST PR, files, check-runs, releases, tags and ref objects. The public PyPI JSON includes an `info.author_email` field; it was received but not printed, stored or sent. **Files changed:** none in any repo; scratch files only under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12A1.zSMUqG/`.

---

## Lane 12-A2 (measurement re-creation, raw-evidence-first)

*agent `a639f73ec2477bd4d` · round 1 · last-assistant-text (not resumed) · 12276 chars*

**VERDICT: SOUND-WITH-FIXES.** Every number in Phase 12, its three Status bullets and the evidence README that comes from the raw tree reproduces from my own readers. The repo's readers, run afterwards, agree with mine. The fixes are one wrong renderer line citation, one wrong explanation in the README, and three wording overstatements.

**TABLE**

| Claim | Re-derived (my readers) | Result | Evidence |
|---|---|---|---|
| Census run 1 on :8052: scored windows 0 evicted / 287; whole run 304 answered / 0 evicted / 1 open; cycle 4.3–5.4 s; in flight 3.7 / 5.3 s | 47+33+40+39+128 = 287, 0 evicted; 305 entered watched, 304 answered, 1 open; census upper-median 4.265–5.438 (true median 4.265–5.402); in flight 3.710 / 5.338 s | MATCH | `raw.req`: W 305, A 304 |
| Census run 2: 0 / 286; 303 / 0 / 0; cycle 4.4–4.9 s; in flight 3.5 / 5.4 s | 52+36+38+36+124 = 286; 303 / 0 / 0; 4.384–4.882 s; 3.542 / 5.362 s | MATCH | |
| One disabled episode per run, 62.2 s and 61.2 s, under the Apply clamp; no `running=` release | One episode each: gate wrote `true` at 663.942 s and `false` at 726.110 s (62.168 s); run 2: 61.206 s; no other lane change | MATCH | `raw.lane` has 5 records = initial layout + 2 changes, each logged twice |
| T-apply MISSED because E-3's 60 s release came too late | Lane re-enabled at 726.110 s, next request entered 727.970 s, census release written 729.319 s (run 2: 721.065 / 722.807 / 725.533 s) | MATCH | E-3 limit is `APPLY_IN_FLIGHT_MAX_MS` = 60000 at 25c5c887 |
| Idle windows: 128 and 124 answered, 0 evicted, cycle 4.8 s, no fire; baselines CLEAN; T-gate, T-tab, T-mode NO-EFFECT | Same | MATCH | `fires` is empty in every merge transcript. That is structural: the merge has no watchdog |
| 607 + 381 requests on the merge, none evicted; the branch's four runs add 912 (845 scored) | 607 answered (608 entered watched); 381/381; branch 912 / 0 / 845 | MATCH | I folded the four `pacer-live/` transcripts myself |
| Demo merge leg: 0 / 246; 381 / 0; cycle 1.27–1.44 s; in flight 0.64 / 2.86 s; one 61.7 s episode; every answer carries props | 82+39+39+86 = 246; cycle by census estimator 1.267–1.436 (true median 1.267–1.414); 0.639 / 2.861 s; 61.715 s; props {1: 378, 2: 3} | MATCH | |
| Demo parent leg: 1 / 241; 356 / 1; cycle 1.68–2.13 s; in flight 0.58 / 2.10 s; 354 releases (353 own, 1 late); 356 episodes, median 569 ms; every answer `no_update` | 53+28+30+32+35+63 = 241; census estimator 1.682–2.126 (true median 1.620–2.117); 0.579 / 2.102 s; 356 true→false clusters minus 2 gate writes = 354; own releases precede their answer by 12–32 ms; episode median 568.5 ms; props {0: 356} | MATCH | |
| The parent's one eviction | Request 109 entered watched at 252.650 s and was evicted at 252.849 s. The lane was released at 255.093 s (2.443 s after entry, 2.244 s after eviction) while request 110 was in flight (entered 253.126 s, answered 255.228 s). That release came 135 ms before 110's answer, against 12–32 ms for every own release. It falls in T-tab's window, 4.47 s after that trigger fired | MATCH (attribution rests on timing) | |
| Ledger "The cost" table, all 16 cells | Merge aborts 35.176, 31.419, 30.132, 30.071 s; merge 500s 34.072, 31.673, 31.073 s; status bar 36.853 / 37.076 s. Parent aborts 7.145, 22.828, 37.512, 40.473 s; parent 500s 3.277, 3.941, 3.136 s; status bar 0.908 / 1.381 s | MATCH | Gaps taken from the `requests` lists |
| Stale bounds 34.0 s and 36.4 s in run 1; run 2 at the 30.0 s floor | 3 × 11330.3 ms and 3 × 12134.8 ms in run 1; 3 × 9708.6 ms = 29.1 s → 30 s in run 2 | MATCH | |
| The merge's next request after each of the 9 failures | `stale: true`, reason `stale`, then `tick`s, every time | MATCH | |
| Run 1's maxima set early: `seq` 2 followed by 12.2 s and 12.5 s gaps; later gaps 3.5–6.5 s | 12.176 s and 12.542 s; later gaps 3.461–6.482 s. These are the only non-injection gaps at least as long as the maxima, and the maxima never changed afterwards | MATCH | The pacer records each round trip as a lower bound (`poll_pacer_js`) |
| Run 2: the parent's three aborts held the lane disabled until a watchdog fire; next request 2.3–2.4 s after the fire | Fires at 20.538, 35.094 and 38.157 s; lane disabled from −0.03 / −0.12 / −0.03 s until each fire; next requests 2.290, 2.418, 2.316 s after | MATCH | |
| Run 2: parent 500s released the guard 1.1 s and 1.3 s after the failure; merge showed no lane change and no fire | 1.106 s and 1.256 s; merge: nothing | MATCH | |
| Allow arm, merge: lands at 35.0 s, enabled at 54 of 84 samples; denial returns at 10.5 s; bar `Running` from 3.3 s; round trips 7, 12.9 s (4.5–29.5) | Same. Round trips grew 4.5, 4.9, 5.3, 12.9, 17.2, 24.4, 29.5 s | MATCH | |
| Allow arm, parent: never lands, 85 of 85 samples disabled with the run live and the flag on; bar frozen at `Stopped` / `0`; round trips 65, 29.6 s (4.6–54.6) | Same. Requests started about 1.0 s apart; median round trip by thirds 9.5, 29.3, 49.3 s | MATCH | |
| F-055 census, merge: APPLIES, 31 / 31 requests/responses, 31 of 32 watched executed, 19 latency changes, latency 1.71 s (0.49–3.22) | Same | MATCH | |
| F-055 census, parent: NEVER-APPLIES, 116 / 116, 0 of 118 executed, 0 latency changes, latency 1.10 s (0.21–2.15) | Same | MATCH | |
| Full-mode cadence | Merge: cycle 4.982 s (n 29); predicted fetches 28.3–39.0 ms, skips 7.4–11.6 ms; refetch period 24.0 s (22.5–27.7, n 5). Parent: cycle 5.223 s; fetches 36.5–42.6 ms, skips 9.0–20.6 ms; 26.8 s (12.9–29.2, n 5). My predictions match the recorded ones exactly, and on each leg the two round-trip ranges are disjoint (16.6 ms and 15.9 ms apart) | MATCH | The handler's gate is at `dashboard_manager.py:8113` at 25c5c887 |
| WS liveness: `metrics_live` true at 17/17 and 16/16 readings | Same | MATCH | |
| Served commit per leg | 25c5c887 on :8052/:8058 and 4f69524b on :8053/:8059 in every transcript that records one. The liveness transcripts record none | MATCH | |
| :8052's capture equals the merge's tree (181), :8053's the parent's (180); demo captures byte-identical | Both IDENTICAL, symmetric difference 0. Control: :8052 against the parent's tree DIFFERs by 7. Demo captures have equal sha256 | MATCH | Ran `2026-10-08_compare_canopy_wiring.py` on scratch copies of both worktrees' `src` |
| The two captures differ by 3 removed and 4 added callbacks; the merge's only writer of `metrics-store-interval.disabled` is the gate | Same; 177 callbacks unchanged | MATCH | Against the branch's `2689a207` capture: +2, both the recurrence request preview |
| Load: 1-minute averages before/after ranged 2.1–5.6; run 1 2.08/3.63, run 2 4.71/4.05 | Lowest 2.08, highest 5.63 across all 12 runs | MATCH | "Reached 6.5 during run 1" has no artifact: UNTRACEABLE |
| Self-test 28 of 28 passes; 16 cores; Playwright 1.59.0; dash 4.2.0; trio pids started 2026-09-22 | 28/28 passed when run; others match the host as it is now | MATCH | Current state only, not at run time |
| "`completeJob()` (`dash_renderer.dev.js:931`, `:1038`, `:1113`)" | Only `:931` is in `completeJob()` (`:925-937`). `:1038` and `:1113` are the release calls inside `handleWebsocketCallback`. `:987-998` and `:1363-1449` are as stated | MISMATCH | Finding 1 |

Could each instrument have come out otherwise?
- **Census:** yes, it can count an eviction; it caught one on the parent's demo leg. On the merge, though, its trigger predicates cannot be met, so its trigger windows act as extra baselines rather than tests.
- **Injector:** yes. Its failures reached the page as failures: on the merge the next request was a `stale` re-issue, and on the parent the guard behaved as for a real 500 or abort.
- **Allow-arm drive, status-bar census, cadence probe, wiring comparison:** yes. Both verdicts occur, the round-trip ranges are disjoint, and the wiring comparison reports DIFFER 7 against the wrong tree.
- **Watchdog fire count on the merge:** no. It is 0 by construction because the merge has no watchdog.
- **Liveness probe:** yes, it could read false, but it ran on fresh pages after the censuses, not on the census pages.

**FINDINGS**

1. **MINOR.** The ledger's "The cost" section says: "dash 4.2.0 releases a `running=` guard only from `completeJob()` (`dash_renderer.dev.js:931`, `:1038`, `:1113`)".
   - Evidence: `:1038` and `:1113` are inside `handleWebsocketCallback`, and `:1113` releases the guard on an error. The conclusion still holds for these pages: every callback in both captures has `websocket: False`, and the failures went over HTTP POSTs.
   - Fix: cite `:931` (`completeJob`, called at `:966`, `:970`, `:979`, `:983`) for the HTTP path, and say the WebSocket path does not apply here.
   - Changes a number, disposition or action: no.
2. **MINOR.** README, demo-training section: "The merge: T-gate and T-apply MISSED (few requests stay in flight the 1.5 s a trigger waits for)".
   - Evidence: that is wrong for T-apply. Its 1.5 s wait found request 250 (in flight 372.123–374.433 s), and the clamp was applied: the gate wrote `true` at 374.132 s, which is the 61.7 s episode the README's own table attributes to the clamp. The miss came from the second (1 s) wait under the clamp. After E-3's release at 435.847 s, requests 251 and 252 were in flight only 0.33 s and 0.43 s.
   - Fix: say T-apply MISSED for the same reason as on :8052.
   - Changes a number, disposition or action: no.
3. **MINOR.** F-068's "Status 2026-10-10" says Phase 12 "observed this predicate once more, at the write: … from a clock that had started before the failure, on samples of healthy requests".
   - Evidence: only the fire's time is in the artifact. The injector keeps `f[0]` and drops the shim's recorded clock start (`__metricsStoreDisabledSince`) at `2026-10-10_pacer_failure_injection.py:230`. The clock start is deduced from the 30 s threshold: soundly, but deduced.
   - Fix: replace "observed" with "inferred from the 30 s threshold".
   - Changes a number, disposition or action: no.
4. **NIT.** Ledger: request 109's "discarded response landed 2.4 s later". It landed 2.44 s after entering watched but 2.24 s after its eviction, which "later" points to. The README's "after it entered" is right. Changes: no.
5. **NIT.** Ledger summary: the abort was retried "only once the strand watchdog had fired, 7–41 s after the abort". Run 1's 7.1 s case has no recorded fire (the body says so), and the raw maximum is 40.47 s. Changes: no.
6. **NIT.** README: the button's later response "which at these round trips came tens of seconds later". From finish time minus round trip, the merge's second status-bar request *started* 30.6 s after the first and took 4.9 s, so the wait came before it was sent. The parent shows a 29.9 s gap at the same point, and the cause can't be traced because no request bodies were recorded. Changes: no.

**WHAT YOU COULD NOT CHECK**
- Times the predictions were written (06:20 and 06:48 CDT); clamscan; demo training until 06:12:20 and "about a core"; load reaching 6.5 during run 1. No artifact for any of these.
- Worktree cleanliness and trio pids at run time. I checked only the current state: both worktrees are clean at the right HEADs, and the pids are the same.
- The parent's history growing during its census; whether training was restarted for the liveness probe. This is indirectly supported: `metrics_live` needs a metrics frame no older than 5 s.
- Demo service URLs pointing at `:9`; cascor's origin allowlist refusing the legs.
- PR, CI, commit and merge-time claims, and the finding counts from `e2e_finding_triage.py`. Outside my entry point.
- Canopy line references other than `canopy_constants.py:500-506` and the pacer and gate code.
- My worktree now shows an untracked `util/ad-hoc/2026-10-10_phase12_ledger_round1_corrections.py`. I did not create it. All my writes went to `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12a2.a3XwwV/`, with my readers in its `bin/`.

**SECRETS/PII:** no slips. No environment variables, tokens or credential files were printed or read. No email field was requested. `ps` printed only pid, start time and command name, never command lines. Git was used only for `show <sha>:<path>`, `ls-tree`, `grep`, `log --format='%h %s'`, `rev-parse` and `status --no-optional-locks`.

---

## Lane 12-A3 (instrument adequacy)

*agent `a1bf3f15cb076cb04` · round 1 · last-assistant-text (not resumed) · 12100 chars*

**VERDICT: SOUND-WITH-FIXES.** Every verdict and number the three FIXED statuses rest on comes from the page, not from the instruments. Mutations and known-answer runs show that each instrument can return a different answer. Five text fixes are owed; none changes a status or a disposition. Scratch directory S = `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12A3.NUjtl1` (scripts in `S/work/`, live outputs in `S/out/`).

**TABLE**

| Claim | Re-derived value | Result | Evidence |
|---|---|---|---|
| `classify` names exactly the two feeders | I built a request body for every captured callback (181 on `:8052`, 180 on `:8053`, 179 on `2689a207`). Each capture gives exactly one metrics feeder and one status feeder; the WS append (`…@15586d…`) is excluded. `feeder_count` gives the same result. | MATCH | `S/work/classify_all.py` |
| "28 of 28 pass" | I re-ran the frozen selftest: 28 of 28. I added 11 judge cases (the 120 s cap, the 30 s floor when no maxRtt is recorded, legs serving the wrong commit, edge thresholds): 11 of 11 as expected. The documented blind spot holds: a parent-labelled leg that serves the pacer reads AS-PREDICTED on metrics/abort. | MATCH (see F5) | same |
| The injected failure reaches the page, and only for the one request | One live run of a copy of the injector with only additions (a page-side `fetch` wrapper and a raw shim dump), schedule `metrics/500,metrics/abort,status/500`, `:8052` then `:8053`, 08:01–08:08 CDT. The page saw HTTP 500 four times and `TypeError: Failed to fetch` twice, each at the armed request. Every lane's next fetch returned 200, and so did every other lane fetch (67 on the merge, 178 on the parent). On the parent the guard released in the same millisecond the page received the 500. After the abort there was no release until a watchdog fire at +27.6 s. | MATCH | `S/out/fi_live.json`, `S/work/fi_live_timeline.py` |
| The `--shim` time base | Python `time.time()` and page `Date.now()` are the same host clock. On all 252 matched lane requests the route's stamp trails the page's own `fetch()` call by 12–686 ms (median 102 ms on the merge, 412 ms on the parent; never negative). The route gap equals the page gap within 0.07 s on all 6 injections. Shim `W` records trail by 12–336 ms. So `dt_s` is relative to the route's stamp; for run 2's metrics failures that stamp is about 30 ms late (its guard-set records sit at −0.031 s). Instrument side effect: the route holds every callback POST for that lag, and the failure reached the page 0.7–2.1 s after the route acted. | MATCH (side effect noted) | same |
| My run against the ledger's ranges | Merge: 30.8, 32.0 and 31.1 s at the 30.0 s floor, each re-issue `stale` and then `tick`. Parent: metrics/500 3.75 s (DIFFERS again); metrics/abort 29.8 s, after a fire at 27.6 s; status/500 0.73 s. | MATCH | `S/out/fi_live.log` |
| CDP latency is set before the first navigation | Known-answer probe on `:8058` using the drive's exact call sequence. Document `responseStart`: 2,502 ms with latency set before `goto`, 4 ms with none, 6 ms with latency set after `goto` (a mutation). Callbacks: minimum 2,505 ms with latency, median 13 ms without. | MATCH | `S/out/latency_probe.json` |
| REGIME is computable and HELD on both legs | Recomputed from `status_bar_round_trips`: medians 12,867 ms and 29,630 ms, so HELD on both. NOT-HELD is reachable: the no-latency probe's callback median is 13 ms. The rule uses the median, so a leg with some sub-second round trips can still read HELD; the ledger itself relies on the minimum (4.5 and 4.6 s), which is correct. | MATCH | `S/work/aa_dump.py` |
| The drive's round-trip counts and ranges | The drive records only `requestfinished`. Reconstructed parent request starts (finish minus `responseEnd`) stop at +98.6 s, spaced about 1 s apart, while the page stayed open to about +152 s. About 50 requests are missing, so the recorded range and median are censored at the top. | MISMATCH | F1 |
| `predicted_fetch` is the handler's own gate | I called canopy's own `_update_metrics_store_handler` with `requests.get` recorded. On the merge the trigger came from `_metrics_store_trigger`; on the parent it was `changedPropIds[0]`. All 30 merge requests and all 32 parent requests agree. It diverges only on cases that never occurred here (seq-0 with no reason, `seq` None, `n_intervals` 0, tick listed before mode, no `changedPropIds`). | MATCH | `S/work/gate_check.py` |
| The mode switch's own request is excluded; periods 24.0 s and 26.8 s | Excluded: merge `extra` seq 7 at +4.09 s, parent n 11 at +0.08 s. Recomputed 24.0 s (22.5–27.7) and 26.8 s (12.9–29.2). Including the switch request gives 23.4 and 26.4 s; the verdict is unchanged. | MATCH | `S/work/fm_dump.py` |
| `responseEnd` is the network round trip | Playwright 1.59 (`crNetworkManager.js:437`) computes `loadingFinished − requestWillBeSent`, so it excludes the page's main thread. Fetches 28.3–42.6 ms against skips 7.4–20.6 ms: the two ranges do not overlap. | MATCH | — |
| `census_totals` reproduces the logs and counts open requests | All four 2026-10-10 transcripts reproduce every per-window figure in their logs: 304/0/1 open, 303/0/0, 381/0, 356/1; the branch runs give 912/0/845. Mutations behave correctly: A→X adds one eviction to its window, a dropped A adds one open request, an `R` record or a duplicate `W` changes nothing. | MATCH | `S/work/mut_totals.py` |
| Wiring: `:8052` = merge tree (181), `:8053` = parent tree (180), 3 removed / 4 added, `2689a207` vs merge +2 | All reproduced, including with a full-fidelity diff that keeps every output and each clientside sha256. Limitation: both tools reduce the clientside sha256 to a boolean (dash `_callback.py:891`) and truncate each output at its first `@` (23 callbacks per capture). A merge tree mutated to `PACER_STALE_RTT_FACTOR` 3→9 still reads IDENTICAL. Using the sha256 values directly, all 39 clientside functions on `:8052` match the merge tree, and both pacers match the `2689a207` capture. That supports "the pacer the merge serves is `2689a207`'s" more strongly than the tools themselves can. | MATCH | `S/work/full_diff.py`, `S/work/cs_from_tree.py` |
| Release trace on the merge: no release, one episode of 62.2 / 61.2 / 61.7 s | Reproduced. Mutations of run 1 are detected: 10 injected guard cycles read as 10 own releases; an injected eviction plus late release reads as 1 late release, correctly paired; the gate's own write moved 3 ms off its gate record reads as 1 unassigned release. A lane written only by the gate is handled because its write matches a same-millisecond gate record, which holds in all three transcripts. | MATCH | `S/work/mut_release_trace.py` |
| Parent demo census: 354 releases (353 own), one late (request 109 under 110), 356 episodes | Reproduced. The late-release pairing depends on `--own-ms`: it flips to "none" at 136 ms or more, against own-release gaps of 12–32 ms (n = 353) in that same transcript. | MATCH (threshold-dependent) | — |
| The liveness probe reads the store the feeder reads | It reads `ws-liveness-store.data.metrics_live`, which is the feeder's State at both commits (`:4913` and `:4922` at `25c5c887`); the value is a JS boolean (`:4715`). Known-answer run on `:8052`: false. | MATCH (see F3) | `S/out/wsl_8052.json` |
| F-055 status-bar census figures | Merge 31/31, 32 watched / 31 executed, 19 latency changes. Parent 116/116, 118 watched / 0 executed, 0 changes, bar at its layout defaults. The marker `status-indicator.style` matches exactly one callback per commit. | MATCH | — |
| Reused instruments unchanged; line references | Last commits touching them are at or before `0174c3dd`, and the freeze adds only `2026-10-10_*` files. All cited lines in `dashboard_manager.py`, `canopy_constants.py`, `CHANGELOG.md` and `test_poll_gating.py` check out at `25c5c887`. | MATCH | — |

**FINDINGS**

1. **MINOR.** README: "The parent's grew steadily, from 4.6 s to 54.6 s over its 65 requests, one per 1 s tick". The README table has "65, 29.6 s (4.6–54.6)"; the ledger has "4.6–54.6 s on the parent (65, …)" and "4.5–29.5 s on the merge (7 requests)".
   - **Evidence:** the drive records only `requestfinished` events (`…latency_drive.py:94-101`). Requests still in flight at `browser.close()` are never recorded. The parent's reconstructed starts stop at +98.6 s while its lane was still issuing about one request a second until the page closed at about +152 s. Roughly 50 requests are missing; the merge is probably missing one.
   - **Fix:** say "65 / 7 finished before the page closed; requests issued in its last ~50 s are not recorded, so the range and median are lower bounds."
   - **Changes a number?** Yes, the count and the range need that qualifier. No disposition changes: REGIME and "no round trip under 1 s" still hold.

2. **MINOR.** "…and the evidence README held each run's predicted outcome before the run."
   - **Evidence:** the README says its predictions were "Written at 06:20 CDT, after census run 1 had started". Run 1's log reads `[06:15:18] T-apply: MISSED`, so its README prediction "T-apply MISSED or NO-EFFECT" was written about 5 minutes after that outcome. Only the 2026-10-08 wrapper docstring pre-registered run 1's evictions and its T-gate, T-tab and T-mode outcomes; it says nothing about T-apply.
   - **Fix:** state that exception.
   - **Changes a number?** No.

3. **MINOR.** Summary and the F-058 Status bullet: "381 in a census on a training demo leg with its metrics stream live".
   - **Evidence:** the flag was read only on fresh pages at 07:11–07:12, with training restarted for the probe. The census ran 06:48–06:59 on a different page. The probe's own docstring says such a claim "must show the flag true on its page". The census's only proxy (378 of 381 answers carried just the ack) fits a live stream but fits a static history equally well. The Phase 12 body qualifies this; the summary and the Status bullet do not.
   - **Fix:** add the body's qualifier.
   - **Changes a number?** No.

4. **NIT.** Summary: "after a network abort the metrics store asked again only once the strand watchdog had fired, 7–41 s after the abort".
   - **Evidence:** run 1 had no shim, so its 7.1 s fire was not observed (both the README and the ledger body say so). My run adds a fourth observed case: a fire at +27.6 s and the next request at +29.8 s.
   - **Fix:** "(observed in run 2; run 1's 7.1 s unrecorded)".
   - **Changes a number?** No.

5. **NIT.** "…each prediction with a case that must read DIFFERS".
   - **Evidence:** the selftest has no case at all for the parent's status/500, only an AS-PREDICTED case for the parent's status/abort, and no test of the cadence probe's HOLDS rule. The shared `< 3 s` branch is covered through metrics/500, and my added case (status gap of 3.0 s → DIFFERS) passes.
   - **Fix:** reword.
   - **Changes a number?** No.

**WHAT I COULD NOT CHECK**
- I did not re-run the full latency drive. I used the known-answer probe on `:8058`, which changed no training or flag state.
- Whether the injector's per-request hold (median 0.1–0.4 s) inflated the parent's 3.1–3.9 s metrics/500 gaps, or run 1's 11.3 s and 12.1 s early round trips. This would need an unrouted comparison, which is not possible.
- Why both aborts settled exactly 2,118 ms after their `fetch()` call. No claim depends on it.
- "while its history grew" (parent demo census) is UNTRACEABLE in the transcript.
- The order in which docstrings and first runs were written beyond the README's own timestamps is UNTRACEABLE: everything is in one freeze commit.
- dash 4.4.1 and the cascor-training regime were not exercised.
- An untracked `util/ad-hoc/2026-10-10_phase12_ledger_round1_corrections.py` appeared in the worktree at 08:08. This lane did not create it.

**SECRETS/PII:** none printed, read or sent. No environment variables, tokens, credential files, author lines or email fields were touched; output was limited to `/v1/health` version and sha fields and callback ids. No repository writes, and no slips.

---

## Lane 12-B1 (analysis review, adversarial against closure)

*agent `a218c1a305be6d6a5` · round 1 · last-assistant-text (not resumed) · 12408 chars*

VERDICT: SOUND-WITH-FIXES. All three FIXED statuses hold. The served wiring on :8052 has no `running=` guard and no watchdog: 0 guarded callbacks, and the gate is the only writer of `metrics-store-interval.disabled`. The status-bar census reads APPLIES on the merge and NEVER-APPLIES on the parent in the same session. No eviction occurred in about 990 merge requests. Two findings are MAJOR: item 29 would write a figure that holds only on one page type into canopy's CHANGELOG, and a measured 10× slowdown in recovery is recorded as a cost rather than filed. Five MINOR findings fix stated limits and numbers.

TABLE

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| #731 merged 2026-10-09 02:27:27Z as `25c5c887`; first parent `4f69524b` (#734); `main` unchanged | same | MATCH | `gh` pulls/731; git parents; GraphQL history of `main` |
| Wiring: 181 vs 180 callbacks, 3 removed / 4 added; demo captures identical to their twins | same; blobs `cc851f58` / `9bf5be84` | MATCH | `2026-10-10_dash_dependencies_diff.py` |
| No guard; the gate is the only lane writer | 0 `running=` callbacks; 1 writer | MATCH | :8052 capture |
| Code refs: `:464-506`, `:520-523`, `:526-597`, `:585`, `:2645`, `:2657-2701`, `:4274-4291`, `:4917-4933`, `:446`; constants `:500-506`; CHANGELOG `:244-252`; tests `:228-230` | as cited (the test is strictly 227–230) | MATCH | canopy `25c5c887` |
| Stale bound `min(120, max(30, 3×maxRtt))`; round trip is a lower bound; `Math.max` | same | MATCH | `poll_pacer_js` `:579-587` |
| Phase 11's phrases "occur nowhere" | "the apply clamp alone" is at `test_poll_gating.py:255` (inside a correcting note) | MISMATCH | `git grep` at `25c5c887` |
| The merge commits touch no pacer code | same | MATCH | diff `65ead946..`, `2689a207..25c5c887` |
| CI on `13834945`: 31 runs = 25 success, 5 neutral, 1 skipped | same | MATCH | check-runs |
| 5 signed commits + 3 merges | all 8 VALID | MATCH | GraphQL signature fields |
| Latest release 0.8.1 (2026-09-18) on GitHub and PyPI | same | MATCH | releases API; PyPI JSON |
| F-058 census on the merge, runs 1 and 2 | 0/287, 304/0/1, 4.27–5.44 s, 3.71/5.34 s, 62.2 s episode; 0/286, 303/0/0, 4.38–4.88 s, 3.54/5.36 s, 61.2 s; idle 128 and 124 at 4.8 s | MATCH | totals script + release trace |
| Demo-training census: merge vs parent, and request 109 | merge 381/0, 1.27–1.44 s, 61.7 s; parent 356/1, 1.68–2.13 s; request 109 watched at 252650, evicted 252849, late release 255093 under request 110 | MATCH | same tools |
| Metrics stream "live" on the census pages | not recorded on those pages; 17/17 and 16/16 only on fresh pages afterwards | UNTRACEABLE | liveness logs |
| F-055 census | merge 31/31, 32/31, 19 latency changes; parent 116/116, 118/0 | MATCH | census JSON |
| Allow arm | LANDS at 35.0 s, 54/84 samples; DENY 10.5 s; `Running` at 3.3 s; parent 85/85 disabled; round trips 4.5–29.5 s (7) and 4.6–54.6 s (65) | MATCH | drive JSON |
| Round-trip growth was the parent's own requests queueing | the merge's grew too; on both legs the 2nd status-bar request was issued about 30 s after the 1st | MISMATCH (attribution) | `t` − `responseEnd` |
| Failure-injection gaps, bounds, fires, releases | all as stated | MATCH | both injection JSONs |
| The cost "holds the bar 36.9/37.1 s" | that is the gap to the next *request*; the next applied answer came up to 4.7–6.0 s later | MISMATCH | stale request → next `tick` |
| Run 1's 7.1 s came "once the watchdog had fired"; the clock "started 10–15 s before" | run 1 had no shim; the clock start is computed from code, not read | UNTRACEABLE (inferred) | injector keeps only `f[0]` |
| Full-mode cadence numbers | same | MATCH | cadence JSON |
| canopy's "5–10 s" does not hold | holds as measured on the trio page only | MISMATCH (scope) | Finding 1 |
| Counts | 79 / 56 / 1 / 2 / 20; 4 open P1; 16 open P2 | MATCH | `e2e_finding_triage.py` on the frozen ledger |
| Load averages 2.1–5.6 | same (README has 6.5 during run 1) | MATCH | `*.load.txt`, log heads |
| Limits "stated with each status" | F-055 states none; F-058 only item 25; F-068 none | MISMATCH | ledger `:8256`, `:9144`, `:10737` |
| Guard released only from `completeJob()` (`:931`, `:1038`, `:1113`) | `:1038` / `:1113` belong to the WebSocket path; the conclusion holds for canopy's HTTP path | MISMATCH (cite) | renderer `:925-1124`, `:1311` |
| Scratch app 12/12; branch 912 / 845; self-test 28/28 | same | MATCH | renderer-check README; totals; self-test run |
| Item 24 DONE | its own re-trigger condition was met; the release trace is unchanged since `0fca7ada` | MISMATCH | Finding 7 |
| Predictions written before each run | census run 1 started 06:03; the README predictions are timed 06:20 | MISMATCH | README |
| Trio pids unchanged | no artifact | UNTRACEABLE | — |

FINDINGS

1. **MAJOR.** The ledger says canopy's expectation "does not hold" and item 29 says to "correct … to the measured ~24 s".
   - Evidence: the full-mode probe ran only on :8052 / :8053 (the idle trio legs). There the lane cycle is set by the renderer: median 4.98 s, while skipped requests took 7–12 ms on the network. The refetch period is simply 5 × cycle.
   - The merge's own demo census cycled at 1.27–1.44 s. In full mode, requests between refetches skip the fetch exactly as the WS-live window view does (`dashboard_manager.py:8107-8114` at `25c5c887`). So the same arithmetic gives about 6–7 s on that page, inside canopy's 5–10 s.
   - What failed on the trio page is canopy's reasoning ("the next one follows about a period later"), not its figure everywhere.
   - Fix: scope the Summary to the trio page. Make item 29 read "5 × the lane's cycle, set by the page: 24.0 s where the cycle is ~5 s".
   - Changes an action? Yes.
2. **MAJOR (disposition; the owner's call).** The ledger says "the disclosed cost is as stated … the merge waits 30–37 s where the parent retried in 1–4 s".
   - Evidence: on the metrics store, same legs and session, a 500 cost 3.3 / 3.9 / 3.1 s on the parent against 34.1 / 31.7 / 31.1 s on the merge — about 10×.
   - On pages where the parent's bar did apply (Phase 9's demo legs), the bar goes from the next tick to at least 30 s. That follows from the code; it was not measured.
   - The ledger files regressions caused by fixes (F-CANOPY-059). ACCEPTED needs owner sign-off, and none is recorded. canopy#731's CHANGELOG documents the cost, so under plan §6.3 it is P2, not P1.
   - Precedent against: earlier fix costs were recorded inline (Phase 8's "The cost:"), but those were cosmetic and unmeasured.
   - Fix: file as an OPEN P2, or record the owner's explicit acceptance before item 27's release.
   - Changes a number? Yes: 80 findings / 21 open / 17 open P2.
3. **MINOR.** The Summary says the limits are "stated with each status: … item 25 …, cascor training …, dash 4.4.1".
   - Evidence: only F-058's Status names item 25. F-055's and F-068's name none of the three.
   - The list also leaves out F-058's own user-visible regime: "visible only while the history is changing and the WS is stale or the view is a full mode" (`:9212-9215`). No metrics-feeder run in this phase delivered changing data: the trio legs were idle (the fetch equalled the store), and the demo legs had the stream live.
   - Fix: add one limits sentence to each Status bullet: dash 4.2.0 only, headless Chromium, demo training only, no growing history with a stale stream or a full view, and (F-058) no scored mid-request trigger.
   - Changes a stated limit? Yes. A status? No.
4. **MINOR.** F-055's Status says "holds the bar for the page's stale bound, 36.9 s and 37.1 s", and the Summary says the lane was held "30–37 s".
   - Evidence: `gap_s` stops when the stale re-issue reaches the network. The next `tick` request, which the pacer writes only after reading the re-issue's ack, followed 4.7–6.0 s later in all nine merge injections.
   - So data and bar stayed stale for roughly 34–43 s. The parent's figures are also counted to the next request.
   - Fix: report both "next request" and "next applied answer".
   - Changes a number? Yes.
5. **MINOR.** The ledger says "a slow early request raises [the floor] for the life of the page", and item 18 says "set by the page's slowest early request".
   - Evidence: `:581-587` raises the bound from any acknowledged request, at any time, with no decay.
   - Run 1's slow early requests (06:36:11–06:36:25) coincide with the concurrent latency drive's page load and training start on :8058. The 34–37 s top of the range is therefore a concurrency effect.
   - Not stated anywhere: a request slower than the current bound is re-issued over and evicted, so its ack never lands and the bound cannot learn from it. Any page whose round trips stay above the bound (always above the 120 s cap) re-requests forever — F-055's failure at a 30–120 s period. The drive's merge page ended at 29.5 s round trips and was still rising.
   - Fix: drop "early", note the concurrency, add this limit.
   - Changes a stated limit? Yes.
6. **MINOR.** The ledger attributes the round-trip growth to the parent alone: "growing steadily … consistent with its requests queueing behind each other".
   - Evidence: the merge's round trips also rose (4.5 → 29.5 s) with only one paced request outstanding at a time. Both legs issued their 2nd status-bar request about 30 s after the 1st, a startup backlog common to both.
   - That backlog, not round-trip time, explains the 31.7 s between the bar and the button. The README's "at these round trips came tens of seconds later" is wrong: that request took 4.9 s.
   - "ALLOW LANDS" is a 90-second result on a page that was still degrading.
   - Fix: state the merge's growth and the shared backlog; correct the README.
   - Changes a stated limit? Yes.
7. **MINOR.** The ledger says "Item 24 is DONE … It is owed again only if a guarded lane is traced (this phase traced one … no alternation break)".
   - Evidence: by its own condition it is owed again, and that trace backs F-058's Status.
   - "No alternation break" is the test Phase 11's round 3 found insufficient (release trace docstring `:46-48`). The release trace is unchanged since `0fca7ada`: no push-order comparison, and `--self-test` still does not refuse a transcript with a break.
   - Fix: keep both checks owed, or qualify the parent-side reading.
   - Changes an action? Yes (the owed list). A status? No.
8. **NIT** (each would change a quote, not a status):
   - (a) The renderer cites `:1038` / `:1113` as `completeJob()` releases; they are WebSocket-path sites.
   - (b) "occur nowhere": the phrase is at `test_poll_gating.py:255`.
   - (c) The Summary's "only once the strand watchdog had fired, 7–41 s" includes run 1 (no shim). F-068's "observed this predicate … at the write" is derived: the shim recorded the clock start (`__metricsStoreDisabledSince`), but the injector discarded it.
   - (d) The merge's "0 fires" and "no `running=` release" are structural zeros; the wrapper's own docstring says so.
   - (e) "Prediction written before the run" is false for census run 1.
   - (f) "607 … all ended": there were 608 requests, one open at close. "Alone on the verify legs": both demo legs trained during run 1 until 06:12:20.
   - (g) F-058's Status asserts the stream was live on the census page, which was not recorded there.

WHAT YOU COULD NOT CHECK
- Whether :8052 / :8053 match their trees, which needs the canopy app built. I checked only the leg-to-leg diff.
- Anything on dash 4.4.1.
- Whether a stale re-issue raced the merge's 2nd status-bar request in the drive (the drive records no request bodies).
- Whether the merge's T-mode / T-gate `set_props` landed before the open request ended (requests stayed open 0.3–1.9 s past the trigger; landing times not recorded).
- The trio's pids and start times, and the Playwright version.
- The PyPI 0.8.1 wheel's contents.
- Phase 9 and Phase 11 figures cited in passing.

SECRETS/PII: I printed no environment variables, tokens or credential files, and requested no email fields from GitHub. GraphQL selections had no author or email fields; REST calls were the PR, its files, check-runs and releases. One public GET of PyPI's JSON for juniper-canopy fetched package metadata; I printed only the version list. One slip: I ran `/opt/miniforge3/envs/JuniperCanopy1/bin/python -c "import dash"` without `-B`, which may have written bytecode into the conda env (not a repo tree).

---

## Lane 12-B2 (analysis review, adversarial on universal claims and omissions)

*agent `a44ef7566d4d3e97b` · round 1 · last-assistant-text (not resumed) · 15316 chars*

VERDICT: SOUND-WITH-FIXES. The evidence supports all three FIXED statuses. Phase 12 still closes item 24 against its own stated condition, and it has several universal claims that the artifacts contradict. All references below are to the ledger (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` @`9d514232`, cited as `:line`) or to the evidence README (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` @`9d514232`, cited as `README:line`).

TABLE

| # | Claim | Re-derived | Verdict | Evidence |
|---|---|---|---|---|
| 1 | #731 merged 2026-10-09 02:27:27Z as `25c5c887`; first parent `4f69524b` (#734); canopy `main` still `25c5c887` | Same | MATCH | GraphQL PR and ref history (no author fields requested) |
| 2 | Five commits, each signed, then three merges | 8 commits, every signature VALID | MATCH | GraphQL |
| 3 | The merges "brought in canopy#730, #732, #733 and #734" (`:11320`) | #730 is `be9085e7`, the parent of `7aed1f2b` (the branch base). The merges brought in only #732, #733 and #734 | MISMATCH | `git log be9085e7..4f69524b` |
| 4 | Across the ten PR files, `65ead946`→merge changes only `CHANGELOG.md` and `dashboard_manager.py`; "None touches a pacer…" | 2 files changed; every hunk is #733 or #732 | MATCH | `git diff` |
| 5 | `poll_pacer_js` and `canopy_constants.py` unchanged from `2689a207` to the merge | Empty diff for the constants; no hunk inside `:464-597` | MATCH | `git diff` |
| 6 | CI on `13834945`: 31 runs = 25 success / 5 neutral / 1 skipped; one review thread, resolved | Same | MATCH | check-runs (jq-filtered); GraphQL |
| 7 | Line references `:446`, `:464-506`, `:520-523`, `:526-597`, `:585`, `:2645`, `:2657-2701`, `:4274-4291`, `:4917-4933`; constants `:500-506`; CHANGELOG `:244-252`; `test_poll_gating.py:228-230` | All correct at `25c5c887` | MATCH | `git show` |
| 8 | No `running=` guard; the gate is "the only writer"; ack written "on every return path" | Searched: the merge capture has 0 `running` specs and 1 writer (the gate); no `set_props` on the lane in src or assets; each feeder has a single return after `try/except Exception` | MATCH | captures; `git grep` |
| 9 | 181 vs 180 callbacks; 3 removed, 4 added; demo captures byte-identical; merge vs `2689a207` differ by 2 callbacks (#733) | Same; sha256 values equal | MATCH | my comparison |
| 10 | "the apply clamp alone" occurs nowhere in `test_poll_gating.py` | It occurs at `test_poll_gating.py:255` | MISMATCH | `git grep 25c5c887` |
| 11 | "each beside its first parent" (`:11266-11267`); README:17 says `:8053` is "the controls of each" | Neither F-058 census run on `:8052` has a `4f69524b` run | MISMATCH | evidence file list; README timeline |
| 12 | Predictions "written before the run" (`:11268-11269`, `:11502`) | Written 06:20; census run 1 began 06:03:08; its live-flushed log showed "T-apply: MISSED" at 06:15:18 | MISMATCH | README:40; run-1 log; `census_v2_live.py:131-132` |
| 13 | F-058 census table; idle windows 128 and 124 answered, cycle 4.8 s, no fire | Identical | MATCH | totals script and release trace re-run |
| 14 | Demo censuses: 381/0; 356/1; 354 releases (353 own, 1 late); 356 episodes; request 109 | Identical. The late release came 2443 ms after 109 entered `watched`, 2244 ms after its eviction | MATCH | same scripts |
| 15 | F-055 census: merge 31/31 requests/responses, 32 watched / 31 executed, 19 latency changes; parent 116/116, 118/0 | Identical | MATCH | logs |
| 16 | Allow-arm drive: 35.0 s, 54 of 84, 10.5 s, `Running` at 3.3 s; parent 0 of 85; round trips 4.5–29.5 s (7) and 4.6–54.6 s (65) | Identical; shortest round trip 4.5 s | MATCH | JSON |
| 17 | Injection gaps, stale bounds, watchdog fires, guard releases | Identical | MATCH | JSON |
| 18 | "recovered only by the watchdog" (`:11438`) | Holds only on an untouched page | MISMATCH | `4f69524b` `dashboard_manager.py:474`, `:2491`, `:4761-4762` |
| 19 | Guard released "only from `completeJob()` (`:931`, `:1038`, `:1113`)" | `:1038` and `:1113` are in `_handleWebsocketCallback`, and `:1113` releases on error | MISMATCH | renderer `:1014-1115`; the ledger's own `:7104` |
| 20 | Full-mode cadence figures | Identical | MATCH | log |
| 21 | Counts 79/56/1/2/20; 4 open P1; 16 open P2 | Identical | MATCH | `e2e_finding_triage.py --note <frozen copy>` |
| 22 | Latest release is 0.8.1, which still has the guard and watchdog; the image publishes only on release | GitHub release published 2026-09-18T00:38Z; PyPI 0.8.1; `v0.8.1` has `running=` and the strand constant; `publish-image.yml` triggers only on release or dispatch | MATCH | gh api; PyPI; `git grep v0.8.1` |
| 23 | "every installed canopy still has the guard" (`:11288`) | The JuniperCanopy1 editable install points at the primary checkout, which has been at `25c5c887` since 2026-10-09 07:41 CDT | MISMATCH | `direct_url.json`; reflog |
| 24 | "Not verified live, and stated with each status" (`:11290`) | Only F-058's Status names item 25; no Status names cascor training or dash 4.4.1 | MISMATCH | `:8256-8267`, `:9144-9152`, `:10737-10744` |
| 25 | Item 24 DONE | The required push-order walk was not added, and the phase's own condition for owing it is met | MISMATCH | `:11243-11245`; release-trace source |
| 26 | Item 18: "set by the page's slowest early request" | The bound is `min(120, max(30, 3 × longest round trip ever seen))` | MISMATCH | `:585-587` |
| 27 | README:253, parent "T-apply CONTAINED (its release…)" | No clamp was ever set on that page | MISMATCH | `raw.gate` |
| 28 | Self-test 28 of 28; totals reproduce 912/0/845; 16 cores; load 2.1–5.6; trio pids and start times | Same; load read 2.08–5.63 | MATCH | re-run; `nproc`; load files; `ps` |
| 29 | README: "reached 6.5" during run 1; "each had used about a core" | No artifact | UNTRACEABLE | — |

FINDINGS

1. **MAJOR.** Item 24 is closed although its own exemption condition is met.
   - **Ledger text:** "**Item 24 is DONE.** … The readers' push-order comparison that item 24 asked for before these runs was not added … It is owed again only if a guarded lane is traced (this phase traced one, the parent's training demo leg: 356 disabled episodes, no alternation break)." (`:11561-11566`)
   - **Evidence:** Item 24 (`:11243-11245`) asked for three things before the runs: a push-order walk compared with the type selection, exit 2 on any difference, and a `--self-test` that refuses an alternation break. The release trace @`9d514232` has none of them. Its docstring still says a disable/enable pair "leave[s] no break and [is] not caught". Phase 12 uses that trace on the guarded parent leg ("read by the release trace"; "354 releases, 353 own"), and its "no alternation break" is the innermost-records count that item 24 called insufficient. My approximate walk (`push_walk.py` in my scratch directory) finds 713 = 713 changes in the same order, so the reading likely survives. Nothing in the ledger records a walk.
   - **Fix:** Record a walk on `f058-census-demo-training-parent-4f69524b.json`, or keep item 24's instrument repair owed. Either way, remove the self-contradiction.
   - **Changes number/disposition/action?** yes (an owed action).

2. **MINOR.** The limits are not "stated with each status".
   - **Ledger text:** `:11290-11291`.
   - **Evidence:** The F-055 and F-068 Status bullets state none of the three limits. F-058's Status states only item 25. "The three statuses" section is the same.
   - **Fix:** Put the three limits in each Status bullet.
   - **Changes number/disposition/action?** no.

3. **MINOR.** The F-058 census runs have no same-session parent control.
   - **Ledger text:** "each beside its first parent `4f69524b`, so each pair differs by canopy#731 alone" (`:11266-11267`), and README:17.
   - **Evidence:** Both 25-minute census runs, which carry the F-058 evidence and F-068's idle windows, ran on `:8052` only. The only same-session parent control for F-058 is the demo-training census (1 of 357 evicted).
   - **Fix:** Exempt those two runs and name their controls (Phase 11's 2026-10-05 runs and the demo parent census). Correct README:17.
   - **Changes number/disposition/action?** no.

4. **MINOR.** Not every prediction was written before its run.
   - **Ledger text:** `:11268-11269`, `:11502`, and the heading at README:38.
   - **Evidence:** README:40 says the predictions were written at 06:20, which was after run 1 started. The census `log()` prints with `flush=True`, so "T-apply: MISSED" was on disk at 06:15:18. Run 1's prediction "MISSED or NO-EFFECT" followed that observation; the branch runs had read NO-EFFECT.
   - **Fix:** State the exception for census run 1.
   - **Changes number/disposition/action?** no.

5. **MINOR.** "Recovered only by the watchdog" is true only for an untouched page, and the cost comparison understates the merge's cost on an interactive page.
   - **Ledger text:** `:11438`, `:11448-11449`, `:11283`.
   - **Evidence:**
     - On `4f69524b` the metrics lane is gated (`:474`). On every tab or Apply change the gate writes `clamped || (tab !== null && tab !== activeTab)` (`:2491`), which re-enables the stranded lane.
     - The guarded feeder's second Input re-requests on a display-mode change (`:4762`).
     - On `25c5c887` none of these helps: the pacer returns `no_update` while `!acked && now - issuedAt < staleMs` (`:588`), and that check runs before a mode change is considered.
     - Run 1's 7.1 s recovery has no recorded watchdog fire.
   - **Fix:** Qualify the claim with "on an untouched page", and say that only the stale bound or a reload recovers the merge.
   - **Changes number/disposition/action?** no.

6. **MINOR.** Item 18's restatement narrows the stale bound.
   - **Ledger text:** "set by the page's slowest early request: measured here at 30.1–35.2 s" (`:11573-11574`).
   - **Evidence:** The bound is set by the longest round trip ever seen (`Math.max`, `:585`), capped at 120 s. A slow request after a restart raises it. A restart that outlasts the bound also fails the stale re-issue, which then waits another bound.
   - **Fix:** Restate the bound as above, keeping the measured range as one example.
   - **Changes number/disposition/action?** no.

7. **MINOR.** Item 0 and item 25 drop parts of what was owed.
   - **Ledger text:** "What it asked for and did not get: … (item 25)" (`:11559`); "since the pacer issues nothing while the clamp holds" (`:11570`); "T-apply cannot reach a request" (`:11491`).
   - **Evidence:**
     - Phase 9's item 0 required the allow-arm verification "before its consensus rounds, PR and merge" (`:9719`). It was first driven on 2026-10-10, after the 2026-10-09 merge.
     - `HANDOFF_2026-10-03_canopy-consolidated.md:132` puts item 25 "with its tests", which also did not happen before the merge.
     - Phase 11's item 25 includes "the end of an Apply (with the clamp defeat)" (`:11251`). The re-aim drops it, although the merge's census did observe it. In run 2, the clamp was set at 659,860 ms and request 139 was answered at 660,436. In the demo census, the clamp was set at 374,132 and request 250 was answered at 374,433. In both, the lane stayed disabled until the clamp's release about 61 s later.
   - **Fix:** Record that the merge preceded the allow-arm drive and item 25. Record the two completions under the clamp as live "no clamp defeat" evidence.
   - **Changes number/disposition/action?** no (item 25 wording only).

8. **MINOR (the phase could state this more strongly).** F-025 fails on a slow page in every released canopy, and this is now driven, not inferred.
   - **Ledger text:** "is answered on the merge" (`:11481-11482`); item 27 (`:11586-11588`).
   - **Evidence:** The parent never enabled the button (0 of 85 samples). This establishes what Phase 8 inferred and Phase 9 called "not established" (`:9675-9677`). `v0.8.1`'s status-bar feeder has the same Input (`fast-update-interval`) and the same Live Switch Output.
   - **Fix:** State the regression on pre-#731 code and add F-CANOPY-025's slow-page allow arm to item 27.
   - **Changes number/disposition/action?** no.

9. **MINOR.** The README mislabels the parent's T-apply, which also exposes a census defect for Lane A.
   - **README text:** README:253.
   - **Evidence:** The parent page's `raw.gate` holds 6 writes and none of them is `true`; each merge page has one. `census_v2_live.py:239-249` skips the clamp when its first wait times out but still fires and scores the release. That makes the parent's "T-apply" a bare gate write, in effect a second T-gate. README:252 also gives the wrong reason for the merge demo's T-apply MISSED: its clamp was set.
   - **Fix:** Reword both rows and report the census defect to Lane A.
   - **Changes number/disposition/action?** no.

10. **NIT.** The merges did not bring in #730 (`:11320`); it was the branch's base. **Fix:** drop #730. **Changes:** no.
11. **NIT.** "the apply clamp alone" does occur, at `test_poll_gating.py:255`, quoted inside a correction note (`:11337`). **Fix:** "occurs only as quoted". **Changes:** no.
12. **NIT.** `:1038` and `:1113` are the WebSocket transport, not `completeJob()` (`:11439`). **Fix:** cite `:931` only, "on the HTTP transport". **Changes:** no.
13. **NIT.** "every installed canopy" (`:11288`) is too broad; "code that is gone" (`:11489`) is gone only from `main`. **Fix:** say "every released canopy" and "gone from main". **Changes:** no.
14. **NIT.** The parent's one eviction (`:11383-11386`) had no re-enable before it. The lane was disabled from 252,647 to 255,093 ms, and request 110 was requested at about 252,849 with no enable, fire or gate write in between. T-tab's gate write (250,266) preceded request 109's dispatch, and T-tab's TOOK read false. The late release is F-058's mechanism, but the trigger of the eviction is unidentified. "2.4 s later" is 2.24 s after the eviction. **Changes:** no.
15. **NIT.** "The pacer issues nothing under the clamp" (`:11374`, `:11491`, `:11570`) holds only for ticks. The display-mode Input (`:2680`) still issues an `extra` request under the clamp. **Changes:** no.
16. **NIT.** F-CANOPY-067's entry still says a Full History page "fetches once every ~27-37 s" (`:10246`). It is uncorrected; `main` measured 24.0 s. **Changes:** no.

WHAT YOU COULD NOT CHECK
- Whether each instrument's rule predates its first run (everything lands in one commit, so there is no history).
- The GHCR image contents. I avoided Actions run listings because they carry commit author fields.
- Whether the verify worktrees were clean at launch.
- The README claims "reached 6.5", "about a core" and "No leg posts to cascor or data" (no artifact).
- A same-day parent F-058 census, because none exists.
- dash 4.4.1 and cascor training, which nobody ran.
- The recovery paths in finding 5 are derived from source, not driven.
- My walk in finding 1 approximates item 24's instrument; it has no exit 2 and no self-test.

SECRETS/PII: I printed no environment variables, tokens or credentials and sent nothing anywhere. GitHub reads used GraphQL with selected non-author fields, plus check-runs and releases filtered by `--jq`; I read no `git log` author lines and no `git show` headers. One near-miss: the PyPI JSON I fetched to read canopy's version also contains the package's author-email metadata; I neither printed nor sent it. No other slips.

---
