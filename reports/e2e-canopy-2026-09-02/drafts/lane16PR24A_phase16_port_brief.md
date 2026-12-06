# Lane 16P-R24A — replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners (Phase 16, round 24)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR24_common_brief.md`,
which is the only working-tree file you may read, apart from round 23's sources named in it, rounds 19 to 22's
`tmp/phase16-round19/` to `tmp/phase16-round22/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md`
it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round24/lane16PR24A/`.

Your entry point is **round 23's pass, the spec builder, template assembly and generator that wrote it, the rules
that wrapped and grew its windows, the records the pass writes (round 23's record is the last entry of Phase 16's
Consensus record), round 23's archived probes and orchestrator scripts with their hand edit, and the four banners
round 23 wrote or changed**. Show that each does what it says, and that every figure round 23 introduces is true.

1. **Replay the pass.** Materialise `7be65215`'s copies of the 7 files it touches in a scratch tree, run
   `git show da8a682d:util/ad-hoc/2026-11-03_phase16_ledger_round23_corrections.py` there from the tree's root, and
   compare each result byte for byte with `da8a682d`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 7be65215 da8a682d`.
2. **The spec builder, the template and the generator.** In a scratch root that holds `7be65215`'s 7 files at their
   paths, copies of `tmp/phase16-round23/orch/`'s inputs (`r23_src_{h1025,ledger,parent,rest}.txt`,
   `r23_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `da8a682d`'s copies of the generator, of `…_r23_o_r23_spec_build.py` (as `tmp/phase16-round23/o/r23_spec_build.py`),
   of `…_r23_o_r23_wrap_q.py` (as `tmp/phase16-round23/o/r23_wrap_q.py`) and of `…_r23_o_r23_build_pass.py`, run the
   build with `1,222 1,726 19 0`. Does it reproduce `r23_spec.txt`, `pass_r23_template.py.txt`,
   `r23_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r23_build_stdout.txt` and the frozen pass byte for
   byte?
   - **The builder's change.** Test it against round 22's builder on known inputs: a `>` followed by a non-space
     (`>=0.6.0`) as a growth stop and as a refused continuation line's start. Is it sound, and does it stop anything
     CommonMark would not read as a block quote? Does `…_r23_o_r23_test_builder.py` test what its docstring says (T1
     to T4), does T2 assert the `max end` label in the builder's own stdout so that a builder without the fix fails
     it, and do T3 and T4 fail for round 22's builder for the right reason? Did any window rewrap text it should not
     have (a line with a code span wider than the width, a list item, a table row, a fence, a heading)? Check the two
     `max end` windows (h1025 `:418-425` and the ledger `:15957-15963`, at `7be65215`) and the long reflows (h1025
     `:141-184` and `:231-303`, the ledger `:15994-16013`, the parent `:544-580`, all at `7be65215`).
   - For every `GROW` block: is its old text verbatim from its file, did it grow as the builder's docstring says, and
     does its new text hold exactly the old words with only the block's phrase pairs changed? Did any rewrap change a
     line's indentation, merge a list item, touch a table row or split a code span? Is any short line left at a
     window's start or end where the next text fits? The archive record's last window appends the Round 23 section
     (`{{+ R23_ARCHIVE}}`), the separate append block of the first sources folded into it: is the section placed,
     spaced and terminated as the file's other sections are? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - For every `SUBLINES` block: are only the named phrases changed, and does each `\n` it inserts start a line
     indented as its neighbours? The ledger's round-22 "Not taken" line was wrapped outside the spec, by the archived
     `…_r23_o_r23_wrap_q.py`: does it reproduce by that rule?
   - Were the record's, the archive section's and the docstring's figures filled before wrapping, so that no line
     breaks short for a placeholder's width?
3. **The banners.** The two round-23 handoffs' new SUPERSEDED banners (outside the pass,
   `tmp/phase16-round23/orch/banner_{r23rp,h1103}{,_q,_repl}.txt`) and the two the pass changes (the round-21 and
   round-22 reports-in handoffs): does each reproduce by the builder's rule at 117 with its `> ` prefix, one space
   after `>`? Is every statement in them true at its date: the sessions and their transcripts' times (the common brief
   allows names, sizes, times and record types), each round-23 handoff's own time (its writer's copy's `stat`), what
   was false when written, what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   eleven primaries' HEAD reflogs (read as files) for O13's pulls, their order and whole seconds, and the HEAD and
   `origin/main` reflogs since round 22's freeze; `git grep -l 2026-10-30-trio-stop` at `50d2b229` and `ab5eda6d`, and
   round 21's pass's `:11`; canopy `25c5c887`'s `src/backend/cascor_service_adapter.py` (`:239`, `:1003-1033`,
   `:1365-1373`, `:1382`, `:1817-1820`), the same file at `4f69524b` and its change at `63fe4b6d`, juniper-cascor-client's
   `update_params` (`client.py:419`, `:527-528`) and cascor's `src/api/routes/training.py:238`, and the launcher's
   `:79-89` and `:90`; `e2e_m16_glow_instrument.py:261`, `e2e_f039_rebuild_instrument.py:200` and
   `e2e_f039_topoprobe_instrument.py:300`; `util/isolated_stack.bash:60-66` and `:128` at `7be65215` and `96c54b9f`;
   the demo copies and the four legs' guards; `main` at `ab5eda6d`, its 79 commits and 294 paths since `f694a450` and
   their overlap with the branch; `git merge-tree` of `96c54b9f` with it, its three conflicts and the suite counts;
   the open PRs' paths (71 counted by PR, 67 distinct); canopy, cascor and data `main`; and the two round-23 handoffs'
   copies and the transcripts' times. Then the record's figures: the PR's 1,222 paths
   (`git diff --name-only f694a450 da8a682d`), the link check's 1,726 files (`tmp/phase16-round23/orch/r23_linkcheck.txt`),
   the 30 lane probes (21 and 9) and 19 + 0 lane-`o` files, the 2,770 excluded (2,761 and 9) and the by-blob 3 and 6,
   the seven predicted CodeQL alerts in four files and all seven fixed, the G-TMP line in lane `a`'s `p21`, and how
   many archived probes there are at `da8a682d` (910 at `7be65215`, 182 and 728).
5. **The hand edit and the G5 account.** Lane `a`'s `p08` was edited by hand for G5, and its `p06` rewritten by the
   G5 tool: does the archived `p08` equal its scratch source under the archiver's header with only the edit its marker
   line names, and does its marker line give the original text truly? Does `p06`'s `--reverse` give
   `tmp/phase16-round23/r23_g5_before_p06.py.txt`? Count the G5 markers at `da8a682d`: does every statement of the
   account give 93 (86 and 7), alike?
6. **Round 23's probes and archive.** Each of the 49 new archived files (`…_r23_{a,b}_*.py`, `…_r23_o_*.py`) compiles,
   and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds
   from its source (`tmp/phase16-round23/lane16PR23A/`, `…/lane16PR23B/`) under the archiver's header with only its
   recorded edits (the CodeQL fixer's, `p06`'s, `p08`'s), and each lane-`o` file from `tmp/phase16-round23/o/`. Check
   `probe_archive_runs.md`'s Round 23 section and round 23's record against the run outputs. Read the ten markers of
   pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any
   file round 23 added hold one whole?
7. **Shape.** Count the cells of every table row in the 7 files and the two new handoffs against each table's header.
   Report every line round 23 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any
   line round 23 added that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep
   `da8a682d`'s files for every line number round 23's pass and record cite: does each still point at what it names,
   or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <da8a682d's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
