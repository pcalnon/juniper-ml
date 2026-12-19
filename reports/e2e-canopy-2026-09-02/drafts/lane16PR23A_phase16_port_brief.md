# Lane 16P-R23A — replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners (Phase 16, round 23)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR23_common_brief.md`,
which is the only working-tree file you may read, apart from round 22's sources named in it, rounds 19 to 21's
`tmp/phase16-round19/` to `tmp/phase16-round21/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md`
it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round23/lane16PR23A/`.

Your entry point is **round 22's pass, the spec builder, template assembly and generator that wrote it, the rules
that wrapped and grew its windows, the records the pass writes (round 22's record is the last entry of Phase 16's
Consensus record), round 22's archived probes and orchestrator scripts with their two hand edits, and the eight
banners round 22 wrote or changed**. Show that each does what it says, and that every figure round 22 introduces is
true.

1. **Replay the pass.** Materialise `1b79662c`'s copies of the 12 files it touches in a scratch tree, run
   `git show 7be65215:util/ad-hoc/2026-11-01_phase16_ledger_round22_corrections.py` there from the tree's root, and
   compare each result byte for byte with `7be65215`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 1b79662c 7be65215`.
2. **The spec builder, the template and the generator.** In a scratch root that holds `1b79662c`'s 12 files at their
   paths, copies of `tmp/phase16-round22/orch/`'s inputs (`r22_src_{h1025,ledger,parent,rest}.txt`,
   `r22_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `7be65215`'s copies of the generator, of `…_r22_o_r22_spec_build.py` (as `tmp/phase16-round22/o/r22_spec_build.py`),
   of `…_r22_o_r22_wrap_q.py` (as `tmp/phase16-round22/o/r22_wrap_q.py`) and of `…_r22_o_r22_build_pass.py`, run the
   build with `1,166 1,720 20 0`. Does it reproduce `r22_spec.txt`, `pass_r22_template.py.txt`,
   `r22_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r22_build_stdout.txt` and the frozen pass byte for
   byte?
   - **The builder's changes.** Test each against round 21's builder on known inputs: the window-start warning after
     an item's first line whose content begins at the continuation indent; the fence, `~~~`, bare `>` and HTML-start
     openers, both as growth stops and as refused continuation lines; the `max end` stop label; the comment's account
     of what markdownlint lints (`.pre-commit-config.yaml`'s top-level `exclude` and markdownlint's own). Is each
     sound? Does `…_r22_o_r22_test_builder.py` test what its docstring says, and do its controls fail for round 21's
     builder for the right reason? Did any window rewrap text it should not have (a line with a code span wider than
     the width, a list item, a table row, a fence, a heading)?
   - For every `GROW` block: is its old text verbatim from its file, did it grow as the builder's docstring says, and
     does its new text hold exactly the old words with only the block's phrase pairs changed? Did any rewrap change a
     line's indentation, merge a list item, touch a table row or split a code span? Is any short line left at a
     window's start or end where the next text fits? The archive record's last window appends the Round 22 section
     (`{{+ R22_ARCHIVE}}`): is it placed, spaced and terminated as the file's other sections are? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - For every `SUBLINES` block: are only the named phrases changed, and does each `\n` it inserts start a line
     indented as its neighbours?
   - Were the record's, the archive section's and the docstring's figures filled before wrapping, so that no line
     breaks short for a placeholder's width?
3. **The banners.** The round-22 handoff's new SUPERSEDED banner (outside the pass,
   `tmp/phase16-round22/orch/banner_r22_handoff*.txt` and `banner_r22_repl.txt`) and the seven the pass changes
   (the round-13, round-14, round-15, round-16, round-18 and round-19 frozen handoffs and the round-21 reports-in
   handoff): does each reproduce by the builder's rule at 117 with its `> ` prefix, one space after `>`? Is every
   statement in them true at its date: the sessions and their transcripts' times (the common brief allows names,
   sizes, times and record types), the round-22 handoff's own time (its writer's copy's `stat`), what was false when
   written, what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the HEAD
   and `origin/main` reflogs of the eleven repositories directly under `Juniper/` (read as files); every round handoff
   with its paragraphs joined; `.pre-commit-config.yaml`'s top-level `exclude` (`:41-62`) and markdownlint's
   (`:248-249`); the ten markers of the cached `detect-private-key`; `util/isolated_stack.bash:60-66` and `:128`,
   `2026-09-04_canopy_verify_instance.bash:77-78` and `:90`, `e2e_f039_await_cascade.bash:30`, `e2e_poll_status.py:70`,
   `e2e_seg16_dataset_driver.py:568`, and F-E2E-008; §6 of #2360's convention doc at `96c54b9f` (`:256-271`), the
   trio-stop copies' `README.md`, and every file that cites `2026-10-30-trio-stop` at `1b79662c` and at `50d2b229`;
   `diff -q -Z` on known-answer pairs; the demo copies' sha256; the stopping session's handoff on `main` (`:31`,
   `:35`); Lane 16P-R21B's question 1 in round 21's reports; round 19's scratch tools against their archived bodies;
   `main` at `117d20d5` and `50d2b229`, its 78 commits and 291 paths since `f694a450` and their overlap with the
   branch; `git merge-tree` of `96c54b9f` with each and the suite counts; the open PRs' paths; and canopy, cascor and
   data `main`. Then the record's figures: the PR's 1,166 paths (`git diff --name-only f694a450 7be65215`), the link
   check's 1,720 files (`tmp/phase16-round22/orch/r22_linkcheck.txt`), the 30 lane probes (17 and 13) and 20 + 0
   lane-`o` files, the 2,835 excluded (2,833 and 2) and the by-blob 2, the four predicted CodeQL alerts in four files
   and the three fixed in three, the 5 G-TMP lines in 3 lane files and lane `o`'s 1, and how many archived probes
   there are at `7be65215` (860 at `1b79662c`, 182 and 678).
5. **The hand edits and the G5 account.** Lane `a`'s `p05` was edited by hand for CodeQL, and lane `o`'s
   `…_r22_o_r22_build_common_brief.py` by hand for G5: does each archived file equal its scratch source under the
   archiver's header with only the edit its marker line names, and does each marker line give the original text
   truly? Does the edited brief builder still build the round-22 common brief byte for byte on this host? Count the
   G5 markers at `7be65215`: does every statement of the account give 91 (85 and 6), alike?
6. **Round 22's probes and archive.** Each of the 50 new archived files (`…_r22_{a,b}_*.py`, `…_r22_o_*.py`) compiles,
   and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds
   from its source (`tmp/phase16-round22/lane16PR22A/`, `…/lane16PR22B/`) under the archiver's header with only its
   recorded edits (the CodeQL fixer's, `p05`'s, the G5 tool's), and each lane-`o` file from `tmp/phase16-round22/o/`.
   Does the first lane-`o` archive (`tmp/phase16-round22/orch/o_first_archive/`) differ from the final one only in
   its header lines? Check `probe_archive_runs.md`'s Round 22 section and round 22's record against the run outputs.
   Read the ten markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached
   copy, read-only: does any file round 22 added hold one whole?
7. **Shape.** Count the cells of every table row in the 12 files against each table's header. Report every line
   round 22 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record, or over 140 in the
   parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any line round 22 added
   that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep `7be65215`'s files
   for every line number round 22's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <7be65215's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
