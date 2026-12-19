# Lane 16P-B — adversarial: what the port adds, and how it fits `main` (Phase 16, round 1)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16P_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is `…/scratchpad/lane16PB/`.

Your entry point is **`main`**. The ten 2026-10-10 rounds reviewed a text written against `main` as it stood on
2026-10-10. Since then `main` gained Phases 12–15 (read them in the frozen ledger), and canopy gained 0.9.0 and
canopy#760 to #763. Attack what the port claims that those rounds never saw.

1. **"canopy 0.9.0's source is what those legs served."**
   - Check the diff from `25c5c887` to `bd001153` (tag `v0.9.0`) over the whole repo, not only `src/`.
   - Name every difference that could change what a page does: packaged data, assets, `conf/`, and dependency pins
     against the `JuniperCanopy1` environment's dash 4.2.0.
   - Say whether "ran the pacer, the feeders and the model-selection path that 0.9.0 ships" is true as stated.
2. **"What this phase adds to Phase 12's record."**
   - For each item, quote Phase 12's statement exactly, from the ledger at `3050eaec`, and say whether the
     correction is true and no stronger than its evidence.
   - Count the injections in the failure-injection JSON files yourself ("Nine were injected in the browser on the
     merge, and nine on the parent").
   - Check the dated note under Phase 12's heading (E8) the same way.
3. **Items 27 and 28.**
   - Read Phase 12's item 27 and item 28 and Phase 15's extension of item 27, in Phase 12's and Phase 15's "Still
     owed".
   - Is "done in part", "the census half is done" and "the injected-failure half is done in another form"
     defensible?
   - Is leaving item 28 open for the leg-stop recipe and for the 0.9.0 wheel and its dash 4.4.1 right?
   - Should anything else be closed, or left open?
4. **The new items 35, 36 and 37.**
   - Are they well-formed, and do they duplicate an existing item (18, 25, 27, 28, 29, 34)?
   - Is item 37 fair to the owner's ruling it cites? Read §5.6.1 of
     `notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md` at `3050eaec`, and the dialog code at
     canopy `afed03f0`.
5. **The four findings at `afed03f0`.**
   - Re-read each mechanism of F-CANOPY-070 to -073 in canopy at `afed03f0`, and say whether it still holds:
     - the pacer and its stale bound;
     - the tab-container rebuild (`suppress_cascade_tabs`);
     - the model-selection path;
     - the empty rebuilt store;
     - the WS append;
     - the dropped initial call.
   - Read canopy#760's to #763's diffs. Check that none of them, the dash floor of 4.0.0 included, changes any of
     these.
   - Check whether `main`'s F-CANOPY-069 (Phase 14: canopy inert under dash 3.x) bears on the 2026-10-10 evidence,
     which ran dash 4.2.0.
6. **F-CANOPY-019 and F-CANOPY-016.**
   - Check both arms of F-CANOPY-019 at `afed03f0`, and the header's placement and claims (E2).
   - Check F-CANOPY-016's FIXED attribution to canopy#658 and canopy#670 against the ledger's Phase 7 and Phase 8
     records and the PRs (E1).
7. **Ratings against `main`'s later rules** — the question this lane exists for.
   - Phase 13 re-rated five findings P1 "by the manual" and set a manual rule (read its "Still owed" and Phase 15's
     use of the rule).
   - Under Phase 13's practice, should F-CANOPY-070's first harm stand as "P2 pending a drive, P1 on the manual read
     with no ruling", or does Phase 13 make it P1 now?
   - Does F-CANOPY-071 survive as drift (P2) under Phase 13's rule?
   - Are F-CANOPY-072's and -073's "P2 pending a drive" consistent with how Phases 13–15 rated source-only findings?
   - Give the rule you apply and its source, and say what each answer would do to the counts.
8. **The counts and the exit criterion.** Check "now waits on five P1s" and its item mapping.
