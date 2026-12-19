# Lane 16P-R13A — replay and re-derivation of round 12's pass, records, probes, the G5 tool's `ast` change and `p06`'s fix (Phase 16, round 13)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR13_common_brief.md`,
which is the only working-tree file you may read, apart from round 12's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round13/lane16PR13A/`.

Your entry point is **round 12's pass, the records it writes (round 12's record is the last entry of Phase 16's
Consensus record), round 12's archived probes and orchestrator scripts, the G5 tool's `ast` insertion point, and the
fix to round 11's `p06`**. Show that each does what it says, and that every figure round 12 introduces is true.

1. **Replay the pass.** Materialise `4dcd0cd7`'s copies of the 8 files it touches in a scratch tree, run
   `git show cc2bd0ba:util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py` there from the tree's root, and
   compare each result byte for byte with `cc2bd0ba`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 4dcd0cd7 cc2bd0ba`.
2. **Re-derive every figure, quote and source line the pass adds**, among them:
   - the stack, `util/isolated_stack.bash` at `f694a450`: `:79-88`, `:103-105`, `:115-117`, `:231-244`, `:361-368`,
     `:380`, `:412`, `:522`, `:538`, `:556-560`, `:572-576`, `:596-602`, `:607-608` and `:623`;
   - the leg launcher, `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`: `:64`, `:113` and `:133-155`;
   - canopy at `25c5c887`: `src/main.py:3794-3812` and `src/security.py:589-591`;
   - the parent's C1 (`:483-487` at `4dcd0cd7`), its commands (`:579-587`), A9 (`:357-362`) and O13 (`:534-540`), and
     h1021's item 9, each as the pass found it and as `cc2bd0ba` now has it;
   - #2360: `96c54b9f`'s parents and committer, its convention doc's §4.6 (`:159-160`) and its CHANGELOG entry (`:18`)
     at that head, and the times round 12's record gives for its auto-merge and its BEHIND state;
   - `main`'s CI runs 40567581970 and 40614515606, and the merges round 12's record lists since its launch, with their
     times and shas (`gh api` GETs).
3. **The G5 tool's `ast` insertion point.** Run its `--self-test` and read its cases: do they cover an import inside a
   string, a module with only a docstring, `from __future__` imports, a module with no import, imports inside
   `try`/`if`, and imports after code? Check that every file in `cc2bd0ba` carrying the tool's marker rebuilds exactly
   (`rewrite(reverse(f)) == f`), and count them.
4. **Round 11's `p06`.** `util/ad-hoc/2026-10-26_phase16_r11_a_p06_af_unix_bound.py` at `cc2bd0ba` against `4dcd0cd7`:
   is the moved import the only change, does the probe now compile and import without `NameError` (do not run its
   measurement unless you follow the common brief's measurement rule), and does the tool's `--reverse` still give the
   archived text?
5. **Round 12's probes and the orchestrator's scripts.** Each of the 30 compiles; the CodeQL prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them and on rounds 1 to 11's archived probes and
   scripts. Each rebuilds from its source (`tmp/phase16-round12/lane16PR12A/`, `…/lane16PR12B/`, and the three
   `tmp/phase16-round12/*.py` the orchestrator's carry) under the archiver's header, with no other edit than the
   CodeQL fixer's and the G5 rewrite's, if any.
6. **Round 12's archive.** Check `probe_archive_runs.md`'s round-12 section against the run outputs: 27 / 0 / 5,991 /
   0 for the lanes, 5,990 copies and 1 canary by content, and 3 / 0 / 6,032 / 0 for the orchestrator's scripts; and
   its G-TMP figure (4 lines in 3 of the 30 files) with the copy of #2360's checker.
7. **Shape.** Count the cells of every table row in the 8 files against each table's header, and report any line the
   pass added that is over 512 characters, or over 120 in prose.
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <cc2bd0ba's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
