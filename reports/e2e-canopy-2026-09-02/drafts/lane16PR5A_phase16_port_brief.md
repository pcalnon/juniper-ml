# Lane 16P-R5A — replay and re-derivation of round 4's pass, records and probes (Phase 16, round 5)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR5_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR5A/`.
Round 4's lane directories, `…/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/` and `…/lane16PR4B/`, and
the blob listings in `…/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/blobs/` may be read read-only. Write nothing
there.

Your entry point is **round 4's pass, the records it writes and round 4's archived probes**. Show that each does what
it says, and that every figure round 4 introduces is true.

1. **Replay the pass.**
   - Materialise `45f3281f`'s copies of the 6 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 11966d19:util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `11966d19`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 45f3281f 11966d19`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the twenty freezes Phases 10 to 14's Consensus records cite: which exist on this host, which any ref reaches
     (before and after the two new refs), which only a reflog reaches, and that the two new refs hold Phase 10's
     five and Phase 11's six;
   - the two branches' rebase entries, the reflog dates, and the dates from which git's default expiry reaches them
     (2026-11-03 to 2026-11-07);
   - GitHub's answer for those commits;
   - canopy's four reflog-only commits (`78c057e2`, `26bf27b3`, `96e7b105`, `b07943d6`): every reflog entry naming
     them, branch and worktree HEAD alike, and whether all are now past 30 days;
   - the gc and maintenance configuration of both repositories, and what `git-gc(1)` and `git-reflog(1)` of the
     installed git say about `gc.reflogExpireUnreachable` and `--auto`;
   - the archive record's counts:
     - round 2's 15,243 of 15,294 and round 3's 18,365 of 18,463;
     - round 1's 55 / 2,250, and 63 / 2,242 without canopy `v0.6.0`–`v0.8.1`;
     - round 3's 18,503 files and its 89 / 9;
     - round 4's 46 / 0 / 11,068 of 11,114, with 10,963 recognised and 105 generated (84 / 20 / 1);
   - the round-4 record's lane tallies and probe counts, against the round-4 report archive;
   - Lane 12-R2A's "0 of 80 and 0 of 55" and the renderer lines `:966`, `:970`, `:979`, `:983`, `:1038` and `:1113`, as
     Phase 16 now cites them;
   - `main`'s commits since `f694a450` at `d64ffcec` and at `f823b0b7`, and the times given for them.
3. **Round 4's probes.**
   - Each of the 46 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 3's 146.
   - Each rebuilds from its lane source (`…/lane16PR4A/probes/`, `…/lane16PR4B/`) under the archiver's header,
     except by the recorded edits:
     - the fixer's two (check its headers);
     - the hand edit to `…_r4_b_p10_precommit_generic.py`: its `KEYS` values are unchanged, no `detect-private-key`
       marker is left whole, and no other line differs.
   - Check the fixer's new docstring against what its header code (`:163`, `:198-199` at `11966d19`) records.
4. **Round 4's archive.** Every `.py` file in round 4's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 4. Report any file that is
   none of these.
5. **Shape.** Count the cells of every table row in the 6 files, against each table's header (the pass that made round
   3's split row passed every gate). Report any line the pass added that is over 512 characters.
6. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <11966d19's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
