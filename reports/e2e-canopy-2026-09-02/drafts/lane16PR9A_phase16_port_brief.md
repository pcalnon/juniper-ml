# Lane 16P-R9A — replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper (Phase 16, round 9)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR9_common_brief.md`,
which is the only working-tree file you may read, apart from round 8's lane sources named below. Your scratch
directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9A/`.
Round 8's lane directories, blob listings and run outputs are in this worktree's gitignored
`tmp/phase16-round8/` (below, `<round-8 scratch>`): `lane16PR8A/`, `lane16PR8B/`, `blobs/`,
`r8_archive_{dryrun,run}.txt` and `r8_precommit.txt`. Read them read-only and write nothing there.

Your entry point is **round 8's pass, the records it writes, round 8's archived probes, the archiver's header change
and the fifth gate helper**. Show that each does what it says, and that every figure round 8 introduces is true.

1. **Replay the pass.**
   - Materialise `33d3605e`'s copies of the 6 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 76d5f2c7:util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `76d5f2c7`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 33d3605e 76d5f2c7`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the seven guard files, each first line against `ss -ltnpH` for its port, and the times they were written;
   - the reaper's `:88-89` and its reading of `JUNIPER_EXP_RUN_ROOT` (and who sets that variable:
     `util/systemd/juniper-soak-probe.service:61`, `util/experiment_stack.bash:192`);
   - the launcher's `:53`, `:64`, `:78`, `:113` and `:114`; the stack's `:115`, `:378`, `:380`, `:412`, `:522`,
     `:599-602` and `:604-608`; the f037 leg script's `:27` and `:84`; A1's example wrapper's `:42` and `:49`; the
     CodeQL fixer's `:278`;
   - canopy's `notes/WORKTREE_CLEANUP_PROCEDURE_V2.md` Steps 2, 3, 4 and 8b at `afed03f0`, and A9's claim about the
     eligible canopy worktree's HEAD reflog;
   - `agile-napping-popcorn`'s branch tip and whether it is an ancestor of `f694a450`;
   - `/usr/lib/tmpfiles.d/tmp.conf`'s install time, and the ledger's Phase 7 line `:7700`;
   - the logs under `/tmp/juniper-e2e` (sizes and modification times, by `stat` only), against "past 505 MB";
   - A2's "~1.3 MB" against the ledger's size at `76d5f2c7`.
3. **Round 8's probes.**
   - Each of the 28 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 7's 258.
   - Each rebuilds from its lane source (`<round-8 scratch>/lane16PR8A/`, `<round-8 scratch>/lane16PR8B/`) under the
     archiver's round-8 header, with no other edit than the CodeQL fixer's (which its header records) and, for six of
     lane `b`'s, the home-path rewrite's (`util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`; its
     `--reverse` undoes it).
4. **The archiver change and the fifth helper.**
   - The archiver at `76d5f2c7` gives rounds 1 to 7 byte-identical headers to its `33d3605e` copy, and round 8 the
     "scratch path" form.
   - `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py` does what its docstring says, and builds the
     command round 8's pre-commit run used (`<round-8 scratch>/r8_precommit.txt`).
5. **Round 8's archive.** Every `.py` file in round 8's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 8. Report any file that is
   none of these, and check the record's 28 / 0 / 291 of 319 and its 284 / 6 / 1.
6. **Shape.** Count the cells of every table row in the 6 files and in the round-8 handoff, against each table's
   header, and report any line the pass added that is over 512 characters.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <76d5f2c7's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
