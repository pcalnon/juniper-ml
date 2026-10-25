<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
> **2026-10-23: never opened.** This was the body drafted for the Linux host's local Phase 12, which was ported onto
> `main` as Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` instead. Its F-CANOPY-069
> to -072 are that ledger's F-CANOPY-070 to -073, and its items 27, 28 and 29 are done (canopy 0.9.0), item 35 and item
> 36. Kept as a record of the review; do not open it.

<<<<<<< HEAD
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
## Summary

The canopy E2E evidence ledger's **Phase 12** (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`) records canopy#731, the request/ack pacer for canopy's top status bar and metrics store, and closes the three findings it fixes:

- **F-CANOPY-055** (P1), **F-CANOPY-058** (P1) and **F-CANOPY-068** — FIXED by canopy#731 (merged 2026-10-09 as `25c5c887`), verified live on the merge, with each Status bullet stating what "verified live" does not cover.
- **F-CANOPY-069** (OPEN, new, **P2 pending a live drive**): the cost canopy#731 discloses, measured. A feeder request that fails outside the feeder, with a non-OK reply or a network failure, holds its paced lane for the page's whole stale bound (30–37 s to the next request), where the parent retried a non-OK reply in 1.4–3.9 s (and a network abort on the status bar in 0.9 s). On the idle legs measured this showed a user nothing worse than the parent; by the source two harms could make it P1 (on a page where the parent's bar applied, a stop or a backend error made during the hold and left unshown for up to the rest of the bound, where the parent's bar showed a stop within 2.7 s, P1 only if the owner leaves a lag carried past a run's end to canopy's manual; an interaction during the hold past the 16 s the owner's F-CANOPY-004 contract gives interaction-triggered renders), so it is rated as F-CANOPY-067 was, and item 28 owes the drive. The owner may also ACCEPT the cost.
- **F-CANOPY-070** (OPEN, new, **P2**, drift under plan §11): canopy's manual gives fixed update cadences and latencies and states none of the freshness contract the owner accepted with F-CANOPY-004, which the owner ruled must be stated in user-facing docs. Measured on the status bar: about every 4.8 s on the merge's trio leg. The manual's text is older than canopy#731; fixed by stating the contract (item 29).
- **F-CANOPY-071** (OPEN, new, **P2** pending a drive): by the source, on canopy#731 and its parent alike, a successful model selection while the metrics stream is live drops the Training Metrics view's history, until 500 new points fill the window (about 3.5–4 minutes on the demo legs), the stream goes stale, the view goes full or Between Hidden Units, or the page reloads. If its charts are not redrawn during a run, the view stays empty instead, which the contract does not cover and which could make it P1.
- **F-CANOPY-072** (OPEN, new, **P2** pending a drive): by the source, on canopy#731's pacer, a successful model selection made while a metrics request is unacknowledged, on a page without a live metrics stream, leaves the Training Metrics view empty for the rest of the stale bound (about 25–30 s), where the parent's rebuilt feeder keeps its initial call and, on a page faster than its 1 s tick, refills the view in about a round trip. canopy#731 says the path costs at most one response. Item 28 owes the drive on a fast and a slow page, at least 5 selections per commit.
- **Two Phase 1 findings no count had included**: F-CANOPY-016 (the in-metrics replay controls never dispatched), under a header the triage tool could not parse and never dispositioned, now recorded FIXED by canopy#658 and canopy#670 (with F-CANOPY-048); and **F-CANOPY-019** (the restart confirmation dialog describes the sidebar's dataset while Confirm applies the staged one), which had no header at all, now given one as an **open P1**, both arms standing by the source on `main`.
- Triage: 85 findings, **57 fixed**, 1 accepted, 2 withdrawn, **25 open** (0 P0, **5 P1**, 20 P2). With F-CANOPY-065 ruled P2, 4 and 21; each of F-CANOPY-069, -071 and -072 that its drive makes P1 moves one from P2 to P1.

Every live check before the merge served the branch. This phase's checks ran on the merge, each against its first parent `4f69524b`, so each pair differs by canopy#731 alone (the two legs' captured wiring differs by exactly the PR's rewiring). Evidence: `reports/e2e-canopy-2026-09-02/pacer-merged-live/` and its README.

