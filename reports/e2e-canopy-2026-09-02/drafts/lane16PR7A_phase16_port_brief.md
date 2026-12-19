# Lane 16P-R7A — replay and re-derivation of round 6's pass, records and probes (Phase 16, round 7)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR7_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR7A/`.
Round 6's lane directories and blob listings are in the same scratchpad (below, `<scratch>`): `lane16PR6A/`,
`lane16PR6B/` and `blobs/`. Read them read-only and write nothing there.

Your entry point is **round 6's pass, the records it writes and round 6's archived probes**. Show that each does what
it says, and that every figure round 6 introduces is true.

1. **Replay the pass.**
   - Materialise `78e5fd8f`'s copies of the 5 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 9c285e55:util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `9c285e55`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 78e5fd8f 9c285e55`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the reaper: its run-directory default (`util/reap_pytest_orphans.bash:89`), candidate filter (`:161`),
     protection keys (`:88-117`) and orphan test, applied read-only to the seven listeners; which of them are
     reapable; the service-smoke skill's `.claude/skills/service-smoke/SKILL.md:155-158`; and
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`;
   - the trio's data service: `util/isolated_stack.bash` `:116`, `:355-363` and `:361-380`; what
     `/tmp/juniper-e2e/.venv-data` and `logs/` hold now; and each leg's demo flag and data URL;
   - `/tmp`'s tmpfiles line, and what an `x` line in `/etc/tmpfiles.d/` would do (the installed `tmpfiles.d` man page);
   - the five canopy commits' full ids, the two rebases' reflog dates and the 30-day arithmetic;
   - the reachability tool's fixed list (`util/ad-hoc/2026-09-24_ledger_cited_commit_reachability.py`);
   - the f035 worktree and its branch, and the launcher's `:113` (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash`);
   - canopy `main`'s move to `da08414f` (canopy#764), with `gh api` GETs;
   - the turing record, `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`: both messages,
     character for character, and their timestamps, against the transcript it names (the common brief says how);
   - the round-6 record's lane tallies and probe counts, against the round-6 report archive;
   - round 6's archive run: 25 / 0 / 2,235 of 2,260, with all 2,235 recognised.
3. **Round 6's probes.**
   - Each of the 25 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 5's 213.
   - Each rebuilds from its lane source (`<scratch>/lane16PR6A/`, `<scratch>/lane16PR6B/probes/`) under the
     archiver's header, with no other edit than the fixer's, which its header records.
4. **Round 6's archive.** Every `.py` file in round 6's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 6. Report any file that is
   none of these.
5. **Shape.** Count the cells of every table row in the 5 files, the turing record and the round-6 handoff, against
   each table's header, and report any line the pass added that is over 512 characters.
6. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <9c285e55's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
