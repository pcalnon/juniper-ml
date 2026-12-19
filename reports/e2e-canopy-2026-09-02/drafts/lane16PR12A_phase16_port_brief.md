# Lane 16P-R12A — replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts (Phase 16, round 12)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR12_common_brief.md`,
which is the only working-tree file you may read, apart from round 11's and round 10's sources named in it. Your
scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round12/lane16PR12A/`.

Your entry point is **round 11's pass, the records it writes, round 11's archived probes, round 10's archived
orchestrator scripts, and the pre-commit helper's citation change**. Show that each does what it says, and that every
figure round 11 introduces is true.

1. **Replay the pass.** Materialise `6a098df8`'s copies of the 7 files it touches in a scratch tree, run
   `git show 4dcd0cd7:util/ad-hoc/2026-10-26_phase16_ledger_round11_corrections.py` there from the tree's root, and
   compare each result byte for byte with `4dcd0cd7`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 6a098df8 4dcd0cd7`.
2. **Re-derive every figure, quote and source line the pass adds**, among them:
   - `util/kill_all_pythons.bash:4`, the stack's `:599-602` and `:608`, `util/ad-hoc/2026-08-10_ea_finish_cells.bash:16`,
     and the 2026-10-10 wrappers' `POST /api/train/stop` (`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59`,
     `:65`);
   - the line pin's every move, against #2360's head (`gh api` GETs);
   - the G-TMP figures at `6a098df8` (347 lines in 107 files; 217 in nine of the branch's round passes: 206, 10 and
     1), and what they are at `4dcd0cd7`;
   - `juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`; the parent's A9 and h1021's item 9 as they now read.
3. **Round 11's probes and round 10's orchestrator scripts.** Each of the 24 compiles; the prescreen is silent on
   them and on rounds 1 to 10's 328. Each rebuilds from its source (`tmp/phase16-round11/lane16PR11A/`,
   `…/lane16PR11B/probes/`, `tmp/phase16-round10/orch/`) under the archiver's header, with no other edit than the
   CodeQL fixer's, the G5 rewrite's (its `--reverse` undoes it) and the two hand edits their header lines describe.
4. **Round 11's archive.** Check `probe_archive_runs.md`'s round-11 section against the run outputs: 21 / 0 / 3,164
   of 3,185 and 3,155 / 9 for the lanes, and 3 / 0 / 2 for round 10's orchestrator scripts.
5. **Shape.** Count the cells of every table row in the 7 files against each table's header, and report any line the
   pass added that is over 512 characters.
6. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <4dcd0cd7's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
