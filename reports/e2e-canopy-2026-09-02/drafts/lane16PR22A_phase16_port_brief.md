# Lane 16P-R22A — replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners (Phase 16, round 22)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR22_common_brief.md`,
which is the only working-tree file you may read, apart from round 21's sources named in it, rounds 19 and 20's
`tmp/phase16-round19/` and `tmp/phase16-round20/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md`
it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round22/lane16PR22A/`.

Your entry point is **round 21's pass, the spec builder, template assembly and generator that wrote it, the rules
that wrapped and grew its windows, the records the pass writes (round 21's record is the last entry of Phase 16's
Consensus record), round 21's archived probes and orchestrator scripts with the one hand edit, and the nine banners
round 21 wrote or changed**. Show that each does what it says, and that every figure round 21 introduces is true.

1. **Replay the pass.** Materialise `5c27a3a6`'s copies of the 13 files it touches in a scratch tree, run
   `git show 1b79662c:util/ad-hoc/2026-11-01_phase16_ledger_round21_corrections.py` there from the tree's root, and
   compare each result byte for byte with `1b79662c`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 5c27a3a6 1b79662c`.
2. **The spec builder, the template and the generator.** In a scratch root that holds `5c27a3a6`'s 13 files at their
   paths, copies of `tmp/phase16-round21/orch/`'s inputs (`r21_src_{h1025,ledger,parent,rest}.txt`,
   `r21_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `1b79662c`'s copies of the generator, of `…_r21_o_r21_spec_build.py` (as `tmp/phase16-round21/o/r21_spec_build.py`),
   of `…_r21_o_r21_wrap_q.py` (as `tmp/phase16-round21/o/r21_wrap_q.py`) and of `…_r21_o_r21_build_pass.py`, run the
   build with `1,110 1,715 17 0`. Does it reproduce `r21_spec.txt`, `pass_r21_template.py.txt`,
   `r21_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt` and the frozen pass byte for byte?
   - **The builder's changes.** Test each against round 20's builder on known inputs: the `q` wrap's single space; the
     `#` test (a continuation line may begin `#2360's`, and never at column 0); the `>  ` lines a `q` window accepts;
     the window-end rule (a window grows past 80% while the next line's first token still fits); the stated last line;
     the window-start warning. Is each sound, and did any of them let a window rewrap text it should not have (a line
     with a code span wider than the width, a list item, a table row, a fence, a heading)?
   - For every `GROW` block: is its old text verbatim from its file, did it grow as the builder's docstring says, and
     does its new text hold exactly the old words with only the block's phrase pairs changed? Did any rewrap change a
     line's indentation, merge a list item, touch a table row or split a code span? Is any short line left at a
     window's start or end where the next text fits (the builder now claims none at an end)? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - For every `SUBLINES` block: are only the named phrases changed, and does each `\n` it inserts start a line
     indented as its neighbours?
   - Were the record's, the archive section's and the docstring's figures filled before wrapping, so that no line
     breaks short for a placeholder's width?
3. **The banners.** The round-21 handoff's new SUPERSEDED banner (outside the pass,
   `tmp/phase16-round21/orch/banner_r21_handoff*.txt`) and the eight the pass changes (round-12-frozen, round-12
   reports-in, round-13-frozen, round-14-frozen, round-15-frozen, round-18, round-19 and round-20 handoffs): does each
   reproduce by the builder's rule at 117 with its `> ` prefix, one space after `>`? Is every statement in them true at
   its date: the sessions and their transcripts' times (the common brief allows names, sizes, times and record types),
   what was false when written, what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   stopping session's handoff on `main` (`:31`, `:35`) and its notice of 2026-10-30 08:22:46Z (the transcript record
   the common brief allows); §6 of #2360's convention doc at `96c54b9f` (`:256-271`); `e2e_p1wave_redrive.py:84` and
   `:742`, `e2e_f037_ab_premerge_leg.bash:27` and `:32`, `2026-09-04_canopy_verify_instance.bash:77-78`, and the CodeQL
   fixer's `main()` (`:299`) and `mktemp -d` (`:327`); this host's `diff -q -Z` and `-b` on known-answer pairs in both
   orders; the transcripts' times and `eec35eb6`'s slug; `main` at `7b3e622e`, its 76 commits and 287 paths since
   `f694a450` and their overlap with the branch; `git merge-tree` of `96c54b9f` with it and the suite counts; the
   primaries' reflogs (no HEAD moved since 2026-10-30 18:18:34Z; the fetches since; the sweeps of 2026-10-26, -29 and
   -30, their repositories, times and order); and canopy, cascor and data `main`. Then the record's figures: the PR's
   1,110 paths (`git diff --name-only f694a450 1b79662c`), the link check's 1,715 files
   (`tmp/phase16-round21/orch/r21_linkcheck.txt`), the 26 lane probes (20 and 6) and 17 + 0 lane-`o` files, the 2,699
   excluded (2,696 and 3) and the by-blob 1 and 2, the seven predicted CodeQL alerts in five files and the six fixed in
   four, the one G-TMP line, the demo legs' copies (by `stat` and `sha256sum` of the copies, and `stat` alone of their
   sources), and how many archived probes there are at `1b79662c` (817 at `5c27a3a6`, 182 and 635).
5. **The hand edit and the G5 account.** Lane `a`'s `p05` was edited by hand for CodeQL: does the archived file equal
   its scratch source under the archiver's header with only the edit its marker line names, and does the marker line
   give the original text truly? Count the G5 markers at `1b79662c`: does every statement of the account still give
   88 (83 and 5), alike?
6. **Round 21's probes and archive.** Each of the 43 new archived files (`…_r21_{a,b}_*.py`, `…_r21_o_*.py`) compiles,
   and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds
   from its source (`tmp/phase16-round21/lane16PR21A/`, `…/lane16PR21B/`) under the archiver's header with only its
   recorded edits (the CodeQL fixer's, `p05`'s), and each lane-`o` file from `tmp/phase16-round21/o/`. Check
   `probe_archive_runs.md`'s Round 21 section and round 21's record against the run outputs. Does the CodeQL fixer's
   comment now describe its glob truly, and does its self-test pass? Read the ten markers of pre-commit's
   `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy under `~/.cache/pre-commit/`,
   read-only: does any file round 21 added hold one whole?
7. **Shape.** Count the cells of every table row in the 13 files against each table's header. Report every line
   round 21 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record, or over 140 in the
   parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any line round 21 added
   that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep `1b79662c`'s files
   for every line number round 21's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <1b79662c's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
