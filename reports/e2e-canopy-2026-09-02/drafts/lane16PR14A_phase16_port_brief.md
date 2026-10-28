# Lane 16P-R14A — replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check (Phase 16, round 14)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR14_common_brief.md`,
which is the only working-tree file you may read, apart from round 13's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round14/lane16PR14A/`.

Your entry point is **round 13's pass, the records it writes (round 13's record is the last entry of Phase 16's
Consensus record), round 13's archived probes and orchestrator scripts, the G5 tool's three new refusals, and the
archive of round 12's rebuild check**. Show that each does what it says, and that every figure round 13 introduces is
true.

1. **Replay the pass.** Materialise `cc2bd0ba`'s copies of the 7 files it touches in a scratch tree, run
   `git show c5bb0300:util/ad-hoc/2026-10-28_phase16_ledger_round13_corrections.py` there from the tree's root, and
   compare each result byte for byte with `c5bb0300`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only cc2bd0ba c5bb0300`.
2. **Re-derive every figure, quote and source line the pass adds**, among them:
   - #2360: its state and auto-merge as the pass gives them; its merge base with `main` (`ff6cc37d`);
     `git merge-tree --write-tree --name-only 96c54b9f` with `db3a9087` (clean) and with `c77b7be5` (three conflicts);
     the suite counts behind `AGENTS.md`'s 228 (227 at `96c54b9f`, 226 at `c77b7be5`, 225 at `ff6cc37d`); juniper-ml#2381's
     `mergedAt`;
   - `.github/workflows/ci.yml` at `c77b7be5`: `push` only on `main` and `develop` (`:37-47`), and no checkout setting
     `ref:`;
   - the stack, `util/isolated_stack.bash` at `f694a450`: `:105`, `:117`, `:213-224`, `:379`, `:411`, `:521`,
     `:531-542`, `:556-557`, `:604-608`, and the line map to #2360's head (`:79-80` → `:82-83`, `:82-88` → `:89-95`,
     `:231-244` → `:245-258`);
   - `util/ad-hoc/2026-09-08_cascor_leg_swap.bash`: `:41`, `:43`, `:54-60`;
   - `/tmp/juniper-e2e`, by `stat` only: the demo legs' logs' last-write times (2026-10-27 12:33:36Z for `:8058`,
     13:53:01Z for `:8059`), the trio's two logs' sizes, and the data service's deleted log (its `/proc/<pid>/fd`
     links); `/usr/lib/tmpfiles.d/tmp.conf`'s line;
   - canopy#776 (`c7846b4e`, its merge time, the issues it closes), canopy `main` `3f0fb949` (its time, six commits past
     `da08414f`) and its `src/frontend/dashboard_manager.py:6684`, `:6695`, `:6880` and `:6912`;
   - the parent's changes since `f694a450` (A1's note, A9, C1, its § Verification comment), as h1025's Changed list and
     the PR body draft's Files now list them;
   - `docs/REFERENCE.md:2268-2269` at `c77b7be5`, `util/ad-hoc/e2e_seg17_topology_driver.py:122`, and the ten other
     `util/ad-hoc/` scripts said to default to `/tmp/juniper-e2e`, each within #2360's baseline
     (`tmp/phase16-round13/orch/tmp_path_literal_baseline_96c54b9f.json`);
   - round 12's `r12_precommit.txt`, `r12_linkcheck.txt` (1,670 files) and `r12_pr_paths.txt` (760 paths), and Lane
     16P-R12B's tally and round 11's "Not taken" as round 12's record now gives them;
   - `main` since round 13's launch: `ccca5e98` (#2382) and `a9a2db52` (#2383).
3. **The G5 tool's three new refusals.** Run its `--self-test` (17 of 17) and read its cases. Does each refusal fire on
   its shape (a needle line inside a multi-line string, `Path` imported only under another name, a module-level use of
   `Path` before the module's last top-level import), and only on it? Build a probe of each shape, and of a near-miss
   that runs correctly, in your scratch directory: can a shape that runs be refused, or one that still raises
   `NameError` when run pass? Check that every file in `c5bb0300` carrying the tool's marker rebuilds exactly
   (`rewrite(reverse(f)) == f`), and count them (83 expected). Does the tool, run over `c5bb0300`'s archived probes
   without `--reverse` in a scratch copy, find anything further to rewrite or refuse?
4. **Round 12's rebuild check.** Does `util/ad-hoc/2026-10-28_phase16_r12_o_g5_ast_rebuild_check.py` rebuild from
   `tmp/phase16-round12/orch/g5_ast_rebuild_check.py` under the archiver's header, with no other edit than the CodeQL
   fixer's and the G5 rewrite's, if any, and does the archived copy still run and give the count round 13's record
   gives?
5. **Round 13's probes and the orchestrator's scripts.** Each of the 33 new archived files compiles; the CodeQL
   prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them and on rounds 1 to 12's archived
   probes and scripts. Each rebuilds from its source (`tmp/phase16-round13/lane16PR13A/`, `…/lane16PR13B/`, and
   `…/orch/` for the orchestrator's three) under the archiver's header, with no other edit than the CodeQL fixer's and
   the G5 rewrite's, if any.
6. **Round 13's archive.** Check `probe_archive_runs.md`'s Round 13 section against the run outputs: 29 / 0 / 6,287 /
   0 for the lanes, 6,283 copies and 4 not by content; 3 / 0 / 1 / 0 for the orchestrator's scripts and 1 / 0 / 2 / 0
   for round 12's rebuild check; the fixer's 4 alerts in 3 files; and its G-TMP figure (0 lines in the 33 files and the
   G5 tool) with the copy of #2360's checker and that head's baseline.
7. **Shape.** Count the cells of every table row in the 7 files against each table's header, and report any line the
   pass added that is over 512 characters, or over 120 in a file wrapped at 120 (the parent is wrapped near 140; the
   PR body draft's bullets are single lines).
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <c5bb0300's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
