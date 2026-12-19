# Lane 16P-R4A — replay and re-derivation of round 3's pass and tools (Phase 16, round 4)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR4_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/`.
The earlier rounds' lane directories are in another session's scratchpad,
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/`
(below, `<old scratch>`). Read them read-only and write nothing there.

Your entry point is **round 3's pass, its tool changes and their outputs**. Show that each does what it says, and that
every figure round 3 introduces is true.

1. **Replay the pass.**
   - Materialise `5b6fdb57`'s copies of the 58 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 45f3281f:util/ad-hoc/2026-10-25_phase16_ledger_round3_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `45f3281f`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the watchdog gaps: run 2's 22.8, 37.5 and 40.5 s, each 2.3–2.4 s after a recorded fire, and run 1's 7.1 s with
     no fire recorded;
   - the evidence README's hand readings, 6.14 and 6.45, at about 06:12 during census run 1;
   - the rewrite's 74 string-form and 3 `Path`-form assignments, its 48 added imports, and the marker's date;
   - the dissent figures: Lane 16P-B's round-1 table (5 / 14, 6 / 13, 8 / 11), the derived 7 / 12, and F-CANOPY-072's
     reason;
   - round 2's archive counts in the ledger and `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`:
     15,376 files, 51 archived, 31 copies and 15,294 excluded, and the by-content split 15,276 / 47 / 2;
   - the 13 local commits on `provenance/canopy-e2e-phase12-local-2026-10-10` that the parent's new A6 row names,
     and Phase 15's freezes `6f933d07`, `f65541a5` and `71417d33` in Phase 15's Consensus record;
   - the cleanup procedure's Step 2 (a push) and Step 10 (a branch delete), as item 29 and the handoffs now cite them;
   - `dash_renderer.dev.js:925-937`, `:987-998` and `:1363-1449`, as Phase 16 cites them for the parent's recovery;
   - the round-3 record's lane tallies and probe counts, against the round-3 archive;
   - the round-2 probes' header date change, in all 51 and nowhere else in them.
3. **The CodeQL fixer.**
   - Run its `--self-test`, and check its 16 known answers are the right answers.
   - On scratch copies, check it refuses `for x in open(A).readlines():`, `.read(5)` and `.readline()` on an
     iterated call, and still fixes every form its docstring claims.
   - Check the new header format names the line each dropped import came from, on round 3's fixed probes, and that
     round 1's p02 probe's header now names `import sys, pathlib, re` correctly (round 1's lane scratch,
     `<old scratch>/lane16PA/probes/p02_port_source_check.py`, may be read read-only for this).
   - Check that round 1's 55, round 2's 51 and round 3's 40 probes compile, and that the prescreen
     (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on all of them.
4. **Round 3's archive.** You may read, read-only, `<old scratch>/lane16PR3A/` and `<old scratch>/lane16PR3B/`. Every
   `.py` file in them must be archived, or be a copy of a repository file, or match one of the excludes
   `probe_archive_runs.md` lists for round 3. Report any file that is none of these, and any archived file whose
   content below its header differs from its source except by the fixer's recorded edits.
5. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <45f3281f's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
