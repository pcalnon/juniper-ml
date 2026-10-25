#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-25
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 2's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``486e05ba``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 2's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round2.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the relocator's re-run (151 rows), the
G5 rewrite's re-application (70 of 70 reversing to the archived blobs, every string constant value-equal), canopy's
``pyproject.toml`` between ``25c5c887`` and ``bd001153``, ``src/main.py:3960`` at ``afed03f0``, the ledger's Phase 13 and
Phase 12 texts, and ``git branch --contains`` for the freeze commits. The tools' own changes (the relocator, the
rewrite, the archiver and the CodeQL fixer) and their regenerated outputs are not part of this pass. Run from the
juniper-ml worktree root on a tree whose seven files equal ``486e05ba``'s:

    python3 util/ad-hoc/2026-10-25_phase16_ledger_round2_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_INDEX = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md"
EV_README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
PORT_README = "reports/e2e-canopy-2026-09-02/phase16-port/README.md"

SUBS = [
    # ==== Summary. Lane 16P-R2A NIT 2, Lane 16P-R2B NIT 5: pyproject's change.
    (
        LEDGER,
        """  `juniper_canopy/__init__.py` holds a third. `pyproject.toml` (its version and dependency floors),""",
        """  `juniper_canopy/__init__.py` holds a third. `pyproject.toml` (its version, two floors and a ceiling),""",
    ),
    # ==== Who, and from what. Lane 16P-R2A MINOR 2: --reverse prints the archived text.
    (
        LEDGER,
        """  pre-commit and CI since 2026-10-20) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, whose
  `--reverse` prints each probe as the lane ran it (Instruments).""",
        """  pre-commit and CI since 2026-10-20) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, whose
  `--reverse` prints each probe as archived on 2026-10-10 (Instruments).""",
    ),
    # Lane 16P-R2A MAJORs 1 and 2, MINOR 4: the relocator's tallies, its hidden references, the NOFILE definition.
    (
        LEDGER,
        """    - The relocator emits 133 rows for canopy line references: 41 MOVED, 60 UNCHANGED, 20 SKIPPED (read at another
      revision, or the renderer's) and 12 NOFILE (a bare reference whose paragraph names no file before it); 15 more
      rows are the legs' and the trio's ports. Its first version wrote no row for a NOFILE reference (round 1, Lane
      16P-A).
    - Its file attribution is heuristic, so the rows were read by hand. By that reading the 133 are 99 at the merge
      (37 moved, 62 unchanged), 19 read at another commit or tag, and 15 in the renderer (round 1, Lane 16P-A), and
      none lies in a changed hunk.""",
        """    - The relocator emits 136 rows for canopy line references: 43 MOVED, 61 UNCHANGED, 20 SKIPPED (read at another
      revision, or the renderer's) and 12 NOFILE (a bare reference with no `file:line` reference before it in its
      paragraph); 15 more rows are the legs' and the trio's ports. Its first version wrote no row for a NOFILE
      reference (round 1, Lane 16P-A), and its second none for three references a double-backticked span hid (round
      2, Lane 16P-R2A); it was re-run each time.
    - Its file attribution is heuristic, so the rows were read by hand. By that reading the 136 are 101 at the merge
      (39 moved, 62 unchanged), 20 read at another commit or tag (among them F-CANOPY-067's `canopy_constants.py:476-491`,
      a Phase 10 citation made before canopy#731), and 15 in the renderer (rounds 1 and 2, Lanes 16P-A and 16P-R2A),
      and none lies in a changed hunk.""",
    ),
    # ==== The live checks. Lane 16P-R2A MINOR 5: the load range belongs to the merge's checks.
    (
        LEDGER,
        """review added ran at 08:32–09:04 (below). Each run's `uptime` was read before
and after it, and those 1-minute load averages ranged 2.1–5.6.""",
        """review added ran at 08:32–09:04 (below). Each run's `uptime` was read before
and after it; for the merge's checks those 1-minute load averages ranged 2.1–5.6, and the review's parent census
read 6.61 after (below).""",
    ),
    # ==== F-CANOPY-070. Lane 16P-R2B MINOR 9: the early clock is deduced, and only for the gaps under 30 s.
    (
        LEDGER,
        """    fixes replaced lanes that applied nothing on the pages they were measured on. Phase 12's "recovered from a network
    failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, the watchdog's clock having started
    before the failure (The cost).""",
        """    fixes replaced lanes that applied nothing on the pages they were measured on. Phase 12's "recovered from a network
    failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, each gap ending at a watchdog fire; the
    two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost).""",
    ),
    # Lane 16P-R2B MINOR 2: O18 holds F-CANOPY-019's question too.
    (
        LEDGER,
        """  - **The timing.** The 10-10 review wanted these answered before the release that shipped canopy#731. canopy 0.9.0
    shipped it on 2026-10-17 without them, so they now decide what the next release carries.""",
        """  - **The timing.** The 10-10 review wanted these answered before the release that shipped canopy#731. canopy 0.9.0
    shipped it on 2026-10-17 without them, so they now decide what the next release carries.
  - **Also in O18**, apart from this finding: F-CANOPY-019's disposition (item 37).""",
    ),
    # ==== What this phase adds. Lane 16P-R2B MINOR 9.
    (
        LEDGER,
        """- **The cost** (Summary), recorded beside the fix and not filed, is filed as F-CANOPY-070 on its measurement. Its
  "recovered from a network failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, the watchdog's
  clock having started before the failure (The cost).""",
        """- **The cost** (Summary), recorded beside the fix and not filed, is filed as F-CANOPY-070 on its measurement. Its
  "recovered from a network failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, each gap ending
  at a watchdog fire; the two under 30 s fit a clock started before the failure (deduced, not recorded; The cost).""",
    ),
    # ==== Instruments. Lanes 16P-R2A MAJOR 1, MINORs 1 to 3 and 4: the tools as round 2 left them.
    (
        LEDGER,
        """    hunk arithmetic and one for its scan. Round 1 (Lane 16P-A) found the scan writing no row for a bare reference
    whose paragraph names no file; such a row now reads NOFILE, and a bare service port PORT. Its output and the
    zero-context diff it read are in `reports/e2e-canopy-2026-09-02/phase16-port/`.""",
        """    hunk arithmetic and one for its scan. Round 1 (Lane 16P-A) found the scan writing no row for a bare reference
    with no `file:line` reference before it in its paragraph; such a row now reads NOFILE, and a bare service port
    PORT. Round 2 (Lane 16P-R2A) found a double-backticked span shifting the scan's span pairing and hiding three
    references; the scan now reads it as a single span, and the scan case tests it. Its output and the zero-context
    diff it read are in `reports/e2e-canopy-2026-09-02/phase16-port/`.""",
    ),
    (
        LEDGER,
        """    `util/home_path_literal_check.py`). On this host every rewritten constant keeps its value, and `--reverse` prints
    a probe as the lane ran it; `--self-test` checks both forms, the added import, a refusal and the round trip.""",
        """    `util/home_path_literal_check.py`). Its first version wrote `str(Path.home() / "REST")`, which drops a trailing
    `/`, and so changed two constants, `OLD_T` and `NEW_T` in `2026-10-10_phase12_r8_a_pair_r7.py` (round 2, Lane
    16P-R2A). Every probe was reversed to its archived text, checked against its blob at round 1's freeze `3050eaec`,
    and rewritten again as `str(Path.home()) + "/REST"`, so on this host every rewritten string has its original value
    exactly. Each rewritten probe carries one marker line saying so, above its 2026-10-10 header, which still reads
    "unmodified" (53) or "modified 2026-10-10 only for CodeQL" (17). `--reverse` prints a probe as archived on
    2026-10-10, that day's CodeQL edits included for those 17 (recorded in
    `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py`). `--self-test` checks both forms, a trailing `/`, the
    marker and import lines, a refusal and the round trip.""",
    ),
    (
        LEDGER,
        """    `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`, which fixes the CodeQL alerts the prescreen predicts on
    them by rule (an `open()` closed through a `with` helper, an unused import dropped, an unread global renamed),
    refusing to write unless every touched file compiles and the prescreen is then silent.""",
        """    `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`, which fixes the CodeQL alerts the prescreen predicts on
    them by rule (an `open()` closed through a `with` helper, an unused import dropped, an unread global or local
    renamed), refusing to write unless every touched file compiles and the prescreen is then silent. Its first version
    turned any `open()` it did not recognise into a list of lines unchecked; it now refuses an `open()` that is not
    read, written, json-loaded or iterated, and its header line names each dropped import and renamed name (round 2,
    Lane 16P-R2A). Round 1's probes were archived again from the lanes' scratch and fixed again by this version, and
    round 2's needed its new unused-local rule. The archiver gained `--exclude`, for a lane's reconstructions of other files and its extractions
    of commits no blob listing covers.""",
    ),
    # ==== What this phase cannot support. Lane 16P-R2B MINOR 12, Lane 16P-R2A NIT 9.
    (
        LEDGER,
        """- **The first applied answer after a failure.** The failures were routed in the browser, and no leg was stopped. The
  route adds 12–686 ms to each request it holds, and the answer is bracketed between the stale re-issue (30.1–37.1 s)
  and the next tick (34.9–42.0 s), not measured.""",
        """- **The first applied answer after a failure.** The failures were routed in the browser, and no leg was stopped. In
  a re-run by the 10-10 review the route held each request 12–686 ms, and a failure reached the page 0.7–2.1 s after
  the route acted. The answer is bracketed between the stale re-issue (30.1–37.1 s) and the next tick (34.9–42.0 s),
  not measured.
- **When the parent's watchdog clock started.** No transcript records one (Instruments). The early clock behind the
  7.1 s and 22.8 s gaps, and each fire's attribution to F-CANOPY-068's predicate, are deduced from the 30 s threshold.
- **The order of rules and runs.** Each verdict rule and prediction preceded its run on that session's record alone:
  one commit holds them all, and census run 1's prediction was written 17 minutes in.
- **A live stream on the checked pages.** `metrics_live` was read on fresh pages (07:11–07:12), not on the census,
  cadence or allow-arm pages.
- **Another renderer's source.** F-CANOPY-073's mechanism, and F-CANOPY-070's model-selection case, rest on dash
  4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`. The renderer of dash 4.4.1, which canopy's lock ships, was not
  read.""",
    ),
    # ==== Consensus record. Lane 16P-R2B MINOR 10: the unresolved dissent; round 2's record.
    (
        LEDGER,
        """    - Not taken: Lane 16P-C's option (a), baselining the 70 probes (Instruments), and Lane 16P-B's alternative readings
      of the ratings, which its own analysis leaves as written.
  - **Round 1 changed owed actions** (the handoff chain, item 37, items 27–29 and 35–36), so §4 of the consensus
    procedure requires round 2.""",
        """    - Not taken: Lane 16P-C's option (a), baselining the 70 probes (Instruments), and Lane 16P-B's alternative readings
      of the ratings, which its own analysis leaves as written.
  - **Round 1 changed owed actions** (the handoff chain, item 37, items 27–29 and 35–36), so §4 of the consensus
    procedure requires round 2.
- **Round 2** (2026-10-25): two lanes on the frozen local commit `486e05ba`, briefed on round 1's pass and additions
  only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR2_common_brief.md` and `lane16PR2{A,B}_phase16_port_brief.md`).
  The reports, verbatim, are in `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round2.md`.
  - **Lane 16P-R2A** (replay and re-derivation of round 1's pass): SOUND-WITH-FIXES, two MAJORs (the relocator's
    tallies) and six MINORs. The pass replays byte for byte, and every other figure it adds re-derives.
  - **Lane 16P-R2B** (adversarial on round 1's changes, the handoff chain and the landing): SOUND-WITH-FIXES, one MAJOR
    and thirteen MINORs. Round 1 was answered in substance, and the handoff chain's phase, next item and current
    handoff agree across its six files.
  - Their own probes are archived as `util/ad-hoc/2026-10-24_phase16_r2_{a,b}_*.py` (51 files: 38 and 13), and the 18
    CodeQL alerts the prescreen predicted on them are fixed by the fixer's `--round r2`.
  - **What round 2 changed** (`util/ad-hoc/2026-10-25_phase16_ledger_round2_corrections.py`, with the tools' own
    changes outside it; each re-derived by the orchestrator before it was applied):
    - item 29 and the handoff's cleanup now keep the local branch `docs/canopy-e2e-phase16`, the only ref holding this
      phase's freeze commits, which the cleanup procedure's Step 10 would have deleted (Lane 16P-R2B's MAJOR);
    - the relocator's hidden references and the tallies, 136 rows and 101 / 39 / 62 / 20 / 15 by hand (Lane 16P-R2A's
      MAJORs);
    - the G5 rewrite's trailing `/`, the probes' marker line, and the CodeQL fixer's refusals (Lane 16P-R2A);
    - O18's scope, the RENUMBERED note, the parent's goal statement, the INDEX's next items and item 28's wheel
      (Lane 16P-R2B);
    - "What this phase cannot support", the watchdog's deduced clock, and an unresolved-dissent line (Lane 16P-R2B);
    - the new handoff's order, triage, cleanup, file list and traps (Lane 16P-R2B); and wording (both lanes).
  - **Unresolved dissent.** None among this phase's lanes on a count, rating or disposition. The standing F-CANOPY-067
    dissent (Phase 13, Lane 13-B: P1 on source, by F-CANOPY-056's precedent) reaches the three findings this phase
    rates P2 pending a drive, as F-CANOPY-067 was rated (F-CANOPY-070, -072 and -073). By it F-CANOPY-070 and -073 are
    P1 now, giving 7 open P1 and 12 open P2 (round 1, Lane 16P-B); with Phase 13's reach rule read literally,
    F-CANOPY-071 too, giving 8 and 11.
  - **Round 2 changed an owed action** (item 29's cleanup) and two tallies, so §4 of the consensus procedure requires
    round 3.""",
    ),
    # ==== Still owed. Lane 16P-R2B MINOR 2: item 3's O18 line.
    (
        LEDGER,
        """    36). O18, added to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with
    F-CANOPY-070's ACCEPT.""",
        """    36). O18, added to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with
    F-CANOPY-070's ACCEPT, and F-CANOPY-019's disposition (item 37).""",
    ),
    # Lane 16P-R2B NIT 7: the status-bar census's window.
    (
        LEDGER,
        """  - **The census half is done.** The 2026-10-10 runs on the merge ran the F-058 census twice and the status-bar census
    once, on canopy 0.9.0's source.""",
        """  - **The census half is done.** The 2026-10-10 runs on the merge ran the F-058 census twice and the status-bar census
    once, on canopy 0.9.0's source. The status-bar census used a 150 s window where item 28 asked for 60 s, so that a
    self-clocked lane could reach the rule's floor of 10 responses.""",
    ),
    # Lane 16P-R2B MINOR 8: the trio and the wheel.
    (
        LEDGER,
        """    failure of every request tests and a routed one does not, with the first applied answer timed. Item 28's venue,
    "any leg serving the merged tree", is met; a run on the trio's canopy once restarted on 0.9.0 (O13), or under dash
    4.4.1, adds a renderer, which item 35 owes.""",
        """    failure of every request tests and a routed one does not, with the first applied answer timed. Item 28's venue,
    "any leg serving the merged tree", is met, so its other venue, the trio's canopy once restarted on 0.9.0 (O13), is
    no longer owed by it. A run under dash 4.4.1 adds a renderer, and a run of the 0.9.0 wheel itself an install; item
    35 owes both.""",
    ),
    # Lane 16P-R2B MAJOR 1: keep the local branch that holds this phase's freezes.
    (
        LEDGER,
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, keeping the local provenance
    branch;""",
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone:
    keep the local provenance branch, and the local branch `docs/canopy-e2e-phase16`, the only ref holding this
    phase's freeze commits (`3050eaec`, `486e05ba` and each later round's), which its Consensus record cites and its
    passes replay from. Their removal waits on O2, as the parent's § Context A6 holds Phase 9's freezes;""",
    ),
    # Lane 16P-R2B NIT 4: the floor parenthetical covers the merge and 0.9.0 too.
    (
        LEDGER,
        """    asked: the merge and its parent, or `main` and a pre-#731 tree, every leg on dash 4.x (a pre-#731 tree's floor,
    `dash>=3.0.0`, admits dash 3.x, under which canopy is inert: F-CANOPY-069).""",
        """    asked: the merge and its parent, or `main` and a pre-#731 tree, every leg on dash 4.x (the floor of any tree
    before canopy#760, the merge and 0.9.0 included, is `dash>=3.0.0`, which admits dash 3.x, under which canopy is
    inert: F-CANOPY-069).""",
    ),
    # Lane 16P-R2B MINOR 8: the wheel is owed here.
    (
        LEDGER,
        """    - **dash 4.4.1**, which canopy's lock ships. Every page in this arc's pacer checks ran 4.2.0.""",
        """    - **dash 4.4.1**, which canopy's lock ships. Every page in this arc's pacer checks ran 4.2.0.
    - **The 0.9.0 wheel itself**, installed with its lock on a demo leg: a wheel can differ from its tree
      (canopy#631), and no check has run one.""",
    ),
    # Lane 16P-R2A NIT 1: the manual's :1449 reads differently.
    (
        LEDGER,
        """        latency" (`:39`, `:1449`; `docs/demo/DEMO_MODE_QUICK_START.md:59`) claims give fixed cadences and latencies.""",
        """        latency" (`:39`; `docs/demo/DEMO_MODE_QUICK_START.md:59`) and "<100ms for metric updates" (`:1449`) claims
        give fixed cadences and latencies.""",
    ),
    # Lane 16P-R2B NITs 2 and 3: item 37's baseline, and what an acceptance re-opens.
    (
        LEDGER,
        """      Confirm re-stages nothing (`:6864`) and the restart starts the staged dataset (`:6881-6882`). A fix must take
      that baseline from what an untouched Confirm would apply; an owner ruling that accepts this finding withdraws
      point 4's stated reason, so both go to the owner together (O18).""",
        """      Confirm re-stages nothing (`:6864`) and the restart starts the staged dataset (`:6881-6882`; `src/main.py:3960`,
      "Start consumes the staged dataset"). A fix must take that baseline from the staged dataset, which an untouched
      Confirm restarts; it leaves point 4's ruling standing. An owner ruling that accepts this finding withdraws point
      4's stated reason, and re-opens point 4's own question, "does model-primary-by-clearing bind this site too?",
      since the swap would then show a value an untouched Confirm does not apply. So both go to the owner together
      (O18).""",
    ),
    # ==== The new handoff. Lane 16P-R2B MINOR 5: item 35's order.
    (
        H_1025,
        """3. Run item 35's drives on legs here, in its order. The first are F-CANOPY-073's and F-CANOPY-070's harms, and the
   measure and threshold of each must be fixed before the run.""",
        """3. Run item 35's drives on legs here, F-CANOPY-073's and F-CANOPY-070's harms first (F-CANOPY-070's "What is owed"
   puts the bar harm before item 36's manual correction), then the rest of item 35's list. Fix each drive's measure
   and threshold before its run.""",
    ),
    # Lane 16P-R2B MAJOR 1: keep the branch.
    (
        H_1025,
        """   - **This worktree,** after the merge.""",
        """   - **This worktree,** after the merge, with `git worktree remove` alone. Keep its branch `docs/canopy-e2e-phase16`:
     its local freeze commits (`3050eaec`, `486e05ba` and each later round's) are on no remote, Phase 16's Consensus
     record cites them, and each round's pass replays from them. Do not run the procedure's Step 10 or
     `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2, as the
     parent's § Context A6 holds Phase 9's freezes.""",
    ),
    # Lane 16P-R2B NIT 4: the comparison pairs.
    (
        H_1025,
        """   - **The two commits.** For a comparison, use a pre-#731 tree as well, on dash 4.x: its floor admits dash 3.x, which
     is inert (F-CANOPY-069).""",
        """   - **The two commits.** For a comparison, use the merge and its parent (the four 2026-10-10 legs), or `main` and a
     pre-#731 tree, every leg on dash 4.x: any tree before canopy#760 has a floor that admits dash 3.x, which is inert
     (F-CANOPY-069).""",
    ),
    # Lane 16P-R2B MINOR 2: O18's three questions.
    (
        H_1025,
        """   - F-CANOPY-070: ACCEPT, or a faster recovery.""",
        """   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery.""",
    ),
    # Lane 16P-R2B NIT 6: the guard's refusals vary.
    (
        H_1025,
        """- **The shell guard in a worktree-isolated session.** It refuses compound git commands, git inside `python -c` or""",
        """- **The shell guard in a worktree-isolated session.** Its judgement varies by form: it has refused some compound git
  commands (others ran), git inside `python -c` or""",
    ),
    # Lane 16P-R2B MINOR 14: finding ids too.
    (
        H_1025,
        """- **Two Lane A chains.** Agree phase numbers and item numbers before filing; Phase 12's collision happened because two
  hosts each wrote one.""",
        """- **Two Lane A chains.** Agree phase numbers, item numbers and finding ids before filing (turing files from
  F-CANOPY-074); Phase 12's collision happened because two hosts each wrote one, and F-CANOPY-069 collided the same
  way.""",
    ),
    # Lane 16P-R2B MINOR 4: the triage after Phase 17.
    (
        H_1025,
        """python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7    # 86 / 64 / 1 / 2 / 19; open P1 5; open P2 14""",
        """python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7    # 86 / 64 / 1 / 2 / 19, open P1 5, open P2 14; after Phase 17 records item 20, 86 / 65 / 1 / 2 / 18, open P1 4, open P2 14""",
    ),
    # Lane 16P-R2B NIT 1, Lane 16P-R2A NIT 11: true at landing, not at the freeze.
    (
        H_1025,
        """  for each round, never pushed. It was landed through the API as GitHub-signed commits on a branch of the same name
  created at `main`'s sha.""",
        """  for each round, never pushed. At landing it is pushed through the API as GitHub-signed commits to a remote branch
  of the same name created at its base, `f694a450`, and the PR is then brought up to date with `main` server-side.""",
    ),
    (
        H_1025,
        """    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landed;""",
        """    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landing with this PR;""",
    ),
    # Lane 16P-R2B MINOR 13, Lane 16P-R2A NIT 11: the file list.
    (
        H_1025,
        """  - drafts: the 2026-10-10 briefs and PR body draft (bannered), plus `lane16P*_…` briefs;""",
        """  - drafts: the 2026-10-10 briefs (25, unchanged), the PR body draft (bannered), and the `lane16P*_…` briefs;""",
    ),
    (
        H_1025,
        """  - the 2026-10-10 instruments, passes and probes (70 probes rewritten for G5);""",
        """  - the 2026-10-10 instruments and run wrappers (13), passes (10), lane probes (182, 70 rewritten for G5) and review
    tools (4: the probe archiver, its CodeQL fixer, round 1's claim checks and the push-order known answers);""",
    ),
    (
        H_1025,
        """- **Outside the repo,** in auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` and its `MEMORY.md` line.""",
        """- **Outside the repo,** in auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` and its `MEMORY.md` line,
  updated after round 2's freeze and again at landing.""",
    ),
    # ==== The 2026-10-21 handoff. Lane 16P-R2B MINORs 3 and 11.
    (
        H_1021,
        """> merge (the owner's ruling, 2026-10-23; `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`). Read "Phase 16" below as **Phase 17**. After Phase 16 the
> triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14), and item 20 recorded FIXED makes it 86 / 65 / 1 / 2 / 18
> (open P1 4). The owner batch gains O18. Phase 16 adds items 35 to 37, so a new item here is numbered from 38.""",
        """> merge (the owner's ruling, 2026-10-23; `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`). Read "Phase 16" below, and `phase16` in step 2's pass name, as **Phase 17**, except in the
> triage figures. Below, "80 / 63 / 1 / 2 / 14 until Phase 16" and "80 / 64 / 1 / 2 / 13 with 3 open P1" are
> pre-Phase-16; these replace them: after Phase 16 the triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14), and
> item 20 recorded FIXED makes it 86 / 65 / 1 / 2 / 18 (open P1 4, the fourth being F-CANOPY-019). The owner batch
> gains O18. Phase 16 adds items 35 to 37, so a new item here is numbered from 38. Phase 13 states no rule that files
> a finding only if it ships unfixed (Phase 16, F-CANOPY-071, "Phase 13's reading"); record item 34 on Phase 15's own
> condition, "If it ships unfixed, file it". canopy#761's sentence never shipped.""",
    ),
    # ==== The parent. Lane 16P-R2B MINOR 6; Lane 16P-R2A NIT 7: O18's order.
    (
        H_PARENT,
        """put ONE owner message containing every owner-gated item below (O1–O17).""",
        """put ONE owner message containing every owner-gated item below (O1–O18).""",
    ),
    (
        H_PARENT,
        """move it one either way). O18 (added 2026-10-23, ledger Phase 16) asks about F-CANOPY-070, the failure hold canopy
0.9.0 shipped: ACCEPT it as the design's price (the entry then reads ACCEPTED), or ask canopy for a faster recovery
from a failed request; and, through item 3, whether F-CANOPY-004's during-run steady-state row reaches idle pages, or
a lag carried past a run's end (either makes its bar harm P2).""",
        """move it one either way). O18 (added 2026-10-23, ledger Phase 16) asks about F-CANOPY-070, the failure hold canopy
0.9.0 shipped: first, through item 3, whether F-CANOPY-004's during-run steady-state row reaches idle pages, or a lag
carried past a run's end (either makes its bar harm P2); then whether to ACCEPT it as the design's price (the entry
then reads ACCEPTED), or ask canopy for a faster recovery from a failed request.""",
    ),
    # ==== The INDEX. Lane 16P-R2B MINOR 7.
    (
        H_INDEX,
        """25 and 28 (the trio), 29 (the Linux host), 26's second step (O17)""",
        """25 and 28 (the trio), 29 (the Linux host), 35 to 37 (the Linux host: the pacer's drives, canopy's text, F-CANOPY-019 with the owner), 26's second step (O17)""",
    ),
    # ==== The evidence README. Lane 16P-R2A NIT 8: its body uses no item numbers.
    (
        EV_README,
        """> to -073 there (that ledger's F-CANOPY-069 is a different finding), and its items 27, 28 and 29 are done (canopy
> 0.9.0), item 35 and item 36. Phase 16's "The local names, mapped" has the table.""",
        """> to -073 there (that ledger's F-CANOPY-069 is a different finding). Phase 16's "The local names, mapped" has the
> table.""",
    ),
    # ==== The port README. Lane 16P-R2A MAJOR 1, MINORs 4 and 6, NIT 6.
    (
        PORT_README,
        """| `relocation_25c5c887_to_afed03f0.jsonl` | One line per canopy line reference in the port source: its old range, its status (MOVED, UNCHANGED, SKIPPED, NOFILE, or PORT for a bare service port) and its range at `afed03f0`. The tally is 41 MOVED, 60 UNCHANGED, 20 SKIPPED, 12 NOFILE and 15 PORT, and 0 TOUCHED. The first version wrote no row for a NOFILE reference (round 1, Lane 16P-A) and was re-run. |""",
        """| `relocation_25c5c887_to_afed03f0.jsonl` | One line per canopy line reference or bare service port in the port source: its old range, its status (MOVED, UNCHANGED, SKIPPED, NOFILE, or PORT) and its range at `afed03f0`. The tally is 43 MOVED, 61 UNCHANGED, 20 SKIPPED, 12 NOFILE and 15 PORT, and 0 TOUCHED. The first version wrote no row for a NOFILE reference (round 1, Lane 16P-A), and the second none for three references a double-backticked span hid (round 2, Lane 16P-R2A); it was re-run each time. |""",
    ),
    (
        PORT_README,
        """- **Heuristic file attribution.** A bare `:N` reference inherits the last file named in its paragraph. That works
  for most of the text, but it is not a parser of the prose.""",
        """- **Heuristic file attribution.** A bare `:N` reference inherits the last file named in a `file:line` reference in
  its paragraph. That works for most of the text, but it is not a parser of the prose.""",
    ),
    (
        PORT_README,
        """  - one row whose `rev` reads `:966`, the qualifier pattern having read "called at `:966`" as a revision.
- **NOFILE rows** (12) are bare references whose paragraph names no file before them.""",
        """  - one row whose `rev` reads `:966`, the qualifier pattern having read "called at `:966`" as a revision;
  - three NOFILE rows whose `rev` reads `25c5c887` for lines read at `4f69524b` (`:4762`) or in 0.8.1's manual
    (`:171-172`, `:276`), placed correctly in the NOFILE bullet below (round 2, Lane 16P-R2A).
- **NOFILE rows** (12) are bare references with no `file:line` reference before them in their paragraph.""",
    ),
    (
        PORT_README,
        """- **A file the diff does not name** is unchanged between the two commits, so its references read UNCHANGED.""",
        """- **A file the diff does not name** is unchanged between the two commits within the diff's scope (`src`, `docs`,
  `CHANGELOG.md`), so its references read UNCHANGED.
- **Three references the second version missed**, in one paragraph after a double-backticked span, now have rows:
  `test_poll_gating.py:228-230` (unchanged), `dashboard_manager.py:2645` (now `:2647`) and `CHANGELOG.md:244-252` (now
  `:333-341`), all lines of the merge and none cited by Phase 16.""",
    ),
    (
        PORT_README,
        """- **canopy's CHANGELOG**, at `afed03f0`: the `[0.9.0]` heading (`:90`), canopy#731's account of the model-switch path
  (`:314-316`), and the full-history expectation (`:332`).""",
        """- **canopy's CHANGELOG**, at `afed03f0`: the `[0.9.0]` heading (`:90`), canopy#731's account of the model-switch path
  (`:314-316`), and the full-history expectation (`:332`).
- **Read in round 1's pass**: the manual's `:235` at `afed03f0`; the dialog's swap, baseline and Confirm
  (`dashboard_manager.py:6639-6643`, `:6864`, `:6881-6882` at `afed03f0`) and `src/main.py:3960`; the manual's
  cadence, dot and latency sentences at `v0.5.0` to `v0.9.0`; the lock between the merge and `v0.9.0`; and
  canopy#514's containing tags.""",
    ),
    (
        PORT_README,
        """- **The merge against `v0.9.0`** (`bd001153`): `src/` differs in two version strings, and `pyproject.toml` and
  `conf/requirements_ci.txt` differ in pins.""",
        """- **The merge against `v0.9.0`** (`bd001153`): `src/` differs in two version strings, and `juniper_canopy/__init__.py`
  holds a third; `pyproject.toml` differs in its version, two floors and a ceiling, `conf/requirements_ci.txt` in test
  tooling, and `requirements.lock` in 12 server-side pins, dash staying at 4.4.1.""",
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
    per = {}
    for path, _o, _n in SUBS:
        per[path] = per.get(path, 0) + 1
    if args.check:
        print(f"all {len(SUBS)} substitutions match once, in order: " + ", ".join(f"{p} {n}" for p, n in per.items()))
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
