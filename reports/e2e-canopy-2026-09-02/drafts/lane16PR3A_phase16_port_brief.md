# Lane 16P-R3A — replay and re-derivation of round 2's pass and tools (Phase 16, round 3)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR3_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is `…/scratchpad/lane16PR3A/`.

Your entry point is **round 2's pass, its tool changes and their outputs**. Show that each does what it says, and that
every figure round 2 introduces is true.

1. **Replay the pass.**
   - Materialise `486e05ba`'s copies of the seven files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 5b6fdb57:util/ad-hoc/2026-10-25_phase16_ledger_round2_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `5b6fdb57`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the relocation tallies, 136 rows (43 / 61 / 20 / 12) plus 15 PORT, and the hand reading, 101 at the merge (39
     moved, 62 unchanged), 20 elsewhere and 15 in the renderer;
   - the three references the second version missed, and their lines at `afed03f0`;
   - the three NOFILE rows the port README now lists for their `rev`;
   - the probes' headers, 53 "unmodified" and 17 "modified 2026-10-10 only for CodeQL", and the marker's position;
   - the load figures, 2.1–5.6 for the merge's checks and 6.61 for the review's parent census;
   - the watchdog gaps 7.1 s and 22.8 s, and that every gap in 7.1–40.5 s ends at a watchdog fire;
   - `src/main.py:3960` at `afed03f0`, and §5.6.1 point 4's question as item 37 now quotes it;
   - the status-bar census's 150 s window against item 28's 60 s, and the reason given;
   - the route's 12–686 ms and 0.7–2.1 s, census run 1's "17 minutes", and `metrics_live` at 07:11–07:12;
   - `dash_renderer.dev.js:3027` and `:3113-3136`, as F-CANOPY-070 and F-CANOPY-073 cite them;
   - the unresolved-dissent figures, 7 and 12, then 8 and 11, against Phase 13's dissent and round 1's Lane 16P-B;
   - the new handoff's counts: instruments and run wrappers (13), passes (10), lane probes (182), review tools (4) and
     2026-10-10 briefs (25);
   - Phase 15's "If it ships unfixed, file it", and that no canopy tag contains `aeeaf29b`;
   - the `dash` floor at `25c5c887`, `bd001153`, `fbf01dff` and `afed03f0`;
   - the round-2 record's lane tallies, probe counts and alert count, against the round-2 archive.
3. **The G5 rewrite, second version.**
   - For each of the 70 probes holding the marker, `--reverse` on `5b6fdb57`'s blob must reproduce `3050eaec`'s blob
     byte for byte.
   - Each rewritten string or `Path` must equal its original value on this host, a trailing `/` included.
   - No line other than the marker, an added import and the rewritten assignments may change.
   - Run its `--self-test`, then run `util/home_path_literal_check.py` over the freeze's tree, materialised in scratch.
4. **The CodeQL fixer, its refusals, and the 106 probes it fixed.**
   - Check each of the 55 round-1 and 51 round-2 probes compiles, and that the prescreen
     (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on all of them.
   - Check that each fixed probe's header line names every dropped import and renamed name, so its text before the
     fixes can be rebuilt.
   - Show that the fixes preserve behaviour: read every rewritten line, and run at least five fixed probes, two of
     them round-2 probes touched by the unused-local rule, with their originals rebuilt by inverting the rule, on the
     same inputs.
   - On scratch copies, check the fixer refuses each `open()` form round 2's Lane 16P-R2A listed (MINOR 3), and still
     fixes the forms its docstring claims.
5. **The archive's completeness.** You may also read, read-only, round 2's two scratch directories,
   `…/scratchpad/lane16PR2A/` and `…/scratchpad/lane16PR2B/`. Every `.py` file in them must be archived, or be a copy
   of a repository file, or match one of the excludes the round-2 record names. Report any file that is none of these,
   and any archived file whose content below its header differs from its source.
6. **The relocator.** Run `--self-test`. Re-run it on the archived port source with the archived diff, and compare the
   output with the archived JSONL. Check the port README's NOFILE and "Known misattributions" bullets row by row.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <5b6fdb57's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
