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
"""Round 4's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``5996ef22``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (canopy at ``25c5c887`` and ``4f69524b``; the cadence
probe's and F-CANOPY-055's census transcripts in ``reports/e2e-canopy-2026-09-02/pacer-merged-live/``). Run from the
juniper-ml worktree root on a tree whose two files equal ``5996ef22``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round4_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

F070 = """**F-CANOPY-070 — canopy's manual says status indicators and training metrics update every second, and on neither page measured in Phase 12 does either commit update them that often: the metrics lane's median cycle was 1.85–5.22 s, and on the trio's legs the merge's status bar applied about every 4.8 s and the parent's never (P1 on the manual read at its word, which the owner may rate P2; canopy repo; long-standing, not a regression of canopy#731; measured in Phase 12 and filed in round 4 of its review, Lane 12-R4B, after Lane 12-R3B raised it in round 3; OPEN).**

- **The text** (`docs/USER_MANUAL.md` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1 at `:171`
  and `:276`): under "Update Intervals", "**Fast Updates** (1 second): Status indicators, training metrics"
  (`:175`); under the Training Metrics tab, "**Real-time Updates** - Store updated every second (REST +
  WebSocket-assisted buffering)" (`:321`).
- **What was measured**, on `25c5c887` and its parent `4f69524b`:
  - the metrics lane's median cycle, the time between feeder requests, read by the full-mode cadence probe: 4.98 s
    on the merge and 5.22 s on the parent on the trio's idle legs, and 1.85 s and 2.45 s on training demo legs
    (Full-history refetches);
  - the status bar on the trio's legs: 31 of the merge's 32 watched requests executed in F-CANOPY-055's 150 s
    window, about one every 4.8 s, and none of the parent's 118 (The three statuses).
- **Not a regression of canopy#731.** The parent was slower on every leg measured, and canopy#731 asks again only
  once the last answer is applied, so the cadence is the page's own (Full-history refetches).
- **Rating** as F-CANOPY-069's (its Rating): P1 on the manual read at its word, P2 if the owner reads its update
  intervals as the Intervals' periods. The manual's 5 s Slow Updates (`:176`) were not measured in this phase;
  item 26's sweep reads them.
- **Fixed when** canopy's manual describes the cadence canopy delivers (item 29)."""

SUBS = [
    # ---- The Summary.
    # Lane 12-R4B, finding 1: F-CANOPY-069 rated on the manual read at its word.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 if canopy's manual promises
  its 1 s update cadence, else P2, the owner's question; round 1, Lane 12-B1; round 3, Lane 12-R3B).** One""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 on canopy's manual read at its
  word, which the owner may rate P2; round 1, Lane 12-B1; rounds 3 and 4, Lanes 12-R3B and 12-R4B).** One""",
    ),
    # Lane 12-R4B, finding 3: the rebuild empties the view.
    (
        LEDGER,
        """  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload; a model selection's rebuild of the tab container does not help it (by the source, not driven; Lane
  12-B2; round 3, Lane 12-R3A) (The cost).""",
        """  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload; a successful model selection's rebuild of the tab container does not help it and empties the
  Training Metrics view until the bound (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A; round 4,
  Lane 12-R4B) (The cost).""",
    ),
    # Lane 12-R4B, finding 1: F-CANOPY-070, in the Summary.
    (
        LEDGER,
        """  9.5 s on a training demo leg (13.4 s on the parent) (Lane 12-B1; Full-history refetches; item 29).
- **Unreleased.**""",
        """  9.5 s on a training demo leg (13.4 s on the parent) (Lane 12-B1; Full-history refetches; item 29).
- **canopy's manual, filed as F-CANOPY-070 (OPEN; P1 on the manual read at its word, which the owner may rate P2;
  round 4, Lane 12-R4B).** The manual says status indicators and training metrics update every second. On neither
  page measured does either commit update them that often: the metrics lane's median cycle was 4.98 s on the merge
  and 5.22 s on the parent on the trio's idle legs, and 1.85 s and 2.45 s on training demo legs, and on the trio's
  legs the merge's status bar applied 31 times in 150 s and the parent's never (New findings; item 29).
