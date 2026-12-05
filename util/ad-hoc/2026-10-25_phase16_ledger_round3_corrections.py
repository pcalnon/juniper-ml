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
"""Round 3's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``5b6fdb57``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. A glob substitution applies one such string to every file its glob
matches, each of which must hold it exactly once. The lane that raised each change is named beside it (round 3's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round3.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the parent's § Context A6 table and O2,
the provenance branch's 13 local commits, Phase 15's cited freezes, the cleanup procedure's Steps 2 and 10, the cost's
fire timings, the legs' environment and cascor wiring, the evidence README's hand readings, Lane 16P-B's round-1
table, the rewrite's 74 / 3 forms and 48 imports, round 2's archive counts by a dry re-run, and round 1's p02 import
line from the lane's scratch. The tools' own changes (the CodeQL fixer, the rewrite's and the relocator's
docstrings), round 3's archived probes and ``reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`` are
not part of this pass. Run from the juniper-ml worktree root on a tree whose files equal ``5b6fdb57``'s:

    python3 util/ad-hoc/2026-10-25_phase16_ledger_round3_corrections.py [--check]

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
PORT_README = "reports/e2e-canopy-2026-09-02/phase16-port/README.md"
P02 = "util/ad-hoc/2026-10-24_phase16_r1_a_probes_p02_port_source_check.py"

SUBS = [
    # ==== Who, and from what. Lane 16P-R3B NIT 11: the rewrite's other two changes.
    (
        LEDGER,
        """  pre-commit and CI since 2026-10-20) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, whose
  `--reverse` prints each probe as archived on 2026-10-10 (Instruments).""",
        """  pre-commit and CI since 2026-10-20) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. It also adds
  a marker line to each of the 70 and `from pathlib import Path` to 48 of them, and its `--reverse` prints each probe
  as archived on 2026-10-10 (Instruments).""",
    ),
    # Lane 16P-R3B MAJOR 1: A6, the table O2 is asked from, now lists the refs.
    (
        LEDGER,
        """  `provenance/canopy-e2e-phase12-local-2026-10-10` keeps them reachable; the records cite them, and nothing pushes
  them (O2's provenance question stands). The passes replay against those freezes, not against `main`.""",
        """  `provenance/canopy-e2e-phase12-local-2026-10-10` keeps them reachable; the records cite them, and nothing pushes
  them. The parent's § Context A6, the table O2's provenance question is asked from, lists that branch and this
  phase's own (round 3, Lane 16P-R3B). The passes replay against those freezes, not against `main`.""",
    ),
    # Lane 16P-R3B NIT 8: the first version missed the three references too.
    (
        LEDGER,
        """      reference (round 1, Lane 16P-A), and its second none for three references a double-backticked span hid (round
      2, Lane 16P-R2A); it was re-run each time.""",
        """      reference (round 1, Lane 16P-A), and neither its first nor its second wrote one for three references a
      double-backticked span hid (round 2, Lane 16P-R2A); it was re-run each time.""",
    ),
    # Lane 16P-R3A NIT 8: re-flow.
    (
        LEDGER,
        """      (39 moved, 62 unchanged), 20 read at another commit or tag (among them F-CANOPY-067's `canopy_constants.py:476-491`,
      a Phase 10 citation made before canopy#731), and 15 in the renderer (rounds 1 and 2, Lanes 16P-A and 16P-R2A),
      and none lies in a changed hunk.""",
        """      (39 moved, 62 unchanged), 20 read at another commit or tag (among them F-CANOPY-067's
      `canopy_constants.py:476-491`, a Phase 10 citation made before canopy#731), and 15 in the renderer (rounds 1 and
      2, Lanes 16P-A and 16P-R2A), and none lies in a changed hunk.""",
    ),
    # ==== The live checks. Lane 16P-R3B NIT 1: the hand readings during census run 1.
    (
        LEDGER,
        """read 6.61 after (below). A virus scan (`clamscan`) ran throughout, beside""",
        """read 6.61 after (below). Two readings taken by hand during census run 1, at about 06:12 while the demo legs trained,
were 6.14 and 6.45 (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`). A virus scan (`clamscan`) ran
throughout, beside""",
    ),
    # ==== F-CANOPY-070. Lanes 16P-R3A MINOR 2 and 16P-R3B MINOR 2: a gap ends at the next request, and run 1's fire
    # went unrecorded.
    (
        LEDGER,
        """    failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, each gap ending at a watchdog fire; the
    two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The cost).""",
        """    failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent: run 2's three gaps (22.8, 37.5 and
    40.5 s) each ended 2.3–2.4 s after a recorded watchdog fire, and run 1's 7.1 s, whose fire went unrecorded, fits
    one; the two under 30 s (7.1 s and 22.8 s) fit a clock started before the failure (deduced, not recorded; The
    cost).""",
    ),
    (
        LEDGER,
        """  "recovered from a network failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, each gap ending
  at a watchdog fire; the two under 30 s fit a clock started before the failure (deduced, not recorded; The cost).""",
        """  "recovered from a network failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, run 2's three
  gaps each ending 2.3–2.4 s after a recorded watchdog fire (run 1's went unrecorded); the two under 30 s fit a clock
  started before the failure (deduced, not recorded; The cost).""",
    ),
    # ==== Instruments. Lane 16P-R3B NIT 11 and Lane 16P-R3A MINOR 5: the forms and the marker's date.
    (
        LEDGER,
        """    and rewritten again as `str(Path.home()) + "/REST"`, so on this host every rewritten string has its original value
    exactly. Each rewritten probe carries one marker line saying so, above its 2026-10-10 header, which still reads
    "unmodified" (53) or "modified 2026-10-10 only for CodeQL" (17).""",
        """    and rewritten again on 2026-10-25: 74 of the 77 assignments as `str(Path.home()) + "/REST"`, so on this host
    every rewritten string has its original value exactly, and the other 3, `Path(...)` constants, as
    `Path.home() / "REST"`. Each rewritten probe carries one marker line saying so, above its 2026-10-10 header, which
    still reads "unmodified" (53) or "modified 2026-10-10 only for CodeQL" (17); the marker carries the script's date,
    2026-10-24 (round 3, Lane 16P-R3A).""",
    ),
    # Lane 16P-R3A MINORs 1 and 6 and NITs 1 and 8: the fixer's third refusal, the dropped imports' lines, the record.
    (
        LEDGER,
        """    renamed), refusing to write unless every touched file compiles and the prescreen is then silent. Its first version
    turned any `open()` it did not recognise into a list of lines unchecked; it now refuses an `open()` that is not
    read, written, json-loaded or iterated, and its header line names each dropped import and renamed name (round 2,
    Lane 16P-R2A). Round 1's probes were archived again from the lanes' scratch and fixed again by this version, and
    round 2's needed its new unused-local rule. The archiver gained `--exclude`, for a lane's reconstructions of other files and its extractions
    of commits no blob listing covers.""",
        """    renamed), refusing to write unless every touched file compiles and the prescreen is then silent.
    - Its first version turned any `open()` it did not recognise into a list of lines unchecked (round 2, Lane
      16P-R2A). Its second still did so for an iterated call with a method on it, `for x in open(A).readlines():`,
      turning working code into a crash that its own gates passed (round 3, Lane 16P-R3A); no archived probe has that
      form. It now refuses an `open()` that is not read, written, json-loaded or iterated as it stands, and its
      `--self-test` checks 7 forms it fixes and 9 it refuses.
    - Its header line names each dropped import and renamed name, and from round 3 the line each import was dropped
      from. In round 1's `…_r1_a_probes_p02_port_source_check.py` alone that line was not inferable from the rest
      (`import sys, pathlib, re`, read from the lane's scratch); its header now names it (round 3, Lane 16P-R3A).
    - Round 1's probes were archived again from the lanes' scratch and fixed again by its second version, and round
      2's needed its unused-local rule. The archiver gained `--exclude`, for a lane's extractions, reconstructions and
      controls, which no blob listing can recognise. `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
      records each round's run: its lanes, listings, excludes and counts (round 3, Lane 16P-R3A).""",
    ),
    # ==== What this phase cannot support. Lane 16P-R3A MINOR 2 and NIT 2, Lane 16P-R3B MINORs 3 and 11.
    (
        LEDGER,
        """- **When the parent's watchdog clock started.** No transcript records one (Instruments). The early clock behind the
  7.1 s and 22.8 s gaps, and each fire's attribution to F-CANOPY-068's predicate, are deduced from the 30 s threshold.
- **The order of rules and runs.** Each verdict rule and prediction preceded its run on that session's record alone:
  one commit holds them all, and census run 1's prediction was written 17 minutes in.""",
        """- **When the parent's watchdog clock started, and run 1's fire.** No transcript records a clock start
  (Instruments), and run 1 ran without the shim. The fire behind run 1's 7.1 s gap, the early clock behind the 7.1 s
  and 22.8 s gaps, and each fire's attribution to F-CANOPY-068's predicate are deduced from the source and the 30 s
  threshold.
- **The order of rules and runs.** That each verdict rule preceded its run rests on that session's record alone, one
  commit holding them all. Each prediction did too, except census run 1's, written 17 minutes into the run, after its
  T-apply had read MISSED (Instruments).""",
    ),
    (
        LEDGER,
        """  4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`. The renderer of dash 4.4.1, which canopy's lock ships, was not
  read.""",
        """  4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`, and the parent's watchdog-only recovery, behind the 7.1 s
  deduction, on its `:925-937`, `:987-998` and `:1363-1449`. The renderer of dash 4.4.1, which canopy's lock ships,
  was not read.
- **The 2026-10-10 lanes' own re-runs.** The 39 clientside-function hashes behind `:8052`'s pacer identity, the
  route's 12–686 ms and 0.7–2.1 s, and item 25's scratch-app T-apply check are carried as the 10-10 review recorded
  them. This phase's rounds did not repeat them: round 1's Lane 16P-A confirmed only the hashes' count, a hash needing
  a built canopy app (round 3, Lane 16P-R3B).""",
    ),
    # ==== Consensus record, round 2. Lane 16P-R3B NIT 5, Lane 16P-R3A MINORs 4 and 5 and NIT 1, Lane 16P-R3B NIT 4.
    (
        LEDGER,
        """    tallies) and six MINORs. The pass replays byte for byte, and every other figure it adds re-derives.""",
        """    tallies) and six MINORs. The pass replays byte for byte, and nearly every figure it adds re-derives.""",
    ),
    (
        LEDGER,
        """  - Their own probes are archived as `util/ad-hoc/2026-10-24_phase16_r2_{a,b}_*.py` (51 files: 38 and 13), and the 18
    CodeQL alerts the prescreen predicted on them are fixed by the fixer's `--round r2`.""",
        """  - Their own probes are archived as `util/ad-hoc/2026-10-24_phase16_r2_{a,b}_*.py` (51 files: 38 and 13), and the 18
    CodeQL alerts the prescreen predicted on them are fixed by the fixer's `--round r2`. They were archived on
    2026-10-25 under round 1's date prefix, and their headers, which said 2026-10-24, now give the day (round 3, Lane
    16P-R3A). The run left out 15,325 of the lanes' 15,376 `.py` files: 15,276 copies of repository files, 47
    reconstructions and the 2 control copies Lane 16P-R2B's probes write (`probe_archive_runs.md`).""",
    ),
    (
        LEDGER,
        """    rates P2 pending a drive, as F-CANOPY-067 was rated (F-CANOPY-070, -072 and -073). By it F-CANOPY-070 and -073 are
    P1 now, giving 7 open P1 and 12 open P2 (round 1, Lane 16P-B); with Phase 13's reach rule read literally,
    F-CANOPY-071 too, giving 8 and 11.""",
        """    rates P2 pending a drive, as F-CANOPY-067 was rated (F-CANOPY-070, -072 and -073). By it F-CANOPY-070 and -073 are
    P1 now, which would give 7 open P1 and 12 open P2 (F-CANOPY-072 stays P2: whether its charts redraw is unknown);
    with Phase 13's reach rule read literally, F-CANOPY-071 too, giving 8 and 11 (round 1, Lane 16P-B, whose table
    gives 6 and 13 for the literal reading alone).""",
    ),
    # Round 3's record.
    (
        LEDGER,
        """  - **Round 2 changed an owed action** (item 29's cleanup) and two tallies, so §4 of the consensus procedure requires
    round 3.""",
        """  - **Round 2 changed owed actions** (item 29's cleanup, item 35's wheel, O18's scope and item 37's owner question)
    and two tallies, so §4 of the consensus procedure requires round 3.
- **Round 3** (2026-10-25): two lanes on the frozen local commit `5b6fdb57`, briefed on round 2's pass and tool
  changes only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR3_common_brief.md` and
  `lane16PR3{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round3.md`.
  - **Lane 16P-R3A** (replay and re-derivation of round 2's pass and tools): SOUND-WITH-FIXES, seven MINORs. The pass
    replays byte for byte and nearly every figure it adds re-derives; round 2's 51 probes rebuild exactly from their
    sources, and its census of round 2's scratch accounts for every file.
  - **Lane 16P-R3B** (adversarial on round 2's changes, the handoff chain and the landing): SOUND-WITH-FIXES, one
    MAJOR and ten MINORs. Round 2 was answered, and every number it added re-derives.
  - Their own probes are archived as `util/ad-hoc/2026-10-25_phase16_r3_{a,b}_*.py` (40 files: 26 and 14), and the 3
    CodeQL alerts the prescreen predicted on them are fixed by the fixer's `--round r3`.
  - **What round 3 changed** (`util/ad-hoc/2026-10-25_phase16_ledger_round3_corrections.py`, with the tools' own
    changes outside it; each re-derived by the orchestrator before it was applied):
    - the parent's § Context A6 lists the refs holding this phase's freezes, the 2026-10-10 review's and Phase 15's,
      O2 names them, and the 2026-10-21 handoff keeps Phase 15's branch in its item 9 (Lane 16P-R3B's MAJOR);
    - the watchdog's gaps, each ending 2.3–2.4 s after a recorded fire in run 2, run 1's fire unrecorded (both
      lanes);
    - "What this phase cannot support": the order of rules and runs, the renderer's recovery lines, and the 10-10
      lanes' re-runs (both lanes);
    - the CodeQL fixer's refusal of an iterated call with a method on it, its self-test, and the dropped imports'
      lines (Lane 16P-R3A);
    - item 35's environments and cascor venue; the new handoff's drive list, landing recipe, order and cleanup; the
      2026-10-21 handoff's landing order; and O18's F-CANOPY-019 half in the parent and the new handoff (Lane
      16P-R3B);
    - the dissent figures' source, round 2's archive dates and counts, and wording (both lanes).
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 3 changed owed actions** (the provenance refs O2 decides, the 2026-10-21 handoff's item 9 and landing
    order, and item 35's environments), so §4 of the consensus procedure requires round 4.""",
    ),
    # ==== Still owed. Lane 16P-R3B NIT 2: O18 asks item 3's reach, so it belongs under "Its reach".
    (
        LEDGER,
        """    the bar's harm F-CANOPY-070 is rated on is P2; if neither, canopy's manual governs it.""",
        """    the bar's harm F-CANOPY-070 is rated on is P2; if neither, canopy's manual governs it. O18, added to the owner
    batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with F-CANOPY-070's ACCEPT, and F-CANOPY-019's
    disposition (item 37).""",
    ),
    (
        LEDGER,
        """  - **The docs.** The contract was to be stated in user-facing docs and is in none of canopy's (F-CANOPY-071; item
    36). O18, added to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with
    F-CANOPY-070's ACCEPT, and F-CANOPY-019's disposition (item 37).""",
        """  - **The docs.** The contract was to be stated in user-facing docs and is in none of canopy's (F-CANOPY-071; item
    36).""",
    ),
    # Lane 16P-R3B NIT 12 and MAJOR 1: where to remove the worktree from, A6, and the duplicate branch.
    (
        LEDGER,
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone:
    keep the local provenance branch, and the local branch `docs/canopy-e2e-phase16`, the only ref holding this
    phase's freeze commits (`3050eaec`, `486e05ba` and each later round's), which its Consensus record cites and its
    passes replay from. Their removal waits on O2, as the parent's § Context A6 holds Phase 9's freezes;
  - the local branch `docs/canopy-e2e-phase12`, at `1c38266a` like the provenance branch, and named like juniper-ml#2263's
    head.""",
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone,
    run from the main checkout: keep the local provenance branch, and the local branch `docs/canopy-e2e-phase16`, the
    only ref holding this phase's freeze commits (`3050eaec`, `486e05ba` and each later round's), which its Consensus
    record cites and its passes replay from. Their removal waits on O2: the parent's § Context A6 lists both
    branches, beside Phase 9's freezes and Phase 15's (round 3);
  - the local branch `docs/canopy-e2e-phase12`, at `1c38266a` like the provenance branch, and named like
    juniper-ml#2263's head: delete it with `git branch -D` once it is checked equal to the provenance branch, never
    through the procedure, whose Step 2 would push it.""",
    ),
    # Lane 16P-R3B MINOR 5: a cascor of its own, and a venv of its own.
    (
        LEDGER,
        """    - **cascor training**, with cascor's live stream (only demo training has been run).""",
        """    - **cascor training**, with cascor's live stream, on a cascor of its own (the trio's `:8202` is read-only to every
      leg; only demo training has been run).""",
    ),
    (
        LEDGER,
        """      (canopy#631), and no check has run one.""",
        """      (canopy#631), and no check has run one.
    - **Environments.** Install dash 4.4.1, or the wheel with its lock, into a venv of its own, never
      `JuniperCanopy1`, which the four 2026-10-10 legs serve from; Phase 14 kept each dash in a venv of its own.""",
    ),
    # Lane 16P-R3A NIT 8: re-flow item 37's end.
    (
        LEDGER,
        """      (O18). The code comment above the swap says not to
      "reconcile" the two sites without reading point 4. Not driven.""",
        """      (O18). The code comment above the swap says not to "reconcile" the two sites without reading point 4. Not
      driven.""",
    ),
    # ==== The new handoff. Lane 16P-R3B NIT 6: true at the freeze.
    (
        H_1025,
        """boundary, as its PR was opened.""",
        """boundary, before landing its PR.""",
    ),
    (
        H_1025,
        """round 2's scope.""",
        """the scope of every round from round 2 on.""",
    ),
    # Lane 16P-R3B NIT 3, Lanes 16P-R3A NIT 4 and 16P-R3B NIT 10: item 36 waits on F-CANOPY-073; item 28's venue.
    (
        H_1025,
        """   puts the bar harm before item 36's manual correction), then the rest of item 35's list. Fix each drive's measure
   and threshold before its run.
4. Then items 25 and 28 (the trio's legs), 36 (canopy text) and 37 (F-CANOPY-019, with the owner).""",
        """   puts the bar harm before item 36's manual correction, and item 36's model-selection correction waits on
   F-CANOPY-073's drive), then the rest of item 35's list. Fix each drive's measure and threshold before its run.
4. Then items 25 (the trio's legs) and 28 (the leg-stop recipe, on any leg serving the merged tree), 36 (canopy text)
   and 37 (F-CANOPY-019, with the owner).""",
    ),
    (
        H_1025,
        """  Phase 12 under this branch's name, followed by Phases 13–15. The local ten-round Phase 12 was never pushed and was
  seen by none of them.""",
        """  Phase 12 under the 2026-10-10 branch's name, `docs/canopy-e2e-phase12`, followed by Phases 13–15. The local
  ten-round Phase 12 was never pushed and was seen by none of them.""",
    ),
    # Lane 16P-R3A NIT 6.
    (
        H_1025,
        """38 evidence files, 13 instruments, and the ten rounds' records and probes.""",
        """38 evidence files, 13 instruments and run wrappers, and the ten rounds'
    records and probes.""",
    ),
    # Lane 16P-R3B MINOR 7: the landing recipe.
    (
        H_1025,
        """   - Find it with `gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all`.""",
        """   - Find it with `gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all`.
   - **If no PR exists**, land it first. Commit or move every untracked file: the push refuses a dirty tree. Check
     that `main`'s commits since `f694a450` touch none of this branch's paths
     (`gh api repos/pcalnon/juniper-ml/compare/f694a450...main --jq '.files[].filename'` against
     `git diff --name-only f694a450 HEAD`; on 2026-10-25, 5 commits and 31 paths, none shared). Then:
     - create the remote branch at the base:
       `gh api -X POST repos/pcalnon/juniper-ml/git/refs -f ref=refs/heads/docs/canopy-e2e-phase16 -f sha=<full f694a450 sha>`;
     - push it as signed commits, the ledger alone and last:
       `python3 util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <full f694a450 sha> --branch docs/canopy-e2e-phase16 --subject "docs(canopy-e2e): ledger Phase 16"`;
     - open the PR, and bring it up to date with `main`:
       `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`.""",
    ),
    # Lane 16P-R3B NIT 12: the duplicate branch, and where to remove this worktree from.
    (
        H_1025,
        """   - **Branch:** the local branch `docs/canopy-e2e-phase12`. Keep `provenance/canopy-e2e-phase12-local-2026-10-10`.
   - **This worktree,** after the merge, with `git worktree remove` alone. Keep its branch `docs/canopy-e2e-phase16`:""",
        """   - **Branch:** the local branch `docs/canopy-e2e-phase12`. Delete it with `git branch -D` once it is checked equal
     to `provenance/canopy-e2e-phase12-local-2026-10-10` (`1c38266a`), never through the procedure, whose Step 2
     would push it. Keep the provenance branch.
   - **This worktree,** after the merge, with `git worktree remove` alone, run from the main checkout, not from inside
     it. Keep its branch `docs/canopy-e2e-phase16`:""",
    ),
    # Lane 16P-R3B MAJOR 1.
    (
        H_1025,
        """     `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2, as the
     parent's § Context A6 holds Phase 9's freezes.""",
        """     `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2: the
     parent's § Context A6 lists it beside Phase 9's freezes.""",
    ),
    # Lanes 16P-R3B MINORs 4 and 5 and 16P-R3A MINOR 3: the drive list.
    (
        H_1025,
        """     - cascor training;
     - dash 4.4.1 and a second browser.""",
        """     - cascor training, on a cascor of its own, never the trio's `:8202`;
     - F-CANOPY-071's cadence: the window view during training, and the manual's 5 s Slow Updates;
     - dash 4.4.1, a second browser, and the 0.9.0 wheel itself installed with its lock, each in a venv of its own,
       never `JuniperCanopy1`, which the four 2026-10-10 legs serve from.""",
    ),
    # Lane 16P-R3B MINOR 6: O18's order, and F-CANOPY-019's two arms.
    (
        H_1025,
        """   - F-CANOPY-019: the dialog shows one dataset, and Confirm applies the staged one, even for §5.6.1 point 4's swap.
   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery.""",
        """   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery.
   - F-CANOPY-019: the dialog shows one dataset and Confirm applies the staged one, even after §5.6.1 point 4's swap,
     and an edit silently drops the staged dataset. A fix leaves point 4's ruling standing; an acceptance re-opens
     point 4's question, "does model-primary-by-clearing bind this site too?".""",
    ),
    # Lane 16P-R3B NIT 7 and MAJOR 1.
    (
        H_1025,
        """  - the Lane A pointer, O18 and the owner batch's header in `HANDOFF_2026-10-03_canopy-consolidated.md`;""",
        """  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, the owner batch's header, the goal
    statement's O1–O18, and three provenance rows in § Context A6;""",
    ),
    # ==== The 2026-10-21 handoff. Lane 16P-R3A NIT 5; Lane 16P-R3B MAJOR 1 and MINOR 8; Lane 16P-R3A NIT 4.
    (
        H_1021,
        """Read "Phase 16" below, and `phase16` in step 2's pass name, as **Phase 17**""",
        """Read "Phase 16" in this file's title and below, and `phase16` in step 2's pass name, as **Phase 17**""",
    ),
    (
        H_1021,
        """> condition, "If it ships unfixed, file it". canopy#761's sentence never shipped.""",
        """> condition, "If it ships unfixed, file it". canopy#761's sentence never shipped. Item 5's trio venue for item 28 is
> no longer owed: Phase 16's item 28 found its other venue met. Item 9: remove `sequential-coalescing-boot` with
> `git worktree remove` alone, and keep its branch, the only ref holding Phase 15's freezes (`6f933d07`, `f65541a5`,
> `71417d33`), which Phase 15's Consensus record cites; their removal waits on O2 (the parent's § Context A6 lists
> them since 2026-10-25). Land Phase 17 only after Phase 16 has merged, and build the ledger, the parent and the INDEX
> from `origin/main` after that merge: both PRs change all three.""",
    ),
    # ==== The parent. Lane 16P-R3B MAJOR 1: A6's rows and O2.
    (
        H_PARENT,
        """| juniper-ml | `worktree-partitioned-twirling-stream` (Phase 8's own session worktree) | `ada8e50c` |""",
        """| juniper-ml | `worktree-partitioned-twirling-stream` (Phase 8's own session worktree) | `ada8e50c` |
| juniper-ml | local `docs/canopy-e2e-phase16` (worktree `distributed-giggling-clarke`, the Linux host; added 2026-10-25) | Phase 16's freezes `3050eaec`, `486e05ba`, `5b6fdb57` and each later round's |
| juniper-ml | local `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12`, both at `1c38266a` (the Linux host; added 2026-10-25) | the 2026-10-10 review's 13 local commits, `9d514232` (its round-1 freeze) to `1c38266a`, among them `a0c731e2` (round 10's pass) and the handoff commit `cb8f792c` |
| juniper-ml | turing: the branch of worktree `sequential-coalescing-boot` (added 2026-10-25 from the 2026-10-21 handoff; not verified from the Linux host) | Phase 15's freezes `6f933d07`, `f65541a5`, `71417d33` |""",
    ),
    (
        H_PARENT,
        """O2 A6 provenance refs (urgent before any cleanup).""",
        """O2 A6 provenance refs, Phases 9, 15 and 16 and the 2026-10-10 review (urgent before any cleanup).""",
    ),
    # Lane 16P-R3B MINOR 6: O18's F-CANOPY-019 half.
    (
        H_PARENT,
        """then reads ACCEPTED), or ask canopy for a faster recovery from a failed request. It also asks F-CANOPY-019's disposition (item 37): a
canopy fix, or a ruling that accepts the restart dialog's behaviour, which withdraws §5.6.1 point 4's stated reason in
`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`.""",
        """then reads ACCEPTED), or ask canopy for a faster recovery from a failed request. It also asks F-CANOPY-019's
disposition (item 37): a canopy fix, which leaves §5.6.1 point 4's ruling standing, or a ruling that accepts the
restart dialog's behaviour, which withdraws point 4's stated reason and re-opens its question, "does
model-primary-by-clearing bind this site too?" (`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`).""",
    ),
    # ==== The INDEX. Lane 16P-R3B NIT 10, Lane 16P-R3A NIT 4.
    (
        H_INDEX,
        """25 and 28 (the trio), 29 (the Linux host), 35 to 37""",
        """25 (the trio), 28 (the leg-stop recipe, on any leg serving the merged tree), 29 (the Linux host), 35 to 37""",
    ),
    # ==== The port README. Lane 16P-R3B NIT 8 and MINOR 9, Lane 16P-R3A NITs 1 and 8.
    (
        PORT_README,
        """and the second none for three references a double-backticked span hid (round 2, Lane 16P-R2A); it was re-run each time. |""",
        """and neither the first nor the second wrote one for three references a double-backticked span hid (round 2, Lane 16P-R2A); it was re-run each time. |
| `probe_archive_runs.md` | Each review round's lane-probe archive run: its lanes, blob listings, excludes and printed counts, and what the left-out files were (round 3, Lane 16P-R3A). | written from each run's command and output |""",
    ),
    (
        PORT_README,
        """  (`dashboard_manager.py:6639-6643`, `:6864`, `:6881-6882` at `afed03f0`) and `src/main.py:3960`; the manual's
  cadence, dot and latency sentences at `v0.5.0` to `v0.9.0`; the lock between the merge and `v0.9.0`; and
  canopy#514's containing tags.""",
        """  (`dashboard_manager.py:6639-6643`, `:6864`, `:6881-6882` at `afed03f0`); the manual's cadence, dot and latency
  sentences at `v0.5.0` to `v0.9.0`; the lock between the merge and `v0.9.0`; and canopy#514's containing tags.
- **Read in round 2's pass**: `src/main.py:3960` at `afed03f0` ("Start consumes the staged dataset"), and the
  merge's `pyproject.toml` against `v0.9.0`.""",
    ),
    (
        PORT_README,
        """- **NOFILE rows** (12) are bare references with no `file:line` reference before them in their paragraph. By hand, seven are lines of the
  merge (`dashboard_manager.py:588` and `:2893-2900`, both unchanged in content at `afed03f0`, the second moved +2; the
  manual's `:175`, `:176`, `:321` twice and `:168`, unchanged), and five were read elsewhere (`:474`, `:2491` and
  `:4762` at `4f69524b`; the 0.8.1 manual's `:171-172` and `:276`).""",
        """- **NOFILE rows** (12) are bare references with no `file:line` reference before them in their paragraph. By hand,
  seven are lines of the merge (`dashboard_manager.py:588` and `:2893-2900`, both unchanged in content at
  `afed03f0`, the second moved +2; the manual's `:175`, `:176`, `:321` twice and `:168`, unchanged), and five were
  read elsewhere (`:474`, `:2491` and `:4762` at `4f69524b`; the 0.8.1 manual's `:171-172` and `:276`).""",
    ),
    # ==== Round 1's p02 probe. Lane 16P-R3A MINOR 6: the one dropped import whose line was not inferable.
    (
        P02,
        """# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re.""",
        """# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import sys, pathlib, re`, recorded 2026-10-25 from the lane's scratch).""",
    ),
]

