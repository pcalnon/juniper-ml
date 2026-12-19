# Lane 16P-R8A — replay and re-derivation of round 7's pass, records, probes and gate helpers (Phase 16, round 8)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR8_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8A/`.
Round 7's lane directories and blob listings are in the round-6/7 session's scratchpad,
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/`
(below, `<round-7 scratch>`): `lane16PR7A/`, `lane16PR7B/` and `blobs/`. Read them read-only and write nothing there.

Your entry point is **round 7's pass, the records it writes, round 7's archived probes and the four gate helpers**.
Show that each does what it says, and that every figure round 7 introduces is true.

1. **Replay the pass.**
   - Materialise `9c285e55`'s copies of the 10 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 33d3605e:util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `33d3605e`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 9c285e55 33d3605e`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the reaper's two roots and their defaults (`util/reap_pytest_orphans.bash:88-89`), its scan depth, its
     candidate filter (`:161`), its orphan test, and which of the seven listeners are reapable today;
   - the guard: `util/soak_run_probe.py:329-342`, and whether a pid file at
     `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` is read by every reaper run, whatever
     `TMPDIR` is, and is out of `/tmp`'s aging;
   - the callers and pattern killers: `.claude/skills/service-smoke/SKILL.md:155-158`,
     `.claude/skills/ui-test-author/SKILL.md:100`, both skills' `disable-model-invocation`,
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`, `util/kill_all_pythons.bash:4` and `util/juniper_worker_kill.bash:4`;
   - `util/isolated_stack.bash` `:86`, `:116`, `:355-363`, `:361-380`, `:368` and `:608`; the launcher's `:53`, `:113` and
     `:133-155` (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash`);
   - the cleanup procedure's Step 3 fetch and Phase 7 pull
     (`notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`), and the trio canopy's working directory;
   - `/usr/lib/tmpfiles.d/tmp.conf`'s bytes, `/tmp`'s mount options in `/proc/mounts`, and what the installed
     `tmpfiles.d` man page says of the age and of an `x` line;
   - #2263's head and commits, and that GitHub has neither Phase 12 freeze (`gh api` GETs);
   - the round-7 record's lane tallies and probe counts, against the round-7 report archive;
   - round 7's archive run: 20 / 0 / 256 of 276, with 254 recognised and 2 reconstructions.
3. **Round 7's probes.**
   - Each of the 20 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 6's 238.
   - Each rebuilds from its lane source (`<round-7 scratch>/lane16PR7A/`, `<round-7 scratch>/lane16PR7B/`) under the
     archiver's header, with no other edit than the fixer's, which its header records.
4. **The gate helpers.** Each does what its docstring says: the table-cell counter's logic is the round-5/6 scratch
   form's; the scanner's pattern is unchanged by its one split; the by-content checker reproduces round 7's 254 / 2;
   and the wrapper builds the archiver's command as round 7's scratch wrapper did.
5. **Round 7's archive.** Every `.py` file in round 7's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 7. Report any file that is
   none of these.
6. **Shape.** Count the cells of every table row in the 10 files, against each table's header, and report any line the
   pass added that is over 512 characters.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <33d3605e's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
