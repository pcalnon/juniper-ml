<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 2 — validator reports (verbatim)

Round 2 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 4dc1c917 (round 1's pass and additions applied to 9d514232), 2026-10-10. Two lanes, briefed on round 1's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R2{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round2_corrections.py.

## Lane 12-R2A (measurement re-creation, on round 1's corrections)

*agent `a9c5194dee968034c` · round 1 · last-assistant-text (not resumed) · 13644 chars*

**VERDICT: SOUND-WITH-FIXES.** The correction pass replays byte for byte. Every number it introduced or changed re-derives from the transcripts, using my own readers first and the repo's second. The four instrument changes do what the ledger says. One MINOR finding (F-CANOPY-069's P2 rationale covers only one of its two limbs) and six NITs; none changes a number.

L = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, R = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`, both read at `4dc1c917`. Canopy files were read at the stated pin with `git -C juniper-canopy show`. My scripts are in `bin/` under my scratch directory (`…/scratchpad/lane12R2A.LFK2b7`).

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Pass replay on the three files at `9d514232` | 75 substitutions (53 in L, 21 in R, 1 in the injector); all three outputs byte-identical to `4dc1c917` | MATCH | `corrections.py --check`: "all 75 substitutions match once"; `cmp` identical ×3; sha256 `256ef80f…`, `b99b6aa8…`, `77001385…` |
| F-CANOPY-069, merge: 30.1–37.1 s to the next request, 34.9–42.0 s to the next `tick`, re-issue to tick 4.7–6.0 s, status bar 36.9/37.1 → 41.8/42.0 s | 30.071–37.076; 34.856–41.961; 4.724–5.982; 41.828 and 41.961. Every next request is `stale` | MATCH | `bin/inj_reader.py` over each leg's `requests` in `2026-10-10_failure_injection.json` and `…_run2_shim.json`; claim_checks item 4 agrees |
| Parent: 500 retried 1.4–3.9 s; status/abort 0.9 s; metrics/abort 7.1–40.5 s with a fire in all 3 shim cases; merge "about ten times" on metrics/500 | 1.381–3.941; 0.909; 7.145–40.474 with fires at 20.538/35.094/38.157; 31.1–34.1 vs 3.1–3.9 s (about 9.4×) | MATCH | same reader |
| Bounds 34.0 / 36.4 / 30.0 s | 3×11330.3 ms, 3×12134.8 ms, then the 30 s floor | MATCH | `max_rtt_ms_before` |
| Canopy refs at `25c5c887` | `:464-506` is the comment above `_METRICS_STORE_REQUEST` (`:507`), cost at `:504-506`. `:581-585` raises the bound on acked requests only; `:587` is the bound. `:588` checks the bound before `:593` handles a mode change. `canopy_constants.py:412` = 1000 ms | MATCH | `git show` at the pin |
| Canopy refs at `4f69524b` | `:474` `(_METRICS_STORE_INTERVAL, None)`; `:2491` `clamped \|\| (…)`; `:4762` the display-mode Input; `:2550` clears `__metricsStoreDisabledSince` before `return false` | MATCH | `git show` at the pin |
| Releases and install | `v0.8.1:3743-3763` has the parent's feeder decorator, identical. v0.8.0 and v0.8.1 carry the guard and the watchdog; v0.7.0 has neither. Latest release v0.8.1, 2026-09-18T00:38Z. `JuniperCanopy1` is an editable install of the canopy checkout, now at `25c5c887` | MATCH | `git grep` at the tags; `gh api …/releases/latest --jq`; `direct_url.json` |
| canopy#731's `[Unreleased]` CHANGELOG entry discloses the cost | "One cost" at `CHANGELOG.md:255-258` | MATCH | `git show 25c5c887:CHANGELOG.md` |
| Rating P2 under plan §6.3 (`notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`) | Supported for the measured limb; the second limb is not argued | partial | Finding 1 |
| New demo-leg cadence rows | Merge: 1.85 s (0.83–4.96, n 79); fetch 2.06 s (0.18–3.57, n 17); skip 0.48 s (0.04–1.98, n 63); period **9.5 s** (7.0–11.9, n 15). Parent: 2.45 s (1.37–7.05, n 54); fetch 3.23 s (0.23–5.80, n 11); skip 0.84 s (0.30–2.25, n 44); 13.4 s (12.0–17.1, n 9). Predictions stamped 13:32:07Z and 13:35:32Z; runs 08:32–08:39; ranges overlap | MATCH | `bin/gate_check.py` recomputes all of these from `requests` |
| `predicted_fetch` vs canopy's own handler gate, demo legs | 0 of 80 (merge) and 0 of 55 (parent) disagree. No request falls in Lane 12-A3's divergent cases (merge: tick or extra only, seq ≥ 21; parent: one changedPropId, n > 0) | MATCH | rule from `25c5c887:8059-8064, 8113` and `4f69524b:4772, 7945`. Lane 12-A3 checked the trio legs at 07:59, before these runs; the conclusion holds anyway |
| Parent control on `:8053` | 20/269; 263/20/1 open; cycle 5.107–5.532 s; in flight 2.966/4.719 s; 275 releases (255 own, 20 late, 0 unassigned or ambiguous); 285 episodes, median 2893 ms. 7 fires, lane enabled 13 055–14 824 ms of the 30 s before each. Runs [57-58], [69-74], [204-207], [234-241] (2, 6, 4, 8), each begun by a fire during its first request; T-gate followed by fires at +15.0 and +74.6 s; idle 108 answered / 12 evicted. T-apply `clamp_applied` true, gate wrote `true` at 667 778 ms. Replay at 5000 ms: median 8 over 500 phases, jittered median 1, zero in 90. Load 4.53/6.61; prediction 13:39:20Z | MATCH | `bin/my_census_reader.py`, then `2026-10-10_pacer_census_totals.py`, the release trace and the replay |
| Old release trace crashes on the control | TypeError at `cur["tEnd"] - t` (request 284 open at a fire) | MATCH | release trace at `9d514232` |
| Figures `2026-10-10_phase12_round1_claim_checks.py` derives | Request 139 answered +576 ms after the set (659 860 ms), lane enabled +61.206 s; request 250 +301 ms; run 1 had none in flight. Request 110 entered at 253 126 ms, 476 ms after 109; lane disabled since 252 647 ms with no enable, fire or gate write between; T-tab's write at 250 266 ms came before 109; T-tab took false. Drive: 30.567 / 29.869 s; parent's last start 53.0 s before its last finish | MATCH | `bin/clamp_and_110.py`, my drive reader; then the script itself (exit 0, agrees) |
| Counts 80/56/1/2/21; 4 open P1; 17 open P2; F-CANOPY-069 open | Same; F-CANOPY-069 reads `OPEN P2` | MATCH | `e2e_finding_triage.py --note <copy of L>` |
| Item 24's repair | Walk equals selection on all 11 transcripts (617, 610, 713, 571, and 3 in each of 7 pacer runs). `--self-test` 7/7 on both 2026-10-05 runs and the control. Parent demo leg: (b) and (e) "cannot run", the other five pass. Known answers PASS. My own mutations — a non-thunk disable/enable pair inserted, a middle pair re-typed, an innermost record made non-thunk under a thunk re-log (backdated) — each give exit 2 from the trace, `--self-test` and the replay; a harmless re-type changes no exit | MATCH | `bin/run_trace_all.py`, `bin/my_mutations.py` |
| Census T-apply change | Only the branch where the first wait fails changes: it now records MISSED, sends no release and skips the 4 s hold and second wait; the field `clamp` becomes `clamp_applied`. The parent demo leg's first wait could not succeed (no request in flight ≥1.5 s in 310–430 s; request 211 was caught by the 1.0 s wait at 438 886 ms) | MATCH | diff; raw records |
| Shim: the clock-start field is always null | `:2550` clears it before `return false`; dash 4.2.0 runs the clientside function inside `__execute` (`:1251`, `:1465`) before dispatching AddExecuted (`:2676`/`:2707`). Null at all 28 fires of the 2026-10-05 runs, the control's 7 and Lane 12-A3's 2 | MATCH | `bin/find_census.py`; Lane 12-A3's `fi_live.json` |
| Archived probes are the lanes' own; CodeQL edits change nothing computed | Re-running the archiver and the CodeQL fixes on the lanes' scratch copies reproduces all 39 files byte-identically. Prescreen: 39 alerts before, 0 after. Headers: 29 amended, 10 verbatim. 26 of the 29 edited probes give identical output before and after on the same inputs | MATCH | `bin/cmp_dirs.py`, `bin/run_probe_pairs.py` |
| Hand load readings 6.14 and 6.45 are in the orchestrating session's transcript | Found as `/proc/loadavg` lines at 11:12:06Z and 11:12:35Z | MATCH | `grep -o` on the session transcript |
| Lane 12-A3's route delay and the 39 clientside hashes | 12–686 ms, medians 102 / 412 ms; failures settled 0.708–2.089 s after the route stamp. Capture holds 39 clientside callbacks; Lane 12-A3's log: tree 39, 0 differ | MATCH | archived A3 probes on `fi_live.json`; `cs_orig_vs_8052.log` |
| Run 1 timing; item 4 "10–30 %"; self-test 28/28 | Run 1 started 06:03:08, predictions 06:20, `T-apply: MISSED` logged 06:15:18; the wrapper was committed in `0174c3dd` (2026-10-08). 10.4 % and 29.1 %. 28/28 | MATCH | logs; `git log --format`; self-test run |
| Consensus record vs the verbatim round-1 reports (`reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md`) | Verdicts, MAJORs, the refuted point and the slips are faithful. Attribution leaves out concurring lanes (12-B1 also found the renderer citation and run 1's prediction timing; 12-A3 the "7–41 s"; 12-B2 the demo T-apply) | MATCH (incomplete, not false) | the reports |
| Items rows 31–36 | see Findings 2–7 | MISMATCH or UNTRACEABLE | — |

**FINDINGS**

1. **MINOR. F-CANOPY-069's P2 rationale covers only the measured limb.**
   - Text (L:11563): "canopy#731 documents the cost … so it breaks no documented behaviour; it delays a page's recovery … by half a minute or more".
   - Evidence: the entry's second limb ("a page whose round trips rise above that bound applies nothing", L:11549, which the entry calls "F-CANOPY-055's symptom") is disclosed nowhere. canopy's disclosure names only the failure wait (`25c5c887:504-506`; `CHANGELOG.md:255-258`). canopy#731's own entry promises "The top status bar applies its periodic responses again" (`CHANGELOG.md:213`). F-CANOPY-055 is P1, and its FIXED Status (L:8256-8269) does not state this limit.
   - Fix: give the second limb its own reason (derived from source only, beyond any page driven, and no worse than the parent, which fails above 1 s), or put it to the owner. Add the limit to F-CANOPY-055's Status.
   - Changes a number: no. Disposition: only if that limb is re-rated.
2. **NIT. A false universal in R's Triggers bullet.**
   - Text (R:313): "T-gate MISSED (no request stayed in flight the 1.5 s it waits for, within its 120 s)".
   - Evidence: in `f058-census-demo-training-merge-25c5c887.json`, request 166 was in flight 246 949 → 248 546 ms (1.597 s), inside T-gate's wait (168.7–288.7 s). It was past 1.5 s for only 97 ms, shorter than the census's ~100 ms poll.
   - Fix: "its poll caught none". Changes: no.
3. **NIT. The demo legs did not train for run 1's first nine minutes.**
   - Text (L:11390): "the demo legs trained … for census run 1's first nine minutes".
   - Evidence: `:8058` and `:8059` came up at 06:07 (R's timeline; build_date 11:07:02Z and 11:07:10Z). Run 1 began 06:03:08, so they trained in its 4th–9th minutes.
   - Fix: "until 06:12:20, nine minutes into run 1" (as L's table intro already says). Changes: no.
4. **NIT. A model-class switch also recovers the merge's metrics lane.**
   - Text: "A page in use does not recover sooner" (L:11561); "only the bound or a reload recovers it" (L:11545); also L:11310 and R:262.
   - Evidence: canopy's own comment (`25c5c887:494-498`) says a live/one-shot model switch rebuilds the tab container (`suppress_cascade_tabs`, `:2893-2900`) and the renderer's initial call re-requests the metrics feeder. That call acks the outstanding `seq` (`:4930-4933`), so the pacer resumes before the bound. This is from source; I did not drive it.
   - Fix: add that path for the metrics lane. Changes: no.
5. **NIT. The record credits a script with checks it does not make.**
   - Text (L:11745): "Re-derived … (`…claim_checks.py`): … the pacer's lines at `25c5c887` …, `:474`, `:2491`, `:4762` …, `canopy_constants.py:412` …, `v0.8.1` …".
   - Evidence: the script reads transcripts only and checks no canopy line. The values themselves are correct.
   - Fix: attribute that bullet to a by-hand `git show`. Changes: no.
6. **NIT. Only one comparison tool reduces a clientside function to a flag.**
   - Text (L:11405, R:25): "Both comparison tools reduce a clientside function to a flag".
   - Evidence: `2026-10-08_compare_canopy_wiring.py` `_norm` keeps no clientside field at all; only `2026-10-10_dash_dependencies_diff.py:35` keeps a flag. The conclusion (neither can see a change inside a pacer) still holds.
   - Changes: no.
7. **NIT. The parent's guarded lane did not retry on the next tick.**
   - Text (L:11549): "where canopy#613's guard retried a non-OK reply on the next tick".
   - Evidence: the guarded lane's 500s were retried after 3.277, 3.941 and 3.136 s. All three read DIFFERS under the injector's own "next tick, < 3 s" rule, and Lane 12-A3's re-run gave 3.75 s, about 2.8 s after the page received the 500.
   - Fix: give the measured 3.1–3.9 s. Changes: no.

**WHAT I COULD NOT CHECK**
- Three edited probes were not run, because they need the canopy app built or drive a live page (`cs_from_tree`, `gate_check`, `latency_probe`). Their edits are with-blocks or a dead assignment (`t_nav`), so I checked them by reading.
- The 39 clientside hashes against the merge's tree: I relied on Lane 12-A3's log.
- That the lanes' scratch copies equal what they ran at the time.
- "With no page open" and "no other check driving a page", beyond the logs' timestamps.
- That predictions and verdict rules came before their runs, beyond the logs' own stamps (everything is in one commit).
- The model-switch recovery path, which I read from source only.

**SECRETS/PII:** No environment variables, tokens, credentials or email fields were printed, requested or sent, and PyPI was not fetched. Near-misses and slips:
- `git log --format='%h %ad %s'` printed author dates, but no names or emails.
- Grepping the orchestrator's session transcript printed only two load-average lines and their timestamps.
- Slip: two repo scripts I ran, `2026-10-10_push_order_repair_known_answers.py` and the CodeQL fixes (run on my scratch copy), created and removed their own temporary directories under `/tmp`, outside my `mktemp -d` directory.

Changed: nothing in any repo. All Python ran with `-B`, all writes went to `…/scratchpad/lane12R2A.LFK2b7`, and the worktree's `git status` is unchanged.

---

## Lane 12-R2B (analysis review, adversarial, on round 1's corrections)

*agent `a7968379148fd4ed3` · round 1 · last-assistant-text (not resumed) · 13611 chars*

**VERDICT: SOUND-WITH-FIXES.** Every new number re-derives and the pass replays byte for byte. Item 24's repair does what item 24 asked. One MAJOR finding: F-CANOPY-069's title and rating carry a limb taken from the source that canopy#731 does not disclose, that is not a regression against the parent, and whose symptom the ledger rates P1 in F-055. It changes two statuses' stated limits and the owner's question, so §4 of the consensus procedure needs a round 3 on that fix.

Short names used below:
- `EVIDENCE.md:N` is the ledger `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at 4dc1c917.
- `README:N` is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at 4dc1c917.
- `dm` is canopy's `src/frontend/dashboard_manager.py`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| The pass replays: 53 ledger, 21 README and 1 injector substitutions | 75 applied to 9d514232's three files give 4dc1c917's, byte-identical | MATCH | My replay in scratch |
| Counts: 80 / 56 / 1 / 2 / 21; 4 open P1; 17 open P2 | Same | MATCH | `e2e_finding_triage.py` on the 4dc1c917 ledger |
| Merge: 30.1–37.1 s to the next request; 34.9–42.0 s to the next tick; the tick 4.7–6.0 s after the re-issue "in all nine"; F-055's 41.8 / 42.0 s | 30.071–37.076; 34.856–41.961; 4.724–5.982 (9 of 9); 41.828 / 41.961 | MATCH | Both injection JSONs |
| Bounds 34.0 / 36.4 s; run 2 at the 30 s floor | 3×11.33, 3×12.13, and 3×9.71 = 29.1 → 30 | MATCH | Same |
| Parent: a 500 retried in 1.4–3.9 s; metrics aborts 7.1–40.5 s; fires at 20.5 / 35.1 / 38.2 s | Same | MATCH | Same |
| Parent control census: 20 / 269 evicted / resolved; 263 / 20 plus 1 open; 275 releases (255 own, 20 late, 0 unassigned) | Same | MATCH | Release trace at 4dc1c917, run on the control transcript, and its log |
| Control (cont.): 285 disabled episodes, median 2.9 s; 7 fires with the lane enabled 13.1–14.8 s of the 30 s before each | 285, median 2.893 s; enabled 13.06–14.82 s | MATCH | Same |
| Control (cont.): eviction runs of 2 / 6 / 4 / 8, each begun by a fire; T-gate's two fires at +15 s and +75 s | Runs begun by fires at 307.7, 367.3, 1127.9 and 1278.0 s; T-gate fires at +15.0 and +74.6 s | MATCH | Same |
| Control (cont.): load 4.53 / 6.61; 08:39–09:04, "an hour after" run 2 | Same; 61 min after run 2 ended | MATCH | Control log |
| Control `--self-test` 7/7; walk of 571 changes; replay median 8 fires vs 1, no fire in 90 of 500 | Same | MATCH | My runs |
| "All eleven census v2 transcripts": walk equals the type selection | Exactly 11 exist; 617 / 610 / 713 / 571 / 3 (×7); 0 differences each | MATCH | My runs on every transcript |
| `--self-test` 7/7 on both 2026-10-05 runs and the control; on the parent's demo leg (b) and (e) cannot be built and five pass | True, but that transcript's self-test exits 1 (FAIL), as do all seven pacer transcripts; not stated | MATCH (incomplete) | Same |
| Push-order known answers | Original 0/0/0; re-typed 2/2/2; dropped 2/2/2 | MATCH | My run |
| Item 24's three asks: both readers walk in push order, compare with the type selection and exit 2 on a difference; `--self-test` refuses a break | All present at 4dc1c917. Its "before those runs" was not met; the ledger discloses that | MATCH | Diff 9d514232 → 4dc1c917 |
| Clock-start field always null; "no transcript holds a clock start" | Null at 28 (2026-10-05 runs) + 7 (control) + 2 (Lane 12-A3's scratch) + 5 (synthetic check); the watchdog clears it at `dm:2550` (4f69524b). Already recorded in Phase 11's `f058-census-v2/2026-10-05_RESULTS.md:56` | MATCH | My scan of every report JSON |
| Completions under the clamp | Request 139 answered +0.576 s after the set; request 250 +0.301 s; none in flight in run 1; the parent's demo leg has no `true` gate write | MATCH | Transcripts |
| Demo-leg full-mode cadence: merge 9.5 s (7.0–11.9, n 15), parent 13.4 s (12.0–17.1, n 9) | Merge median 9.53, cycle 1.845 s; parent 13.42, cycle 2.455 s; predictions are the first line of each log | MATCH | Logs and JSONs. Full mode ignores `ws_live` (`dm:8107`) and refetches when seq % 5 = 0 (`dm:8113`) |
| Pacer: only an acknowledged request raises the bound; the bound is checked before a mode change | `dm:581-586`; `:588` precedes `:593` (25c5c887) | MATCH | Source |
| The whole of F-069 is "the cost canopy#731 discloses" | #731 discloses only a failure outside the feeder's `try` (`dm:504-506`; `CHANGELOG.md:255-258`). Its headline promises the bar "applies its periodic responses again" (`CHANGELOG.md:214`) | MISMATCH (second limb) | Source at 25c5c887 |
| "Only the bound or a reload recovers it" | A live/one-shot model switch also recovers the metrics lane: re-mounting the metrics store re-runs the feeder, which acks the outstanding request | MISMATCH | `dm:494-498`, `:2893-2900`, `:4908-4916`; `CHANGELOG.md:225-227`; dash 4.2.0 `dash_renderer.dev.js:6967-6981` |
| "Now stated in each status" | F-068's Status names only headless Chromium and dash 4.2.0; F-055's names neither item 25 nor the growing-history regime | MISMATCH | `EVIDENCE.md:10746-10757`, `:8256-8269` |
| 0.8.1 has the guard and watchdog "as 0.8.0 did"; 0.8.1's status-bar feeder | Guard at v0.8.0 `dm:4369` and v0.8.1 `dm:4376`, watchdog in both; v0.7.0 has neither. v0.8.1 `dm:3743-3763` has the same Input and Output. The switch is written from `fast-update-interval` in v0.7.0, v0.8.0 and v0.8.1 | MATCH | `git show <tag>:…` |
| Latest release; the `JuniperCanopy1` install | v0.8.1, published 2026-09-18T00:38:14Z; editable install pointing at the canopy checkout, at 25c5c887 | MATCH | `gh api releases/latest`; `direct_url.json` |
| Line cites: parent `:474`, `:2491`, `:4762`; `canopy_constants.py:412`; 39 archived probes | All as cited; 3 + 11 + 20 + 1 + 4 = 39 | MATCH | Source |
| Round 1's findings | All taken in some form. B1-5 (a limit) was turned into F-069's title (finding 1); B2-8, B2-3 and B2-14 were narrowed or mis-stated (finding 8) | — | Reports file |

**FINDINGS**

1. **MAJOR — F-069's second limb.**
   - Text: "…and a page whose round trips rise above that bound applies nothing until they fall (P2, canopy repo; the cost canopy#731 discloses, measured in Phase 12 and filed in round 1 of its review, Lane 12-B1; OPEN)" (`EVIDENCE.md:11549`).
   - Not disclosed: canopy#731's comment and CHANGELOG name one cost, a failure outside the feeder's `try`. Its CHANGELOG headline promises the opposite of this limb.
   - Not measured: the entry itself says "by the source, not driven" (`EVIDENCE.md:11346`, `:11556`), yet the title says "measured in Phase 12". The ledger's form for a source-only finding puts "pending a live drive" in the title (F-CANOPY-067).
   - Not a regression: on these legs the parent's bar applied nothing at all (0 of 118). The parent's watchdog re-requests over any request older than about 30–40 s (`dm:2533-2551` at 4f69524b). So this is a residual limit of F-055's fix (and of F-058's symptom) at a 30–120 s threshold. The ledger states such limits beside the fix rather than filing them (canopy#613's cost, `EVIDENCE.md:6979`; F-055's first fix, `:8903`).
   - Unrated: it is F-055's symptom, which the ledger rates P1, and the "Why P2" basis does not reach it.
   - Missing elsewhere: F-055's and F-058's Status bullets do not carry it, and "What the evidence cannot support" omits it.
   - Mis-attributed: Lane 12-B1 proposed it as a stated limit (its finding 5), not as part of the filed finding (its finding 2).
   - Fix: scope F-069 (title, measured bullet, owner question) to the first limb. State the second limb in F-055's and F-058's Status as a limit taken from the source and not driven, add the drive to item 28, and list it under "cannot support". Alternatively keep it in F-069, marked pending a live drive and rated against F-055's P1.
   - Changes a number/disposition/action: yes.

2. **MINOR — the "Why P2" basis is circular.**
   - Text: "canopy#731 documents the cost … so it breaks no documented behaviour … The ledger files the regressions its fixes cause (F-CANOPY-059)" (`EVIDENCE.md:11563-11567`).
   - Evidence: the basis is the change's own comment plus an unshipped CHANGELOG entry. Whether a CHANGELOG counts as documented is the open Phase 10 owner question, on which F-068 and F-065 are rated conditionally.
   - Item 26 still stands (`EVIDENCE.md:11265`) and requires checking every open finding against canopy's manual; that check was not made. The manual at 25c5c887 says "Fast Updates (1 second): Status indicators, training metrics" (`docs/USER_MANUAL.md:175`) and "Store updated every second" (`:321`).
   - My reading: P2 holds for the first limb, because the ledger counted F-055 FIXED at a roughly 5 s applied cadence, so it treats the manual's 1 s as nominal. Filing is defensible because that limb is slower than a working baseline. F-059, an undisclosed bug, is the wrong precedent.
   - Fix: state the manual check and the distinction from the inline-cost precedents.
   - Changes a number/disposition/action: no.

3. **MINOR — "only the bound or a reload recovers it" is false** (`EVIDENCE.md:11543-11545`, `:11310-11311`, `:11561-11562`; `README:262`).
   - Evidence: as in the TABLE row. A live/one-shot model switch rebuilds `visualization-tabs` and re-runs the feeder, which acks the outstanding request. canopy#731's own comment and CHANGELOG name this path. This comes from the source, not a drive.
   - Fix: "the bound, a reload, or (metrics lane) a live/one-shot model switch".
   - Changes a number/disposition/action: no.

4. **MINOR — F-069's measured comparison is one-sided.**
   - Text: "On the parent … a 500 was retried in 1.4–3.9 s and a network abort on the status bar in 0.9 s" (`EVIDENCE.md:11553-11555`).
   - It omits the parent's metrics-store aborts, 7.1 / 22.8 / 37.5 / 40.5 s against the merge's 30.1–35.2 s, so a network failure shows no measured regression.
   - The parent's status-bar retries applied nothing on these pages (0 of 118).
   - The measured regression is non-OK replies on the metrics store: 34.1 / 31.7 / 31.1 s against 3.3 / 3.9 / 3.1 s.
   - Fix: add both points.
   - Changes a number/disposition/action: no.

5. **NIT — "now stated in each status" / "Each Status bullet now says so"** (`EVIDENCE.md:11319`, `:11607`, `:11725`).
   - F-068's Status omits cascor training and the legs; F-055's omits item 25 and the growing-history regime. This is the claim round 1's B1-3 and B2-2 flagged, now asserted as fixed.
   - Changes a number/disposition/action: no.

6. **NIT — "canopy#731 shortened it by about 10–30 %"** (`EVIDENCE.md:11845`) is causal from one window per leg, run in sequence.
   - The demo pair's load differed: the merge ran from 2.53 to 5.36, the parent from 5.25 to 5.00.
   - The trio's 24.0 s lies inside the parent's own 12.9–29.2 s, the same data round 0 read as "did not shorten it materially".
   - "Which Lane 12-A3 checked" (`EVIDENCE.md:11587`) refers to the trio transcripts; the demo runs did not exist yet.
   - "Holds": 4 of the merge's 15 periods are above 10.0 s.
   - Changes a number/disposition/action: no.

7. **NIT — "Reused, unchanged for the runs above"** (`EVIDENCE.md:11672`) is false for the parent control. Its transcript has `clamp_applied: true`, and `README` says it ran "after round 1's T-apply repair". The change had no effect there.
   - Changes a number/disposition/action: no.

8. **NIT — the Consensus record mis-states three round-1 items.**
   - B2-8: "every released canopy" was narrowed with no reason given. The reason offered belongs to finding 13 (pre-#613 releases have no guard), and the switch failure needs no guard: v0.7.0 and v0.8.0 have the same feeder. The pass's own comment at `…round1_corrections.py:359` says "every release".
   - B2-3: B2 said the merge's runs had no "same-session" control. The record says "same-day control … lacked", as if the new run filled that gap.
   - B2-14: B2's 252.85 s is request 110's request time, which is the same event as request 109's eviction. 253.13 s is when 110 entered `watched`. Both are right; the record calls B2 wrong.
   - Changes a number/disposition/action: no.

9. **NIT — "seen live twice on the merge with no defeat"** (`EVIDENCE.md:11628`, `:11833`) is a zero by construction. The merge has no `running=` guard, and the gate is the lane's only writer. This is the same reason the pass calls the fire count zero by construction.
   - Changes a number/disposition/action: no.

**WHAT YOU COULD NOT CHECK**
- Nothing was driven, per the rules. The second limb, the model-switch recovery path and the parent's recovery on a page in use all rest on source, plus dash 4.2.0's initial-call rule.
- The published image's contents, and the PyPI wheel (fetching PyPI's JSON is forbidden).
- When predictions and docstrings were written, beyond the log stamps; everything is in one commit.
- Whether the demo-leg period holds over a longer training run.
- Lane 12-A3's two fires were read from its surviving scratch directory, which is not an archived artifact.
- Trio process ids at run time.

**SECRETS/PII:** No slips. I printed no environment variables, tokens or credentials, and requested no email field. GitHub: two release GETs, filtered with `--jq` to tag and date. No PyPI fetch. Git was used only as `show <rev>:<path>`, `ls-tree`, `diff --stat`, `grep`, `tag --list`, `rev-parse` and `log --format='%h %s'`. I read Lane 12-A3's scratch file read-only. **Changed:** no tracked file. All writes are under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12r2b.loIQUO/`.

---
