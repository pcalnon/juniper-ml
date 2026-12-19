# Lane 16P-R15A — replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-`o` re-archive (Phase 16, round 15)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR15_common_brief.md`,
which is the only working-tree file you may read, apart from round 14's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round15/lane16PR15A/`.

Your entry point is **round 14's pass, the records it writes (round 14's record is the last entry of Phase 16's
Consensus record), round 14's archived probes and orchestrator scripts, the G5 tool's fourth refusal, and the
re-archive of the orchestrator's scripts under a second label**. Show that each does what it says, and that every
figure round 14 introduces is true.

1. **Replay the pass.** Materialise `c5bb0300`'s copies of the 5 files it touches in a scratch tree, run
   `git show 216b4985:util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py` there from the tree's root, and
   compare each result byte for byte with `216b4985`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only c5bb0300 216b4985`.
2. **Re-derive every figure, quote and source line the pass adds**, among them (the pass's docstring lists its
   sources):
   - #2360: its state, `mergeable` and auto-merge as the pass gives them; the squash body stored when it was armed
     ("G-TMP whole scope PASS (2656 files, 452 lines)"); `main`'s ruleset and its 17 required contexts, the three
     Pre-commit jobs among them and "Verify AGENTS.md Last Updated" not, and check run 122415563626; the whole-scope
     G-TMP step at `ci.yml:169-175` at `96c54b9f`; the baseline's figures in the convention doc's §4.6 (`:159-160`),
     the CHANGELOG entry (`:18`) and `docs/REFERENCE.md:3905`;
   - #2360's convention doc §10 (`:319-321` at `96c54b9f`) and PR body (`:62`, `:69`, `:74`); the 34 `util/ad-hoc/`
     scripts at `c77b7be5` that default a path under the E2E run directory, split two ways in h1025's G-TMP step (14
     undated `e2e_*` drivers and 20 dated; 11 defaulting a run directory and 23 a results file, log or screenshot
     directory), each within #2360's baseline, and the one #2360 rewrites; `docs/REFERENCE.md:2148` and `:2268-2269`
     at `9b1f4db7` and at `c5350c98`; `util/ad-hoc/e2e_w3_params_driver.py:45`;
   - cascor 2857489's two children (2904570, 2904571) and what they hold on fds 1 and 2 (`readlink` only); the stack
     at `f694a450`: `stop_port` (`:538`), `RECURRENCE_PORT` (`:105`), `--down` (`:600`), the pre-check under
     `--with-recurrence` (`:556-560`), and the difflib map to #2360's head (`:105` → `:112`, `:213-224` → `:227-238`);
   - `tmp.mount`'s `Options=` and `tmpfiles.d(5)`'s age-by default; the leg launcher at `f694a450` (`:110`, `:113`,
     `:143-154`) and the reaper's `*.pid` read (`:103`);
   - canopy `c7846b4e`'s `src/frontend/dashboard_manager.py:6684`, `:6695`, `:6912` and `:7010`, F-CANOPY-019's own
     sentence the pass quotes, and canopy `main` `86e831f8` (canopy#770, its time, three commits past `3f0fb949`, none
     touching `src/`);
   - round 13's `r13_precommit.txt:21`, `r13_linkcheck.txt` (1,675 files) and `r13_pr_paths.txt` (799 paths), and
     round 14's own figures: 838 PR paths, the link check's 1,680 files (`r14_linkcheck.txt`), and its pre-commit run
     (`r14_precommit.txt`).
3. **The G5 tool's fourth refusal.** Run its `--self-test` (18 of 18) and read its cases. Does the new refusal fire on
   its shape (a module-level use of `Path` before the module's own `from pathlib import Path`), and only on it? Build
   a probe of the shape, and of near-misses that run correctly (a use inside a function body, a use after the import,
   a use under `if TYPE_CHECKING:`, a second import later in the module), in your scratch directory: can a shape that
   runs be refused, or one that still raises `NameError` when run pass? Check that every file in `216b4985` carrying
   the tool's marker rebuilds exactly (`rewrite(reverse(f)) == f`), and count them (83 expected). Does the tool, run
   over `216b4985`'s archived probes without `--reverse` in a scratch copy, find anything further to rewrite or refuse,
   and how many probes does it read (round 14's record says 656)?
4. **The lane-`o` re-archive.** Round 14 archived the orchestrator's five scripts twice: the first run's label named
   the E2E run directory, so those five files, never frozen, were deleted and archived again. Check, from
   `o/r14_archive_{dryrun,run}_first_label.txt` and `o/r14_archive_{dryrun,run}.txt`, that the account in
   `probe_archive_runs.md`'s Round 14 section is true; that no archived header in `216b4985` names a `/tmp` path (all
   of rounds 1 to 14's archived files, not only round 14's); and that each `…_r14_o_*.py` rebuilds from its source in
   `tmp/phase16-round14/orch/` under the archiver's header with the label it now carries.
5. **Round 14's probes.** Each of the 33 new archived files compiles; the CodeQL prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them and on rounds 1 to 13's archived probes and
   scripts. Each lane probe rebuilds from its source (`tmp/phase16-round14/lane16PR14A/`, `…/lane16PR14B/`) under the
   archiver's header, with no other edit than the CodeQL fixer's and the G5 rewrite's, if any.
6. **Round 14's archive.** Check `probe_archive_runs.md`'s Round 14 section against the run outputs: 28 / 0 / 9,497 /
   0 for the lanes, 9,318 copies and 179 not by content (151 at `c77b7be5`, 6 at `96c54b9f`, 21 copies of lane `a`'s
   own probes, and one no copy, the control); 5 / 0 / 1 / 0 for the orchestrator's scripts; the fixer's 4 alerts in 3
   files; and its G-TMP figures (6 lines in 2 of the 28 at the lines it names, 2 in one of lane `o`'s, 0 in the G5
   tool), with the copy of #2360's checker run with `--root` and that head's baseline. Is the record's "8 G-TMP lines
   in 3 files" the sum of those?
7. **Shape.** Count the cells of every table row in the 5 files against each table's header, and report any line the
   pass added that is over 512 characters, or over 120 in a file wrapped at 120 (the parent is wrapped near 140; the
   PR body draft's bullets are single lines). Report any line the pass added that breaks a sentence over a line
   shorter than its paragraph's wrap without cause.
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <216b4985's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
