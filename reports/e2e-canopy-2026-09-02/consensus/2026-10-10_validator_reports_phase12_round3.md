<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 3 — validator reports (verbatim)

Round 3 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 3a929ce9 (round 2's pass applied to 4dc1c917), 2026-10-10. Two lanes, briefed on round 2's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R3{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round3_corrections.py.

## Lane 12-R3A (measurement re-creation, on round 2's corrections)

*agent `ada713e041ca840fb` · round 1 · last-assistant-text (not resumed) · 11603 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 2's pass replays byte for byte. Almost every number, line and quote it added re-derives. One MAJOR: the new "live/one-shot model switch" recovery path is contradicted by dash 4.2.0's renderer source, and it appears in five places. Two NITs are in the record.

S = `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R3A.LICwzA` (my readers are in `S/bin/`). L = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `3a929ce9`. R = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `3a929ce9`. dm/mp/main = canopy `src/frontend/dashboard_manager.py`, `src/frontend/components/metrics_panel.py` and `src/main.py` at `25c5c887`. js = `/opt/miniforge3/envs/JuniperCanopy1/lib/python3.13/site-packages/dash/dash-renderer/build/dash_renderer.dev.js` (dash 4.2.0).

**TABLE**

| Claim | Re-derived | Result | Evidence (command → output) |
|---|---|---|---|
| Replay of the pass on `4dc1c917`'s two files | 31 substitutions (25 in L, 6 in R); both outputs identical to `3a929ce9` | MATCH | `pass_r2.py --check` → "all 31 substitutions match once, in order"; `cmp_replay.py` → IDENTICAL ×2 (sha256 `4fa9d7a1…`, `c863e53d…`) |
| F-069 on the merge: 30.1–37.1 s to the next request (stale, 9 of 9); 34.9–42.0 s to the next tick; bounds 30.0 / 34.0 / 36.4 s | 30.071–37.076; 34.856–41.961; `max_rtt_before` 9708.6 / 11330.3 / 12134.8 ms | MATCH | `inj_summary.py` on both injection JSONs |
| Metrics store, non-OK reply: merge 31.1–34.1 s, parent 3.1–3.9 s, "about ten times" | 34.072 / 31.673 / 31.073 against 3.277 / 3.941 / 3.136; ratios 8.0–11.0×, paired 10.4 / 8.0 / 9.9 | MATCH | same reader |
| Metrics store, network failure: merge 30.1–35.2 s, parent 7.1–40.5 s | 35.176 / 31.419 / 30.132 / 30.071 against 7.145 / 22.828 / 37.512 / 40.473 (fires at 20.5, 35.1, 38.2 s) | MATCH | same reader |
| Status bar: merge 36.9 / 37.1 s, parent 0.9 / 1.4 s; the parent's bar applied 0 of 118 | 36.853 / 37.076; 0.908 / 1.381; parent census: watched 118, executed 0 | MATCH | inj reader; `status_bar_apply_census_parent_4f69524b.json` |
| Plan §6.3: "P1 breaks a documented behaviour, P2 is cosmetic or drift" | Plan :359-360, verbatim | MATCH | plan at `3a929ce9` |
| Manual `:175` and `:321` | "Fast Updates (1 second): Status indicators, training metrics"; "Store updated every second" | MATCH | `git -C canopy show 25c5c887:docs/USER_MANUAL.md` |
| Disclosure `:504-506`; unshipped CHANGELOG entry | "One cost: a failure OUTSIDE the feeder's own `try` … >= 30 s"; the entry sits under `[Unreleased]` (CHANGELOG :10, :255-258) | MATCH | dm; CHANGELOG |
| The ledger counts F-055 FIXED at a ~5 s applied cadence on the trio's page | 31 executed in 150.8 s ≈ 4.9 s on `:8052`; F-055's Status reads FIXED | MATCH | merge census JSON; L:8256 |
| "Phase 10's open question to the owner" | L:10353, inside Phase 10 | MATCH | grep |
| Model switch: rebuilds the container, re-runs the feeder, and the feeder's ack acknowledges the outstanding request | dm `:494-498`, `:2893-2900` and `:4930-4933` say what the ledger cites. In dash 4.2.0, though, the feeder's initial call is pruned (Finding 1) | MISMATCH | js, dm, mp, main (Finding 1) |
| The bound rises only on an answered request (`:581-587`), caps at 120 s (`:587`), and is checked before a mode change (`:588`); floor 30 s | Same; `POLL_PACER_STALE_MS` = 30000 (canopy_constants :433) | MATCH | dm; constants |
| The limit in F-055's and F-058's Status, and in item 28 | Present at L:8256-8269, F-058's Status, and L:11949; it follows from the source | MATCH | L |
| Merge demo leg: 5 of 15 periods above 10 s, 2 of them by under 0.04 s; median 9.5 s | 10.0014, 10.034, 10.4667, 11.0589, 11.8982; median 9.529; the `extra` request (seq 22) excluded, by the probe's rule | MATCH | `cadence_periods.py` (0 disagreements with the saved `fetch` flags) |
| Demo classification: 0 of 80 (merge) and 0 of 55 (parent) disagree with canopy's handler | 0 and 0 | MATCH | `handler_gate.py` (dm:8059-8064, 8113; parent :4772, :7945) |
| Request 166: in flight 1.597 s, past 1.5 s for 97 ms, inside T-gate's wait | Watched 246 949 → answered 248 546 ms; the only request over 1.5 s in 168.7–288.7 s (baseline end + 120 s; log "06:53:31 T-gate: MISSED") | MATCH | `inflight.py`; census_v2 :226-245 |
| 0.7.0 `:3527-3529` and 0.8.0 `:3748-3750` | Switch Output and `fast-update-interval` Input; decorators identical to v0.8.1 `:3743-3763` | MATCH | `git -C canopy show v0.7.0/v0.8.0/v0.8.1:…` |
| Counts | 80 / 56 / 1 / 2 / 21; 4 open P1; 17 open P2; F-CANOPY-069 OPEN P2 | MATCH | `e2e_finding_triage.py --note S/at3a/…` |
| The two wiring tools | `dash_dependencies_diff.py:35` keeps a clientside flag; `compare_canopy_wiring.py` `_norm` keeps none; both use `split("@")[0]` | MATCH | source |
| Clamp edge on the merge is structural | Request 139 answered +0.576 s, released +61.2 s; request 250 answered +0.301 s; the only lane writes are the gate's | MATCH | `req_window.py` |
| The parent control ran after the T-apply repair, with its clamp set | `clamp_applied: True`; started 08:39:20, 61 min after run 2 ended | MATCH | control JSON; logs |
| Item 4: medians 10 % and 29 % below the parent's | 24.0 / 26.8 → 10.4 %; 9.53 / 13.42 → 29.0 %; one 150 s window per leg; loads 2.53→5.36 against 5.25→5.00 | MATCH | cadence JSONs and logs |
| Demo legs trained 06:07–06:12:20, "minutes 4 to 9" of census run 1 | Run 1 began 06:03:08, so 3:52–9:12 elapsed; the end falls 12 s into minute 10, but exact times are given | MATCH | run-1 log; R:104-106 |
| The 17 archived round-2 probes are the lanes' own files | Rebuilt from the lanes' scratch with the archiver (`--round 2`) and the CodeQL fixes (`--round r2`): 17 of 17 byte-identical to `3a929ce9` | MATCH | `cmp_archive.py` → "identical 17 differ 0" |
| The 6 CodeQL alerts, and the edits leave what each probe computes unchanged | The prescreen gives 6 `open-not-closed` on the verbatim copies, 0 after the edits. The edits are 6 single `with open(x) as fh` wrappers in 5 files, plus the header; no prior `fh` | MATCH | prescreen; `diff verbatim/ arch/` |
| Prescreen on every `.py` in `2a69b817..3a929ce9` | "0 predicted alert(s) in 73 file(s)" | MATCH | `prescreen_all.py` |
| Round-2 record against the round-2 reports (verdicts, the MAJOR, attributions, slips) | Faithful, apart from NITs 2 and 3 | MATCH | `2026-10-10_validator_reports_phase12_round2.md` |
| Round 2's corrections to round 1's record | B1-8(e), B1-8(a), B2-3, B2-14 and the demo T-apply (A2, B2) are all supported. Still incomplete, though nothing is false: B2-14 also flagged "2.4 s later" and B1-8(c) flagged "7–41 s" (L:11776) | MATCH (incomplete) | `…_round1.md` :305-325, :381-434 |

**FINDINGS**

1. **MAJOR. The model-switch "recovery path" is false by the source.**
   - **Text:**
     - L:11579-11581: "A page in use can recover the metrics lane sooner through a live/one-shot model switch, which rebuilds the tab container and re-runs the feeder, whose answer acknowledges the outstanding request".
     - The same claim at L:11559-11560, L:11319 and R:264.
     - The record: "a recovery path round 1 missed … so 'only the bound or a reload' is gone" (L:11840-11841), and the orchestrator's re-derivation (L:11853).
   - **How the rebuild runs.** The rebuilt container holds both stores that matter (mp:642, mp:751, inside `get_layout`). The request and ack stores sit outside it (dm:2105-2106).
     - The feeder's Output (`metrics-panel-metrics-store`) is in the container. So dash requests its initial call (js:6968-6981; `prevent_initial_call=False` at dm:4915).
     - The metrics pacer's Input (`metrics-panel-display-mode-store`) is also in the container, and its Output is not. So dash requests the pacer too, despite its `prevent_initial_call=True` (dm:2690), because this path never checks that flag (js:6983-6995).
     - Both requests share one executionGroup (js:1707-1713).
   - **Why the feeder never answers.**
     - The feeder's only Input is the pacer's Output, so the feeder waits for the pacer (js:1640-1664).
     - In F-069's state (a request unanswered and younger than the bound), the pacer returns `no_update` (dm:588-590). The renderer stores that as "touched `metrics-store-request.data`, updated nothing" (js:651-666, 2586-2602).
     - The requested observer then drops the feeder's initial call (js:3113-3136). Nothing acknowledges the request, and the lane waits out the bound.
     - When the pacer can write (acked, or past the bound), its request triggers the feeder, and the initial call is dropped as a duplicate (js:2992-2996). So the switch never recovers the lane sooner than the bound.
   - **The switch itself.** canopy refuses it while training (main:4185-4190; the ledger says so at L:10271). Otherwise it re-creates the process-global backend (main:4192-4205).
   - **Possible new cost, by the same reading, not driven:** a switch during a fetch evicts the in-flight request (js:3027) and then drops the initial call, so the lane waits a full bound.
   - **Why both round-2 lanes missed it:** they cited only the output path (js:6967-6981).
   - **Fix:** revert the five insertions to round 1's "only the bound or a reload", citing js:3113-3136, and drop the record's "recovery path" item. This contradicts both round-2 lanes, so §4's "reviewers disagreed" applies; a drive would settle it.
   - **Changes a number or disposition:** no. **Changes an action:** yes. The ledger offers a page in use an action, a backend swap, that by the source does not recover the lane.

2. **NIT. The record misquotes B2-8.**
   - **Text (L:11797):** its "every canopy release so far" for the switch (finding 8).
   - **Evidence:** B2-8 reads "every released canopy" (`…_round1.md`:418). The quoted phrase exists only in the R2B brief (:16) and in the pass.
   - **Fix:** quote "every released canopy".
   - **Changes a number/disposition/action:** no.

3. **NIT. The record says R2A "mutated the readers" (L:11823).**
   - **Evidence:** R2A mutated census transcripts, then ran the repo's readers on them (`…_round2.md`:34; the docstring of `2026-10-10_phase12_r2_a_my_mutations.py` says "My own mutations of census v2 transcripts").
   - **Fix:** "ran the repo's readers on its own mutated transcripts".
   - **Changes a number/disposition/action:** no.

**WHAT YOU COULD NOT CHECK**
- Finding 1 by a drive, which the brief forbids. My reading covers canopy `25c5c887` and dash 4.2.0 only, not 4.4.1. Only `update_display_mode` writes the display-mode store, and it has `prevent_initial_call=True` (mp:1352-1362), so nothing reorders the pacer ahead of the feeder.
- Whether the lanes' scratch files are what they ran. Their modification times (09:12–09:35) come before their reports.
- Running the five edited probes before and after. I judged them equivalent by reading.
- The prescreen's `--known-answer` run. The prescreen is a predictor, not CodeQL, though it did report 6 alerts and then 0.
- A replay of round 1's pass.

**SECRETS/PII:** No slips. I printed, requested or sent no environment variables, tokens, credentials or email fields, and did not fetch PyPI. Git was used only as `show <rev>:<path>`, `diff --stat`, `diff <a> <b> -- <paths>`, `ls-tree`, `grep <rev>`, `tag --list`, `rev-parse`, `status` and `log --format='%h %s'`. Canopy was read only from its object store. Every run used `-B`, with TMPDIR inside S. I read the lanes' scratch directories without changing them. **Changed:** nothing in any repo; the worktree's `git status` is unchanged.

---

## Lane 12-R3B (analysis review, adversarial, on round 2's corrections)

*agent `a866e44c078629a58` · round 1 · last-assistant-text (not resumed) · 12092 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 2's pass replays byte for byte, and every number it added re-derives from the transcripts and the source. One MAJOR remains. F-CANOPY-069's new P2 basis contradicts the ledger's own rule for canopy's manual, and it leaves an unfiled discrepancy with no correction owed. That changes a rating or an owed action, so §4 requires another round. There are also two MINORs and three NITs.

L is the ledger `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `3a929ce9`. R is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `3a929ce9`. `dm` is canopy's `src/frontend/dashboard_manager.py`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| The pass: 25 substitutions in L and 6 in R, from `4dc1c917` | All 31 match once; both outputs are byte-identical to `3a929ce9` | MATCH | `--check`, then `cmp` |
| "No count moves" (80 / 56 / 1 / 2 / 21; 4 open P1; 17 open P2) | Same; F-069 reads OPEN P2 | MATCH | `e2e_finding_triage.py` on L |
| F-069's measured figures | Merge: 30.071–37.076 s to the next request, every one `stale`; 34.856–41.961 s to the next tick. Metrics store, 500: merge 31.07–34.07 s, parent 3.14–3.94 s. Metrics store, abort: merge 30.07–35.18 s, parent 7.15–40.47 s. Status bar: merge 36.85 / 37.08 s, parent 0.91 / 1.38 s. Bounds 33.99 s, 36.40 s, and 29.13 s floored to 30 s | MATCH | Both injection JSONs |
| Manual `:175` and `:321`; plan §6.3's definitions | The text is as quoted; plan `:359-360` | MATCH | `git show` |
| The manual's 1 s is "nominal" (the P2 basis) | Contradicts item 26 ("canopy's manual, which §6.3 already counts", L:11273-11274) and F-057 / F-056 (L:9086-9089, :9141-9146). No ruling exists | MISMATCH | Finding 1 |
| The model-switch path (`:494-498`, `:2893-2900`, `:4930-4933`) | Right as far as it goes. The feeder has `prevent_initial_call=False` (`:4915`), and dash 4.2.0 runs callbacks found by output in a new layout chunk (`dash_renderer.dev.js:6972-6977`) | MATCH | Source |
| "only … a live/one-shot model switch" | Any successful model select rebuilds the tab container | MISMATCH | Finding 2 |
| The parent "fails above 1 s" | True of its status bar; false of its guarded metrics lane | MISMATCH | Finding 3 |
| The clamp edge is structural; the gate is the lane's only writer | The only Output on `metrics-store-interval.disabled` is the gate (`:2637`); the lane is declared outside the rebuilt tabs (`:2101`) | MATCH | Source |
| The moved limb is "not disclosed by canopy#731" | The CHANGELOG names one cost (`:255-258`); the docstring claims the RTT factor stops re-issue over legitimate requests (`:552-554`) | MATCH | Source |
| 0.7.0 `:3527-3529` and 0.8.0 `:3748-3750` carry the same feeder | Both have the switch Output and the `fast-update-interval` Input | MATCH | `git show` at the tags |
| Five of 15 demo periods above 10 s, two by under 0.04 s | 11.898, 11.059, 10.467, 10.034 and 10.001 s | MATCH | My reader |
| None of the merge's 80 or the parent's 55 requests disagrees with canopy's gate | 0 and 0 | MATCH | Gate at `:8059-8064`, `:8113`; `4f69524b:4772`, `:7945` |
| Request 166: 1.597 s in flight, past 1.5 s for 97 ms; the census polls every ~100 ms | Watched at 246 949 ms, answered at 248 546 ms; polls every 100 ms | MATCH | Transcript; census v2 `:232` |
| "Both are right" (request 110 requested at 252.85 s) | Request 109 evicted at 252 849 ms; 110 entered watched at 253 126 ms. An eviction is caused by a same-identity request | MATCH (derived) | Transcript; renderer rule |
| Item 4's 10 % and 29 %, "under different loads" | 10.5 % and 29.0 %. The demo pair's loads did differ. The trio pair has no load reading between its legs | MATCH / MISMATCH (trio pair) | Run logs |
| The two wiring tools' fields | One keeps a clientside flag, the other none; both cut outputs at `@` | MATCH | `deps_diff:31,35`; `compare_wiring:33` |
| 17 archived probes; 6 CodeQL alerts | 17 files; 6 alerts with the edits reversed, 0 as committed | MATCH | Prescreen |
| Round 2's record against the verbatim reports | Misquotes B2-8; three items not recorded | MISMATCH | Finding 5 |

**FINDINGS**

1. **MAJOR. F-069's P2 basis is self-referential and conflicts with the ledger's own rule for the manual.**
   - **Text:** "canopy's manual says status indicators and training metrics update every second (…`:175`, `:321`…), a cadence the ledger has not held canopy to: it counts F-CANOPY-055 FIXED at a ~5 s applied cadence on the trio's page … drift from that nominal cadence" (L:11585-11588). Also "which the ledger treats as nominal" (L:11837-11838).
   - **Evidence, the rule:** item 26 says §6.3 "already counts" the manual. The ledger rated F-057 P1 while the manual promised a behaviour that did not exist, and P2 only after the manual was corrected (L:9141-9146). It re-rated F-056 P1 on the manual (L:9086-9089). No owner ruling makes the manual's intervals nominal. The only authority the pass offers is the ledger's own earlier acceptance of F-055.
   - **Evidence, read on its own terms:** the basis shows an unfiled discrepancy.
     - The manual's "Fast Updates (1 second)" and "Store updated every second" describe the wiring from before canopy#731.
     - canopy#731 made both feeders ack-paced but left the manual untouched (`git diff --stat 4f69524b 25c5c887 -- docs/USER_MANUAL.md` is empty). v0.8.1 ships the same text (`:171`, `:276`).
     - Neither commit meets it: on the trio's page the merge applies about every 5 s, and on a slow page 0.8.1's bar never applies.
     - Item 29 owes the correction of canopy#731's "5–10 s", which is the same class of discrepancy. Nothing owes the manual's.
   - **Fix:**
     - Rate F-069 conditionally, as F-065 and F-068 are rated: P1 if the manual's update intervals are a promise, else P2. Put that question to the owner beside item 26.
     - Owe the correction of the manual's "Update Intervals" and "Store updated every second" text, in item 29 or a new item, before the release that ships canopy#731.
   - **Changes a number/disposition/action?** Yes: a rating and an owed action.

2. **MINOR. The recovery-path list still carries an "only", and it is incomplete.**
   - **Text:** "the merge only at the bound, on a reload or, for the metrics lane, on a live/one-shot model switch" (L:11318-11319; R:264). The same path appears at L:11558-11559, L:11579-11580 and in the record at L:11840.
   - **Evidence:**
     - `_select_model_handler` writes `model-class-store` on every successful select, without comparing it to the current class (`25c5c887:3640`, Output at `:2952`).
     - dash 4.2.0 re-requests the dependents of every prop in a response, changed or not (`dash_renderer.dev.js:2510`). So `suppress_cascade_tabs` rebuilds the tabs, and the feeder's initial call acknowledges the outstanding request.
     - Re-selecting the model that is already live therefore recovers the lane. canopy says that re-selection leaves the backend unchanged (`:3765`).
     - The ledger already records this path: "a successful model select writes `model-class-store` unconditionally, `suppress_cascade_tabs` rebuilds the whole tab bar" (L:9092-9093; F-056's title, L:9034). The new text copies canopy#731's narrower wording (`:496-497`, CHANGELOG `:226`).
   - **Fix:** "any successful model selection, including re-selecting the live model".
   - **Changes a number/disposition/action?** No (wording a reader acts on).

3. **MINOR. "No worse than the parent, which fails above 1 s" is false for the metrics store.**
   - **Text:** L:11594-11595; and "nor a regression against the parent, which fails above 1 s" (L:11835).
   - **Evidence:**
     - The parent's metrics lane carries canopy#613's guard (`4f69524b:4765`).
     - Its control applied 263 of 284 requests with 3.0 s median and 4.7 s maximum in flight (L:11433). Its demo leg answered 356 of 357. It retried a 500 in 3.1–3.9 s.
     - By the source it fails only once its watchdog re-enables the lane mid-request, about 30–35 s into a request (`:2547`; `canopy_constants.py:425`), or sooner when F-068's clock is already running.
     - So for the store the comparison is roughly parity, not "1 s". In a 30–35 s band, on a page whose bound is still at its 30 s floor, the merge could fail where the parent sometimes applies. Neither side was driven.
   - **Fix:** "its status bar fails above 1 s; its guarded metrics lane once the watchdog fires mid-request, about 30–35 s into a request (sooner by F-CANOPY-068)". The disposition, a limit of the fix, survives.
   - **Changes a number/disposition/action?** No (a limit's wording).

4. **NIT. The filing rationale gives a reason that does not distinguish F-069 from earlier costs.**
   - **Text:** "filed … because it is measured and is slower than the code it replaced on a non-OK reply" (L:11590-11592).
   - **Evidence:** both precedents were measured: canopy#613's cost, "The measured cost, stated rather than buried" (L:6979), and F-055's first fix, "The cost, stated" (L:8908). What separates F-069 is only that it is slower than a working baseline; both earlier fixes replaced lanes that applied nothing.
   - **Fix:** drop "it is measured and".
   - **Changes a number/disposition/action?** No.

5. **NIT. Round 2's record.**
   - (a) It quotes B2-8 as "every canopy release so far" (L:11797). B2-8 says "every released canopy" (round-1 reports `:418`). The quoted phrase is in no round-1 artifact, only in R2B's brief.
   - (b) It does not record R2B F5's disposition. That finding was answered by narrowing the claim to "as they apply to it", not by adding the limits. It also does not credit R2A F7 for "3.1–3.9 s".
   - (c) R2B's table note was neither taken nor recorded. Item 24's "(b) and (e) cannot be built … and the other five pass" (L:11909-11910) omits that `--self-test` prints SELF-TEST FAIL and exits 1. I reproduced this on the parent demo transcript and on the demo-merge transcript.
   - **Changes a number/disposition/action?** No.

6. **NIT. Three overstatements.**
   - (a) Item 4's "run one after the other under different loads" (L:11933-11934): true for the demo pair. The trio pair ran as one invocation, 07:01:53–07:08:40, with load read only before (4.68) and after (5.43).
   - (b) "on these pages the parent's bar applied nothing" (L:11575-11576): that was measured on F-055's census pages on the same leg, not on the injection pages.
   - (c) "Phase 9's question, whether a slow page regresses it, is answered on the merge" (L:11643-11644), and the Matrix's F-025 bullet: neither is qualified by the new limit. By the source, a page whose status-bar round trips stay above the bound leaves the switch disabled again.
   - **Changes a number/disposition/action?** No.

**WHAT I COULD NOT CHECK**
- Nothing was driven. The moved limb, both recovery paths and the metrics-lane parity rest on canopy's source and dash 4.2.0's renderer.
- The tab rebuild also re-fires the metrics pacer, through `metrics-panel-display-mode-store`, which sits inside the rebuilt tabs. I traced that as `no_update` followed by the feeder's ack, from the renderer source only.
- Whether the merge's second status-bar request in the allow-arm drive was a `stale` re-issue. It came 30.6 s after the first, right at the 30 s floor. The drive records no request reason, and the parent's 29.9 s suggests a common start-up cause.
- No file artifact for 06:12:20.
- The orchestrator's "by hand with `git show`" provenance.
- The PyPI wheel and the published image.

**SECRETS/PII:** No slips. Nothing printed or sent, and no PyPI or GitHub API calls. Git ran only as `show <rev>:<path>`, `diff` (with paths or `--stat`), `ls-tree`, `rev-parse`, `tag --list` and `grep`. One deviation: I did not export `TMPDIR` after the `mktemp -d` call. None of the scripts I ran creates temp files (the prescreen's `tempfile` use is in `--known-answer` mode, which I did not run). Nothing changed in any repo; all writes are under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/tmp.ARbJPNm0rf/`.

---