| check | merge `25c5c887` | parent `4f69524b` |
|---|---|---|
| F-058 census v2, 25 min (trio legs, idle) | two runs: 607 ended, **0 evicted**; no `running=` release | one run, an hour later: 284 ended, **20 evicted**, every one by F-058's mechanism; 7 watchdog fires, all F-068's |
| F-058 census on a training demo leg | 381, **0 evicted** | 356, 1 evicted (F-058's mechanism, read request by request) |
| F-055 status-bar census | **APPLIES** (31 of 32 executed) | **NEVER-APPLIES** (0 of 118) |
| F-025 allow arm, emulated latency (no round trip under 1 s) | **LANDS**, DENY RETURNS | **NEVER**, bar frozen |
| one failed request, injected (500 / network abort) | lane held **30–37 s** to the next request (stale bound) | 500 retried in 1–4 s; metrics-store abort waits for the watchdog, 7–41 s |
| full-history refetch period | **24.0 s** (trio page), **9.5 s** (training demo page) | 26.8 s, 13.4 s |

What the phase also records:

- **canopy's full-history expectation** ("roughly every 5-10 s") holds on the training demo page and not on the trio's idle page: the period is five of the lane's cycles, which the page sets (owed item 29).
- **Unreleased**: canopy 0.8.1 is still the latest release, and keeps the guard and the watchdog; on a slow page it leaves F-CANOPY-025's Live Dataset Switch disabled (item 27).
- **Not verified live** (items 25, 28): a trigger fired and scored in mid-request on a live leg, cascor training, a growing history with a stale stream or a full view under the census, a page whose round trips stay above the pacer's bound, F-CANOPY-069's two source-only harms (the bar's needs a run stopped during the hold on a page where the parent's bar applies, which this phase did not find), F-CANOPY-072 (owed on both commits, on a fast and a slow page, before the release), F-CANOPY-071 (including whether its charts redraw), F-CANOPY-019 on `main`, the window view's stream-fed cadence during training, dash 4.4.1.
- **canopy text to correct before the release** (item 29): the manual's fixed cadences, replaced by F-CANOPY-004's contract (fixes F-CANOPY-070), its run-state colours for the System Status dot, which the code colours by latency, the CHANGELOG's "5-10 s" full-history claim, and, if the owed drive (item 28) bears out the source reading, canopy#731's own claim that a model selection costs at most one response.
- **Item 24 done in full**: the release trace and the replay now compare a push-order walk of the lane records with their type selection and exit 2 on any difference; `--self-test` refuses a broken transcript.

## Review

«N consensus rounds — two lanes each, a measurement re-creation and an adversarial review; every round's pass replayable as `util/ad-hoc/2026-10-10_phase12_ledger_round<N>_corrections.py`, its reports archived verbatim, its lanes' probes archived with their CodeQL alerts fixed. Fill in from the ledger's Phase 12 Consensus record when the review ends.»

## Files

- **Changed**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (Phase 12; F-CANOPY-069 to -072; the Status bullets and headers of F-CANOPY-055, -058, -068; a dated note in F-CANOPY-067; F-CANOPY-016's header, reshaped so the triage tool counts it, and its disposition; a header for F-CANOPY-019, which had none); `util/ad-hoc/2026-10-04_f058_census_v2_live.py` (T-apply no longer releases a clamp it never set), `util/ad-hoc/2026-10-04_f058_census_v2_shim.py` (docstring), `util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py` and `util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py` (item 24's push-order comparison).
- **Created**:
  - `reports/e2e-canopy-2026-09-02/pacer-merged-live/` (README, transcripts, logs, captured wiring);
  - `util/ad-hoc/2026-10-10_*` instruments, run wrappers, the review rounds' correction passes `…_phase12_ledger_round{1,2,3,4,…}_corrections.py`, `…_phase12_round1_claim_checks.py`, `…_push_order_repair_known_answers.py`, `…_archive_phase12_lane_probes.py`, `…_phase12_probes_codeql_fixes.py`, and the archived lane probes `…_phase12_r{1,2,3,4,…}_*.py`;
  - the lane briefs `reports/e2e-canopy-2026-09-02/drafts/lane12*_phase12_*.md` and the lane reports `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round*.md`.

## Requirements

None tracked; the findings are in the canopy E2E evidence ledger.

«Append the landing session's own attribution lines here.»