# Lane 16P-R3A MINOR 5: round 2's probes were archived on 2026-10-25, under round 1's date prefix.
GLOB_SUBS = [
    (
        "util/ad-hoc/2026-10-24_phase16_r2_*.py",
        """# Archived 2026-10-24: Phase 16 review, round 2, """,
        """# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, """,
    ),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    subs = list(SUBS)
    for pattern, old, new in GLOB_SUBS:
        matched = sorted(str(p) for p in Path(".").glob(pattern))
        if not matched:
            raise SystemExit(f"{pattern}: matches no file")
        subs += [(m, old, new) for m in matched]
    texts = {}
    # Each substitution must match exactly once in its file both before the pass and at its own turn, so one that
    # an earlier substitution overlapped stops the pass instead of silently changing nothing.
    for path, old, _new in subs:
        texts.setdefault(path, Path(path).read_text(encoding="utf-8"))
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected one match in the original, found {n}: {old[:100]!r}")
    for k, (path, old, new) in enumerate(subs):
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: substitution {k} expected one match at its turn, found {n}: {old[:100]!r}")
        texts[path] = texts[path].replace(old, new, 1)
    per = {}
    for path, _o, _n in subs:
        per[path] = per.get(path, 0) + 1
    if args.check:
        named = {p: n for p, n in per.items() if "_phase16_r2_" not in p}
        r2 = sum(1 for p in per if "_phase16_r2_" in p)
        print(f"all {len(subs)} substitutions match once, in order: " + ", ".join(f"{p} {n}" for p, n in named.items()) + f", and {r2} round-2 probe headers")
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(subs)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
