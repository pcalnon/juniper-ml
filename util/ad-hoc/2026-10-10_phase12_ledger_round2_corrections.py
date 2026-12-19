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
"""Round 2's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``4dc1c917``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
was re-derived by the orchestrator before use. Run from the juniper-ml worktree root on a tree whose two files
equal ``4dc1c917``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round2_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # Lane 12-R2B, F3, and Lane 12-R2A, F4: a live/one-shot model switch also recovers the merge's metrics lane.
    (
        LEDGER,
        """  recorded (run 2; run 1 had no shim), as the watchdog's clock happened to stand. A page in use would recover the
  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload (by the source, not driven; Lane 12-B2) (The cost).""",
        """  recorded (run 2; run 1 had no shim), as the watchdog's clock happened to stand. A page in use would recover the
  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound, on
  a reload or, for the metrics lane, on a live/one-shot model switch (by the source, not driven; Lanes 12-B2,
  12-R2A and 12-R2B) (The cost).""",
    ),
    # Lane 12-R2B, F5 and F1: the limits each status states are those that apply to it; the pacer's other limit.
    (
        LEDGER,
        """- **Not verified live**, and now stated in each status (round 1, Lanes 12-B1 and 12-B2): a trigger fired and
  scored in mid-request on a live leg (item 25); cascor training (only demo training was run); a history that
  grows while the metrics stream is stale or the view is full, the only state in which F-CANOPY-058's loss shows
  (the trio's legs were idle, and the demo legs' stream was live); dash 4.4.1, which canopy's lock ships; and any
  browser but headless Chromium (item 28).""",
        """- **Not verified live**, and now stated in each status, as they apply to it (round 1, Lanes 12-B1 and 12-B2): a
  trigger fired and scored in mid-request on a live leg (item 25); cascor training (only demo training was run); a
  history that grows while the metrics stream is stale or the view is full, the only state in which
  F-CANOPY-058's loss shows (the trio's legs were idle, and the demo legs' stream was live); a page whose round
  trips stay above the pacer's stale bound, where by the source the bar and the store apply nothing (round 2,
  Lane 12-R2B); dash 4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
    ),
    # Lane 12-R2B, F1: the second limb is a limit of the fix, not part of F-CANOPY-069.
    (
        LEDGER,
        """    30–120 s period (by the source, not driven; round 1, Lane 12-B1; F-CANOPY-069);""",
        """    30–120 s period (by the source, not driven; round 1, Lane 12-B1), a limit of the fix stated in F-CANOPY-055's
    and F-CANOPY-058's Status rather than part of F-CANOPY-069 (round 2, Lanes 12-R2A and 12-R2B);""",
    ),
    # Lane 12-R2A, F3: the demo legs came up at 06:07, so they trained in run 1's minutes 4 to 9.
    (
        LEDGER,
        """though the demo legs trained, with no page open, for census run 1's first nine minutes (Lane 12-B1); the other""",
        """though the demo legs trained, with no page open, from 06:07 to 06:12:20, minutes 4 to 9 of census run 1 (Lanes
12-B1 and 12-R2A); the other""",
    ),
    # Lane 12-R2A, F6: one tool keeps a flag, the other no clientside field at all.
    (
        LEDGER,
        """    (`util/ad-hoc/2026-10-10_dash_dependencies_diff.py`). Both comparison tools reduce a clientside function to a
    flag and an output to its text before the first `@`, so neither can see a change inside a pacer; round 1 of
    this phase's review compared the 39 clientside functions' hashes directly, and all of `:8052`'s match the
    merge's tree (Lane 12-A3).""",
        """    (`util/ad-hoc/2026-10-10_dash_dependencies_diff.py`). That tool reduces a clientside function to a flag,
    `2026-10-08_compare_canopy_wiring.py` keeps none of it, and both cut an output at its first `@`, so neither can
    see a change inside a pacer (round 2, Lane 12-R2A); round 1 of this phase's review compared the 39 clientside
    functions' hashes directly, and all of `:8052`'s match the merge's tree (Lane 12-A3).""",
    ),
    # Lane 12-R2B, F9: on the merge the clamp's hold is structural.
    (
        LEDGER,
        """    It did catch the clamp's other edge: in run 2 request 139, in flight when the clamp was set (659.86 s), was
    answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set, so the completion
    did not defeat the clamp; on the training demo leg likewise, request 250 answered 0.30 s after the set (round 1,
    Lane 12-B2). Run 1 had no request in flight at its set.""",
        """    It did reach the clamp's other edge: in run 2 request 139, in flight when the clamp was set (659.86 s), was
    answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set; on the training
    demo leg likewise, request 250 answered 0.30 s after the set (round 1, Lane 12-B2). Run 1 had no request in
    flight at its set. On the merge that hold is structural, the gate being the lane's only writer, like the fire
    count's zero: it shows the edge was reached, not that a defeat which could have happened did not (round 2,
    Lane 12-R2B).""",
    ),
    # Lanes 12-R2A (F4) and 12-R2B (F3): the model switch, in the cost section.
    (
        LEDGER,
        """  Input (`:4762`). On the merge none of these helps, since the pacer answers `no_update` while a request is
  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`), so only the
  bound or a reload recovers it (by the source, not driven; Lane 12-B2).""",
        """  Input (`:4762`). On the merge these do not help, since the pacer answers `no_update` while a request is
  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`); the bound, a
  reload or, for the metrics lane, a live/one-shot model switch recovers it, the switch because it rebuilds the
  tab container and re-runs the feeder, whose answer acknowledges the outstanding request (`:494-498`,
  `:2893-2900`, `:4930-4933`; by the source, not driven; Lane 12-B2; round 2, Lanes 12-R2A and 12-R2B).""",
    ),
    # Lanes 12-R2A (F1, F7) and 12-R2B (F1-F4): F-CANOPY-069 scoped to what canopy#731 discloses and this phase
    # measured; the other limb moved to F-CANOPY-055's and F-CANOPY-058's Status; the rating argued afresh.
    (
        LEDGER,
        """**F-CANOPY-069 — on canopy#731's pacer, one failed feeder request holds its lane for the page's whole stale bound, at least 30 s and up to 120 s, where canopy#613's guard retried a non-OK reply on the next tick; and a page whose round trips rise above that bound applies nothing until they fall (P2, canopy repo; the cost canopy#731 discloses, measured in Phase 12 and filed in round 1 of its review, Lane 12-B1; OPEN).**

- **What was measured** (The cost): on `25c5c887`, an HTTP 500 or a network abort answered in the browser on one
  feeder request held its lane 30.1–37.1 s to the next request, a `stale` re-issue (nine injections; the bound at
  its 30 s floor, or at 34.0 s and 36.4 s, raised by early slow requests), and 34.9–42.0 s to the next `tick`. On
  the parent `4f69524b`, in the same session, a 500 was retried in 1.4–3.9 s and a network abort on the status bar
  in 0.9 s.
- **Derived from the source, not driven:** on a page where the parent's bar applied, the bar goes from a tick's
  retry to at least 30 s (Lane 12-B1). Only an acknowledged request raises the bound (`dashboard_manager.py:581-587`
  at `25c5c887`), so a request slower than the bound is re-issued over and never answered: a page whose round
  trips stay above its bound, above 30 s before a slower one is answered, past three times the longest answered,
  or above 120 s, applies nothing, re-requesting at the bound, which is F-CANOPY-055's symptom by another path. A
  page in use does not recover sooner: the pacer checks the bound before a display-mode change (`:588`), and a tab
  switch or an Apply's end only re-enables an Interval the pacer already waits on (Lane 12-B2).
- **Why P2** (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`): canopy#731
  documents the cost, in the comment above `_METRICS_STORE_REQUEST` (`:464-506`) and in its `[Unreleased]`
  CHANGELOG entry, so it breaks no documented behaviour; it delays a page's recovery from a failed request by half
  a minute or more, and blocks no mandate-named workflow. The ledger files the regressions its fixes cause
  (F-CANOPY-059); a recorded cost is not an owner's acceptance (round 1, Lane 12-B1).
- **Owner question:** ACCEPT it as the design's price, and the entry reads ACCEPTED; or ask canopy for a faster
  recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).""",
        """**F-CANOPY-069 — on canopy#731's pacer, a feeder request that fails outside the feeder, with a non-OK reply or a network failure, holds its lane for the page's whole stale bound, at least 30 s, where canopy#613's guard retried a non-OK reply on the metrics store in 3.1–3.9 s (P2, canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, and scoped in round 2, Lane 12-R2B; OPEN).**

- **What was measured** (The cost), on `25c5c887` against its parent `4f69524b` in one session, each failure
  answered in the browser on one feeder request:
  - the merge held the lane 30.1–37.1 s to its next request, a `stale` re-issue (nine injections; the bound at
    its 30 s floor, or at 34.0 s and 36.4 s, raised by early slow requests), and 34.9–42.0 s to its next `tick`;
  - a non-OK reply on the metrics store, the measured regression: the merge 31.1–34.1 s, the parent 3.1–3.9 s,
    about ten times as long;
  - a network failure on the metrics store: the merge 30.1–35.2 s, the parent 7.1–40.5 s, as its watchdog's clock
    stood, so no measured regression;
  - the status bar: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s, though on these pages the parent's
    bar applied nothing (F-CANOPY-055's census, 0 of 118).
- **Derived from the source, not driven:** the bound is at most 120 s (`dashboard_manager.py:587` at `25c5c887`), so
  a failure can hold a lane that long; on a page where the parent's bar applied, the bar's recovery goes from a
  tick to at least 30 s (Lane 12-B1). A page in use can recover the metrics lane sooner through a live/one-shot
  model switch, which rebuilds the tab container and re-runs the feeder, whose answer acknowledges the outstanding
  request (`:494-498`, `:2893-2900`, `:4930-4933`); a display-mode change waits behind the bound (`:588`), and a
  tab switch or an Apply's end only re-enables an Interval the pacer already waits on (round 1, Lane 12-B2; round
  2, Lanes 12-R2A and 12-R2B).
- **Why P2** (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a
  documented behaviour, P2 is cosmetic or drift). canopy's manual says status indicators and training metrics
  update every second (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`), a cadence the ledger has not held canopy
  to: it counts F-CANOPY-055 FIXED at a ~5 s applied cadence on the trio's page. A 30–37 s gap after a failure,
  recovered at the bound, is drift from that nominal cadence, transient, and blocks no mandate-named workflow.
  That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry) does not
  settle the rating: whether a CHANGELOG counts as documented is Phase 10's open question to the owner. It is
  filed, not recorded beside the fix as earlier fixes' costs were, because it is measured and is slower than the
  code it replaced on a non-OK reply (round 2, Lane 12-R2B).
- **Not part of this finding** (round 2, Lanes 12-R2A and 12-R2B): the pacer's other limit, a page whose round
  trips stay above its stale bound applying nothing, is neither disclosed by canopy#731 nor measured, and is no
  worse than the parent, which fails above 1 s. It is stated as a limit of the fix in F-CANOPY-055's and
  F-CANOPY-058's Status, and owed as a regime in item 28.
- **Owner question:** ACCEPT it as the design's price, and the entry reads ACCEPTED; or ask canopy for a faster
  recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).""",
    ),
    # Lanes 12-R2A and 12-R2B (F6): the demo legs' classification, now checked on their own transcripts; "holds" is
    # by the median (five of the merge's 15 periods were above 10 s, two by under 0.04 s; re-derived).
    (
        LEDGER,
        """  08:32–08:39, each leg training only during its own run): there the ranges overlap, so the classification rests
  on the handler's gate alone, which Lane 12-A3 checked against canopy's own handler.
- **On the training demo legs canopy's expectation holds.** The merge refetched every 9.5 s, inside "5-10 s", as
  predicted before the run (6–10 s); the parent every 13.4 s, against the 8–12 s predicted, which assumed its
  window-mode cycle (1.68–2.13 s) where full mode cycled every 2.45 s. The period is five of the lane's cycles, so
  canopy's figure holds where the lane cycles in about two seconds, and not where the page stretches it to ~5 s
  (Lane 12-B1).""",
        """  08:32–08:39, each leg training only during its own run): there the ranges overlap, so the classification rests
  on the handler's gate alone, which round 2's Lane 12-R2A checked against canopy's handler on these transcripts:
  none of the merge's 80 requests or the parent's 55 disagrees (Lane 12-A3 had checked the trio's).
- **On the training demo legs canopy's expectation holds, by its median.** The merge refetched every 9.5 s, inside
  "5-10 s", as predicted before the run (6–10 s), though five of its 15 periods were above 10 s, two of them by
  under 0.04 s; the parent every 13.4 s, against the 8–12 s predicted, which assumed its window-mode cycle
  (1.68–2.13 s) where full mode cycled every 2.45 s. Each leg had one 150 s window, run one after the other. The
  period is five of the lane's cycles, so canopy's figure holds where the lane cycles in about two seconds, and not
  where the page stretches it to ~5 s (Lane 12-B1; round 2, Lane 12-R2B).""",
    ),
    # Lane 12-R2B, F5.
    (
        LEDGER,
        """cascor training. Each Status bullet now says so (round 1, Lanes 12-B1 and 12-B2).""",
        """cascor training. Each Status bullet now states the limits that apply to it (round 1, Lanes 12-B1 and 12-B2;
round 2, Lane 12-R2B).""",
    ),
    # Lane 12-R2B, finding 8 (B2-8): 0.7.0's and 0.8.0's feeders are the parent's too (re-derived at both tags).
    (
        LEDGER,
        """  Dataset Switch Output (`dashboard_manager.py:3743-3763` at `v0.8.1`), so on a page that slow the latest release
  leaves the switch disabled (item 27; round 1, Lane 12-B2). The fix direction the entry gives,""",
        """  Dataset Switch Output (`dashboard_manager.py:3743-3763` at `v0.8.1`), as 0.7.0's and 0.8.0's do (`:3527-3529`
  and `:3748-3750` at their tags; round 2, Lane 12-R2B), so on a page that slow those releases leave the switch
  disabled (item 27; round 1, Lane 12-B2). The fix direction the entry gives,""",
    ),
    # Lane 12-R2B, F9: the clamp edge, structural, in F-CANOPY-058's status.
    (
        LEDGER,
        """    T-apply's release cannot reach a request in flight, since the pacer issues no tick under the clamp; the
    clamp's other edge, a completion under it, was seen twice with no clamp defeat (The live checks on the merge).""",
        """    T-apply's release cannot reach a request in flight, since the pacer issues no tick under the clamp; the
    clamp's other edge, a completion under it, was reached twice, and on the merge cannot defeat the clamp, the
    gate being the lane's only writer (The live checks on the merge; round 2, Lane 12-R2B).""",
    ),
    # Lane 12-R2B, F7: the parent's control ran after the T-apply repair.
    (
        LEDGER,
        """- Reused, unchanged for the runs above: the F-058 census v2 and its shim, the release trace, the status-bar census
  and `2026-10-08_compare_canopy_wiring.py`. Round 1 of this phase's review changed three, after those runs:""",
        """- Reused, unchanged for the runs above except the parent's control census, which ran after round 1's T-apply
  repair, to no effect there (its clamp was set; round 2, Lane 12-R2B): the F-058 census v2 and its shim, the
  release trace, the status-bar census and `2026-10-08_compare_canopy_wiring.py`. Round 1 of this phase's review
  changed three, after the merge's runs:""",
    ),
    # Lane 12-R2B, F6: item 4's comparison is not causal.
    (
        LEDGER,
        """  Lane 12-B1). canopy#731 shortened it by about 10–30 %, and the page decides the rest.""",
        """  Lane 12-B1). The merge's medians were 10 % and 29 % below the parent's, from one window per leg, run one after
  the other under different loads, which does not separate canopy#731's effect from the page's (round 2, Lane
  12-R2B).""",
    ),
    # Lane 12-R2B, F9, in item 25.
    (
        LEDGER,
        """  defeat; it stays in the item, and its completion half was seen live twice on the merge with no defeat (The live
  checks on the merge; round 1, Lane 12-B2).""",
        """  defeat; it stays in the item. Its completion half was reached live twice on the merge, where it cannot defeat
  the clamp, the gate being the lane's only writer (The live checks on the merge; round 1, Lane 12-B2; round 2,
  Lane 12-R2B).""",
    ),
    # Lane 12-R2B, F1: the pacer's other limit, a regime owed.
    (
        LEDGER,
        """    census running (round 1, Lane 12-B1); a browser other than headless Chromium; and dash 4.4.1, which canopy's""",
        """    census running (round 1, Lane 12-B1); a page whose round trips stay above the pacer's stale bound, where by
    the source the bar and the store apply nothing (F-CANOPY-055's and F-CANOPY-058's Status; round 2, Lane
    12-R2B); a browser other than headless Chromium; and dash 4.4.1, which canopy's""",
    ),
    # Lanes 12-R2A (F1) and 12-R2B (F1): the limit, in F-CANOPY-055's Status.
    (
        LEDGER,
        """  4.2.0, on the trio's idle legs and on demo legs, with no cascor training (Phase 12, item 28). On pre-#731 code,
  which the latest release, 0.8.1, ships, the allow arm stays unreachable on such a page (item 27).""",
        """  4.2.0, on the trio's idle legs and on demo legs, with no cascor training (Phase 12, item 28). On pre-#731 code,
  which the latest release, 0.8.1, ships, the allow arm stays unreachable on such a page (item 27). A limit read
  from the source and not driven: the pacer's stale bound rises only with an answered request
  (`dashboard_manager.py:581-587` at `25c5c887`), so a page whose round trips stay above it, above 30 s before a
  slower one is answered, past three times the longest answered, or above 120 s, re-requests at the bound and
  applies nothing, this entry's symptom at a 30–120 s threshold where the old lane's was 1 s (Phase 12, item 28;
  round 2, Lanes 12-R2A and 12-R2B).""",
    ),
    # Lane 12-R2B, F1: the limit, in F-CANOPY-058's Status.
    (
        LEDGER,
        """  (item 28). What follows describes `main` before canopy#731.""",
        """  (item 28). A limit read from the source and not driven: the pacer's stale re-issue evicts, deliberately, a
  request older than its bound, so on a page whose round trips stay above the bound every request is evicted
  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). What follows describes `main`
  before canopy#731.""",
    ),
    # Lane 12-R2A (record attribution) and Lane 12-R2B (F8): round 1's record, corrected.
    (
        LEDGER,
        """  - the timing of census run 1's prediction (Lanes 12-A3 and 12-B2); the stream's liveness, not recorded on the""",
        """  - the timing of census run 1's prediction (Lanes 12-A3, 12-B1 and 12-B2); the stream's liveness, not recorded on the""",
    ),
    (
        LEDGER,
        """  - wording: the renderer's release sites (Lanes 12-A1, 12-A2 and 12-B2); "the apply clamp alone" (Lanes 12-A1,
    12-B1 and 12-B2); canopy#730, the branch's base (Lanes 12-A1 and 12-B2); the pacer's stale re-issue (Lane
    12-A1); "recovered only by the watchdog", on a page left alone (Lanes 12-A1 and 12-B2); the watchdog's clock,
    deduced (Lanes 12-A2 and 12-B1); "2.4 s later", "7–41 s" and the demo merge's T-apply (Lane 12-A2); the""",
        """  - wording: the renderer's release sites (Lanes 12-A1, 12-A2, 12-B1 and 12-B2); "the apply clamp alone" (Lanes
    12-A1, 12-B1 and 12-B2); canopy#730, the branch's base (Lanes 12-A1 and 12-B2); the pacer's stale re-issue (Lane
    12-A1); "recovered only by the watchdog", on a page left alone (Lanes 12-A1 and 12-B2); the watchdog's clock,
    deduced (Lanes 12-A2 and 12-B1); "2.4 s later" (Lane 12-A2); "7–41 s" (Lanes 12-A2 and 12-A3); the demo merge's
    T-apply (Lanes 12-A2 and 12-B2); the""",
    ),
    (
        LEDGER,
        """    figure is contradicted on the trio's page only (Lane 12-B1); and the F-058 census on the parent's trio leg,
    the same-day control the merge's two runs lacked (Lane 12-B2): 20 of 284 evicted, every one by""",
        """    figure is contradicted on the trio's page only (Lane 12-B1); and the F-058 census on the parent's trio leg,
    the parent control the merge's two runs lacked in their session (Lane 12-B2), run the same morning an hour after
    them: 20 of 284 evicted, every one by""",
    ),
    (
        LEDGER,
        """  - request 110's entry at 253.13 s, 0.48 s after 109's, the lane disabled from 252.65 s with nothing written
    between: Lane 12-B2 had it at about 252.85 s, which is 109's eviction;""",
        """  - request 110's entry into `watched` at 253.13 s, 0.48 s after 109's, the lane disabled from 252.65 s with
    nothing written between; Lane 12-B2's 252.85 s is when 110 was requested, the event that evicted 109, so both
    are right (round 2, Lane 12-R2B);""",
    ),
    (
        LEDGER,
        """    (`:474`, `:2491`, `:4762`), the metrics lane's 1 s Interval (`canopy_constants.py:412`), and canopy 0.8.1's
    status-bar feeder (`dashboard_manager.py:3743-3763` at `v0.8.1`).""",
        """    (`:474`, `:2491`, `:4762`), the metrics lane's 1 s Interval (`canopy_constants.py:412`), and canopy 0.8.1's
    status-bar feeder (`dashboard_manager.py:3743-3763` at `v0.8.1`), these by hand with `git show` at each pin, the
    script reading transcripts only (round 2, Lane 12-R2A).""",
    ),
    (
        LEDGER,
        """- **Not taken as proposed:** Lane 12-B2's "every released canopy" (finding 13), narrowed to the latest release,
  0.8.1, since releases before canopy#613 have no guard; and Lane 12-B1's item 29 (finding 1), "5 × the lane's
  cycle, set by the page", taken with the demo legs measured rather than derived.""",
        """- **Not taken as proposed:** Lane 12-B2's "every released canopy" (finding 13), narrowed to the latest release,
  0.8.1, since releases before canopy#613 have no guard; its "every canopy release so far" for the switch (finding
  8), narrowed the same way without a reason, though 0.7.0's and 0.8.0's feeders are the same, which round 2 adds
  (Lane 12-R2B); and Lane 12-B1's item 29 (finding 1), "5 × the lane's cycle, set by the page", taken with the demo
  legs measured rather than derived.""",
    ),
    # The Consensus record's round 2, after round 1's.
    (
        LEDGER,
        """  ran an hour after the merge's runs, not beside them; and the merge's slower recovery on a page in use, read
  from the source, not driven.

### Matrix effect and counts""",
        """  ran an hour after the merge's runs, not beside them; and the merge's slower recovery on a page in use, read
  from the source, not driven.

- **Round 2**: two lanes on the frozen `4dc1c917`, briefed on round 1's pass and additions only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R2{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md`.
  - Lane 12-R2A replayed round 1's pass on `9d514232` and got `4dc1c917`'s three files byte for byte, re-derived
    every new figure with its own readers first, mutated the readers, and re-ran the probe archiver and the CodeQL
    edits on the lanes' scratch copies, which reproduce all 39 probes.
  - Lane 12-R2B was adversarial on the pass, replayed it too, and checked each round-1 finding against it.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r2_{a,b}_*.py` (17 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 2`, and the 6 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r2`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R2B's MAJOR changes F-CANOPY-069's scope and the limits
  stated in F-CANOPY-055's and F-CANOPY-058's Status, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 3.
- **What round 2 changed:**
  - F-CANOPY-069, scoped to what canopy#731 discloses and this phase measured: a failure outside the feeder holds
    a lane for the stale bound. The other limb, a page whose round trips stay above the bound applying nothing, is
    neither disclosed nor measured nor a regression against the parent, which fails above 1 s; it is now a limit of
    the fix in F-CANOPY-055's and F-CANOPY-058's Status and a regime owed in item 28 (Lane 12-R2B; the rationale's
    gap, Lane 12-R2A). Its rating stays P2, now argued from the manual's 1 s cadence, which the ledger treats as
    nominal, rather than from canopy#731's own disclosure; and its measured comparison gives each kind of failure,
    a non-OK reply on the metrics store being the measured regression (Lane 12-R2B). No count moves;
  - a recovery path round 1 missed: a live/one-shot model switch re-runs the metrics feeder, whose answer
    acknowledges the outstanding request, so "only the bound or a reload" is gone (Lanes 12-R2A and 12-R2B);
  - the demo legs' full-history verdict, "holds" by its median, with five of the merge's 15 periods above 10 s,
    and their classification now checked against canopy's handler on their own transcripts (Lanes 12-R2A and
    12-R2B);
  - the clamp's completion edge on the merge, a structural hold rather than a defeat that could have happened
    (Lane 12-R2B); item 4's comparison, no longer causal (Lane 12-R2B);
  - wording: T-gate's miss on the demo merge leg (Lane 12-R2A); the demo legs' training during census run 1 (Lane
    12-R2A); the two wiring tools (Lane 12-R2A); "unchanged for the runs above", which the parent's control was not
    (Lane 12-R2B); and round 1's record: lanes that concurred, added (Lane 12-R2A); the canopy lines, credited to a
    check by hand (Lane 12-R2A); and three items it mis-stated (Lane 12-R2B).
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round2_corrections.py`,
    25 substitutions in the ledger and 6 in the evidence README.
- **Re-derived by the orchestrator before applying:** the model-switch path at `25c5c887` (`:494-498`,
  `:2893-2900`, `:4930-4933`); the two wiring tools' fields; request 166's flight of 1.597 s inside T-gate's wait,
  past 1.5 s for 97 ms; the merge's demo periods, five of 15 above 10 s, two by under 0.04 s (Lane 12-R2B counted
  four); the status-bar feeders of 0.7.0 and 0.8.0 (`:3527-3529` and `:3748-3750` at their tags); canopy's manual
  (`docs/USER_MANUAL.md:175`, `:321`); and plan §6.3's definitions.
- **Slips.** Lane 12-R2A ran two repo scripts that made and removed their own temporary directories under `/tmp`,
  outside its `mktemp -d` directory, and printed commit dates with `git log --format='%h %ad %s'`, with no name or
  address. Lane 12-R2B reports none.
- **What the evidence cannot support, added:** a page whose round trips stay above the pacer's stale bound, read
  from the source only.

### Matrix effect and counts""",
    ),
    # ---- The evidence README.
    # Lane 12-R2A, F6.
    (
        README,
        """  parent's (180, 0). The demo legs' captures are byte-identical to their service-mode twins'. Both comparison
  tools reduce a clientside function to a flag and an output to its text before the first `@`, so neither can see a
  change inside a pacer; round 1 of the ledger's review (Lane 12-A3) compared the 39 clientside functions' hashes
  directly, and all of `:8052`'s match the merge's tree.""",
        """  parent's (180, 0). The demo legs' captures are byte-identical to their service-mode twins'.
  `2026-10-10_dash_dependencies_diff.py` reduces a clientside function to a flag, `2026-10-08_compare_canopy_wiring.py`
  keeps none of it, and both cut an output at its first `@`, so neither can see a change inside a pacer (round 2 of
  the ledger's review, Lane 12-R2A); round 1 (Lane 12-A3) compared the 39 clientside functions' hashes directly,
  and all of `:8052`'s match the merge's tree.""",
    ),
    # Lane 12-R2B, F9.
    (
        README,
        """  mid-request release. It did catch the clamp's other edge in run 2: request 139, in flight at the set (659.86 s),
  was answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set, so no clamp
  defeat (round 1 of the ledger's review, Lane 12-B2).""",
        """  mid-request release. It did reach the clamp's other edge in run 2: request 139, in flight at the set
  (659.86 s), was answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set (round
  1 of the ledger's review, Lane 12-B2). On the merge that hold is structural, the gate being the lane's only
  writer (round 2, Lane 12-R2B).""",
    ),
    # Lanes 12-R2A (F4) and 12-R2B (F3).
    (
        README,
        """  use the parent would recover sooner still, through a tab switch, an Apply's end or a display-mode change, and the
  merge only at the bound or on a reload (by the source, not driven; round 1 of the ledger's review, Lane 12-B2).""",
        """  use the parent would recover sooner still, through a tab switch, an Apply's end or a display-mode change, and the
  merge only at the bound, on a reload or, for the metrics lane, on a live/one-shot model switch (by the source, not
  driven; round 1 of the ledger's review, Lane 12-B2; round 2, Lanes 12-R2A and 12-R2B).""",
    ),
    # Lanes 12-R2A and 12-R2B (F6): the demo legs' classification check, and "holds" by the median.
    (
        README,
        """  overlap. On the demo legs they overlap, so there the classification rests on the handler's gate alone, which
  round 1 of the ledger's review (Lane 12-A3) checked against canopy's own handler.""",
        """  overlap. On the demo legs they overlap, so there the classification rests on the handler's gate alone, which
  round 2 of the ledger's review checked against canopy's handler on these transcripts: none of the merge's 80
  requests or the parent's 55 disagrees (Lane 12-R2A; Lane 12-A3 had checked the trio's).""",
    ),
    (
        README,
        """  its own run, prediction first in each log): the merge refetched every 9.5 s, as predicted (6–10 s), and the""",
        """  its own run, prediction first in each log): the merge refetched every 9.5 s by its median, as predicted
  (6–10 s), though five of its 15 periods were above 10 s, two of them by under 0.04 s (round 2, Lane 12-R2B); and the""",
    ),
    # Lane 12-R2A, F2: request 166 was past 1.5 s in flight for 97 ms, under the census's poll.
    (
        README,
        """- **Triggers.** The merge: T-gate MISSED (no request stayed in flight the 1.5 s it waits for, within its
  120 s); T-apply""",
        """- **Triggers.** The merge: T-gate MISSED (its poll, every ~100 ms, caught no request past 1.5 s in flight within
  its 120 s; request 166 was past it for 97 ms; round 2 of the ledger's review, Lane 12-R2A); T-apply""",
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
