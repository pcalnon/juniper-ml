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
"""Round 6's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``3e755469``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (the ledger's F-CANOPY-004, M-CANDIDATES-07 and
F-CANOPY-067 entries; plan §11; canopy at ``25c5c887`` and ``4f69524b``). Run from the juniper-ml worktree root on a
tree whose two files equal ``3e755469``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round6_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

F070_OLD = """**F-CANOPY-070 — canopy's manual gives steady-state polling surfaces fixed cadences, 1 s for status indicators and training metrics and 5 s for the topology, decision boundaries and dataset, where the freshness contract the owner accepted with F-CANOPY-004, to be stated in user-facing docs, makes them no freshness guarantee; no canopy doc states the contract, and on the trio's idle legs the status bar applied about every 4.8 s on the merge and never on the parent (P2, drift, P1 if the owner's re-evaluation of that contract leaves idle pages to the manual; canopy repo; long-standing, not a regression of canopy#731; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped to the contract in round 5, Lanes 12-R5A and 12-R5B; OPEN).**

- **The text** (`docs/USER_MANUAL.md` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1 at `:171`
  and `:276`): under "Update Intervals", "**Fast Updates** (1 second): Status indicators, training metrics"
  (`:175`) and "**Slow Updates** (5 seconds): Network topology, decision boundaries, dataset" (`:176`); under the
  Training Metrics tab, "**Real-time Updates** - Store updated every second (REST + WebSocket-assisted buffering)"
  (`:321`).
- **The contract** (F-CANOPY-004's owner disposition, 2026-08-26): clientside callbacks immediate,
  interaction-triggered renders within 16 s, fresh-session population within 40 s, and during-run steady-state
  polling surfaces "best-effort; **no freshness guarantee**", "as it must be stated in user-facing docs and in any
  row that asserts freshness". No canopy doc at `25c5c887` states it: a `git grep` of its docs for its wording
  finds nothing (round 5, Lane 12-R5B).
- **What was measured** (The live checks on the merge): the status bar on the trio's idle legs, 31 of the merge's
  32 watched requests executed in F-CANOPY-055's 150 s window, about one every 4.8 s, and none of the parent's
  118.
- **What was not** (round 5, Lanes 12-R5A and 12-R5B):
  - the training metrics where the manual's cadence applies. On the trio's idle legs the metrics feeder wrote the
    store in 1 of 304 and 1 of 303 of its answers on the merge and in 1 of 263 on the parent, canopy suppressing
    an unchanged fetch, so their ~5 s request cycle is no update rate. The demo legs' 1.85 s and 2.45 s are the
    full view's request cycles; canopy calls that view non-real-time, and its store changes only on every fifth
    request, every 9.5 s and 13.4 s (Full-history refetches). During training the window view, the one `:321`
    describes, is fed by the stream, drained on the 1 s fast tick (`dashboard_manager.py:4597-4610`,
    `:4943-4952`), with the REST fetch skipped while the stream is live (`:8107-8108`), and no Phase 12
    instrument read it (item 28);
  - the 5 s Slow Updates.
- **Not a regression of canopy#731.** In the steady state the parent's status bar never applied, where the merge's
  applied about every 4.8 s.
- **Rating:** P2, drift between the manual and the contract the owner ruled must be stated there; P1 if item 3's
  re-evaluation of the contract leaves idle pages to the manual, where the measured bar falls short of its 1 s
  (F-CANOPY-069's Rating).
- **Fixed when** canopy's manual states the contract in place of its fixed cadences (item 29)."""

F070_NEW = """**F-CANOPY-070 — canopy's manual gives status indicators and training metrics a fixed 1 s update cadence and topology, decision boundaries and dataset a fixed 5 s one, and states none of the freshness contract the owner accepted with F-CANOPY-004 to be stated in user-facing docs, under which, during a run, server-fed steady-state polling surfaces have no freshness guarantee and clientside ones are immediate; on the trio's idle legs the merge's status bar applied about every 4.8 s (P2, drift, plan §11; canopy repo; long-standing, not a regression of canopy#731; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped in rounds 5 and 6, Lanes 12-R5A, 12-R5B, 12-R6A and 12-R6B; OPEN).**

- **The text** (`docs/USER_MANUAL.md` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1 at
  `:171-172` and `:276`): under "Update Intervals", "**Fast Updates** (1 second): Status indicators, training
  metrics" (`:175`) and "**Slow Updates** (5 seconds): Network topology, decision boundaries, dataset" (`:176`);
  under the Training Metrics tab, "**Real-time Updates** - Store updated every second (REST + WebSocket-assisted
  buffering)" (`:321`). The manual and the demo quick start also claim "<100ms latency" for WebSocket updates
  (`docs/USER_MANUAL.md:39`, `:1445`; `docs/demo/DEMO_MODE_QUICK_START.md:59`).
- **The contract** (F-CANOPY-004's owner disposition, 2026-08-26): clientside callbacks immediate,
  interaction-triggered renders within 16 s, fresh-session population within 40 s, and during-run steady-state
  polling surfaces "best-effort; **no freshness guarantee**", "as it must be stated in user-facing docs and in any
  row that asserts freshness". No canopy doc at `25c5c887` states it: a `git grep` of its docs for its wording
  finds nothing (round 5, Lane 12-R5B). Its rows say nothing of idle pages (item 3).
- **What was measured** (The live checks on the merge): the status bar on the trio's idle legs, 31 of the merge's
  32 watched requests executed in F-CANOPY-055's 150 s window, about one every 4.8 s. The parent's bar executed
  none of 118 there, which is F-CANOPY-055, a surface that never renders, not a cadence (round 6, Lane 12-R6B).
- **What was not** (rounds 5 and 6, Lanes 12-R5A, 12-R5B and 12-R6B):
  - the training metrics where the manual's cadence applies. On the trio's idle legs the metrics feeder wrote the
    store in 1 of 304 and 1 of 303 of its answers on the merge and in 1 of 263 on the parent, canopy suppressing
    an unchanged fetch, so their ~5 s request cycle is no update rate. The demo legs' 1.85 s and 2.45 s are the
    full view's request cycles; canopy calls that view non-real-time, and its store changes only on every fifth
    request, every 9.5 s and 13.4 s (Full-history refetches). During training the window view, the one `:321`
    describes, is fed by the stream, drained on the 1 s fast tick (`dashboard_manager.py:4597-4610`,
    `:4943-4952`), with the REST fetch skipped while the stream is live (`:8107-8108`), and its charts are
    extended clientside from the same buffer (`metrics_panel.py:1003-1143`), the contract's "immediate" class; no
    Phase 12 instrument read either (item 28);
  - the 5 s Slow Updates (item 28).
- **Not a regression of canopy#731**: the parent's bar never applied on these legs.
- **Rating: P2.** Plan §11 makes the code the truth and a manual that differs from it drift, P2 unless it would
  mislead an operator into a destructive action, which a cadence does not; the steady-state cadence is the page's
  own and long-standing. F-CANOPY-069 is rated as a behaviour instead: a hold canopy#731 introduced, slower than the
  code it replaced, which the owner has not accepted. Round 4 rated this P1 on the manual read at its word, and
  round 5 gave it a P1 branch, both against §11 (round 6, Lane 12-R6B).
- **Fixed when** canopy's manual states the contract for a run and, for idle pages, what item 3 rules or a cadence
  measured there (item 29)."""

F071 = """**F-CANOPY-071 — on a page whose metrics stream is live, as it is while training, a successful model selection drops the Training Metrics view's history: it rebuilds the tab container over an empty metrics store, the REST fetch stays skipped while the stream is live, and the stream appends only the points after the selection, so the earlier history comes back only when the stream goes stale, the view is switched to full or the page reloads (P2 pending a live drive; canopy repo; read from the source, on canopy#731 and its parent alike; found in round 6 of Phase 12's review, Lane 12-R6B, after Lanes 12-R5A and 12-R5B read the path in round 5; OPEN).**

- **The path, by the source** (canopy at `25c5c887`, and the same at `4f69524b`):
  - a successful selection writes `model-class-store` (`dashboard_manager.py:2952`, `:3640`), on which
    `suppress_cascade_tabs` rebuilds the tab container (`:2893-2900`); a same-backend selection, a re-selection of
    the live model included, is accepted even during training (`main.py:4180-4183`);
  - the rebuilt metrics store starts empty (`metrics_panel.py:751`) in the window view (`:642`), while the stream's
    buffer and live flag sit outside the container (`dashboard_manager.py:2149`, `:2161`) and survive it;
  - the REST fetch answers `no_update` while the stream is live (`:8107-8108`; `:7939-7940` at `4f69524b`), and
    the stream's append writes the store's contents plus the new frames (`:4943-4952`, `:8039-8047`; `:7895` at
    `4f69524b`), here only the new ones; the charts, redrawn from the empty store, are then extended clientside
    from the same buffer (`metrics_panel.py:1003-1143`).
- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits.
- **Rating: P2 pending the drive**, as F-CANOPY-067 was filed from the source: a user-visible loss of the view's
  history, which a stale stream, the full view or a reload restores."""

SUBS = [
    # ---- The Summary.
    # Lanes 12-R6A (finding 1) and 12-R6B (finding 1): F-CANOPY-069, P1 on the manual, which the during-run row
    # does not reach on idle legs.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P2 under F-CANOPY-004's freshness
  contract, P1 if the owner's re-evaluation of that contract leaves idle pages to canopy's manual; round 1, Lane
  12-B1; rounds 3 to 5, Lanes 12-R3B, 12-R4B and 12-R5B).** One""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 on canopy's manual, which
  F-CANOPY-004's during-run freshness row does not reach on the idle legs measured, P2 if the owner extends that
  row to idle pages; round 1, Lane 12-B1; rounds 3 to 6, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B).** One""",
    ),
    # Lane 12-R6B (findings 3, 4 and 5; NIT (a)): F-CANOPY-070 as drift, and F-CANOPY-071, in the Summary.
    (
        LEDGER,
        """- **canopy's manual, filed as F-CANOPY-070 (OPEN; P2, drift; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B).**
  The manual gives steady-state polling surfaces fixed cadences, 1 s for status indicators and training metrics,
  where the freshness contract the owner accepted with F-CANOPY-004, to be stated in user-facing docs, makes them
  no freshness guarantee; no canopy doc states it. On the trio's idle legs the merge's status bar applied 31
  times in 150 s and the parent's never. The training metrics were not measured where the manual's cadence
  applies (New findings; items 3 and 29).""",
        """- **canopy's manual, filed as F-CANOPY-070 (OPEN; P2, drift; rounds 4 to 6, Lanes 12-R4B, 12-R5A, 12-R5B and
  12-R6B).** The manual gives status indicators and training metrics a fixed 1 s cadence and states none of the
  freshness contract the owner accepted with F-CANOPY-004 to be stated in user-facing docs, under which, during a
  run, server-fed steady-state polling surfaces have no freshness guarantee. On the trio's idle legs the merge's
  status bar applied 31 times in 150 s, about every 4.8 s (New findings; items 3 and 29).
- **A model selection on a training page, filed as F-CANOPY-071 (OPEN; P2 pending a drive; round 6, Lane
  12-R6B).** By the source, on canopy#731 and its parent alike, a successful selection while the metrics stream is
  live drops the Training Metrics view's history until the stream goes stale, the view goes full or the page
  reloads (New findings; item 28).""",
    ),
    # Lane 12-R6B (findings 2, 3 and 5): what was not verified live.
    (
        LEDGER,
        """  then (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B); the training metrics' own update
  cadence in the window view, which the stream feeds during training (round 5, Lanes 12-R5A and 12-R5B); dash
  4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
        """  then (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B), and one made while the stream is
  live, which by the source drops the view's history (F-CANOPY-071); a display-mode change or a model selection
  during a hold after a failure, timed against the 16 s F-CANOPY-004's contract gives interaction-triggered renders
  (round 6, Lane 12-R6B); the training metrics' own update cadence in the window view, which the stream feeds
  during training, on the store and on the charts it extends clientside (rounds 5 and 6, Lanes 12-R5A, 12-R5B and
  12-R6B); dash 4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
    ),
    # The counts.
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 81 findings, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**; no open
  P0, **4 open P1** and 18 open P2, F-CANOPY-069 and -070 the new ones, both P2 under F-CANOPY-004's freshness
  contract and P1 if the owner's re-evaluation of it leaves idle pages to canopy's manual (their Rating; item 3).
  F-CANOPY-068 no longer moves an open count by the owner's ruling (Matrix effect and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 82 findings, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **5 open P1** and 18 open P2, F-CANOPY-069, -070 and -071 the new ones: F-CANOPY-069 P1 on canopy's manual,
  P2 if the owner extends F-CANOPY-004's during-run freshness row to idle pages (item 3), and F-CANOPY-070 and
  -071 P2 (their Ratings). F-CANOPY-068 no longer moves an open count by the owner's ruling (Matrix effect and
  counts).""",
    ),
    # ---- The cost. Lane 12-R6B, finding 3.
    (
        LEDGER,
        """  stream refills the view with only the points after the selection (`:4943-4952`), on either commit. With no""",
        """  stream refills the view with only the points after the selection (`:4943-4952`), on either commit and whatever
  the pacer's state (F-CANOPY-071). With no""",
    ),
    # ---- New findings. Lanes 12-R6A and 12-R6B, finding 1: F-CANOPY-069's header.
    (
        LEDGER,
        """(P2 under the freshness contract the owner accepted with F-CANOPY-004, P1 if the owner's re-evaluation of that contract leaves idle pages to canopy's manual; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 5, Lanes 12-R3B, 12-R4B and 12-R5B; OPEN).**""",
        """(P1 on canopy's manual, which the during-run freshness row of F-CANOPY-004's contract does not reach on the idle legs measured, P2 if the owner extends that row to idle pages; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 6, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B; OPEN).**""",
    ),
    # Lanes 12-R6A and 12-R6B (findings 1 and 2): the rating, and the 16 s reading beside item 3.
    (
        LEDGER,
        """- **Rating: P2, under F-CANOPY-004's freshness contract** (plan §6.3,
  `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented behaviour, P2
  is cosmetic or drift). The owner accepted F-CANOPY-004 on 2026-08-26 under a freshness contract "as it must be
  stated in user-facing docs", whose row for steady-state polling surfaces is "best-effort; no freshness
  guarantee", and the ledger applied that row to refresh in rating F-CANOPY-053. A lane held 30–37 s after a
  failure, and then recovering, is a refresh that comes late, not a surface that never renders, so the row governs
  it, and a late refresh breaks no behaviour the contract documents. canopy's manual still says status indicators
  and training metrics update every second (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`): the contract never
  reached it, which is F-CANOPY-070. The row reads "during-run", and these measurements were on idle legs; if the
  owner's open re-evaluation of the contract (item 3) leaves idle pages to the manual, this is P1 on the manual
  read at its word. Rounds 3 and 4 rated it on the manual alone, and round 4 called that a reading with no ruling
  (Lanes 12-R3B and 12-R4B; corrected in round 5, Lane 12-R5B). That canopy#731 discloses the cost (`:504-506`,
  and its unshipped `[Unreleased]` CHANGELOG entry) settles nothing, a CHANGELOG's standing being Phase 10's open
  question to the owner. It is filed, not recorded beside the fix as canopy#613's cost and F-CANOPY-055's first
  fix were, because it is slower than the code it replaced on a non-OK reply, where those fixes replaced lanes
  that applied nothing on the pages they were measured on (round 3, Lane 12-R3B; round 4, Lane 12-R4B).""",
        """- **Rating: P1, on canopy's manual, which F-CANOPY-004's during-run freshness row does not reach on the idle legs
  measured; P2 if the owner extends that row to idle pages** (plan §6.3,
  `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented behaviour, P2
  is cosmetic or drift). The owner accepted F-CANOPY-004 on 2026-08-26 under a freshness contract "as it must be
  stated in user-facing docs", whose row for during-run steady-state polling surfaces is "best-effort; no
  freshness guarantee"; the ledger applied that row to refresh in rating F-CANOPY-053, during a live phase. Both
  injection runs were on the trio's idle legs, which no row of the contract reaches, so canopy's manual governs
  them, read with no ruling as item 26 reads it: status indicators and training metrics update every second
  (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`), and a 30–37 s hold after one failure breaks that. It is
  counted at P1, as the ledger counts F-CANOPY-065's and -068's open questions; if the owner's re-evaluation of the
  contract (item 3) extends the row to idle pages, it is P2. Round 5 rated it P2 under that row, which reaches none
  of these measurements (Lanes 12-R6A and 12-R6B). Beside item 3 too, from the source and not driven: during the
  hold a display-mode change waits behind the bound (`:588`) and a model selection leaves the lane to wait it out,
  so interaction-triggered renders, which the contract gives 16 s, can take 30 s or more. The ledger recorded such
  a breach for the owner's re-evaluation without filing it (M-CANDIDATES-07, Phase 7), and does the same here, the
  contract being in none of canopy's docs, against which §6.3 rates (item 28 owes the timed drive; round 6, Lane
  12-R6B). That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry)
  settles nothing, a CHANGELOG's standing being Phase 10's open question to the owner. It is filed, not recorded
  beside the fix as canopy#613's cost and F-CANOPY-055's first fix were, because it is slower than the code it
  replaced on a non-OK reply, where those fixes replaced lanes that applied nothing on the pages they were measured
  on (rounds 3 and 4, Lanes 12-R3B and 12-R4B).""",
    ),
    # The owner's questions, F-CANOPY-070 as drift, and F-CANOPY-071.
    (
        LEDGER,
        """- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract, which decides whether idle pages
  fall to canopy's manual and so whether this and F-CANOPY-070 are P1 (Rating, above); then, ACCEPT the cost as the
  design's price, and the entry reads ACCEPTED, or ask canopy for a faster recovery from a failed request. Best
  answered before the release that ships canopy#731 (item 27).

"""
        + F070_OLD,
        """- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract: whether its during-run row
  extends to idle pages, which would make this P2, and how a hold that keeps interaction-triggered renders past the
  contract's 16 s sits with it (Rating, above); then, ACCEPT the cost as the design's price, and the entry reads
  ACCEPTED, or ask canopy for a faster recovery from a failed request. Best answered before the release that ships
  canopy#731 (item 27).

"""
        + F070_NEW
        + """

"""
        + F071,
    ),
    # ---- F-CANOPY-058's Status. Lane 12-R6B, finding 3.
    (
        LEDGER,
        """  items 28 and 29; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B). With nothing
  unacknowledged, a selection costs about one round trip, as canopy says. What follows describes `main` before
  canopy#731.""",
        """  items 28 and 29; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B). With nothing
  unacknowledged, a selection costs about one round trip on a page without a live metrics stream, as canopy says;
  with one, it drops the view's history whatever the pacer's state (F-CANOPY-071; round 6, Lane 12-R6B). What
  follows describes `main` before canopy#731.""",
    ),
    # ---- The Consensus record. Lane 12-R6B, finding 3: round 5's record, where the live-stream reading went.
    (
        LEDGER,
        """    says (Lanes 12-R5A, finding 2, and 12-R5B, finding 3), in the cost section, F-CANOPY-069, F-CANOPY-058's
    Status, the Summary, items 28 and 29, and the evidence README;""",
        """    says (Lanes 12-R5A, finding 2, and 12-R5B, finding 3), in the cost section, F-CANOPY-069, F-CANOPY-058's
    Status, the Summary, items 28 and 29, and the evidence README: the stream qualifier went to each, the refill
    with only the later points to the cost section and item 28 alone, and "about one round trip" to F-CANOPY-058's
    Status without the qualifier, both corrected in round 6 (Lane 12-R6B, finding 3);""",
    ),
    # Lanes 12-R6A (finding 3) and 12-R6B (finding 1): round 5's record, Lane 12-R5B's alternative fix.
    (
        LEDGER,
        """    no measurement would change, and owes the measurement as a regime (item 28). Its finding 1 offered rating both
    P2 under the contract, or putting the idle-page question beside item 3; the pass does both.""",
        """    no measurement would change, and owes the measurement as a regime (item 28). Its finding 1 offered rating both
    P2 under the contract or, as an alternative, to "argue that the contract's 'during-run' row leaves idle pages to
    the manual, and put that narrower question beside item 3"; the pass rated both P2 and put the question beside
    item 3, without taking that argument, which round 6 took (Lanes 12-R6A, finding 3, and 12-R6B, finding 1).""",
    ),
    # The Consensus record's round 6, after round 5's.
    (
        LEDGER,
        """- **What the evidence cannot support, added:** the window view's update cadence during training, which the stream
  feeds (item 28); and whether F-CANOPY-004's "during-run" row covers idle pages, the owner's (item 3).

### Matrix effect and counts""",
        """- **What the evidence cannot support, added:** the window view's update cadence during training, which the stream
  feeds (item 28); and whether F-CANOPY-004's "during-run" row covers idle pages, the owner's (item 3).

- **Round 6**: two lanes on the frozen `3e755469`, briefed on round 5's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R6{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md`.
  - Lane 12-R6A replayed round 5's pass byte for byte, re-derived its figures, quotes and counts with its own
    readers, rebuilt the 16 round-5 probes and ran each CodeQL-edited probe against its verbatim copy, with
    identical output, and read F-CANOPY-004's contract for its reach.
  - Lane 12-R6B was adversarial on the pass, replayed it too, and read the contract's other rows and the stream's
    paths in canopy's source on both commits.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r6_{a,b}_*.py` (12 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 6`, and the 6 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r6`.
- **Verdicts.** Both returned SOUND-WITH-FIXES, and both found, independently, that round 5's P2 default rests on a
  row that reaches none of the measurements. Lane 12-R6B's three MAJORs also change two owed actions and file a
  finding, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 7.
- **What round 6 changed:**
  - F-CANOPY-069's rating, P1 again: on canopy's manual, since F-CANOPY-004's steady-state row reads "during-run"
    and both injection runs were on idle legs, counted at P1 as the ledger counts F-CANOPY-065's and -068's open
    questions; P2 if item 3 extends the row to idle pages (Lanes 12-R6A, finding 1, and 12-R6B, finding 1). The
    sentence that a late refresh breaks no behaviour the contract documents is struck: by the source, a hold keeps
    interaction-triggered renders past the contract's 16 s, which goes beside item 3 unfiled, as M-CANDIDATES-07
    did, with a timed drive owed in item 28 (Lane 12-R6B, finding 2);
  - F-CANOPY-070 P2, drift, with no P1 branch, by plan §11 (Lane 12-R6B, finding 4); its claim limited to what the
    contract disclaims during a run, the clientside paths named under its "immediate" row, the parent's bar left to
    F-CANOPY-055, and the manual's latency claims added (Lanes 12-R6A, finding 2, and 12-R6B, finding 5 and NITs (a)
    and (e));
  - F-CANOPY-071 filed: by the source, on both commits, a successful model selection on a page whose stream is live
    drops the Training Metrics view's history whatever the pacer's state, P2 pending a drive, as F-CANOPY-067 was
    filed (Lane 12-R6B, finding 3). F-CANOPY-058's "about one round trip" now holds only without a live stream;
  - the counts: 82 findings, 23 open, 5 open P1 and 18 open P2; with F-CANOPY-065 or F-CANOPY-069 P2, 4 and 19;
    with both, 3 and 20;
  - item 3 records the idle-page question and the 16 s reading; item 28 owes the timed drive, the selection on a
    training page on both commits, the charts' clientside path and the Slow Updates; and item 29 states the
    contract's whole table for a run, waits on item 3 for idle pages, and reaches the manual's latency claims
    (Lanes 12-R6A, finding 2, and 12-R6B, findings 2 to 5 and NITs (e) and (f));
  - wording: the 0.8.1 lines (Lane 12-R6A, NIT 4; Lane 12-R6B, NIT (b)); the evidence README's rating line; and
    round 5's record, its account of Lane 12-R5B's alternative fix (Lanes 12-R6A, finding 3, and 12-R6B, finding
    1) and of where the live-stream reading went (Lane 12-R6B, finding 3).
  - Not taken: Lane 12-R6B's NIT (d), that F-CANOPY-058's Status keeps "during a fetch" where other places say "while
    a metrics request is unacknowledged": its limit is the eviction, which needs a request in flight. Its NIT (c),
    the Summary's missing P1 branch for F-CANOPY-070, falls away with that branch.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round6_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** F-CANOPY-004's row, "during-run", against the injection
  legs, `:8052` and `:8053`, both idle; plan §11's drift rule
  (`JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`); M-CANDIDATES-07's handling of a 16 s breach
  and F-CANOPY-067's filing from the source; in canopy at `25c5c887`, the stream's buffer and live flag outside the
  tab container (`dashboard_manager.py:2149`, `:2161`), the selection's write of `model-class-store` (`:2952`,
  `:3640`), the charts' clientside extension (`metrics_panel.py:1003-1143`) and the manual's latency claims
  (`docs/USER_MANUAL.md:39`, `:1445`; `docs/demo/DEMO_MODE_QUICK_START.md:59`); and at `4f69524b`, the same REST
  skip (`dashboard_manager.py:7939-7940`), append (`:7895`) and rebuilt store (`metrics_panel.py:642`, `:751`).
- **Slips.** Lane 12-R6A did not export `TMPDIR` in its plain shells or five inline checks, and ran the repo's triage
  before its own reader, against the brief's order; none of these writes temporary files. Lane 12-R6B reports none.
- **What the evidence cannot support, added:** F-CANOPY-071 and the 16 s reading, until driven (item 28).

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts.
    (
        LEDGER,
        """- **Counts**, from `e2e_finding_triage.py`: **81 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**.""",
        """- **Counts**, from `e2e_finding_triage.py`: **82 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**.""",
    ),
    (
        LEDGER,
        """  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 19 open P2.
  - **18 open P2**, F-CANOPY-069 and -070 the new ones, both P2 under F-CANOPY-004's freshness contract. If the
    owner's re-evaluation of the contract leaves idle pages to canopy's manual (item 3), both are P1: 6 open P1
    and 16 open P2, or 5 and 17 with F-CANOPY-065 P2. F-CANOPY-069 was filed in round 1 of this phase's review as
    P2, rated conditionally in round 3 and P1 in round 4, when F-CANOPY-070 was filed, and both P2 under the
    contract in round 5 (Lanes 12-R3B, 12-R4B and 12-R5B).""",
        """  - **5 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1
    only if a shipped CHANGELOG or design-plan promise counts as documented, and F-CANOPY-069 only while
    F-CANOPY-004's during-run freshness row does not reach idle pages (item 3): with one of them P2, 4 open P1 and
    19 open P2, and with both, 3 and 20.
  - **18 open P2**, F-CANOPY-070 and -071 among them. F-CANOPY-069 was filed in round 1 of this phase's review as
    P2, rated conditionally in round 3, P1 in round 4, P2 under the contract in round 5 and P1 again in round 6,
    the row it rested on reaching none of its measurements (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B).
    F-CANOPY-070, filed in round 4, is P2 as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane
    12-R6B).""",
    ),
    # ---- Still owed. Item 3 (Lanes 12-R6A and 12-R6B, findings 1 and 2).
    (
        LEDGER,
        """- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, which reads "during-run", covers idle pages, where F-CANOPY-069 and -070 were
  measured: if it leaves them to canopy's manual, both are P1 (6 open P1 and 16 open P2). The contract was to be
  stated in user-facing docs and is in none of canopy's, which F-CANOPY-070 records and item 29 owes (round 5,
  Lane 12-R5B).""",
        """- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, which reads "during-run", reaches idle pages, where F-CANOPY-069 was measured:
  until it does, F-CANOPY-069 is P1 on canopy's manual, and if it is extended, P2 (4 open P1 and 19 open P2).
  Beside it, from the source and not driven: during F-CANOPY-069's hold a display-mode change or a model selection
  keeps an interaction-triggered render past the contract's 16 s, recorded for this re-evaluation and not filed, as
  M-CANDIDATES-07 was (item 28 owes the timed drive). The contract was to be stated in user-facing docs and is in
  none of canopy's, which F-CANOPY-070 records and item 29 owes (rounds 5 and 6, Lanes 12-R5B, 12-R6A and 12-R6B).""",
    ),
    # Item 15.
    (
        LEDGER,
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: they are rated under F-CANOPY-004's
  freshness contract, so item 3 is the question that can move them (their Rating; round 5, Lane 12-R5B).""",
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: item 3 is the question that can move
  F-CANOPY-069, and F-CANOPY-070 is drift (their Ratings; rounds 5 and 6, Lanes 12-R5B and 12-R6B).""",
    ),
    # Item 28 (Lane 12-R6B, findings 2, 3 and 5; NIT (f)).
    (
        LEDGER,
        """    4, Lane 12-R4B); the window view's update cadence during training, which the stream feeds and no Phase 12
    instrument read (F-CANOPY-070; round 5, Lanes 12-R5A and 12-R5B); a browser other than headless Chromium; and
    dash 4.4.1, which canopy's""",
        """    4, Lane 12-R4B); a successful model selection with nothing unacknowledged on a training page, on both commits,
    which by the source drops the view's history (F-CANOPY-071; round 6, Lane 12-R6B); a display-mode change, with
    a history longer than the window, and a model selection, each during a hold after a failure and timed from the
    interaction against F-CANOPY-004's 16 s (item 3; round 6, Lane 12-R6B); the window view's update cadence during
    training, which the stream feeds and no Phase 12 instrument read, on the store and on the charts the stream
    extends clientside (`metrics_panel.py:1003-1143`), and the manual's 5 s Slow Updates (F-CANOPY-070; rounds 5
    and 6, Lanes 12-R5A, 12-R5B and 12-R6B); a browser other than headless Chromium; and dash 4.4.1, which
    canopy's""",
    ),
    # Item 29 (Lanes 12-R6A, finding 2, and 12-R6B, findings 4 and 5, NIT (e)).
    (
        LEDGER,
        """    A correction is owed in canopy's manual too: its "Update Intervals" and "Store updated every second"
    (`docs/USER_MANUAL.md:173-176`, `:321` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1) give
    steady-state polling surfaces fixed cadences, where F-CANOPY-004's contract, which the owner ruled must be
    stated in user-facing docs, gives them none; stating the contract there fixes F-CANOPY-070 and needs no
    measurement (round 3, Lane 12-R3B; owed outright from round 4, Lane 12-R4B; to the contract from round 5,
    Lanes 12-R5A and 12-R5B).""",
        """    A correction is owed in canopy's manual too: its "Update Intervals", "Store updated every second" and "<100ms
    latency" claims (`docs/USER_MANUAL.md:39`, `:173-176`, `:321`, `:1445` at `25c5c887`, the manual unchanged by
    canopy#731; `docs/demo/DEMO_MODE_QUICK_START.md:59`) give fixed cadences and latencies, where F-CANOPY-004's
    contract, which the owner ruled must be stated in user-facing docs, gives during-run steady-state polling
    surfaces none and clientside ones "immediate". Stating its table there, for a run, needs no measurement; for
    idle pages, which its rows do not reach, the manual waits on item 3, or on a cadence measured there. That fixes
    F-CANOPY-070 (round 3, Lane 12-R3B; owed outright from round 4, Lane 12-R4B; to the contract from round 5,
    Lanes 12-R5A and 12-R5B; its reach and its idle half from round 6, Lanes 12-R6A and 12-R6B).""",
    ),
    # ---- The evidence README. Lanes 12-R6A (finding 2) and 12-R6B (finding 1).
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 under F-CANOPY-004's freshness contract), and the
  manual's fixed update cadences, which that contract disclaims, as F-CANOPY-070 (OPEN, P2; the status bar applied
  about every 4.8 s on the merge's trio leg and never on the parent's).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 on canopy's manual, which F-CANOPY-004's during-run
  freshness row does not reach on these idle legs; P2 if the owner extends that row to idle pages), and the
  manual's fixed update cadences, which state none of that contract, as F-CANOPY-070 (OPEN, P2, drift; the status
  bar applied about every 4.8 s on the merge's trio leg).""",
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
