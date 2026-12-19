# Lane 16P-R2A — replay and re-derivation of round 1's pass (Phase 16, round 2)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR2_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is `…/scratchpad/lane16PR2A/`.

Your entry point is **round 1's pass and what came with it**. Show that it does what it says, and that every figure
it introduces is true.

1. **Replay the pass.**
   - Materialise `3050eaec`'s copies of the nine files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 486e05ba:util/ad-hoc/2026-10-25_phase16_ledger_round1_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `486e05ba`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the 12 lock pins between `25c5c887` and `bd001153`, and the dash pin;
   - `juniper_canopy/__init__.py` as a third version string;
   - canopy#761's hunks moving F-CANOPY-019's sites;
   - the manual's `:235` at `afed03f0`;
   - §5.6.1 point 4's quoted sentence;
   - the dialog's swap, baseline and Confirm lines (`:6639-6643`, `:6864`, `:6881-6882` at `afed03f0`);
   - canopy#514's containing tags and the merge's dash floor;
   - the liveness probe's 07:11–07:12;
   - "nine days";
   - the non-OK range, 31–37 s;
   - "every release since at least 0.5.0";
   - the relocation tallies, 133 rows: 41 / 60 / 20 / 12, plus 15 PORT; and the hand reading, 99 / 37 / 62 / 19 / 15;
   - the round-1 record's lane tallies, against the archived reports;
   - the INDEX row's and the parent's figures.
3. **The G5 rewrite.**
   - For each of the 70 rewritten probes, `--reverse` must reproduce `3050eaec`'s blob byte for byte.
   - Each rewritten constant must equal its original value on this host.
   - No other line may change.
   - Run its `--self-test`, then run `util/home_path_literal_check.py` over the freeze's `util/` scope.
4. **The CodeQL fixes on the 55 round-1 probes.**
   - Check each fixed probe compiles, and that the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is
     silent on all 55.
   - Show that each fix preserves behaviour: by reading every rewritten line, and by running at least five fixed
     probes, together with their originals reconstructed by reversing the rule, on the same inputs.
   - Say whether the fixer's rule can change behaviour anywhere. One case to examine: `_p16_lines` reads the whole
     file where `open()` iterated lazily.
5. **The relocator.**
   - Run `--self-test`.
   - Re-run it on the archived port source with the archived diff, and compare the output with the archived JSONL.
   - Read every NOFILE and PORT row.
   - Check the README's new "Known misattributions" list against the rows: is any misattribution still unlisted?
6. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <486e05ba's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1.
