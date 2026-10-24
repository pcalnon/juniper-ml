#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 9's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``2c7fdd57``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (canopy at ``4f69524b`` and ``25c5c887``; canopy's
manual; the failure-injection transcripts; ``e2e_finding_triage.py``'s header pattern; F-CANOPY-016's, F-CANOPY-048's
and Phase 7's entries). Run from the juniper-ml worktree root on a tree whose two files equal ``2c7fdd57``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round9_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # ---- Phase 1, segment 7. Lane 12-R9A, finding 3: F-CANOPY-016, never dispositioned and never counted.
    (
        LEDGER,
        """**F-CANOPY-016 (new, P1) — the in-metrics replay control cluster never dispatches.** The evidence is on
the wire, not inferred:""",
        """**F-CANOPY-016 — the in-metrics replay control cluster never dispatches (P1, canopy repo; found in Phase 1, segment 7; dispositioned in round 9 of Phase 12's review, Lane 12-R9A, as FIXED by canopy#658, merged as `9fbd697a`, the fix of F-CANOPY-048, verified live in Phase 7).** Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until then, so every count before that round left the finding out. F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire and M-METRICS-11, -12, -14, -15, -16 and -18 passing, the play control's remaining fault being F-CANOPY-054. The evidence is on
the wire, not inferred:""",
    ),
    # ---- F-CANOPY-058's Status. Lane 12-R9B, finding 1: the source does not settle the regression.
    (
        LEDGER,
        """A second, also from the source and
  not driven, now rated with F-CANOPY-069's second harm as a regression against the parent, whose rebuilt feeder
  keeps its initial call (round 8, Lane 12-R8B): a successful model selection during a fetch,""",
        """A second, also from the source and
  not driven, and a limit of the fix unless item 28's drive on both commits finds the merge worse than the parent
  (round 8, Lane 12-R8B; round 9, Lane 12-R9B): a successful model selection during a fetch,""",
    ),
    (
        LEDGER,
        """Lanes 12-R4B, 12-R5A and 12-R5B). With nothing
  unacknowledged, a selection costs about one round trip""",
        """Lanes 12-R4B, 12-R5A and 12-R5B). Whether the
  parent fares better the source does not settle: its rebuilt feeder keeps its initial call, its Input an Interval
  that no callback writes (`:4761` at `4f69524b`), but the rebuild evicts the request in flight, whose completion
  releases the guard, this finding's own trigger, and re-runs the tab/apply gate, which writes the lane mid-fetch
  (`:474`, `:2500`, `:4747-4750` at `4f69524b`), so on a lane that ticks every 1 s a chain is likely there too, by
  the source and not driven (round 9, Lane 12-R9B). With nothing
  unacknowledged, a selection costs about one round trip""",
    ),
    # ---- The Summary.
    (
        LEDGER,
        """  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 8, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A and 12-R8B).** One""",
        """  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 9, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A, 12-R8B and 12-R9B).** One""",
    ),
    # Lane 12-R9B, findings 1 and 3: the regimes not verified live.
    (
        LEDGER,
        """  then (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B), and one made while the stream is""",
        """  then on the merge, while by the source the parent's lane may chain instead (round 3, Lane 12-R3A; rounds 4 and
  5, Lanes 12-R4B, 12-R5A and 12-R5B; round 9, Lane 12-R9B), and one made while the stream is""",
    ),
    (
        LEDGER,
        """a failure injected on an idle page
  where the parent's bar applies, timing the bar's recovery (round 8, Lanes 12-R8A and 12-R8B); a display-mode
  change or a model selection during a hold after a failure,""",
        """a failure injected on the bar of a page
  where the parent's bar applies and the run stopped during the hold, timing the status line (rounds 8 and 9,
  Lanes 12-R8A, 12-R8B and 12-R9B); a display-mode change or a model selection during a hold after a failure,""",
    ),
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 82 findings, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **4 open P1** and 19 open P2, F-CANOPY-069, -070 and -071 the new ones, all P2: F-CANOPY-069 pending a live
  drive, which by the source would make it P1, and F-CANOPY-070 and -071 as their Ratings say. F-CANOPY-068 no
  longer moves an open count by the owner's ruling (Matrix effect and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 83 findings, **57 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **4 open P1** and 19 open P2, F-CANOPY-069, -070 and -071 the new ones, all P2: F-CANOPY-069 pending a live
  drive, which by the source would make it P1, and F-CANOPY-070 and -071 as their Ratings say. F-CANOPY-068 no
  longer moves an open count by the owner's ruling, and F-CANOPY-016, FIXED in Phase 7 and never counted, now is
  (Matrix effect and counts).""",
    ),
    # ---- New findings. Lane 12-R9B, findings 1 to 3: F-CANOPY-069's header.
    (
        LEDGER,
        """(P2 pending a live drive, though by the source an idle page where the parent's bar applied, and an interaction made during a hold or a model selection that starts one, would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and limited and widened in round 8, Lanes 12-R8A and 12-R8B; OPEN).**""",
        """(P2 pending a live drive, though by the source a status indicator left stale past a change of the server's state during the hold, on a page where the parent's bar applied, and an interaction made during the hold would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and its harms restated in rounds 8 and 9, Lanes 12-R8A, 12-R8B and 12-R9B; OPEN).**""",
    ),
    # Lane 12-R9B, finding 3: on an idle page with no change of state, the hold changes nothing the manual lists.
    (
        LEDGER,
        """  - on an idle page where the parent's bar applied, as on Phase 9's demo legs once their runs stopped (the parent's
    bar read Stopped 2.7 s after the stop), the bar's recovery goes from a tick to at least 30 s. There canopy's
    manual governs it, read with no ruling as item 26 reads it (status indicators update every second,
    `docs/USER_MANUAL.md:175` at `25c5c887`), since the only steady-state row of the freshness contract the owner
    accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads "during-run". During a run that row
    governs the bar, so on a training page this harm is P2 at most, and if the owner's re-evaluation of the
    contract (item 3) extends the row to idle pages, it is P2 there too. No page this phase measured the bar on was
    such a page: the parent's bar applied none of 118 on the trio's idle legs, and every round trip of the demo
    legs' latency drive exceeded the old 1 s tick it needs (round 8, Lanes 12-R8A and 12-R8B);""",
        """  - on a page where the parent's bar applied, a change of the server's state during the hold that no interaction
    on that page made, a run stopped by the API or from another page, leaves a status indicator the manual lists,
    the training status line or the System Status dot (`docs/USER_MANUAL.md:155-171` at `25c5c887`), stale for the
    rest of the bound, 30 s or more, where the parent's bar showed it within a tick (on Phase 9's demo legs the
    parent's bar read Stopped 2.7 s after a stop the drive made by the API). Once the run has stopped the page is
    idle, so canopy's manual governs it, read with no ruling as item 26 reads it (status indicators update every
    second, `:175`), since the only steady-state row of the freshness contract the owner accepted with
    F-CANOPY-004, "best-effort; no freshness guarantee", reads "during-run"; if the owner's re-evaluation of the
    contract (item 3) extends that row to idle pages, this harm is P2. With no such change an idle bar's hold
    freezes only its latency readout, which the manual does not list, and during a run the steady-state row
    governs the bar, so neither is P1 (round 8, Lanes 12-R8A and 12-R8B; round 9, Lane 12-R9B). No page this phase
    measured the bar on was one where the parent's bar applied: it applied none of 118 on the trio's idle legs, and
    every round trip of the demo legs' latency drive exceeded the old 1 s tick it needs;""",
    ),
    # Lane 12-R9B, findings 1 and 2: round 8's fold reversed; the selection case is F-CANOPY-058's limit again.
    (
        LEDGER,
        """  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. A model selection needs no failure to
    start such a hold: made while a metrics request is unacknowledged, on a page without a live metrics stream, its
    rebuild evicts the request in flight and dash 4.2.0 then drops the rebuilt feeder's initial call, whose only
    Input is the pacer's request store (`:2681`, `:4911`), so the Training Metrics view stays empty for the rest of
    the bound (F-CANOPY-058's Status). canopy#731 does not disclose this; it says the path costs at most one
    response (`:494-498`, `:4895-4898`). The parent's rebuilt feeder keeps its initial call, its Interval Input
    being no callback's Output (`:4761` at `4f69524b`), so by the source the case is a regression, though the
    parent's guard, released by the evicted request, could start an F-CANOPY-058 chain there. On the trio's idle
    legs a request was in flight a median 3.5–3.7 s of each 4.3–5.4 s cycle (The live checks on the merge) (round
    8, Lane 12-R8B). The ledger scored M-CANDIDATES-07, a driven 3-of-3 breach of the 16 s row, FAIL against it,
    and left it unfiled only as F-CANOPY-004's own envelope (Phase 7); this breach would be canopy#731's, so the
    extension in item 3 does not reach it.""",
        """  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. The ledger scored M-CANDIDATES-07, a
    driven 3-of-3 breach of that row, FAIL against it, and left it unfiled only as F-CANOPY-004's own envelope
    (Phase 7); this breach would be canopy#731's, so the extension in item 3 does not reach it. A model selection
    made with no failure, while a metrics request is unacknowledged on a page without a live metrics stream, can
    start a hold of its own (`:2681`, `:4911`; `dash_renderer.dev.js:3113-3136`), which canopy#731 does not
    disclose (it says the path costs at most one response, `:494-498`, `:4895-4898`). It is not part of this
    finding, which an ACCEPT of the disclosed cost would close, but a limit of F-CANOPY-058's fix, recorded in its
    Status, until item 28's drive on both commits shows whether the merge is worse than the parent, whose own lane
    may chain, which the source does not settle; if it is worse, the case is its own finding (round 8, Lane
    12-R8B; round 9, Lane 12-R9B).""",
    ),
    # Lane 12-R9B, finding 4: F-CANOPY-071's drive and rating, with the charts' redraw.
    (
        LEDGER,
        """- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill. Nor was it read whether, during a run, the display callback redraws the charts at
  all: if it is starved they stay without traces, which the clientside extension skips (Lane 12-R7B's unchecked
  item, recorded in round 8, Lane 12-R8B).""",
        """- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill of the store and of the charts' traces: if the display callback is starved during a
  run the charts stay without traces, which the clientside extension skips (Lane 12-R7B's unchecked item, recorded
  in round 8, Lane 12-R8B, and owed in round 9, Lane 12-R9B).""",
    ),
    (
        LEDGER,
        """- **Rating: P2 pending the drive**: a user-visible loss of the view's earlier history, every value it shows still
  correct. F-CANOPY-067's rule, P1 if wrong values persist beyond a few seconds, does not reach a loss of correct
  values, and the window takes minutes to refill, which F-CANOPY-067 would not call bounded to a few seconds (round
  8, Lane 12-R8B). Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is
  read from the source alone (round 7, Lane 12-R7B).""",
        """- **Rating: P2 pending the drive**, if the charts redraw: a user-visible loss of the view's earlier history, every
  value it shows still correct. F-CANOPY-067's rule, P1 if wrong values persist beyond a few seconds, does not reach
  a loss of correct values, and the window takes minutes to refill, which F-CANOPY-067 would not call bounded to a
  few seconds (round 8, Lane 12-R8B). If the display callback is starved during a run, the charts keep no traces,
  an empty view rather than a shorter one, which the drive must read and rate on its own (round 9, Lane 12-R9B).
  Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is read from the
  source alone (round 7, Lane 12-R7B).""",
    ),
    # ---- The Consensus record. Lanes 12-R9A (NIT 1) and 12-R9B (NIT 6): round 8's record of Lane 12-R8A.
    (
        LEDGER,
        """    readers, rebuilt the 22 round-7 probes and ran each CodeQL-edited probe against its verbatim copy, with
    identical output, and matched both round-7 reports against the lanes' transcripts.""",
        """    readers, rebuilt the 22 round-7 probes, ran 11 of the 12 CodeQL-edited ones against their verbatim copies, with
    identical output, and checked the twelfth, `r7_a_pair_runs`, statically, and matched both round-7 reports
    against the lanes' transcripts (corrected in round 9, Lanes 12-R9A and 12-R9B).""",
    ),
    # Round 9's record.
    (
        LEDGER,
        """  the census runs on the same legs (Lane 12-R8A).

### Matrix effect and counts""",
        """  the census runs on the same legs (Lane 12-R8A).

- **Round 9**: two lanes on the frozen `2c7fdd57`, briefed on round 8's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R9{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md`.
  - Lane 12-R9A replayed round 8's pass byte for byte, re-derived its figures, lines, quotes and counts with its own
    readers, rebuilt the 14 round-8 probes, ran 5 of the 7 CodeQL-edited ones against their verbatim copies, with
    identical output, and checked the other two statically, and matched both round-8 reports against the lanes'
    transcripts.
  - Lane 12-R9B was adversarial on the pass, replayed it too, and read the parent's rebuild, its guard and its
    tab/apply gate, canopy's manual on its status indicators, and the parent's injection gaps.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r9_{a,b}_*.py` (16 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 9`, and the 6 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r9`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R9A's two findings on the pass are NITs, but its finding 3,
  outside the pass, changes a count; Lane 12-R9B's three MAJORs change a disposition and two owed actions, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 10.
- **What round 9 changed:**
  - round 8's fold of the selection case into F-CANOPY-069, reversed. By the source the parent's rebuild evicts the
    request in flight too, whose completion releases its guard, F-CANOPY-058's own trigger, and re-runs its
    tab/apply gate, which writes the lane mid-fetch, so a chain is likely there and the source does not settle that
    the merge is worse. The case is again a limit of F-CANOPY-058's fix, recorded in its Status; item 28's drive of
    it is owed on both commits and decides between a limit and its own finding; and it is out of F-CANOPY-069, which
    an ACCEPT of the disclosed cost would close (Lane 12-R9B, findings 1 and 2). Item 3 now says a hold after a
    failure;
  - F-CANOPY-069's bar harm, restated: a status indicator the manual lists, left stale 30 s or more past a change of
    the server's state during the hold, a run stopped by the API or from another page, on a page where the parent's
    bar applied. On an idle page with no such change the hold freezes only the latency readout, which canopy's
    manual does not list among its status indicators, so round 8's idle-page harm changed nothing documented; item
    28 owes a failure injected on the bar of a training demo leg where the parent's bar applies, the run stopped by
    the API during the hold, timing the status line on both commits (Lane 12-R9B, finding 3);
  - F-CANOPY-071's rating, conditioned on the charts redrawing, a starved display callback leaving an empty view to
    be rated on its own, and item 28's drive reading the charts' traces as well as the store (Lane 12-R9B, finding
    4);
  - F-CANOPY-016, filed in Phase 1 with "(new, P1)" before its dash, which `e2e_finding_triage.py` cannot parse, and
    never dispositioned: recorded FIXED by canopy#658 with F-CANOPY-048, whose cycle is the mechanism of its zero
    requests, verified live in Phase 7, and its header reshaped, so the counts move to 83 findings and 57 fixed, the
    open counts unchanged (Lane 12-R9A, finding 3, outside round 8's pass);
  - wording: round 8's record, Lane 12-R8A having run 11 of the 12 edited round-7 probes (Lanes 12-R9A, NIT 1, and
    12-R9B, NIT 6); and the PR body's parent figures, a non-OK reply retried in 1.4–3.9 s and an abort on the bar in
    0.9 s (Lane 12-R9B, finding 5, in `reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md`).
  - Lane 12-R9A's NIT 2, the archiver's note on Lane 12-R8A's `pairs/`, is corrected in that script.
  - Not taken: Lane 12-R9B's other fix for its finding 3, arguing that the latency readout is a documented status
    indicator, since the manual's list does not name it; and its finding 2's filing, which waits on finding 1's
    drive.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round9_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** in canopy at `4f69524b`, the feeder's guard
  (`dashboard_manager.py:4765`), the tab/apply gate's lanes and initial call (`:470-487`, `:2500`), its comment on a
  mid-fetch write (`:4747-4750`) and the lane's 1 s tick (`canopy_constants.py`'s `METRICS_STORE_POLL_INTERVAL_MS`);
  canopy's manual on its status indicators (`docs/USER_MANUAL.md:155-171` at `25c5c887`); the parent's injection gaps
  (`2026-10-10_failure_injection.json` and its run 2: a 500 retried in 1.4–3.9 s, an abort on the bar in 0.9 s); the
  triage's header pattern and the one header it misses; F-CANOPY-016's entry, F-CANOPY-048's fix and Phase 7's live
  check of it.
- **Slips.** Neither lane exported `TMPDIR` in every plain shell, nor Lane 12-R9B in one inline check; every script
  of both lanes ran with it set. The shell guard refused three of Lane 12-R9A's commands before they ran, and that
  lane read canopy once with `git archive`, outside the brief's `git show` form and read-only.
- **What the evidence cannot support, added:** whether the parent's lane chains after a model selection during a
  fetch, read from the source and not driven (Lane 12-R9B); whether the parent's bar applies on an unemulated Phase
  12 demo leg (Lane 12-R9B); whether the bar's fields other than the three the census watches change on an idle page
  (Lane 12-R9A); and F-CANOPY-016's fix beyond Phase 7's live check, its play control's fault being F-CANOPY-054.

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts. Lane 12-R9A, finding 3.
    (
        LEDGER,
        """- **Counts**, from `e2e_finding_triage.py`: **82 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**.""",
        """- **Counts**, from `e2e_finding_triage.py`: **83 findings**, **57 fixed**, 1 accepted, 2 withdrawn, **23 open**.
  F-CANOPY-016, filed in Phase 1 with a header the tool could not parse, was never dispositioned or counted; round 9
  of this phase's review records it FIXED by canopy#658 with F-CANOPY-048, verified live in Phase 7, so every count
  before it, Phase 12's own included, was one finding and one fix short (Lane 12-R9A).""",
    ),
    (
        LEDGER,
        """; round 8 limited its bar's harm to an
    idle page and took into its interaction harm a model selection that starts a hold (Lanes 12-R8A and 12-R8B).""",
        """; round 8 limited its bar's harm to an
    idle page and took into its interaction harm a model selection that starts a hold (Lanes 12-R8A and 12-R8B),
    and round 9 restated the bar's harm as a status indicator left stale past a change of the server's state and
    returned the selection to F-CANOPY-058's Status until a drive on both commits (Lane 12-R9B).""",
    ),
    # ---- Still owed. Item 3. Lane 12-R9B, finding 1.
    (
        LEDGER,
        """interactions reaches idle pages as it is, so a hold that keeps an interaction past it is canopy#731's, not the
  envelope's.""",
        """interactions reaches idle pages as it is, so a hold after a failure that keeps an interaction past it is
  canopy#731's, not the envelope's; one a model selection starts with no failure waits on item 28's drive on both
  commits (F-CANOPY-058's Status; round 9, Lane 12-R9B).""",
    ),
    # Item 28. Lane 12-R9B, finding 1: the selection drive, on both commits.
    (
        LEDGER,
        """since that claim ships in it (round
    4, Lane 12-R4B), timed from the selection against F-CANOPY-004's 16 s, which on a page without a live stream
    rates F-CANOPY-069's second harm (round 8, Lane 12-R8B); a successful model selection with nothing unacknowledged""",
        """since that claim ships in it (round
    4, Lane 12-R4B), on both commits, timed from the selection against F-CANOPY-004's 16 s, since by the source the
    parent's lane may chain where the merge's waits, and the comparison decides whether the case, without a live
    stream, stays a limit of F-CANOPY-058's fix or is its own finding (rounds 8 and 9, Lanes 12-R8B and 12-R9B); a
    successful model selection with nothing unacknowledged""",
    ),
    # Lane 12-R9B, finding 4: F-CANOPY-071's drive reads the charts.
    (
        LEDGER,
        """    demo and cascor, which by the source drops the view's history, timing the refill (F-CANOPY-071; rounds 6 and 7,
    Lanes 12-R6B and 12-R7B);""",
        """    demo and cascor, which by the source drops the view's history, timing the refill of the store and of the
    charts' traces (F-CANOPY-071; rounds 6, 7 and 9, Lanes 12-R6B, 12-R7B and 12-R9B);""",
    ),
    # Lane 12-R9B, finding 3: the bar's drive, a run stopped during the hold.
    (
        LEDGER,
        """a failure injected on an idle page where the parent's bar applies, shown
    applying first, such as a demo leg after its run stops, whose round trips stay under the old 1 s tick, timing the
    bar's recovery on both commits, and a display-mode change, with a history longer than the window, and a model
    selection, each during the hold and timed from the interaction against F-CANOPY-004's 16 s: F-CANOPY-069's two
    harms, whose drive rates it, the bar's harm only on an idle page (rounds 6 to 8, Lanes 12-R6B, 12-R7B, 12-R8A
    and 12-R8B);""",
        """a failure injected on the bar of a training demo leg whose round trips stay
    under the old 1 s tick, where the parent's bar is shown applying first, and the run stopped by the API during
    the hold, timing the training status line's Stopped on both commits, and a display-mode change, with a history
    longer than the window, and a model selection, each during the hold and timed from the interaction against
    F-CANOPY-004's 16 s: F-CANOPY-069's two harms, whose drive rates it (rounds 6 to 9, Lanes 12-R6B, 12-R7B,
    12-R8A, 12-R8B and 12-R9B);""",
    ),
    # ---- The evidence README. Lane 12-R9B, findings 2 and 3.
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source an idle
  page where the parent's bar applied, and an interaction made during a hold or a model selection that starts one,
  would make it P1), and the manual's fixed update cadences, which state none of F-CANOPY-004's freshness contract,
  as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about every 4.8 s on the merge's trio leg).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a status
  indicator left stale past a change of the server's state during the hold, on a page where the parent's bar
  applied, and an interaction made during the hold would make it P1), and the manual's fixed update cadences, which
  state none of F-CANOPY-004's freshness contract, as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about
  every 4.8 s on the merge's trio leg).""",
    ),
]

# The record states the pass's own size; fill it in from SUBS, so the number cannot drift from the list.
_COUNTS = {"__N_LEDGER__": str(sum(1 for p, _o, _n in SUBS if p == LEDGER)), "__N_README__": str(sum(1 for p, _o, _n in SUBS if p == README))}
SUBS = [(p, o, n.replace("__N_LEDGER__", _COUNTS["__N_LEDGER__"]).replace("__N_README__", _COUNTS["__N_README__"])) for p, o, n in SUBS]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    texts = {}
    # Each substitution must match exactly once in its file both before the pass and at its own turn, so one that
    # an earlier substitution overlapped stops the pass instead of silently changing nothing.
    for path, old, _new in SUBS:
        texts.setdefault(path, Path(path).read_text(encoding="utf-8"))
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected one match in the original, found {n}: {old[:100]!r}")
    for k, (path, old, new) in enumerate(SUBS):
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: substitution {k} expected one match at its turn, found {n}: {old[:100]!r}")
        texts[path] = texts[path].replace(old, new, 1)
    if args.check:
        print(f"all {len(SUBS)} substitutions match once, in order ({_COUNTS['__N_LEDGER__']} in the ledger, {_COUNTS['__N_README__']} in the README)")
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
