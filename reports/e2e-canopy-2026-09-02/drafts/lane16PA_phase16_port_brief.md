# Lane 16P-A — replay and re-derivation (Phase 16, round 1)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16P_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is `…/scratchpad/lane16PA/`.

Your entry point is **the sources**. Show that every figure in Phase 16 and in the eight edits comes from them,
carried faithfully.

1. **Fidelity of the port.**
   - Take the 2026-10-10 text at `a0c731e2` (its Phase 12 section and the lines its passes added before Phase 12)
     and Phase 16 at `3050eaec`, with edits E1–E8.
   - For every number, quote, range and qualifier in Phase 16 and the edits, find its source and say whether it was
     carried exactly, adapted with the adaptation stated, or changed without reason.
   - Pay attention to qualifiers that were dropped, such as "by the source, not driven", "lower bound" and "median",
     and to figures that were merged or split.
   - Where Phase 16 is new (its "Who, and from what", "What this phase adds to Phase 12's record", the statuses, the
     new item 37, and every "At `afed03f0`" line), check it against its own cited source.
2. **Re-derive the measurements with the archived readers**, run in your scratch directory on the evidence files at
   the freeze. Cover each of these, and include any other figure you find in Phase 16 that the evidence holds:
   - the five census transcripts' totals, cycles and in-flight times (`2026-10-10_pacer_census_totals.py`, which
     imports `2026-10-04_f058_census_v2_shim.py`);
   - the parent control's release-trace reading: 275 releases, 20 late, 285 disabled episodes and 7 fires
     (`2026-10-05_f058_census_v2_release_trace.py`);
   - F-CANOPY-055's census verdicts and counts;
   - the allow-arm figures: 35.0 s, 54 of 84, 10.5 s, 3.3 s, 0 of 85, the round-trip ranges 4.5–29.5 s and
     4.6–54.6 s, and 30.6 s and 29.9 s;
   - the failure-injection table: every gap, the bounds 34.0 s and 36.4 s, and 34.9–42.0 s to the next tick;
   - the full-history table.
3. **The relocation.**
   - Run `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --self-test`, then run it on the archived port
     source with the archived diff, and compare its output with
     `reports/e2e-canopy-2026-09-02/phase16-port/relocation_25c5c887_to_afed03f0.jsonl`.
   - Spot-check at least 12 MOVED references by reading the lines at `25c5c887` and at `afed03f0` in canopy. Include
     every `dashboard_manager.py` site that an "At `afed03f0`" line in Phase 16 cites.
   - Check that every reference Phase 16 gives at `afed03f0` points at the code it describes.
4. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <the frozen ledger copied to your scratch>`. Check
   that 86 / 64 / 1 / 2 / 19, 5 open P1 and 14 open P2 hold, and that F-CANOPY-016 counts as fixed and F-CANOPY-019
   as open P1.
5. **The renumbering.** Check that no 2026-10-10 id or item number survives in Phase 16 or the edits with its old
   meaning, except where the text says it is citing the 2026-10-10 records. For example, "F-CANOPY-069" meaning the
   cost, or "item 28" meaning the drives. List every occurrence of F-CANOPY-069 to -073 and of items 27–37 in Phase
   16 and the edits, with what each means.
