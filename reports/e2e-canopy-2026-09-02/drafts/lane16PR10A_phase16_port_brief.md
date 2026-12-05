# Lane 16P-R10A — replay and re-derivation of round 9's pass, records, probes and docstring changes (Phase 16, round 10)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR10_common_brief.md`,
which is the only working-tree file you may read, apart from round 9's lane sources named below. Your scratch
directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round10/lane16PR10A/`.
Round 9's lane directories, blob listings and run outputs are in this worktree's gitignored
`tmp/phase16-round9/` (below, `<round-9 scratch>`): `lane16PR9A/`, `lane16PR9B/`, `blobs/`,
`r9_archive_{dryrun,run}.txt` and `r9_precommit.txt`. Read them read-only and write nothing there.

Your entry point is **round 9's pass, the records it writes, round 9's archived probes, and the archiver's and the
pre-commit helper's docstring changes**. Show that each does what it says, and that every figure round 9 introduces is
true.

1. **Replay the pass.**
   - Materialise `76d5f2c7`'s copies of the 8 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 0f552d03:util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `0f552d03`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 76d5f2c7 0f552d03`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the launcher's `:67-70`, `:77-78`, `:97`, `:109` and `:122-127`, and the legs README's `:25-26`;
   - Python 3.14's `multiprocessing/util.py` socket-path fallback in `JuniperCascor1`, and the 80-character figure;
   - the stack's `:557-576` and `:567-570`; `util/ad-hoc/e2e_canopy_leg_restart.bash`'s `:36` and `:50-70`;
     `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and `util/ad-hoc/e2e_f039_relaunch_canopy.bash`'s pid-file kills;
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`; A1's example wrapper's `:42` and `:49-50`; the reaper's
     `:113-117`;
   - the link checker's `rglob` (`juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`) and the hook's
     arguments (`.pre-commit-config.yaml:264-284`);
   - the G-TMP exposure, 222 lines in 84 files at `76d5f2c7`: re-count it with juniper-ml#2360's checker, read with
     `gh api` GETs, and say what it is at `0f552d03`;
   - every count the pass changed (four to five helpers; 70 to 83 rewritten probes; round 8's and 9's archive figures).
3. **Round 9's probes.**
   - Each of the 21 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 8's 286.
   - Each rebuilds from its lane source (`<round-9 scratch>/lane16PR9A/`, `<round-9 scratch>/lane16PR9B/`) under the
     archiver's header, with no other edit than the CodeQL fixer's (which its header records), the home-path
     rewrite's for six of lane `b`'s (its `--reverse` undoes it), and, for `r9_b_p04`, the hand edit its marker line
     describes.
4. **The two docstring changes.** The archiver's says what is true of rounds 1 to 7 and from round 8; the pre-commit
   helper's reason for `git add -A` and its link-check instruction match pre-commit's and the hook's behaviour.
5. **Round 9's archive.** Every `.py` file in round 9's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 9. Report any file that is
   none of these, and check the record's 21 / 0 / 2,203 of 2,224 and its 2,202 / 1.
6. **Shape.** Count the cells of every table row in the 8 files, against each table's header, and report any line the
   pass added that is over 512 characters.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <0f552d03's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
