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
"""Round 3's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``3a929ce9``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (dash 4.2.0's renderer at
``/opt/miniforge3/envs/JuniperCanopy1/.../dash_renderer.dev.js``; canopy at ``25c5c887``). Run from the juniper-ml
worktree root on a tree whose two files equal ``3a929ce9``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round3_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # Lane 12-R3B, F1: F-CANOPY-069's rating is conditional on the owner's reading of canopy's manual.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (P2, OPEN; round 1, Lane 12-B1).** One""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 if canopy's manual promises
  its 1 s update cadence, else P2, the owner's question; round 1, Lane 12-B1; round 3, Lane 12-R3B).** One""",
    ),
    # Lane 12-R3A, F1: a model selection's rebuild does not recover the lane; round 2's recovery path, reverted.
    (
        LEDGER,
        """  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound, on
  a reload or, for the metrics lane, on a live/one-shot model switch (by the source, not driven; Lanes 12-B2,
  12-R2A and 12-R2B) (The cost).""",
        """  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload; a model selection's rebuild of the tab container does not help it (by the source, not driven; Lane
  12-B2; round 3, Lane 12-R3A) (The cost).""",
    ),
    # Lane 12-R3B, F1: the counts.
    (
        LEDGER,
        """  P0, **4 open P1** and 17 open P2, F-CANOPY-069 the new one. F-CANOPY-068 no longer moves an open count by the
  owner's ruling (Matrix effect and counts).""",
        """  P0, **5 open P1** and 16 open P2, F-CANOPY-069 the new one, P1 unless the owner reads canopy's manual's 1 s
  update cadence as a description of the poll Interval (its Rating). F-CANOPY-068 no longer moves an open count by
  the owner's ruling (Matrix effect and counts).""",
    ),
    # Lane 12-R3A, F1, in the cost section.
    (
        LEDGER,
        """  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`); the bound, a
  reload or, for the metrics lane, a live/one-shot model switch recovers it, the switch because it rebuilds the
  tab container and re-runs the feeder, whose answer acknowledges the outstanding request (`:494-498`,
  `:2893-2900`, `:4930-4933`; by the source, not driven; Lane 12-B2; round 2, Lanes 12-R2A and 12-R2B).""",
        """  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`), so only the
  bound or a reload recovers it. A model selection, live/one-shot or a re-selection of the live model, rebuilds the
  tab container (`:2893-2900`) and so re-requests the feeder (`:494-498`) and its pacer, in one execution group;
  while the pacer answers `no_update`, dash 4.2.0 drops the feeder's initial call
  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either (by the source, not driven;
  Lane 12-B2; round 3, Lane 12-R3A, against round 2's reading).""",
    ),
    # Lane 12-R3B, F1: the header, conditional.
    (
        LEDGER,
        """where canopy#613's guard retried a non-OK reply on the metrics store in 3.1–3.9 s (P2, canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, and scoped in round 2, Lane 12-R2B; OPEN).**""",
        """where canopy#613's guard retried a non-OK reply on the metrics store in 3.1–3.9 s (P1 if canopy's manual promises the 1 s update cadence it states, else P2, the owner's question; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in round 3, Lane 12-R3B; OPEN).**""",
    ),
    # Lane 12-R3B, F6(b): the parent's bar was measured not applying on F-CANOPY-055's census pages, on this leg.
    (
        LEDGER,
        """  - the status bar: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s, though on these pages the parent's
    bar applied nothing (F-CANOPY-055's census, 0 of 118).""",
        """  - the status bar: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s, though on this leg the parent's bar
    applied nothing (F-CANOPY-055's census on `:8053`, 0 of 118; round 3, Lane 12-R3B).""",
    ),
    # Lane 12-R3A, F1: the rebuild does not help.
    (
        LEDGER,
        """  tick to at least 30 s (Lane 12-B1). A page in use can recover the metrics lane sooner through a live/one-shot
  model switch, which rebuilds the tab container and re-runs the feeder, whose answer acknowledges the outstanding
  request (`:494-498`, `:2893-2900`, `:4930-4933`); a display-mode change waits behind the bound (`:588`), and a
  tab switch or an Apply's end only re-enables an Interval the pacer already waits on (round 1, Lane 12-B2; round
  2, Lanes 12-R2A and 12-R2B).""",
        """  tick to at least 30 s (Lane 12-B1). A page in use does not recover sooner: a display-mode change waits behind the
  bound (`:588`); a tab switch or an Apply's end only re-enables an Interval the pacer already waits on; and a model
  selection's rebuild of the tab container re-requests the feeder and its pacer in one execution group, where
  dash 4.2.0 drops the feeder's initial call while the pacer answers `no_update` (`dash_renderer.dev.js:3113-3136`)
  (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the rebuild recovers the lane).""",
    ),
    # Lane 12-R3B, F1 and F4: the rating, conditional; the filing rationale.
    (
        LEDGER,
        """- **Why P2** (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a
  documented behaviour, P2 is cosmetic or drift). canopy's manual says status indicators and training metrics
  update every second (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`), a cadence the ledger has not held canopy
  to: it counts F-CANOPY-055 FIXED at a ~5 s applied cadence on the trio's page. A 30–37 s gap after a failure,
  recovered at the bound, is drift from that nominal cadence, transient, and blocks no mandate-named workflow.
  That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry) does not
  settle the rating: whether a CHANGELOG counts as documented is Phase 10's open question to the owner. It is
  filed, not recorded beside the fix as earlier fixes' costs were, because it is measured and is slower than the
  code it replaced on a non-OK reply (round 2, Lane 12-R2B).""",
        """- **Rating: P1 or P2, the owner's question** (plan §6.3,
  `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented behaviour, P2
  is cosmetic or drift). canopy's manual, which §6.3 already counts (item 26; F-CANOPY-056 and -057 were rated P1
  on it), says status indicators and training metrics update every second (`docs/USER_MANUAL.md:175`, `:321` at
  `25c5c887`). If that promises an applied cadence, a 30–37 s freeze after a failure breaks it, and this is P1. If
  it describes the poll Intervals, which are 1 s on both commits (`canopy_constants.py:370`, `:412`), this is P2:
  drift, transient, and blocking no mandate-named workflow. Round 2 rated it P2 by reading the manual's cadence as
  nominal, which no ruling supports; the ledger rates an open documentation question conditionally, as it rates
  F-CANOPY-065 and -068 (round 3, Lane 12-R3B). Either way the manual describes a cadence no commit here applies on
  the trio's page (item 29). That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]`
  CHANGELOG entry) settles nothing, a CHANGELOG's standing being Phase 10's open question to the owner. It is
  filed, not recorded beside the fix as canopy#613's cost and F-CANOPY-055's first fix were, because it is slower
  than the code it replaced on a non-OK reply, where those fixes replaced lanes that applied nothing (round 3,
  Lane 12-R3B).""",
    ),
    # Lane 12-R3B, F3: the parent's guarded metrics lane fails once its watchdog fires mid-request, not above 1 s.
    (
        LEDGER,
        """  trips stay above its stale bound applying nothing, is neither disclosed by canopy#731 nor measured, and is no
  worse than the parent, which fails above 1 s. It is stated as a limit of the fix in F-CANOPY-055's and
  F-CANOPY-058's Status, and owed as a regime in item 28.""",
        """  trips stay above its stale bound applying nothing, is neither disclosed by canopy#731 nor measured, and is about
  as bad as the parent: its status bar fails above 1 s, and its guarded metrics lane once its watchdog fires
  mid-request, about 30–35 s into a request (sooner by F-CANOPY-068's early clock), where the merge's fails above
  its bound, 30 s at the floor (round 3, Lane 12-R3B). It is stated as a limit of the fix in F-CANOPY-055's and
  F-CANOPY-058's Status, and owed as a regime in item 28.""",
    ),
    (
        LEDGER,
        """- **Owner question:** ACCEPT it as the design's price, and the entry reads ACCEPTED; or ask canopy for a faster
  recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).""",
        """- **Owner questions:** first, whether canopy's manual's update intervals promise an applied cadence, which rates
  this P1 or P2 (Rating, above); then, ACCEPT the cost as the design's price, and the entry reads ACCEPTED, or ask
  canopy for a faster recovery from a failed request. Best answered before the release that ships canopy#731
  (item 27).""",
    ),
    # Lane 12-R3B, F6(c): F-CANOPY-025's answer holds below the pacer's bound.
    (
        LEDGER,
        """  every response. F-CANOPY-025 stays FIXED, and Phase 9's question, whether a slow page regresses it, is answered
  on the merge, and on the parent the other way:""",
        """  every response. F-CANOPY-025 stays FIXED, and Phase 9's question, whether a slow page regresses it, is answered
  on the merge for round trips under the pacer's bound (above it, by the source, the bar and the switch freeze
  again; F-CANOPY-055's Status; round 3, Lane 12-R3B), and on the parent the other way:""",
    ),
    # Lane 12-R3A, F1: the model-selection limit, in F-CANOPY-058's Status.
    (
        LEDGER,
        """  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). What follows describes `main`
  before canopy#731.""",
        """  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). A second, also from the source and
  not driven: a model selection during a fetch rebuilds the tab container, whose feeder initial call evicts the
  request in flight (`dash_renderer.dev.js:3027`) and is then dropped while the pacer answers `no_update`
  (`:3113-3136`), so the lane waits out the bound, where canopy#731's comment says that path costs at most one
  response (`dashboard_manager.py:494-498`; Phase 12, item 28; round 3, Lane 12-R3A). What follows describes
  `main` before canopy#731.""",
    ),
    # Lanes 12-R3A (NIT 2) and 12-R3B (F5a): round 1's record misquoted Lane 12-B2's finding 8.
    (
        LEDGER,
        """0.8.1, since releases before canopy#613 have no guard; its "every canopy release so far" for the switch (finding""",
        """0.8.1, since releases before canopy#613 have no guard; its "every released canopy" for the switch (finding""",
    ),
    # Lane 12-R3A (table): two more concurring lanes in round 1's record.
    (
        LEDGER,
        """    deduced (Lanes 12-A2 and 12-B1); "2.4 s later" (Lane 12-A2); "7–41 s" (Lanes 12-A2 and 12-A3); the demo merge's""",
        """    deduced (Lanes 12-A2 and 12-B1); "2.4 s later" (Lanes 12-A2 and 12-B2); "7–41 s" (Lanes 12-A2, 12-A3 and
    12-B1); the demo merge's""",
    ),
    # Lane 12-R3A, NIT 3: Lane 12-R2A mutated transcripts, not readers.
    (
        LEDGER,
        """    every new figure with its own readers first, mutated the readers, and re-ran the probe archiver and the CodeQL""",
        """    every new figure with its own readers first, ran the repo's readers on its own mutated transcripts, and re-ran
    the probe archiver and the CodeQL""",
    ),
    # Lanes 12-R3A (F1) and 12-R3B (F3, F5b): round 2's record, corrected where it would now mislead.
    (
        LEDGER,
        """    neither disclosed nor measured nor a regression against the parent, which fails above 1 s; it is now a limit of""",
        """    neither disclosed nor measured nor a regression against the parent (its status bar fails above 1 s, and its
    guarded metrics lane, round 3 adds, once its watchdog fires mid-request); it is now a limit of""",
    ),
    (
        LEDGER,
        """    gap, Lane 12-R2A). Its rating stays P2, now argued from the manual's 1 s cadence, which the ledger treats as
    nominal, rather than from canopy#731's own disclosure;""",
        """    gap, Lane 12-R2A). Its rating stays P2, now argued from the manual's 1 s cadence, which the ledger treats as
    nominal, rather than from canopy#731's own disclosure (re-rated conditional in round 3, Lane 12-R3B);""",
    ),
    (
        LEDGER,
        """    acknowledges the outstanding request, so "only the bound or a reload" is gone (Lanes 12-R2A and 12-R2B);""",
        """    acknowledges the outstanding request, so "only the bound or a reload" is gone (Lanes 12-R2A and 12-R2B);
    reverted in round 3, the renderer dropping that initial call while the pacer answers `no_update` (Lane 12-R3A);""",
    ),
    (
        LEDGER,
        """    (Lane 12-R2B); and round 1's record: lanes that concurred, added (Lane 12-R2A); the canopy lines, credited to a
    check by hand (Lane 12-R2A); and three items it mis-stated (Lane 12-R2B).""",
        """    (Lane 12-R2B); the limits each status states, now "as they apply to it" (Lane 12-R2B, finding 5); the guard's
    retry, 3.1–3.9 s rather than "the next tick" (Lane 12-R2A, finding 7); and round 1's record: lanes that
    concurred, added (Lane 12-R2A); the canopy lines, credited to a check by hand (Lane 12-R2A); and three items it
    mis-stated (Lane 12-R2B). The last two were left out of this record until round 3 (Lane 12-R3B).""",
    ),
    (
        LEDGER,
        """- **Re-derived by the orchestrator before applying:** the model-switch path at `25c5c887` (`:494-498`,
  `:2893-2900`, `:4930-4933`);""",
        """- **Re-derived by the orchestrator before applying:** the model-switch path's canopy lines at `25c5c887`
  (`:494-498`, `:2893-2900`, `:4930-4933`), though not the renderer's handling of them, which round 3 read (Lane
  12-R3A);""",
    ),
    # The Consensus record's round 3, after round 2's.
    (
        LEDGER,
        """- **What the evidence cannot support, added:** a page whose round trips stay above the pacer's stale bound, read
  from the source only.

### Matrix effect and counts""",
        """- **What the evidence cannot support, added:** a page whose round trips stay above the pacer's stale bound, read
  from the source only.

- **Round 3**: two lanes on the frozen `3a929ce9`, briefed on round 2's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R3{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md`.
  - Lane 12-R3A replayed round 2's pass on `4dc1c917` and got `3a929ce9`'s two files byte for byte, re-derived
    every new figure with its own readers first, read the model-selection path through dash 4.2.0's renderer, and
    rebuilt all 17 round-2 probes from the lanes' scratch copies.
  - Lane 12-R3B was adversarial on the pass and replayed it too.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r3_{a,b}_*.py` (16 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 3`, and the 10 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r3`.
- **Verdicts.** Both returned SOUND-WITH-FIXES, each with one MAJOR. Lane 12-R3A's removes the recovery path round
  2 added, an action a reader would take; Lane 12-R3B's re-rates F-CANOPY-069, which moves the open counts. So §4
  of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 4.
- **What round 3 changed:**
  - F-CANOPY-069's rating, now P1 if canopy's manual promises the 1 s update cadence it states, else P2, the
    owner's question, as F-CANOPY-065 and -068 are rated. Round 2's P2 read the manual's cadence as nominal, which
    no ruling supports, and the ledger rated F-CANOPY-056 and -057 P1 on the manual (Lane 12-R3B). The counts move
    to 5 open P1 and 16 open P2; with one of F-CANOPY-065 and -069 P2, to 4 and 17; with both, to 3 and 18. Item
    29 now owes the manual's correction, and item 15 the question (Lane 12-R3B);
  - the recovery path round 2 added, reverted: a model selection's rebuild re-requests the feeder and its pacer in
    one execution group, and dash 4.2.0 drops the feeder's initial call while the pacer answers `no_update`, so only
    the bound or a reload recovers the lane (Lane 12-R3A; Refuted, below). By the same reading, a selection made
    during a fetch evicts the request in flight and leaves the lane to wait out the bound, where canopy#731's
    comment says that path costs at most one response: now a limit in F-CANOPY-058's Status and a regime owed in
    item 28, read from the source and not driven (Lane 12-R3A);
  - the parent's guarded metrics lane in the comparison, which fails once its watchdog fires mid-request, about
    30–35 s in, not above 1 s (Lane 12-R3B);
  - wording: the filing rationale, measured costs having been recorded beside earlier fixes (Lane 12-R3B);
    F-CANOPY-025's answer, which holds below the pacer's bound (Lane 12-R3B); the parent's bar measured on its leg,
    not on the injection pages (Lane 12-R3B); item 4's loads (Lane 12-R3B); item 24's self-test, which reports FAIL
    where it cannot build a case (Lane 12-R3B); round 1's record, its misquote of Lane 12-B2's finding 8 and two
    attributions (Lanes 12-R3A and 12-R3B); and round 2's, its account of Lane 12-R2A's mutations, its comparison
    with the parent, its recovery path, its rating and two dispositions it left out (Lanes 12-R3A and 12-R3B).
  - Two fixes were taken in another form. Round 2's record keeps its recovery-path item, marked reverted, where
    Lane 12-R3A proposed dropping it, since the record reports what round 2 did. And F-CANOPY-069's question goes
    to the owner in item 15, beside F-CANOPY-065's and -068's, where Lane 12-R3B proposed placing it beside item
    26; item 29 owes the manual's correction.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round3_corrections.py`,
    28 substitutions in the ledger and 2 in the evidence README.
- **Re-derived by the orchestrator before applying:** in dash 4.2.0's renderer, the pruning of a callback all of
  whose inputs were touched and none updated in its execution group (`dash_renderer.dev.js:3113-3136`); the
  layout-chunk collection, which adds a callback by its output inside the chunk unless it prevents its initial
  call, and by its input, with no such check, when its output lies outside it (`:6966-6995`); one execution group per chunk
  (`:1707-1713`); the dropped duplicate initial call (`:2992-2996`); and the watched duplicate removed, the
  eviction (`:3027`). In canopy at `25c5c887`: the request and ack stores outside the tab container
  (`dashboard_manager.py:2105-2106`), the display-mode and metrics stores inside it (`metrics_panel.py:642`,
  `:751`), the pacer's `prevent_initial_call=True` and the feeder's `False` (`dashboard_manager.py:2690`,
  `:4915`), the model switch refused during training (`main.py:4185-4190`), and the poll Intervals' 1 s
  (`canopy_constants.py:370`, `:412`). In the ledger, the P1 ratings of F-CANOPY-056 and -057 on canopy's manual.
  On the evidence tree, item 24's self-test results, by running `--self-test` on the parent's demo leg and the
  seven pacer transcripts.
- **Refuted:** Lane 12-R3B's finding 2, that re-selecting the live model recovers the lane. Its trace, by its own
  account, has the rebuilt pacer answer `no_update` and the feeder's initial call then acknowledge the request;
  the renderer drops that initial call instead, its only input having been touched and not updated in the same
  execution group (`dash_renderer.dev.js:3113-3136`). Its observation that any successful selection rebuilds the
  tab container stands, and is now in the text. Round 2's lanes read the path the same way, citing only the
  renderer's collection of the feeder by its output (`:6967-6981`; Lane 12-R3A).
- **Slips.** Lane 12-R3B did not set `TMPDIR` as briefed; none of the scripts it ran writes temporary files. Lane
  12-R3A reports none.
- **What the evidence cannot support, added:** that a model selection does not recover the lane, and that one made
  during a fetch costs a full bound, both read from the source only: Lane 12-R3A named a drive as the way to settle
  its disagreement with round 2's lanes, and none was run, the dispute being one about what the renderer says (§5
  of the consensus procedure); and F-CANOPY-069's rating, which waits on the owner.

### Matrix effect and counts""",
    ),
    # Lane 12-R3B, F6(c), in the Matrix; F1, the counts.
    (
        LEDGER,
        """- **F-CANOPY-025** stays counted FIXED, now with its allow arm driven on the pacer where the old lane fails, and""",
        """- **F-CANOPY-025** stays counted FIXED, now with its allow arm driven on the pacer where the old lane fails (for
  round trips under the pacer's bound; F-CANOPY-055's Status), and""",
    ),
    (
        LEDGER,
        """  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 18 open P2.
  - **17 open P2**, F-CANOPY-069 the new one (filed in round 1 of this phase's review).""",
        """  - **5 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1
    only if a shipped CHANGELOG or design-plan promise counts as documented, and F-CANOPY-069 only if canopy's
    manual promises its 1 s update cadence; with one of them P2, 4 open P1 and 17 open P2, and with both, 3 and 18.
  - **16 open P2.** F-CANOPY-069, filed in round 1 of this phase's review as P2, is conditional from round 3 (Lane
    12-R3B).""",
    ),
    # Lane 12-R3B, F5(c): item 24's self-test result on the transcripts it cannot fully test.
    (
        LEDGER,
        """  control; on the parent's demo leg (b) and (e) cannot be built (no disabled episode past 31 s, no eviction run)
  and the other five pass.""",
        """  control; on the parent's demo leg (b) and (e) cannot be built (no disabled episode past 31 s, no eviction run),
  so `--self-test` reports FAIL there, by its rule that a case it cannot build fails, though the other five pass;
  and on the seven pacer transcripts it reports FAIL too: (a) and (c)–(e) need a late release, and they have
  none; (b), (f) and (g) pass (round 3, Lane 12-R3B).""",
    ),
    # Lane 12-R3B, F6(a): item 4's loads.
    (
        LEDGER,
        """  Lane 12-B1). The merge's medians were 10 % and 29 % below the parent's, from one window per leg, run one after
  the other under different loads, which does not separate canopy#731's effect from the page's (round 2, Lane
  12-R2B).""",
        """  Lane 12-B1). The merge's medians were 10 % and 29 % below the parent's, from one window per leg, run one after
  the other, the demo pair under different loads and the trio pair with load read only before and after, which
  does not separate canopy#731's effect from the page's (round 2, Lane 12-R2B; round 3, Lane 12-R3B).""",
    ),
    # Lane 12-R3B, F1: item 15 gains the question that moves a count.
    (
        LEDGER,
        """- **Item 15**'s ratings question: F-CANOPY-068 is FIXED, so the second limb of the owner's question moves no open
  count (Matrix effect and counts).""",
        """- **Item 15**'s ratings question: F-CANOPY-068 is FIXED, so the second limb of the owner's question moves no open
  count (Matrix effect and counts). F-CANOPY-069 adds a question that does: whether canopy's manual's update
  intervals promise an applied cadence (its Rating; round 3, Lane 12-R3B).""",
    ),
    # Lane 12-R3A, F1: the model selection during a fetch, a regime owed.
    (
        LEDGER,
        """    the source the bar and the store apply nothing (F-CANOPY-055's and F-CANOPY-058's Status; round 2, Lane
    12-R2B); a browser other than headless Chromium; and dash 4.4.1, which canopy's""",
        """    the source the bar and the store apply nothing (F-CANOPY-055's and F-CANOPY-058's Status; round 2, Lane
    12-R2B); a model selection made during a fetch, which by the source evicts the request in flight and drops the
    rebuilt feeder's initial call, so the lane waits out the bound, where canopy#731's comment says that path costs
    at most one response (`dashboard_manager.py:494-498`; F-CANOPY-058's Status; round 3, Lane 12-R3A); a browser
    other than headless Chromium; and dash 4.4.1, which canopy's""",
    ),
    # Lane 12-R3B, F1: item 29 owes the manual's correction too.
    (
        LEDGER,
        """    these measurements in hand (item 4). Before the next canopy release, since the CHANGELOG entry ships with it.""",
        """    these measurements in hand (item 4). Before the next canopy release, since the CHANGELOG entry ships with it.
    The same correction is owed in canopy's manual, whose "Fast Updates (1 second): Status indicators, training
    metrics" and "Store updated every second" (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`, unchanged by
    canopy#731, and the same text in 0.8.1) describe a cadence no commit here applies on the trio's page (~5 s),
    unless the owner rules them a promise, which makes F-CANOPY-069 P1 and that shortfall a finding to file (round
    3, Lane 12-R3B).""",
    ),
    # ---- The evidence README.
    # Lane 12-R3A, F1.
    (
        README,
        """  merge only at the bound, on a reload or, for the metrics lane, on a live/one-shot model switch (by the source, not
  driven; round 1 of the ledger's review, Lane 12-B2; round 2, Lanes 12-R2A and 12-R2B).""",
        """  merge only at the bound or on a reload; a model selection's rebuild of the tab container does not help, dash
  4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update` (by the source, not driven;
  round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A).""",
    ),
    # Lane 12-R3B, F1.
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (P2, OPEN).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 or P2 by the owner's reading of canopy's manual).""",
    ),
]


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
        print(f"all {len(SUBS)} substitutions match once, in order")
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