- **Unreleased.**""",
    ),
    # Lane 12-R4B, finding 7: the model-selection regime, in the list of what was not verified live.
    (
        LEDGER,
        """  trips stay above the pacer's stale bound, where by the source the bar and the store apply nothing (round 2,
  Lane 12-R2B); dash 4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
        """  trips stay above the pacer's stale bound, where by the source the bar and the store apply nothing (round 2,
  Lane 12-R2B); a successful model selection made during a fetch or after a failure, where by the source the lane
  waits out the bound with the Training Metrics view emptied (round 3, Lane 12-R3A; round 4, Lane 12-R4B); dash
  4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
    ),
    # Lane 12-R4B, finding 1: the counts, with F-CANOPY-070.
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 80 findings, **56 fixed**, 1 accepted, 2 withdrawn, **21 open**; no open
  P0, **5 open P1** and 16 open P2, F-CANOPY-069 the new one, P1 unless the owner reads canopy's manual's 1 s
  update cadence as a description of the poll Interval (its Rating). F-CANOPY-068 no longer moves an open count by
  the owner's ruling (Matrix effect and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 81 findings, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**; no open
  P0, **6 open P1** and 16 open P2, F-CANOPY-069 and -070 the new ones, both P1 on canopy's manual read at its
  word and P2 if the owner reads its update intervals as the Intervals' periods (their Rating). F-CANOPY-068 no
  longer moves an open count by the owner's ruling (Matrix effect and counts).""",
    ),
    # ---- The cost.
    # Lane 12-R4A, NIT 1: round 3 corrected "these pages" in F-CANOPY-069 only.
    (
        LEDGER,
        """  7–41 s, on its watchdog's clock. On the status bar the parent retried a failure in about a second, though on
  these pages its bar applied nothing anyway (F-CANOPY-055's census); on a page where the parent's bar applied,
  such as Phase 9's demo legs, the merge's bar now waits at least 30 s where the parent's waited a tick (by the""",
        """  7–41 s, on its watchdog's clock. On the status bar the parent retried a failure in about a second, though on
  this leg its bar applied nothing anyway (F-CANOPY-055's census on `:8053`; round 4, Lane 12-R4A); on a page
  where the parent's bar applied, such as Phase 9's demo legs, the merge's bar now waits at least 30 s where the
  parent's waited a tick (by the""",
    ),
    # Lane 12-R4B, finding 3: which selections rebuild, during training too, and the emptied view.
    (
        LEDGER,
        """  bound or a reload recovers it. A model selection, live/one-shot or a re-selection of the live model, rebuilds the
  tab container (`:2893-2900`) and so re-requests the feeder (`:494-498`) and its pacer, in one execution group;
  while the pacer answers `no_update`, dash 4.2.0 drops the feeder's initial call
  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either (by the source, not driven;
  Lane 12-B2; round 3, Lane 12-R3A, against round 2's reading).""",
        """  bound or a reload recovers it. A successful model selection, live/one-shot or a re-selection of the live model,
  rebuilds the tab container (`:2893-2900`); a same-backend selection is accepted even during training
  (`main.py:4180-4183`), a change of backend is refused then (`:4185-4190`), and a failed selection changes nothing
  (`dashboard_manager.py:3638-3644`). The rebuild re-requests the feeder (`:494-498`) and its pacer, in one
  execution group; while the pacer answers `no_update`, dash 4.2.0 drops the feeder's initial call
  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either, and the Training Metrics
  view, rebuilt over an empty store (`metrics_panel.py:751`), stays empty until the bound unless a live metrics
  stream appends to it, which was not traced (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A, against
  round 2's reading; round 4, Lane 12-R4B).""",
    ),
    # ---- New findings.
    # Lane 12-R4B, finding 1: the header of the section and F-CANOPY-069's rating.
    (
        LEDGER,
        """### New finding

**F-CANOPY-069 — on canopy#731's pacer""",
        """### New findings

**F-CANOPY-069 — on canopy#731's pacer""",
    ),
    (
        LEDGER,
        """(P1 if canopy's manual promises the 1 s update cadence it states, else P2, the owner's question; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in round 3, Lane 12-R3B; OPEN).**""",
        """(P1 on canopy's manual read at its word, which the owner may rate P2; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 and 4, Lanes 12-R3B and 12-R4B; OPEN).**""",
    ),
    # Lane 12-R4B, finding 3, in F-CANOPY-069.
    (
        LEDGER,
        """  bound (`:588`); a tab switch or an Apply's end only re-enables an Interval the pacer already waits on; and a model
  selection's rebuild of the tab container re-requests the feeder and its pacer in one execution group, where
  dash 4.2.0 drops the feeder's initial call while the pacer answers `no_update` (`dash_renderer.dev.js:3113-3136`)
  (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the rebuild recovers the lane).""",
        """  bound (`:588`); a tab switch or an Apply's end only re-enables an Interval the pacer already waits on; and a
  successful model selection's rebuild of the tab container re-requests the feeder and its pacer in one execution
  group, where dash 4.2.0 drops the feeder's initial call while the pacer answers `no_update`
  (`dash_renderer.dev.js:3113-3136`), and leaves the Training Metrics view empty until the bound (round 1, Lane
  12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the rebuild recovers the lane; round 4, Lane
  12-R4B).""",
    ),
    # Lane 12-R4B, findings 1, 5 and 8; Lane 12-R4A, NIT 3: the rating, on the manual read at its word.
    (
        LEDGER,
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
        """- **Rating: P1, on canopy's manual read at its word, which the owner may rate P2** (plan §6.3,
  `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented behaviour, P2
  is cosmetic or drift). canopy's manual says status indicators and training metrics update every second, and the
  Training Metrics store is "updated every second" (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`). The ledger
  reads the manual itself, with no ruling (item 26), as it did to rate F-CANOPY-056 and -057 P1; read at its word,
  a 30–37 s freeze after one failure breaks that cadence, so this is P1, and so is F-CANOPY-070, its shortfall in
  the steady state. The owner may read it otherwise (item 15): `:175` sits under "Update Intervals" beside 5 s Slow
  Updates, so it may give the Intervals' periods, 1 s on both commits (`canopy_constants.py:370` and `:412` at
  `25c5c887`, `:370` and `:410` at `4f69524b`), a rate the ledger has measured below its nominal 1 Hz since Phase 6
  without reading the manual against it. On that reading this is P2, drift, transient and blocking no
  mandate-named workflow, and so is F-CANOPY-070. Round 2 rated it P2 on that reading, citing only the ledger's own
  acceptance of F-CANOPY-055 (Lane 12-R3B); round 3 rated it conditionally, as F-CANOPY-065 and -068 are rated,
  but their questions are whether a document counts, and the manual counts with no ruling (Lane 12-R4B). Once the
  manual describes the cadence canopy delivers (item 29), this rates P2, as F-CANOPY-057 did once its manual was
  corrected. That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry)
  settles nothing, a CHANGELOG's standing being Phase 10's open question to the owner. It is filed, not recorded
  beside the fix as canopy#613's cost and F-CANOPY-055's first fix were, because it is slower than the code it
  replaced on a non-OK reply, where those fixes replaced lanes that applied nothing on the pages they were measured
  on (round 3, Lane 12-R3B; round 4, Lane 12-R4B).""",
    ),
    # Lane 12-R4B, finding 1: the owner's questions, and F-CANOPY-070 filed after F-CANOPY-069.
    (
        LEDGER,
        """- **Owner questions:** first, whether canopy's manual's update intervals promise an applied cadence, which rates
  this P1 or P2 (Rating, above); then, ACCEPT the cost as the design's price, and the entry reads ACCEPTED, or ask
  canopy for a faster recovery from a failed request. Best answered before the release that ships canopy#731
  (item 27).

### Full-history refetches""",
        """- **Owner questions:** first, confirm this rating and F-CANOPY-070's, or read the manual's update intervals as
  the Intervals' periods, which rates both P2 (Rating, above; item 15); then, ACCEPT the cost as the design's price,
  and the entry reads ACCEPTED, or ask canopy for a faster recovery from a failed request. Best answered before the
  release that ships canopy#731 (item 27).

"""
        + F070
        + """

### Full-history refetches""",
    ),
    # ---- F-CANOPY-058's Status.
    # Lane 12-R4B, findings 2 and 3: the limit's reach, the emptied view, and the other places canopy makes the claim.
    (
        LEDGER,
        """  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). A second, also from the source and
  not driven: a model selection during a fetch rebuilds the tab container, whose feeder initial call evicts the
  request in flight (`dash_renderer.dev.js:3027`) and is then dropped while the pacer answers `no_update`
  (`:3113-3136`), so the lane waits out the bound, where canopy#731's comment says that path costs at most one
  response (`dashboard_manager.py:494-498`; Phase 12, item 28; round 3, Lane 12-R3A). What follows describes
  `main` before canopy#731.""",
        """  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). A second, also from the source and
  not driven: a successful model selection during a fetch, which a same-backend selection can make even during
  training (`main.py:4180-4183`), rebuilds the tab container, whose feeder initial call evicts the request in
  flight (`dash_renderer.dev.js:3027`) and is then dropped while the pacer answers `no_update` (`:3113-3136`), so
  the lane waits out the bound with the Training Metrics view emptied (`metrics_panel.py:751`), where canopy#731's
  comments and its unreleased CHANGELOG entry say that path costs at most one response
  (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; Phase 12, items 28 and 29; round 3, Lane
  12-R3A; round 4, Lane 12-R4B). What follows describes `main` before canopy#731.""",
    ),
    # ---- The Consensus record.
    # Lanes 12-R4A (NIT 2) and 12-R4B (finding 4): round 2's record, "the last two".
    (
        LEDGER,
        """    mis-stated (Lane 12-R2B). The last two were left out of this record until round 3 (Lane 12-R3B).""",
        """    mis-stated (Lane 12-R2B). The two credited to Lane 12-R2B's finding 5 and Lane 12-R2A's finding 7 were left out
    of this record until round 3 (Lane 12-R3B; named in round 4, Lanes 12-R4A and 12-R4B).""",
    ),
    # Lane 12-R4B, finding 6: round 3's record, a third fix taken in another form.
    (
        LEDGER,
        """  - Two fixes were taken in another form. Round 2's record keeps its recovery-path item, marked reverted, where
    Lane 12-R3A proposed dropping it, since the record reports what round 2 did. And F-CANOPY-069's question goes
    to the owner in item 15, beside F-CANOPY-065's and -068's, where Lane 12-R3B proposed placing it beside item
    26; item 29 owes the manual's correction.""",
        """  - Three fixes were taken in another form. Round 2's record keeps its recovery-path item, marked reverted, where
    Lane 12-R3A proposed dropping it, since the record reports what round 2 did. F-CANOPY-069's question goes to
    the owner in item 15, beside F-CANOPY-065's and -068's, where Lane 12-R3B proposed placing it beside item 26.
    And item 29 owes the manual's correction only unless the owner rules the manual a promise, where Lane 12-R3B
    owed it outright (the third named in round 4, Lane 12-R4B, and owed outright from round 4).""",
    ),
    # Lane 12-R4B, finding 3(a): round 3's record, the training refusal's reach.
    (
        LEDGER,
        """  `:4915`), the model switch refused during training (`main.py:4185-4190`), and the poll Intervals' 1 s
  (`canopy_constants.py:370`, `:412`). In the ledger, the P1 ratings of F-CANOPY-056 and -057 on canopy's manual.""",
        """  `:4915`), the model switch refused during training (`main.py:4185-4190`; a change of backend only, a
  same-backend selection returning first at `:4180-4183`, round 4, Lane 12-R4B), and the poll Intervals' 1 s
  (`canopy_constants.py:370`, `:412` at `25c5c887`). In the ledger, the P1 ratings of F-CANOPY-056 and -057 on
  canopy's manual.""",
    ),
    # Lane 12-R4A, NIT 4: round 3's record, which round-2 lane cited the renderer.
    (
        LEDGER,
        """  tab container stands, and is now in the text. Round 2's lanes read the path the same way, citing only the
  renderer's collection of the feeder by its output (`:6967-6981`; Lane 12-R3A).""",
        """  tab container stands, and is now in the text. Round 2's lanes read the path the same way: Lane 12-R2A from
  canopy's comment alone (`dashboard_manager.py:494-498`), and Lane 12-R2B citing only the renderer's collection
  of the feeder by its output (`:6967-6981`) (Lane 12-R3A; corrected in round 4, Lane 12-R4A).""",
    ),
    # The Consensus record's round 4, after round 3's.
    (
        LEDGER,
        """  of the consensus procedure); and F-CANOPY-069's rating, which waits on the owner.

### Matrix effect and counts""",
        """  of the consensus procedure); and F-CANOPY-069's rating, which waits on the owner.

- **Round 4**: two lanes on the frozen `5996ef22`, briefed on round 3's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R4{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md`.
  - Lane 12-R4A replayed round 3's pass byte for byte, re-derived every figure, line and quote it added, traced the
    model-selection path through dash 4.2.0's renderer on its own and reached round 3's reading, rebuilt the 16
    round-3 probes, and ran each CodeQL-edited probe against its verbatim copy on the evidence, with identical
    output.
  - Lane 12-R4B was adversarial on the pass, replayed it too, and reached the same reading of the renderer.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r4_{a,b}_*.py` (17 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 4`, and the 4 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r4`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R4A's four NITs change nothing that counts. Lane 12-R4B's
  two MAJORs change a rating, the counts and two owed actions, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 5.
- **What round 4 changed:**
  - F-CANOPY-069's rating, now P1 on canopy's manual read at its word, as the ledger read it for F-CANOPY-056 and
    -057 with no ruling (item 26), which the owner may rate P2 (item 15). Round 3's conditional borrowed
    F-CANOPY-065's and -068's form, whose questions are whether a document counts, and its counts matched neither
    branch: the P1 branch also filed the shortfall in the steady state, which no count held (Lane 12-R4B, finding 1;
    Lane 12-R4A noted the same of the counts). The rating now says that the ledger has measured the fast lane below
    its nominal 1 Hz since Phase 6 without reading the manual against it;
  - F-CANOPY-070 filed: canopy's manual's 1 s cadence, which neither commit delivers on either page measured (Lane
    12-R4B, finding 1; raised in round 3 by Lane 12-R3B). The counts move to 81 findings, 22 open, 6 open P1 and 16
    open P2; with F-CANOPY-065 P2, 5 and 17; with F-CANOPY-069 and -070 P2, 4 and 18; with all three, 3 and 19;
  - item 29 owes the manual's correction outright, which fixes F-CANOPY-070 (Lane 12-R4B, findings 1 and 6), and,
    if item 28's drive bears out the source reading, the correction of canopy#731's own account of the
    model-selection path, in its unreleased CHANGELOG entry and two comments. Item 28 owes that drive before the
    release that ships canopy#731 (item 27), on idle and training pages (Lane 12-R4B, findings 2 and 3);
  - the model-selection limit, wherever it appears: any successful selection, including a same-backend one, which
    canopy accepts even during training (`main.py:4180-4183`), rebuilds the tab container, and the rebuild empties
    the Training Metrics view until the bound as well as not recovering the lane (Lane 12-R4B, finding 3); the
    Summary's list of what was not verified live now names it (finding 7); and F-CANOPY-058's Status points to the
    CHANGELOG entry and the second comment that make the same claim (finding 2), the CHANGELOG being a pointer
    Lane 12-R3B gave in round 3 and round 3's pass dropped;
  - wording: the cost section's "these pages", which round 3 corrected only in F-CANOPY-069 (Lane 12-R4A, NIT 1);
    the Intervals' lines on each commit (Lane 12-R4A, NIT 3; Lane 12-R4B, finding 8); "replaced lanes that applied
    nothing", now on the pages measured (Lane 12-R4B, finding 5); round 2's record, its "last two" (Lane 12-R4A,
    NIT 2; Lane 12-R4B, finding 4); and round 3's record: which round-2 lane cited the renderer (Lane 12-R4A, NIT
    4), a third fix taken in another form (Lane 12-R4B, finding 6), and the training refusal's reach (finding 3).
  - Two fixes were taken in another form. Lane 12-R4B's finding 1 offered two fixes; the pass takes the first,
    reading the manual at its word, and keeps the owner's say as a confirmation (item 15), as F-CANOPY-056's and
    -057's ratings were put to the owner. And its finding 2 asked for the drive before the release; the pass owes it
    (item 28) rather than running it in this phase.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round4_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** canopy's manual in context at `25c5c887`
  (`docs/USER_MANUAL.md:173-176`, the "Update Intervals" list with its 5 s Slow Updates, and `:321`, a feature
  bullet under the Training Metrics tab); the four legs' median lane cycles from the cadence probe's transcripts,
  by their own request start times (4,982.0, 5,223.0, 1,845.0 and 2,454.9 ms), and the status bar's census, 31 of
  32 watched requests executed in the merge's 150 s window and 0 of 118 in the parent's; the ledger's earlier uses
  of "nominal" for the fast lane's rate (Phase 6); item 26's "needs no ruling" and the ratings of F-CANOPY-056 and
  -057; and in canopy at `25c5c887`, the same-backend return before the training check (`main.py:4180-4183`), a
  failed selection's four `no_update`s (`dashboard_manager.py:3638-3644`), the pacer's new request whenever its
  last is acknowledged (`:575`, `:588-595`), the rebuilt metrics store's empty `data` (`metrics_panel.py:751`) and its
  display's initial call (`:978`), and the claim at `CHANGELOG.md:225-227` and `dashboard_manager.py:494-498`,
  `:4895-4898`.
- **Slips.** Lane 12-R4B ran two read-only git commands against canopy's object store without exporting
  `TMPDIR`; neither writes temporary files. It made its scratch directory under `/tmp` rather than the session's
  scratchpad, which the brief allowed. Lane 12-R4A reports none.
- **What the evidence cannot support, added:** whether the rebuilt Training Metrics view stays empty during
  training with a live metrics stream, whose appender also writes the store (not traced); and the manual's 5 s
  Slow Updates, which this phase did not measure (item 26).

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts. Lane 12-R4B, finding 1.
    (
        LEDGER,
        """- **Counts**, from `e2e_finding_triage.py`: **80 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **21 open**.""",
        """- **Counts**, from `e2e_finding_triage.py`: **81 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**.""",
    ),
    (
        LEDGER,
        """  - **5 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1
    only if a shipped CHANGELOG or design-plan promise counts as documented, and F-CANOPY-069 only if canopy's
    manual promises its 1 s update cadence; with one of them P2, 4 open P1 and 17 open P2, and with both, 3 and 18.
  - **16 open P2.** F-CANOPY-069, filed in round 1 of this phase's review as P2, is conditional from round 3 (Lane
    12-R3B).""",
        """  - **6 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CANOPY-070, F-CASCOR-001 and F-CASCOR-002.
    F-CANOPY-065 is P1 only if a shipped CHANGELOG or design-plan promise counts as documented. F-CANOPY-069 and
    -070 are P1 on canopy's manual read at its word, and P2 if the owner reads its update intervals as the
    Intervals' periods. With F-CANOPY-065 P2, 5 open P1 and 17 open P2; with F-CANOPY-069 and -070 P2, 4 and 18;
    with all three, 3 and 19.
  - **16 open P2.** F-CANOPY-069 was filed in round 1 of this phase's review as P2, rated conditionally in round 3
    (Lane 12-R3B) and P1 in round 4, when F-CANOPY-070 was filed (Lane 12-R4B).""",
    ),
    # ---- Still owed.
    # Lane 12-R4B, finding 1: item 15 carries both ratings.
    (
        LEDGER,
        """  count (Matrix effect and counts). F-CANOPY-069 adds a question that does: whether canopy's manual's update
  intervals promise an applied cadence (its Rating; round 3, Lane 12-R3B).""",
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 add one that does: the ledger rates both P1 on canopy's
  manual read at its word, as it rated F-CANOPY-056 and -057, and the owner may confirm that or read the manual's
  update intervals as the Intervals' periods, which rates both P2 (their Rating; round 3, Lane 12-R3B; round 4,
  Lane 12-R4B).""",
    ),
    # Item 27: F-CANOPY-069 has two owner questions since round 3.
    (
        LEDGER,
        """    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner question is best
    answered before that release, which ships the cost.""",
        """    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner questions are best
    answered before that release, which ships the cost.""",
    ),
    # Lane 12-R4B, findings 2 and 3: item 28's model-selection regime, its reach and its deadline.
    (
        LEDGER,
        """    12-R2B); a model selection made during a fetch, which by the source evicts the request in flight and drops the
    rebuilt feeder's initial call, so the lane waits out the bound, where canopy#731's comment says that path costs
    at most one response (`dashboard_manager.py:494-498`; F-CANOPY-058's Status; round 3, Lane 12-R3A); a browser
    other than headless Chromium; and dash 4.4.1, which canopy's""",
        """    12-R2B); a successful model selection made during a fetch or after a failure, on an idle or a training page (a
    same-backend selection is accepted during training, `main.py:4180-4183`), which by the source evicts any
    request in flight and drops the rebuilt feeder's initial call, so the lane waits out the bound with the Training
    Metrics view emptied, where canopy#731's comments and its unreleased CHANGELOG entry say that path costs at most
    one response (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; F-CANOPY-058's Status;
    round 3, Lane 12-R3A; round 4, Lane 12-R4B), to be driven before the release that ships canopy#731 (item 27),
    since that claim ships in it (round 4, Lane 12-R4B); a browser other than headless Chromium; and dash 4.4.1,
    which canopy's""",
    ),
    # Lane 12-R4B, findings 1, 2 and 6: item 29 owes the manual's correction outright, and canopy#731's account of
    # the model-selection path if the drive bears the source reading out.
    (
        LEDGER,
        """    canopy#731, and the same text in 0.8.1) describe a cadence no commit here applies on the trio's page (~5 s),
    unless the owner rules them a promise, which makes F-CANOPY-069 P1 and that shortfall a finding to file (round
    3, Lane 12-R3B).""",
        """    canopy#731, and the same text in 0.8.1) describe a cadence neither commit applies on either page measured; that
    correction fixes F-CANOPY-070 and leaves F-CANOPY-069 P2 (round 3, Lane 12-R3B; owed outright from round 4,
    Lane 12-R4B). If item 28's drive bears out the source reading of a model selection, a correction is owed too in
    canopy#731's account of that path (`CHANGELOG.md:225-227`; `dashboard_manager.py:494-498`, `:4895-4898`): any
    successful selection takes it, and it costs the rest of the bound with an emptied Training Metrics view, not
    one response (round 4, Lane 12-R4B).""",
    ),
    # ---- The evidence README.
    # Lane 12-R4B, finding 3.
    (
        README,
        """  merge only at the bound or on a reload; a model selection's rebuild of the tab container does not help, dash
  4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update` (by the source, not driven;
  round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A).""",
        """  merge only at the bound or on a reload; a successful model selection's rebuild of the tab container does not
  help, dash 4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update`, and leaves the
  Training Metrics view empty until the bound (by the source, not driven; round 1 of the ledger's review, Lane
  12-B2; round 3, Lane 12-R3A; round 4, Lane 12-R4B).""",
    ),
    # Lane 12-R4B, finding 1.
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 or P2 by the owner's reading of canopy's manual).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 on canopy's manual read at its word, which the owner
  may rate P2), and the manual's 1 s update cadence, which no leg here delivered, as F-CANOPY-070 (OPEN, rated
  likewise).""",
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
