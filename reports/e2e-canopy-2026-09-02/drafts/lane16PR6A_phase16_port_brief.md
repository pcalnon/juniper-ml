# Lane 16P-R6A — replay and re-derivation of round 5's pass, records and probes (Phase 16, round 6)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR6_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR6A/`.
Round 5's lane directories and blob listings are in another session's scratchpad,
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/`
(below, `<round-5 scratch>`): `lane16PR5A/`, `lane16PR5B/` and `blobs/`. Read them read-only and write nothing there.

Your entry point is **round 5's pass, the records it writes and round 5's archived probes**. Show that each does what
it says, and that every figure round 5 introduces is true.

1. **Replay the pass.**
   - Materialise `11966d19`'s copies of the 6 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 78e5fd8f:util/ad-hoc/2026-10-25_phase16_ledger_round5_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `78e5fd8f`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 11966d19 78e5fd8f`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the trio: `util/isolated_stack.bash`'s run directory and pid-file writes (`:115`, `:117`, `:380`, `:411-412`,
     `:522`); that no `*.pid` file is under `/tmp/juniper-e2e/` to the reaper's depth; the trio cascor's start date,
     its parent, and whether its command line matches `util/reap_pytest_orphans.bash`'s candidate filter (`:161`)
     and either protection key (`:88-117`); and that nothing on this host schedules the reaper;
   - canopy's `eab7cf43`: its citations and their phase, its holders, every reflog entry naming it, the amend to
     `6f04da6e`, and GitHub's answer;
   - canopy's `85415f3c` and `a967a5bd`: their citations (the ledger's `:8381` and `:8520`) and phase, their only
     holder, and GitHub's answer; and `ada8e50c`'s only holder in juniper-ml;
   - the `gc` note's account of `--auto`, `gc.auto` and `gc.autoPackLimit`, against the installed git's man pages;
   - the leg-to-worktree map (`:8052` and `:8058` the merge's, `:8053` and `:8059` the parent's), against the ledger
     and the legs' working directories;
   - the round-5 record's lane tallies and probe counts, against the round-5 report archive;
   - round 5's archive run: 21 / 0 / 2,249 of 2,270, with 2,247 recognised and 2 extractions.
3. **Round 5's probes.**
   - Each of the 21 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 4's 192.
   - Each rebuilds from its lane source (`<round-5 scratch>/lane16PR5A/probes/`, `<round-5 scratch>/lane16PR5B/probes/`)
     under the archiver's header, with no other edit.
   - Check the fixer's docstring change against the file names the archive holds and the code's glob.
4. **Round 5's archive.** Every `.py` file in round 5's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 5. Report any file that is
   none of these.
5. **Shape.** Count the cells of every table row in the 6 files, against each table's header, and report any line the
   pass added that is over 512 characters.
6. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <78e5fd8f's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
