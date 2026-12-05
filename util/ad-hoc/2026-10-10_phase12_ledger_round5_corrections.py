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
"""Round 5's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``7942895d``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (the ledger's own F-CANOPY-004 disposition and its
uses; the census transcripts in ``reports/e2e-canopy-2026-09-02/pacer-merged-live/``; canopy at ``25c5c887``). Run
from the juniper-ml worktree root on a tree whose two files equal ``7942895d``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round5_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

F070_OLD = """**F-CANOPY-070 — canopy's manual says status indicators and training metrics update every second, and on neither page measured in Phase 12 does either commit update them that often: the metrics lane's median cycle was 1.85–5.22 s, and on the trio's legs the merge's status bar applied about every 4.8 s and the parent's never (P1 on the manual read at its word, which the owner may rate P2; canopy repo; long-standing, not a regression of canopy#731; measured in Phase 12 and filed in round 4 of its review, Lane 12-R4B, after Lane 12-R3B raised it in round 3; OPEN).**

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

F070_NEW = """**F-CANOPY-070 — canopy's manual gives steady-state polling surfaces fixed cadences, 1 s for status indicators and training metrics and 5 s for the topology, decision boundaries and dataset, where the freshness contract the owner accepted with F-CANOPY-004, to be stated in user-facing docs, makes them no freshness guarantee; no canopy doc states the contract, and on the trio's idle legs the status bar applied about every 4.8 s on the merge and never on the parent (P2, drift, P1 if the owner's re-evaluation of that contract leaves idle pages to the manual; canopy repo; long-standing, not a regression of canopy#731; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped to the contract in round 5, Lanes 12-R5A and 12-R5B; OPEN).**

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

SUBS = [
    # ---- The Summary.
    # Lane 12-R5B, finding 1: F-CANOPY-069 rated under F-CANOPY-004's freshness contract.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 on canopy's manual read at its
  word, which the owner may rate P2; round 1, Lane 12-B1; rounds 3 and 4, Lanes 12-R3B and 12-R4B).** One""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P2 under F-CANOPY-004's freshness
  contract, P1 if the owner's re-evaluation of that contract leaves idle pages to canopy's manual; round 1, Lane
  12-B1; rounds 3 to 5, Lanes 12-R3B, 12-R4B and 12-R5B).** One""",
    ),
    # Lanes 12-R5A (finding 2) and 12-R5B (finding 3): the view empties only without a live metrics stream.
    (
        LEDGER,
        """  on a reload; a successful model selection's rebuild of the tab container does not help it and empties the
  Training Metrics view until the bound (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A; round 4,
  Lane 12-R4B) (The cost).""",
        """  on a reload; a successful model selection's rebuild of the tab container does not help it and, on a page
  without a live metrics stream, empties the Training Metrics view until the bound (by the source, not driven;
  Lane 12-B2; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B) (The cost).""",
    ),
    # Lanes 12-R5A (finding 1) and 12-R5B (findings 1 and 2): F-CANOPY-070, rescoped, in the Summary.
    (
        LEDGER,
        """- **canopy's manual, filed as F-CANOPY-070 (OPEN; P1 on the manual read at its word, which the owner may rate P2;
  round 4, Lane 12-R4B).** The manual says status indicators and training metrics update every second. On neither
  page measured does either commit update them that often: the metrics lane's median cycle was 4.98 s on the merge
  and 5.22 s on the parent on the trio's idle legs, and 1.85 s and 2.45 s on training demo legs, and on the trio's
  legs the merge's status bar applied 31 times in 150 s and the parent's never (New findings; item 29).""",
        """- **canopy's manual, filed as F-CANOPY-070 (OPEN; P2, drift; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B).**
  The manual gives steady-state polling surfaces fixed cadences, 1 s for status indicators and training metrics,
  where the freshness contract the owner accepted with F-CANOPY-004, to be stated in user-facing docs, makes them
  no freshness guarantee; no canopy doc states it. On the trio's idle legs the merge's status bar applied 31
  times in 150 s and the parent's never. The training metrics were not measured where the manual's cadence
  applies (New findings; items 3 and 29).""",
    ),
    # Lanes 12-R5A and 12-R5B: the model-selection regime, scoped; the stream-fed cadence, not measured.
    (
        LEDGER,
        """  Lane 12-R2B); a successful model selection made during a fetch or after a failure, where by the source the lane
  waits out the bound with the Training Metrics view emptied (round 3, Lane 12-R3A; round 4, Lane 12-R4B); dash
  4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
        """  Lane 12-R2B); a successful model selection made while a metrics request is unacknowledged, where by the source
  the lane waits out the bound and, without a live metrics stream, the Training Metrics view stays empty until
  then (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B); the training metrics' own update
  cadence in the window view, which the stream feeds during training (round 5, Lanes 12-R5A and 12-R5B); dash
  4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).""",
    ),
    # Lane 12-R5B, finding 1: the counts.
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 81 findings, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**; no open
  P0, **6 open P1** and 16 open P2, F-CANOPY-069 and -070 the new ones, both P1 on canopy's manual read at its
  word and P2 if the owner reads its update intervals as the Intervals' periods (their Rating). F-CANOPY-068 no
  longer moves an open count by the owner's ruling (Matrix effect and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 81 findings, **56 fixed**, 1 accepted, 2 withdrawn, **22 open**; no open
  P0, **4 open P1** and 18 open P2, F-CANOPY-069 and -070 the new ones, both P2 under F-CANOPY-004's freshness
  contract and P1 if the owner's re-evaluation of it leaves idle pages to canopy's manual (their Rating; item 3).
  F-CANOPY-068 no longer moves an open count by the owner's ruling (Matrix effect and counts).""",
    ),
    # ---- The cost. Lanes 12-R5A (finding 2) and 12-R5B (finding 3): the model selection's cost, scoped.
    (
        LEDGER,
        """  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either, and the Training Metrics
  view, rebuilt over an empty store (`metrics_panel.py:751`), stays empty until the bound unless a live metrics
  stream appends to it, which was not traced (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A, against
  round 2's reading; round 4, Lane 12-R4B).""",
        """  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either. The Training Metrics view is
  rebuilt over an empty store (`metrics_panel.py:751`): without a live metrics stream it stays empty until the
  bound; with one, the REST fetch is skipped whatever the pacer does (`dashboard_manager.py:8107-8108`), and the
  stream refills the view with only the points after the selection (`:4943-4952`), on either commit. With no
  request unacknowledged, the rebuilt pacer asks at once (`:575`, `:588-595`), and, without a live stream, the view
  refills within a round trip (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A, against round 2's
  reading; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B).""",
    ),
    # ---- New findings. Lane 12-R5B, finding 1: F-CANOPY-069's header.
    (
        LEDGER,
        """(P1 on canopy's manual read at its word, which the owner may rate P2; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 and 4, Lanes 12-R3B and 12-R4B; OPEN).**""",
        """(P2 under the freshness contract the owner accepted with F-CANOPY-004, P1 if the owner's re-evaluation of that contract leaves idle pages to canopy's manual; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 5, Lanes 12-R3B, 12-R4B and 12-R5B; OPEN).**""",
    ),
    # Lane 12-R5A, finding 2, in F-CANOPY-069.
    (
        LEDGER,
        """  (`dash_renderer.dev.js:3113-3136`), and leaves the Training Metrics view empty until the bound (round 1, Lane
  12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the rebuild recovers the lane; round 4, Lane
  12-R4B).""",
        """  (`dash_renderer.dev.js:3113-3136`), and, on a page without a live metrics stream, leaves the Training Metrics
  view empty until the bound (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the
  rebuild recovers the lane; rounds 4 and 5, Lanes 12-R4B and 12-R5A).""",
    ),
    # Lane 12-R5B, findings 1 and 4: the rating, under the contract.
    (
        LEDGER,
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
    ),
    # Lanes 12-R5A and 12-R5B: the owner's questions, and F-CANOPY-070 rescoped to the contract.
    (
        LEDGER,
        """- **Owner questions:** first, confirm this rating and F-CANOPY-070's, or read the manual's update intervals as
  the Intervals' periods, which rates both P2 (Rating, above; item 15); then, ACCEPT the cost as the design's price,
  and the entry reads ACCEPTED, or ask canopy for a faster recovery from a failed request. Best answered before the
  release that ships canopy#731 (item 27).

"""
        + F070_OLD,
        """- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract, which decides whether idle pages
  fall to canopy's manual and so whether this and F-CANOPY-070 are P1 (Rating, above); then, ACCEPT the cost as the
  design's price, and the entry reads ACCEPTED, or ask canopy for a faster recovery from a failed request. Best
  answered before the release that ships canopy#731 (item 27).

"""
        + F070_NEW,
    ),
    # ---- F-CANOPY-058's Status. Lanes 12-R5A (finding 2) and 12-R5B (finding 3).
    (
        LEDGER,
        """  the lane waits out the bound with the Training Metrics view emptied (`metrics_panel.py:751`), where canopy#731's
  comments and its unreleased CHANGELOG entry say that path costs at most one response
  (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; Phase 12, items 28 and 29; round 3, Lane
  12-R3A; round 4, Lane 12-R4B). What follows describes `main` before canopy#731.""",
        """  the lane waits out the bound, with the Training Metrics view empty until then on a page without a live metrics
  stream (`metrics_panel.py:751`), where canopy#731's comments and its unreleased CHANGELOG entry say that path
  costs at most one response (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; Phase 12,
  items 28 and 29; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B). With nothing
  unacknowledged, a selection costs about one round trip, as canopy says. What follows describes `main` before
  canopy#731.""",
    ),
    # ---- The Consensus record.
    # Lanes 12-R5A (NIT 2) and 12-R5B (NIT 8): round 3's record, what Lane 12-R2A cited.
    (
        LEDGER,
        """  tab container stands, and is now in the text. Round 2's lanes read the path the same way: Lane 12-R2A from
  canopy's comment alone (`dashboard_manager.py:494-498`), and Lane 12-R2B citing only the renderer's collection
  of the feeder by its output (`:6967-6981`) (Lane 12-R3A; corrected in round 4, Lane 12-R4A).""",
        """  tab container stands, and is now in the text. Round 2's lanes read the path the same way: Lane 12-R2A from
  canopy's source alone, citing no renderer line (`dashboard_manager.py:494-498`, `:2893-2900`, `:4930-4933`), and
  Lane 12-R2B citing only the renderer's collection of the feeder by its output (`:6967-6981`) (Lane 12-R3A;
  corrected in rounds 4 and 5, Lanes 12-R4A, 12-R5A and 12-R5B).""",
    ),
    # Lane 12-R5A, NIT 1: round 4's record, both fixes were taken as offered.
    (
        LEDGER,
        """  - Two fixes were taken in another form. Lane 12-R4B's finding 1 offered two fixes; the pass takes the first,
    reading the manual at its word, and keeps the owner's say as a confirmation (item 15), as F-CANOPY-056's and
    -057's ratings were put to the owner. And its finding 2 asked for the drive before the release; the pass owes it
    (item 28) rather than running it in this phase.""",
        """  - Both of Lane 12-R4B's MAJORs were taken as offered: of its finding 1's two fixes, the first, reading the
    manual at its word with the owner to confirm or downgrade (item 15); and its finding 2's drive, owed before the
    release (item 28). Round 4's record called them taken in another form until round 5 (Lane 12-R5A), which
    re-rated both findings (below).""",
    ),
    # Lane 12-R5B, finding 5: round 4's record pointed the Slow Updates at item 26; and the record's round 5.
    (
        LEDGER,
        """  training with a live metrics stream, whose appender also writes the store (not traced); and the manual's 5 s
  Slow Updates, which this phase did not measure (item 26).

### Matrix effect and counts""",
        """  training with a live metrics stream, whose appender also writes the store (not traced); and the manual's 5 s
  Slow Updates, which this phase did not measure (item 26, wrongly: item 26 sweeps open findings; from round 5,
  item 29's correction covers them).

- **Round 5**: two lanes on the frozen `7942895d`, briefed on round 4's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R5{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md`.
  - Lane 12-R5A replayed round 4's pass byte for byte, re-derived its figures, lines and counts with its own
    readers, rebuilt the 17 round-4 probes and ran each CodeQL-edited probe against its verbatim copy, with
    identical output, and read the metrics store's writers in canopy's source.
  - Lane 12-R5B was adversarial on the pass, replayed it too, and found the freshness contract the owner accepted
    with F-CANOPY-004, which no round of this phase's review had cited.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r5_{a,b}_*.py` (16 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 5`, and the 3 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r5`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R5A's two MINORs and four NITs change no count; Lane
  12-R5B's two MAJORs change two ratings and the counts, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 6.
- **What round 5 changed:**
  - F-CANOPY-069's and -070's ratings, now P2 under the freshness contract the owner accepted with F-CANOPY-004 on
    2026-08-26, whose steady-state polling row is "best-effort; no freshness guarantee" and which the ledger
    applied to refresh in rating F-CANOPY-053; P1 only if the owner's open re-evaluation of the contract (item 3)
    leaves idle pages, where both were measured, to canopy's manual. Rounds 3 and 4 rated them on the manual alone,
    round 4 calling that a reading with no ruling (Lane 12-R5B, finding 1). The counts move to 4 open P1 and 18
    open P2; with F-CANOPY-065 P2, 3 and 19; if item 3 leaves idle pages to the manual, 6 and 16, or 5 and 17 with
    F-CANOPY-065 P2;
  - F-CANOPY-070, rescoped to the contract: the manual gives steady-state polling surfaces fixed cadences the
    contract disclaims, and no canopy doc states the contract; the measured shortfall is the status bar's, on the
    trio's idle legs. Its training-metrics figures were request cycles, not store updates: the feeder wrote the
    store in 1 of 304 and 1 of 303 answers on the merge's trio leg, the demo legs' figures were the full view's,
    and the window view the manual's `:321` describes is fed by the stream during training, which nothing measured
    (Lanes 12-R5A, finding 1, and 12-R5B, finding 2). Item 29 owes the contract in the manual, which needs no
    measurement, in place of a correction written from figures; item 28 owes the stream-fed cadence;
  - the model-selection limit, scoped to a selection made while a metrics request is unacknowledged, the view
    empty until the bound only without a live metrics stream; with one, refilled from the stream with only the
    points after the selection, on either commit; and with nothing unacknowledged, about one round trip, as canopy
    says (Lanes 12-R5A, finding 2, and 12-R5B, finding 3), in the cost section, F-CANOPY-069, F-CANOPY-058's
    Status, the Summary, items 28 and 29, and the evidence README;
  - item 27 lists the model-selection drive and the correction it may owe as preconditions of the release, and
    what follows if the release is cut first (Lane 12-R5B, finding 6); and item 3 records the contract's open
    question about idle pages, which can move both ratings;
  - wording: F-CANOPY-069's route to P2 through the manual's correction, moot under the contract (Lane 12-R5B,
    finding 4); the Slow Updates' owner, item 29 rather than item 26 (Lanes 12-R5A, NIT 4, and 12-R5B, finding 5);
    "since Phase 6", gone with the sentence it was in, the ledger having measured the fast lane below 1 Hz since
    Phase 1 (Lanes 12-R5A, NIT 3, and 12-R5B, finding 1); F-CANOPY-070's pointers and its "not a regression"
    (Lanes 12-R5A, NIT 4, and 12-R5B, NIT 7); round 3's record, what Lane 12-R2A cited (Lanes 12-R5A, NIT 2, and
    12-R5B, NIT 8); and round 4's record, its "taken in another form" (Lane 12-R5A, NIT 1) and its Slow Updates
    pointer.
  - Taken in another form: Lane 12-R5B's finding 2 offered narrowing F-CANOPY-070 to the status bar or owing a
    measurement; the pass narrows the measured claim to the status bar, grounds the finding in the contract, which
    no measurement would change, and owes the measurement as a regime (item 28). Its finding 1 offered rating both
    P2 under the contract, or putting the idle-page question beside item 3; the pass does both.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round5_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** F-CANOPY-004's owner disposition and its contract table, its
  acceptance in Phase 2, its steady-state row applied to F-CANOPY-053 in Phase 7, and item 3, the owner's open
  re-evaluation of it (Phase 7 item 5; Phase 9 item 3); the census transcripts' answers that wrote the metrics
  store, by the outputs each carried (1 of 304, 1 of 303 and 3 of 381 on the merge; 1 of 263 and 0 of 356 on the
  parent); in canopy at `25c5c887`, the window view's REST skip while the stream is live
  (`dashboard_manager.py:8107-8108`), the stream's append and its drain on the fast tick (`:4943-4952`,
  `:4597-4610`), the full view's opt-out from the append and canopy's "non-real-time" (`:8035-8041`,
  `:8084-8085`), and the sliding window's 500 (`canopy_constants.py:526`); and that no canopy doc states the
  contract (`git grep` at `25c5c887`). In the ledger, Phase 1's measured 2.51 s fast tick.
- **Slips.** Neither lane exported `TMPDIR` in its read-only shells, which ran only git object reads, grep, sed and
  awk; both passed it to every script and subprocess. Lane 12-R5A also reports one failed canopy `rev-parse`.
- **What the evidence cannot support, added:** the window view's update cadence during training, which the stream
  feeds (item 28); and whether F-CANOPY-004's "during-run" row covers idle pages, the owner's (item 3).

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts. Lane 12-R5B, finding 1.
    (
        LEDGER,
        """  - **6 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CANOPY-070, F-CASCOR-001 and F-CASCOR-002.
    F-CANOPY-065 is P1 only if a shipped CHANGELOG or design-plan promise counts as documented. F-CANOPY-069 and
    -070 are P1 on canopy's manual read at its word, and P2 if the owner reads its update intervals as the
    Intervals' periods. With F-CANOPY-065 P2, 5 open P1 and 17 open P2; with F-CANOPY-069 and -070 P2, 4 and 18;
    with all three, 3 and 19.
  - **16 open P2.** F-CANOPY-069 was filed in round 1 of this phase's review as P2, rated conditionally in round 3
    (Lane 12-R3B) and P1 in round 4, when F-CANOPY-070 was filed (Lane 12-R4B).""",
        """  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 19 open P2.
  - **18 open P2**, F-CANOPY-069 and -070 the new ones, both P2 under F-CANOPY-004's freshness contract. If the
    owner's re-evaluation of the contract leaves idle pages to canopy's manual (item 3), both are P1: 6 open P1
    and 16 open P2, or 5 and 17 with F-CANOPY-065 P2. F-CANOPY-069 was filed in round 1 of this phase's review as
    P2, rated conditionally in round 3 and P1 in round 4, when F-CANOPY-070 was filed, and both P2 under the
    contract in round 5 (Lanes 12-R3B, 12-R4B and 12-R5B).""",
    ),
    # ---- Still owed. Lane 12-R5B, finding 1: item 3 now carries the ratings' question.
    (
        LEDGER,
        """  the drive came after the merge, on 2026-10-10, and item 25 is still owed (round 1, Lane 12-B2).
- **Item 5**, canopy#613's guard, is closed with item 0: the guard is gone.""",
        """  the drive came after the merge, on 2026-10-10, and item 25 is still owed (round 1, Lane 12-B2).
- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, which reads "during-run", covers idle pages, where F-CANOPY-069 and -070 were
  measured: if it leaves them to canopy's manual, both are P1 (6 open P1 and 16 open P2). The contract was to be
  stated in user-facing docs and is in none of canopy's, which F-CANOPY-070 records and item 29 owes (round 5,
  Lane 12-R5B).
- **Item 5**, canopy#613's guard, is closed with item 0: the guard is gone.""",
    ),
    (
        LEDGER,
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 add one that does: the ledger rates both P1 on canopy's
  manual read at its word, as it rated F-CANOPY-056 and -057, and the owner may confirm that or read the manual's
  update intervals as the Intervals' periods, which rates both P2 (their Rating; round 3, Lane 12-R3B; round 4,
  Lane 12-R4B).""",
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: they are rated under F-CANOPY-004's
  freshness contract, so item 3 is the question that can move them (their Rating; round 5, Lane 12-R5B).""",
    ),
    # Lane 12-R5B, finding 6: item 27 names the release's preconditions and a fallback.
    (
        LEDGER,
        """    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner questions are best
    answered before that release, which ships the cost.""",
        """    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner questions are best
    answered before that release, which ships the cost. Before it too: item 28's model-selection drive and, if it
    bears the source reading out, item 29's correction of canopy#731's account of that path, since the release's
    CHANGELOG carries the claim; if the release is cut first, the claim ships, and the correction is owed in the
    next release's CHANGELOG (round 5, Lane 12-R5B).""",
    ),
    # Lanes 12-R5A and 12-R5B: item 28's model-selection regime, scoped, and the stream-fed cadence.
    (
        LEDGER,
        """    12-R2B); a successful model selection made during a fetch or after a failure, on an idle or a training page (a
    same-backend selection is accepted during training, `main.py:4180-4183`), which by the source evicts any
    request in flight and drops the rebuilt feeder's initial call, so the lane waits out the bound with the Training
    Metrics view emptied, where canopy#731's comments and its unreleased CHANGELOG entry say that path costs at most
    one response (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; F-CANOPY-058's Status;
    round 3, Lane 12-R3A; round 4, Lane 12-R4B), to be driven before the release that ships canopy#731 (item 27),
    since that claim ships in it (round 4, Lane 12-R4B); a browser other than headless Chromium; and dash 4.4.1,
    which canopy's""",
        """    12-R2B); a successful model selection made while a metrics request is unacknowledged, on an idle or a training
    page (a same-backend selection is accepted during training, `main.py:4180-4183`), which by the source evicts
    any request in flight and drops the rebuilt feeder's initial call, so the lane waits out the bound, the Training
    Metrics view empty until then without a live metrics stream and, with one, refilled from the stream with only
    the points after the selection, on either commit, where canopy#731's comments and its unreleased CHANGELOG
    entry say that path costs at most one response (`dashboard_manager.py:494-498`, `:4895-4898`;
    `CHANGELOG.md:225-227`; F-CANOPY-058's Status; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and
    12-R5B), to be driven before the release that ships canopy#731 (item 27), since that claim ships in it (round
    4, Lane 12-R4B); the window view's update cadence during training, which the stream feeds and no Phase 12
    instrument read (F-CANOPY-070; round 5, Lanes 12-R5A and 12-R5B); a browser other than headless Chromium; and
    dash 4.4.1, which canopy's""",
    ),
    # Lanes 12-R5A (finding 1) and 12-R5B (findings 2, 3 and 5): item 29, the manual states the contract; the
    # model-selection correction, scoped.
    (
        LEDGER,
        """    The same correction is owed in canopy's manual, whose "Fast Updates (1 second): Status indicators, training
    metrics" and "Store updated every second" (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`, unchanged by
    canopy#731, and the same text in 0.8.1) describe a cadence neither commit applies on either page measured; that
    correction fixes F-CANOPY-070 and leaves F-CANOPY-069 P2 (round 3, Lane 12-R3B; owed outright from round 4,
    Lane 12-R4B). If item 28's drive bears out the source reading of a model selection, a correction is owed too in
    canopy#731's account of that path (`CHANGELOG.md:225-227`; `dashboard_manager.py:494-498`, `:4895-4898`): any
    successful selection takes it, and it costs the rest of the bound with an emptied Training Metrics view, not
    one response (round 4, Lane 12-R4B).""",
        """    A correction is owed in canopy's manual too: its "Update Intervals" and "Store updated every second"
    (`docs/USER_MANUAL.md:173-176`, `:321` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1) give
    steady-state polling surfaces fixed cadences, where F-CANOPY-004's contract, which the owner ruled must be
    stated in user-facing docs, gives them none; stating the contract there fixes F-CANOPY-070 and needs no
    measurement (round 3, Lane 12-R3B; owed outright from round 4, Lane 12-R4B; to the contract from round 5,
    Lanes 12-R5A and 12-R5B). If item 28's drive bears out the source reading of a model selection, a correction is
    owed too in canopy#731's account of that path (`CHANGELOG.md:225-227`; `dashboard_manager.py:494-498`,
    `:4895-4898`): a successful selection made while a metrics request is unacknowledged costs the rest of the
    bound, with the Training Metrics view empty until then on a page without a live metrics stream, not one
    response (rounds 4 and 5, Lanes 12-R4B and 12-R5B).""",
    ),
    # ---- The evidence README.
    (
        README,
        """  help, dash 4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update`, and leaves the
  Training Metrics view empty until the bound (by the source, not driven; round 1 of the ledger's review, Lane
  12-B2; round 3, Lane 12-R3A; round 4, Lane 12-R4B).""",
        """  help, dash 4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update`, and, on a page
  without a live metrics stream, leaves the Training Metrics view empty until the bound (by the source, not
  driven; round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B and
  12-R5A).""",
    ),
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 on canopy's manual read at its word, which the owner
  may rate P2), and the manual's 1 s update cadence, which no leg here delivered, as F-CANOPY-070 (OPEN, rated
  likewise).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 under F-CANOPY-004's freshness contract), and the
  manual's fixed update cadences, which that contract disclaims, as F-CANOPY-070 (OPEN, P2; the status bar applied
  about every 4.8 s on the merge's trio leg and never on the parent's).""",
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
