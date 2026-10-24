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
"""Round 10's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``80b059b7``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (F-CANOPY-019's Phase 1 entries and canopy's restart
modal at ``25c5c887``; the parent's metrics Interval at ``4f69524b`` and the ledger's measured eviction rule and
runs; the status dot's colouring and canopy's manual; Phase 9's stop; Phase 8's play passes). Run from the
juniper-ml worktree root on a tree whose two files equal ``80b059b7``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round10_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # ---- Phase 1, segment 7. Lane 12-R10B, finding 6: F-CANOPY-016 fixed by canopy#658 and canopy#670.
    (
        LEDGER,
        """**F-CANOPY-016 — the in-metrics replay control cluster never dispatches (P1, canopy repo; found in Phase 1, segment 7; dispositioned in round 9 of Phase 12's review, Lane 12-R9A, as FIXED by canopy#658, merged as `9fbd697a`, the fix of F-CANOPY-048, verified live in Phase 7).** Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until then, so every count before that round left the finding out. F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire and M-METRICS-11, -12, -14, -15, -16 and -18 passing, the play control's remaining fault being F-CANOPY-054.""",
        """**F-CANOPY-016 — the in-metrics replay control cluster never dispatches (P1, canopy repo; found in Phase 1, segment 7; dispositioned in rounds 9 and 10 of Phase 12's review, Lanes 12-R9A and 12-R10B, as FIXED by canopy#658, merged as `9fbd697a`, the fix of F-CANOPY-048, and canopy#670, verified live in Phases 7 and 8).** Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until then, so every count before that round left the finding out. F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire and M-METRICS-11, -12, -14, -15, -16 and -18 passing. Play advanced only once canopy#670 fixed F-CANOPY-054, M-METRICS-13 passing in Phase 8. F-CANOPY-048 rated the same defect P2; this entry keeps the P1 it was filed with.""",
    ),
    # ---- Phase 1, segment 10. Lane 12-R10A, finding 1: F-CANOPY-019, a P1 with no header, never counted.
    (
        LEDGER,
        """click warns that the staged change is about to be dropped. **Upgraded P2 → P1.**""",
        """click warns that the staged change is about to be dropped. **Upgraded P2 → P1.**

**F-CANOPY-019 — the restart confirmation dialog describes the sidebar's dataset while Confirm applies the staged one, and an edit to any of its dataset fields silently discards the staged dataset (P1, canopy repo; found in Phase 1, its open question settled in segment 9 and upgraded P2 → P1 in segment 10; given this header in round 10 of Phase 12's review, Lane 12-R10A, having had none, so no count before that round included it; OPEN).** By the source at canopy `25c5c887` both arms stand: the dialog still seeds its dataset fields and its Confirm-time baseline from the sidebar's fields (`src/frontend/dashboard_manager.py:6404-6412`, `:6590-6635`), and Confirm still re-stages only when a field differs from that baseline (`:6855`). Not driven since segment 10.""",
    ),
    # ---- F-CANOPY-058's Status. Lane 12-R10B, finding 1: on a page faster than the tick, a regression.
    (
        LEDGER,
        """A second, also from the source and
  not driven, and a limit of the fix unless item 28's drive on both commits finds the merge worse than the parent
  (round 8, Lane 12-R8B; round 9, Lane 12-R9B): a successful model selection during a fetch,""",
        """A second, also from the source and
  not driven, is no limit of the fix but F-CANOPY-072, filed in round 10 of Phase 12's review (Lane 12-R10B), a
  regression on a page whose round trips are under the parent's 1 s tick: a successful model selection during a fetch,""",
    ),
    (
        LEDGER,
        """Lanes 12-R4B, 12-R5A and 12-R5B). Whether the
  parent fares better the source does not settle: its rebuilt feeder keeps its initial call, its Input an Interval
  that no callback writes (`:4761` at `4f69524b`), but the rebuild evicts the request in flight, whose completion
  releases the guard, this finding's own trigger, and re-runs the tab/apply gate, which writes the lane mid-fetch
  (`:474`, `:2500`, `:4747-4750` at `4f69524b`), so on a lane that ticks every 1 s a chain is likely there too, by
  the source and not driven (round 9, Lane 12-R9B). With nothing""",
        """Lanes 12-R4B, 12-R5A and 12-R5B). The
  parent's rebuilt feeder keeps its initial call, its Interval Input written by no callback (`:4761` at
  `4f69524b`); the rebuild also evicts the request in flight, whose completion releases the guard, this finding's
  own trigger, and re-runs the tab/apply gate, which writes the lane mid-fetch (`:474`, `:2500`, `:4747-4750`), so a
  chain is likely only where requests outlast the 1 s tick, and on a faster page the initial call lands first, as
  the parent's demo leg recovered from a mid-request eviction in a run of one (by the source, not driven; rounds 9
  and 10, Lanes 12-R9B and 12-R10B). With nothing""",
    ),
    # ---- The Summary.
    (
        LEDGER,
        """  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 9, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A, 12-R8B and 12-R9B).** One""",
        """  the source two harms could make it P1; round 1, Lane 12-B1; rounds 3 to 10, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A, 12-R8B, 12-R9B and 12-R10B).** One""",
    ),
    (
        LEDGER,
        """  stale, the view goes full or to Between Hidden Units, or the page reloads (New findings; item 28).""",
        """  stale, the view goes full or to Between Hidden Units, or the page reloads (New findings; item 28).
- **A model selection during a fetch, filed as F-CANOPY-072 (OPEN; P2 pending a drive; round 10, Lane 12-R10B).**
  By the source, on canopy#731's pacer, a successful selection made while a metrics request is unacknowledged, on a
  page without a live metrics stream, leaves the Training Metrics view empty for the rest of the stale bound, where
  the parent's rebuilt feeder keeps its initial call and, on a page whose round trips are under its 1 s tick, refills
  the view in about a round trip; canopy#731 says the path costs at most one response (New findings; item 28).""",
    ),
    (
        LEDGER,
        """  then on the merge, while by the source the parent's lane may chain instead (round 3, Lane 12-R3A; rounds 4 and
  5, Lanes 12-R4B, 12-R5A and 12-R5B; round 9, Lane 12-R9B), and one made while the stream is""",
        """  then on the merge, filed as F-CANOPY-072, while by the source the parent's lane chains only where requests
  outlast its 1 s tick (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B; rounds 9 and 10,
  Lanes 12-R9B and 12-R10B), and one made while the stream is""",
    ),
    (
        LEDGER,
        """a failure injected on the bar of a page
  where the parent's bar applies and the run stopped during the hold, timing the status line (rounds 8 and 9,
  Lanes 12-R8A, 12-R8B and 12-R9B);""",
        """a failure injected on the bar of a page
  where the parent's bar applies and the run stopped as soon as the failure is answered, timing the status line from
  the stop on both commits (rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B and 12-R10B);""",
    ),
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 83 findings, **57 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **4 open P1** and 19 open P2, F-CANOPY-069, -070 and -071 the new ones, all P2: F-CANOPY-069 pending a live
  drive, which by the source would make it P1, and F-CANOPY-070 and -071 as their Ratings say. F-CANOPY-068 no
  longer moves an open count by the owner's ruling, and F-CANOPY-016, FIXED in Phase 7 and never counted, now is
  (Matrix effect and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 85 findings, **57 fixed**, 1 accepted, 2 withdrawn, **25 open**; no open
  P0, **5 open P1** and 20 open P2. The new ones are F-CANOPY-069 to -072, all P2: F-CANOPY-069, -071 and -072
  pending drives that by the source could make each P1, and F-CANOPY-070 drift. Two Phase 1 findings no count had
  included now are, F-CANOPY-016 as FIXED and F-CANOPY-019 as an open P1. F-CANOPY-068 no longer moves an open
  count by the owner's ruling (Matrix effect and counts).""",
    ),
    # ---- New findings. Lane 12-R10B, findings 2 to 4: F-CANOPY-069's header and bar harm.
    (
        LEDGER,
        """(P2 pending a live drive, though by the source a status indicator left stale past a change of the server's state during the hold, on a page where the parent's bar applied, and an interaction made during the hold would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and its harms restated in rounds 8 and 9, Lanes 12-R8A, 12-R8B and 12-R9B; OPEN).**""",
        """(P2 pending a live drive, though by the source a stop or a backend error left unshown by the status bar during the hold, on a page where the parent's bar applied, and an interaction made during the hold could make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and its harms restated in rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B and 12-R10B; OPEN).**""",
    ),
    (
        LEDGER,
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
        """  - on a page where the parent's bar applied, a change the bar should show, made during the hold by no interaction
    on that page, stays unshown for up to the rest of the bound: a run stopped by the API or from another page,
    which the training status line shows (`docs/USER_MANUAL.md:164-166` at `25c5c887`), or a backend error, which
    turns the dot red (`dashboard_manager.py:7431`). The parent's bar showed a stop within 2.7 s, still Running at
    1.1 s, on Phase 9's demo legs, where the drive stopped the run by the API. Being slower than the code it
    replaced, that is P1 on canopy's manual (status indicators update every second, `:175`), read with no ruling as
    item 26 reads it, where no row of the contract governs it: the only steady-state row of the freshness contract
    the owner accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads "during-run", so whether it
    covers a lag carried past the end of a run, as a stop's is, is the owner's (item 3), and if it does, or if item
    3 extends the row to idle pages, this harm is P2. With no such change an idle bar's hold freezes only its
    latency readout and its dot, which the code colours by latency, not by run state
    (`dashboard_manager.py:7713-7721`), and which read 4–8 ms, green, on the measured legs, so nothing a user could
    see changed; during a run the steady-state row governs the bar (rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B
    and 12-R10B). No page this phase measured the bar on was one where the parent's bar applied: it applied none of
    118 on the trio's idle legs, and every round trip of the demo legs' latency drive exceeded the old 1 s tick it
    needs;""",
    ),
    # Lane 12-R10B, finding 1: the selection case is F-CANOPY-072.
    (
        LEDGER,
        """A model selection
    made with no failure, while a metrics request is unacknowledged on a page without a live metrics stream, can
    start a hold of its own (`:2681`, `:4911`; `dash_renderer.dev.js:3113-3136`), which canopy#731 does not
    disclose (it says the path costs at most one response, `:494-498`, `:4895-4898`). It is not part of this
    finding, which an ACCEPT of the disclosed cost would close, but a limit of F-CANOPY-058's fix, recorded in its
    Status, until item 28's drive on both commits shows whether the merge is worse than the parent, whose own lane
    may chain, which the source does not settle; if it is worse, the case is its own finding (round 8, Lane
    12-R8B; round 9, Lane 12-R9B).""",
        """A model selection
    made with no failure, while a metrics request is unacknowledged on a page without a live metrics stream, starts
    a hold of its own, which canopy#731 does not disclose: that is F-CANOPY-072, filed apart from this finding,
    which an ACCEPT of the disclosed cost would close (rounds 8 to 10, Lanes 12-R8B, 12-R9B and 12-R10B).""",
    ),
    # Lane 12-R10B, finding 4: the owner's question on a lag past the end of a run.
    (
        LEDGER,
        """whether its during-run row
  extends to idle pages, which would make the bar's harm P2 and leave the interaction harm under the 16 s row
  (Rating, above);""",
        """whether its during-run row
  extends to idle pages or to a lag carried past the end of a run, either of which would make the bar's harm P2,
  leaving the interaction harm under the 16 s row (Rating, above; round 10, Lane 12-R10B);""",
    ),
    # Lane 12-R10B, finding 2: the manual's dot colours, drift beside F-CANOPY-070's.
    (
        LEDGER,
        """  (`docs/USER_MANUAL.md:39`, `:1445`; `docs/demo/DEMO_MODE_QUICK_START.md:59`).
- **The contract** (F-CANOPY-004's owner disposition, 2026-08-26)""",
        """  (`docs/USER_MANUAL.md:39`, `:1445`; `docs/demo/DEMO_MODE_QUICK_START.md:59`). The manual also gives the System
  Status dot run-state colours, Active, Training, Standby and Error (`:157-162`), where the code colours it by
  latency, green under 100 ms, orange under 500 ms, and red above that or on a failed poll
  (`dashboard_manager.py:7713-7721`, `:7431`), and no code draws Standby (round 10, Lane 12-R10B).
- **The contract** (F-CANOPY-004's owner disposition, 2026-08-26)""",
    ),
    # Lane 12-R10B, finding 7: F-CANOPY-071's empty view, outside the contract.
    (
        LEDGER,
        """and bounded in rounds 7 and 8, Lanes 12-R7A, 12-R7B and 12-R8B; OPEN).**""",
        """and bounded in rounds 7 to 10, Lanes 12-R7A, 12-R7B, 12-R8B, 12-R9B and 12-R10B; OPEN).**""",
    ),
    (
        LEDGER,
        """If the display callback is starved during a run, the charts keep no traces,
  an empty view rather than a shorter one, which the drive must read and rate on its own (round 9, Lane 12-R9B).""",
        """If the display callback is starved during a run, the charts keep no traces,
  an empty view rather than a shorter one. Empty until the stream goes stale or the page reloads, that is a surface
  that does not render, which F-CANOPY-004's contract does not cover (its scope note), as it did not cover
  F-CANOPY-037's absent topology, rated P0/P1, so by the source it could make this finding P1; empty only for a
  while during the run, the steady-state row governs it. The drive reads which (rounds 9 and 10, Lanes 12-R9B and
  12-R10B).""",
    ),
    # Lane 12-R10B, finding 1: F-CANOPY-072 filed.
    (
        LEDGER,
        """  source alone (round 7, Lane 12-R7B).

### Full-history refetches""",
        """  source alone (round 7, Lane 12-R7B).

**F-CANOPY-072 — on canopy#731's pacer, a successful model selection made while a metrics request is unacknowledged, on a page without a live metrics stream, leaves the Training Metrics view empty for the rest of the stale bound, where canopy#613's guarded feeder keeps its rebuilt initial call and, on a page whose round trips are under its 1 s tick, refills the view in about a round trip (P2 pending a live drive, though by the source the contract's 16 s row for interaction-triggered renders could make it P1; canopy repo; read from the source, not driven; recorded as a limit of F-CANOPY-058's fix from round 3 of Phase 12's review, folded into F-CANOPY-069 in round 8, returned in round 9, and filed in round 10, Lane 12-R10B; OPEN).**

- **The path, by the source** (canopy `25c5c887` against its parent `4f69524b`; F-CANOPY-058's Status):
  - on the merge, the selection's rebuild of the tab container requests the feeder's initial call, which evicts
    the request in flight (`dash_renderer.dev.js:3027`) and is then dropped, its only Input being the pacer's
    request store, while the pacer answers `no_update` (`dashboard_manager.py:2681`, `:4911`;
    `dash_renderer.dev.js:3113-3136`); the evicted request's ack never lands, so the lane waits out the stale bound,
    at least 30 s from the request, and the view stays empty until then (`metrics_panel.py:751`);
  - on the parent, the rebuilt feeder keeps its initial call, its Interval Input written by no callback (`:4761`);
    the rebuild also evicts the request in flight, whose completion releases the guard, and re-runs the tab/apply
    gate (`:474`, `:2500`, `:4747-4750`), so an F-CANOPY-058 chain can follow where requests outlast the 1 s tick;
    on a faster page the initial call lands first, as the parent's demo leg, cycling every 1.68–2.13 s, recovered
    from a mid-request eviction in a run of one (The live checks on the merge).
- **canopy#731 says otherwise**: its comments and its unreleased CHANGELOG entry give this path at most one response
  (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`), which item 29 corrects if the drive bears
  the source out.
- **Rating: P2 pending a live drive, as F-CANOPY-067 and -071 were rated from the source.** A model selection is an
  interaction and the view it empties its render, so the contract's 16 s row, which no run state limits, is breached
  by the rest of a bound of at least 30 s, about 25–30 s after a selection made mid-request on the trio's legs, and
  the breach is canopy#731's wherever the parent's lane would have refilled the view within 16 s.
- **Not driven.** Item 28 owes the drive on both commits, on a page whose round trips are under the parent's 1 s
  tick and on a slower one, at least 5 selections per commit, the measure (from the selection to the view's first
  applied answer) and the threshold fixed before the run.

### Full-history refetches""",
    ),
    # ---- The Consensus record. Lanes 12-R10A (NIT 4) and 12-R10B (NIT 9): round 9's record.
    (
        LEDGER,
        """Lane 12-R9B's three MAJORs change a disposition and two owed actions, so §4 of""",
        """Lane 12-R9B's three MAJORs change a disposition and three owed actions (corrected in round 10, Lanes 12-R10A
  and 12-R10B), so §4 of""",
    ),
    # Lane 12-R10B, finding 6: round 9's cannot-support line; and round 10's record.
    (
        LEDGER,
        """  (Lane 12-R9A); and F-CANOPY-016's fix beyond Phase 7's live check, its play control's fault being F-CANOPY-054.

### Matrix effect and counts""",
        """  (Lane 12-R9A); and F-CANOPY-016's fix beyond Phases 7 and 8's live checks, play having passed in Phase 8 once
  canopy#670 fixed F-CANOPY-054 (corrected in round 10, Lane 12-R10B).

- **Round 10**: two lanes on the frozen `80b059b7`, briefed on round 9's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R10{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md`.
  - Lane 12-R10A replayed round 9's pass byte for byte, re-derived its figures, lines, quotes and counts with its own
    readers, rebuilt the 16 round-9 probes and ran all 5 CodeQL-edited ones against their verbatim copies, with
    identical output, and censused every finding id in the ledger.
  - Lane 12-R10B was adversarial on the pass, replayed it too, and read the parent's rebuild against the ledger's
    measured eviction rule, the status dot's code, Phase 9's stop and the play control's history.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r10_{a,b}_*.py` (13 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 10`, and the 1 CodeQL alert the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r10`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R10A's finding 1, outside the pass, and Lane 12-R10B's MAJOR
  each change a count, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`
  requires round 11.
- **What round 10 changed:**
  - F-CANOPY-072 filed. Round 9's premise, that the parent's lane would chain after the same rebuild, holds only
    where requests outlast its 1 s tick: on a faster page the parent's kept initial call lands first, as its demo leg
    recovered from a mid-request eviction in a run of one, while the merge waits out its bound at any speed, so by
    the source the case is a regression there, which round 9's own rule files (Lane 12-R10B, finding 1, its first
    fix). F-CANOPY-058's Status, F-CANOPY-069's interaction harm, the Summary, items 3, 28 and 29 and the evidence
    README point to it; item 28's drive is set on a fast and a slow page, at least 5 selections per commit, the
    measure and the threshold fixed before the run (its second fix), and its clause on the dropped initial call is
    limited to the merge (NIT 8);
  - F-CANOPY-019, a Phase 1 P1 with no header, never dispositioned and never counted, given a header as OPEN, its
    two arms standing by the source at `25c5c887` (Lane 12-R10A, finding 1);
  - the counts: 85 findings, 57 fixed, 25 open, 5 open P1 and 20 open P2; with F-CANOPY-065 P2, 4 and 21; each of
    F-CANOPY-069, -071 and -072 that its drive makes P1 moves one from P2 to P1 (Lanes 12-R10A, finding 1, and
    12-R10B, findings 1 and 7); and the history of earlier counts, which left out F-CANOPY-019 throughout and
    F-CANOPY-016 as an open P1 before canopy#658 and a fix after it (Lanes 12-R10A, NIT 2, and 12-R10B, finding 5);
  - F-CANOPY-069's bar harm: a stop, which the training status line shows, or a backend error, which turns the dot
    red, left unshown for up to the rest of the bound, where the parent's bar showed a stop within 2.7 s, still
    Running at 1.1 s; its P1 subject to the owner's ruling whether the during-run row covers a lag carried past the
    end of a run, now asked in item 3 and the owner questions; the dot named a latency indicator, which an idle hold
    froze green; and item 28's drive stopping the run as soon as the failure is answered, timing from the stop
    (Lanes 12-R10A, NIT 3, and 12-R10B, findings 2 to 4);
  - the manual's dot colours recorded as drift in F-CANOPY-070's text and item 29 (Lane 12-R10B, finding 2);
  - F-CANOPY-016 credited to canopy#658 and canopy#670, verified live in Phases 7 and 8, its P1 beside F-CANOPY-048's
    P2 noted, and round 9's cannot-support line corrected (Lane 12-R10B, finding 6);
  - F-CANOPY-071's empty view: until the stream goes stale or the page reloads it falls outside the contract, as
    F-CANOPY-037's absent topology did, and could make it P1; empty only for a while during a run, the steady-state
    row governs it (Lane 12-R10B, finding 7);
  - wording: round 9's record, three owed actions, not two (Lanes 12-R10A, NIT 4, and 12-R10B, NIT 9).
  - Not taken: Lane 12-R10B's second fix for its finding 1 as an alternative, keeping the case a limit with a set
    protocol for its drive, since the source already shows the regression on a fast page; its protocol is kept for
    the drive.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round10_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** F-CANOPY-019's entries in Phase 1's segments 9 and 10 and its
  row in segment 9's table, and, at canopy `25c5c887`, the restart dialog seeded from the sidebar
  (`dashboard_manager.py:6404-6412`, `:6590-6635`) and re-staging only on a change (`:6855`); the parent's metrics
  Interval in the layout (`:1966` at `4f69524b`), the ledger's eviction rule (F-CANOPY-058's Phase 11 Status) and the
  parent's runs this phase (its demo leg's run of one; its trio control's chains, each begun by a watchdog fire); the
  dot's colouring (`:7713-7721`, `:7431` at `25c5c887`) and the manual's run-state colours
  (`docs/USER_MANUAL.md:157-162`); Phase 9's stop (Running at 1.1 s, Stopped at 2.7 s); and Phase 8's M-METRICS-13
  passes after canopy#670.
- **Slips.** Neither lane exported `TMPDIR` in every plain shell; every script of both lanes ran with it set. The
  shell guard refused three of Lane 12-R10A's commands and two of Lane 12-R10B's before they ran, and Lane 12-R10A
  read canopy with read-only object-store commands outside the brief's `git show` form.
- **What the evidence cannot support, added:** F-CANOPY-072 and F-CANOPY-019 as they stand on `main`, both read from
  the source and not driven; and whether the parent's bar lags a stop by less than a tick (Lane 12-R10A).

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts. Lanes 12-R10A (finding 1, NIT 2) and 12-R10B (findings 1, 5 and 7).
    (
        LEDGER,
        """- **Counts**, from `e2e_finding_triage.py`: **83 findings**, **57 fixed**, 1 accepted, 2 withdrawn, **23 open**.
  F-CANOPY-016, filed in Phase 1 with a header the tool could not parse, was never dispositioned or counted; round 9
  of this phase's review records it FIXED by canopy#658 with F-CANOPY-048, verified live in Phase 7, so every count
  before it, Phase 12's own included, was one finding and one fix short (Lane 12-R9A).""",
        """- **Counts**, from `e2e_finding_triage.py`: **85 findings**, **57 fixed**, 1 accepted, 2 withdrawn, **25 open**.
  Two Phase 1 findings no count had included now are: F-CANOPY-016, whose header the tool could not parse, recorded
  in round 9 of this phase's review as FIXED by canopy#658 and canopy#670 (Lanes 12-R9A and 12-R10B), and
  F-CANOPY-019, which had no header, an open P1 given one in round 10 (Lane 12-R10A). Every earlier count left out
  F-CANOPY-019, an open finding throughout, and F-CANOPY-016, an open P1 until canopy#658 and a fix after it (Lanes
  12-R10A and 12-R10B).""",
    ),
    (
        LEDGER,
        """  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 20 open P2.""",
        """  - **5 open P1:** F-CANOPY-019, F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only
    if a shipped CHANGELOG or design-plan promise counts as documented; if it does not, 4 open P1 and 21 open P2.""",
    ),
    (
        LEDGER,
        """  - **19 open P2**, F-CANOPY-069, -070 and -071 among them. F-CANOPY-069 is P2 pending a live drive, which by the
    source would make it P1 (5 open P1 and 18 open P2, or 4 and 19 with F-CANOPY-065 P2). It was filed in round 1""",
        """  - **20 open P2**, F-CANOPY-069, -070, -071 and -072 among them. F-CANOPY-069, -071 and -072 are each P2 pending a
    live drive that by the source could make it P1, and each that does moves one from P2 to P1 (6 open P1 and 19
    open P2 for one of them, or 5 and 20 with F-CANOPY-065 P2). F-CANOPY-069 was filed in round 1""",
    ),
    (
        LEDGER,
        """    returned the selection to F-CANOPY-058's Status until a drive on both commits (Lane 12-R9B).
    F-CANOPY-070, filed in round 4, is P2 as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane 12-R6B).""",
        """    returned the selection to F-CANOPY-058's Status until a drive on both commits (Lane 12-R9B); round 10 put the
    bar's harm on a stop or a backend error, P1 only if the owner leaves a lag past a run's end to the manual, and
    filed the selection as F-CANOPY-072 (Lane 12-R10B). F-CANOPY-070, filed in round 4, is P2 as drift from round 6,
    F-CANOPY-071 is filed in round 6 (Lane 12-R6B), and F-CANOPY-072 in round 10 (Lane 12-R10B).""",
    ),
    # ---- Still owed. Item 3. Lane 12-R10B, findings 1 and 4.
    (
        LEDGER,
        """steady-state polling surfaces, the only one that reads "during-run", reaches idle pages: if it does, the bar's
  harm F-CANOPY-069 is rated on is P2; if not, canopy's manual governs it (F-CANOPY-069's Rating). Its 16 s row for""",
        """steady-state polling surfaces, the only one that reads "during-run", reaches idle pages, and whether it covers a
  lag carried past the end of a run, as the bar's after a stop is: if either, the bar's harm F-CANOPY-069 is rated on
  is P2; if neither, canopy's manual governs it (F-CANOPY-069's Rating; round 10, Lane 12-R10B). Its 16 s row for""",
    ),
    (
        LEDGER,
        """canopy#731's, not the envelope's; one a model selection starts with no failure waits on item 28's drive on both
  commits (F-CANOPY-058's Status; round 9, Lane 12-R9B).""",
        """canopy#731's, not the envelope's, and so is one a model selection starts with no failure wherever the parent's lane
  would have refilled the view in time (F-CANOPY-072; rounds 9 and 10, Lanes 12-R9B and 12-R10B).""",
    ),
    # Item 28. Lane 12-R10B, NIT 8 and finding 1 (the drive's protocol) and finding 3 (the bar's drive).
    (
        LEDGER,
        """    any request in flight and drops the rebuilt feeder's initial call, so the lane waits out the bound, the Training""",
        """    any request in flight and, on the merge, drops the rebuilt feeder's initial call, so the lane waits out the
    bound, the Training""",
    ),
    (
        LEDGER,
        """since that claim ships in it (round
    4, Lane 12-R4B), on both commits, timed from the selection against F-CANOPY-004's 16 s, since by the source the
    parent's lane may chain where the merge's waits, and the comparison decides whether the case, without a live
    stream, stays a limit of F-CANOPY-058's fix or is its own finding (rounds 8 and 9, Lanes 12-R8B and 12-R9B); a
    successful model selection with nothing unacknowledged""",
        """since that claim ships in it (round
    4, Lane 12-R4B), on both commits, on a page whose round trips are under the parent's 1 s tick and on a slower
    one, at least 5 selections per commit, timed from the selection to the view's first applied answer against
    F-CANOPY-004's 16 s, the measure and the threshold fixed before the run: F-CANOPY-072's drive (rounds 8 to 10,
    Lanes 12-R8B, 12-R9B and 12-R10B); a
    successful model selection with nothing unacknowledged""",
    ),
    (
        LEDGER,
        """a failure injected on the bar of a training demo leg whose round trips stay
    under the old 1 s tick, where the parent's bar is shown applying first, and the run stopped by the API during
    the hold, timing the training status line's Stopped on both commits,""",
        """a failure injected on the bar of a training demo leg whose round trips stay
    under the old 1 s tick, where the parent's bar is shown applying first, and the run stopped by the API as soon as
    the failure is answered, the offset recorded, timing the training status line's Stopped from the stop on both
    commits,""",
    ),
    # Item 29. Lane 12-R10B, findings 1 and 2.
    (
        LEDGER,
        """rounds 6 and 7, Lanes 12-R6A, 12-R6B, 12-R7A and 12-R7B). If item 28's drive bears out the source reading of a model selection, a correction is""",
        """rounds 6 and 7, Lanes 12-R6A, 12-R6B, 12-R7A and 12-R7B). The manual's System Status dot is drift too, recorded in
    F-CANOPY-070's text: it gives run-state colours where the code colours the dot by latency (round 10, Lane
    12-R10B). If item 28's drive bears out the source reading of a model selection, a correction is""",
    ),
    (
        LEDGER,
        """    response; on a page with one, any successful selection drops the view's history, on either commit""",
        """    response (F-CANOPY-072); on a page with one, any successful selection drops the view's history, on either commit""",
    ),
    # ---- The evidence README. Lane 12-R10B, findings 1 to 4.
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a status
  indicator left stale past a change of the server's state during the hold, on a page where the parent's bar
  applied, and an interaction made during the hold would make it P1), and the manual's fixed update cadences, which
  state none of F-CANOPY-004's freshness contract, as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about
  every 4.8 s on the merge's trio leg).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a stop or
  a backend error left unshown by the status bar during the hold, on a page where the parent's bar applied, and an
  interaction made during the hold could make it P1), the manual's fixed update cadences, which state none of
  F-CANOPY-004's freshness contract, as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about every 4.8 s on
  the merge's trio leg), and, from the source, a model selection made during a fetch as F-CANOPY-072 (OPEN, P2
  pending a drive).""",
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
