# Lane 16P-R11A — replay and re-derivation of round 10's pass, records, probes and docstring change (Phase 16, round 11)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md`,
which is the only working-tree file you may read, apart from round 10's sources named below. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round11/lane16PR11A/`.
Round 10's lane directories, blob listings, run outputs and the orchestrator's re-derivations are in this worktree's
gitignored `tmp/phase16-round10/` (below, `<round-10 scratch>`). Read them read-only and write nothing there.

Your entry point is **round 10's pass, the records it writes, round 10's archived probes, and the pre-commit helper's
docstring change**. Show that each does what it says, and that every figure round 10 introduces is true.

1. **Replay the pass.**
   - Materialise `0f552d03`'s copies of the 7 files the pass touches in a scratch tree, at their repository paths.
   - Run `git show 6a098df8:util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py` there, from the tree's root.
   - Compare each result byte for byte with `6a098df8`'s copy.
   - Say whether the pass's own docstring and `--check` are accurate, and whether its docstring's list of what lies
     outside the pass is complete against `git diff --name-only 0f552d03 6a098df8`.
2. **Re-derive every figure, quote and source line the pass adds.** Check, among others:
   - the G-TMP figures with juniper-ml#2360's own checker (read with `gh api` GETs; its scope at `:100-101`): 222 lines
     in 84 files at `76d5f2c7`, 123 in seven passes (115 inside their substitution strings, 8 in their docstrings);
     293 in 94 at `0f552d03`, 177 in eight passes (168 and 9); and what they are at `6a098df8`;
   - the `TMPDIR` bound: `multiprocessing/connection.py:82-83`, `util.py:179-183`, `forkserver.py:165-167` and
     `tempfile.py:164-174`, `:197-221` in `JuniperCascor1`, and the 107-byte bind limit, measured as the common brief
     allows;
   - the launcher's `:58`, `:67-70`, `:77-78`, `:92-97`, `:108-109`, `:114` and `:136-154`; the legs README's `:21-26`
     and `:111-113`; `util/ad-hoc/restart_leg_preserving_env.py`;
   - the stack's `:86-88`, `:368`, `:379`, `:521`, `:556-560` and `:572-576`; the reaper's `:110-117` and `:161`;
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash`'s `:35-36` and `:50-52`; A1's example's `FORBIDDEN_PORTS` (`:63`);
   - the canopy verify worktrees' `src/logs` link and canopy's `.gitignore:14`; the ledger's `:2638-2639`;
   - #2360's moves of the lines Phase 16 cites (the new "Who, and from what" pin);
   - `tests/test_tmp_path_literal_check.py:503-506` at #2360's head; the hook's `:285` and the checker's `:437-438`;
     the gitleaks hook's `:312-326`;
   - the G5 records' literals (round 8's `b_p03` and `b_p06`, round 9's `b_p01` and `b_p04`).
3. **Round 10's probes.**
   - Each of the 21 compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
     them and on rounds 1 to 9's 307.
   - Each rebuilds from its lane source (`<round-10 scratch>/lane16PR10A/`, `<round-10 scratch>/lane16PR10B/probes/`)
     under the archiver's header, with no other edit than the CodeQL fixer's (which its header records) and, for lane
     `b`'s `p09`, the hand edit its header line describes.
4. **The docstring change.** The pre-commit helper's two reasons for `git add -A`, and its link-check reason, match
   pre-commit's, the gitleaks hook's and the link checker's behaviour.
5. **Round 10's archive.** Every `.py` file in round 10's two lane directories must be archived, or be a copy the
   listings recognise, or match one of the excludes `probe_archive_runs.md` lists for round 10. Report any file that is
   none of these, and check the record's 21 / 0 / 8,658 of 8,679 and its 8,651 / 7.
6. **Shape.** Count the cells of every table row in the 7 files and in the round-10 handoff, against each table's
   header, and report any line the pass added that is over 512 characters.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <6a098df8's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
