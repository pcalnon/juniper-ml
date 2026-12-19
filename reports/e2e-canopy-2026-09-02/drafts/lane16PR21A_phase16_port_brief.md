# Lane 16P-R21A — replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners (Phase 16, round 21)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR21_common_brief.md`,
which is the only working-tree file you may read, apart from round 20's sources named in it, round 19's
`tmp/phase16-round19/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the handoffs
it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round21/lane16PR21A/`.

Your entry point is **round 20's pass, the spec builder, template assembly and generator that wrote it, the rule that
wrapped its windows, the records the pass writes (round 20's record is the last entry of Phase 16's Consensus
record), round 20's archived probes and orchestrator scripts with their two hand edits, and the two handoffs round 20
bannered**. Show that each does what it says, and that every figure round 20 introduces is true.

1. **Replay the pass.** Materialise `bc31fc3c`'s copies of the 9 files it touches in a scratch tree, run
   `git show 5c27a3a6:util/ad-hoc/2026-10-30_phase16_ledger_round20_corrections.py` there from the tree's root, and
   compare each result byte for byte with `5c27a3a6`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only bc31fc3c 5c27a3a6`.
2. **The spec builder, the template and the generator.** In a scratch root that holds `bc31fc3c`'s 9 files at their
   paths, copies of `tmp/phase16-round20/orch/`'s inputs (`r20_src_{h1025,ledger,parent,rest}.txt`,
   `r20_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_mid_static.txt`) at the same relative paths,
   round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and `5c27a3a6`'s copies of the
   generator, of `…_r20_o_r20_spec_build.py` (as `tmp/phase16-round20/o/r20_spec_build.py`) and of
   `…_r20_o_r20_build_pass.py`, run the build with `1,061 1,710 11 1`. Does it reproduce `r20_spec.txt`,
   `pass_r20_template.py.txt`, `r20_{record,archive}_wrapped.txt` and the frozen pass byte for byte?
   - For every `GROW` block: is its old text verbatim from its file, did it grow as the builder's docstring says (to
     a last line at least 80% of its width, a paragraph's end or the next block's first line), and does its new text
     hold exactly the old words with only the block's phrase pairs changed? Did any rewrap change a line's
     indentation, merge a list item, touch a table row, split a code span, or leave a short line where two blocks
     meet? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - For every `SUBLINES` block: are only the named phrases changed, and does each `\n` it inserts start a line
     indented as its neighbours?
   - Were the record's and the archive section's figures filled before wrapping, so that no line breaks short for a
     placeholder's width?
3. **The banners round 20 wrote.** The round-19 and round-20 handoffs' new SUPERSEDED banners (outside the pass,
   `tmp/phase16-round20/orch/banner_r{19,20}_handoff*.txt`) and the four the pass changes: does each reproduce by the
   span-safe rule at its paragraph's width (117 with its `> ` prefix)? Is every statement in the two new banners true
   at its date (session ids, what was false when written, what was overtaken, the merge approval)?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the f039
   script's `:30` and `:36-41`; `e2e_w3_params_driver.py:44-45`; `2026-09-04_canopy_verify_instance.bash:77-78`;
   `util/isolated_stack.bash:231-244` and `:378`; `util/reap_pytest_orphans.bash:88-89` at `f694a450` and on `main`;
   #2360's reaper's `:110-115` and `:180-186` at `96c54b9f`; the trio's stop as the copies' `README.md` and
   `MANIFEST.tsv` give it; `main` at `2e2a65cc`, the 72 commits and 277 paths since `f694a450` and their overlap with
   the branch; `git merge-tree` of `96c54b9f` with `origin/main` (two conflicted files) and the suite counts in
   `ci.yml` and `AGENTS.md` at the merge base, both heads and the merged tree (227 where 229 is right); the primaries'
   reflogs (the fetches after round 18's freeze, and the pulls of 2026-10-30 18:18:33–34Z, and what each pull brought,
   by `gh api` compares); round 18's archive record for lane `a`'s `p04` and `p18`.
   Then the record's figures: the PR's 1,061 paths (`git diff --name-only f694a450 5c27a3a6`), the link check's 1,710
   files (`tmp/phase16-round20/orch/r20_linkcheck.txt`), the 26 lane probes (19 and 7) and 11 + 1 lane-`o` files, the
   7,816 excluded (7,815 and 1) and the 1 by blob, the three CodeQL fixes in two files, the 6 G-TMP lines in 1 lane
   file and the 3 in 2 lane-`o` files, and how many archived probes there are at `5c27a3a6` (780 at `bc31fc3c`, 182 and
   598).
5. **The hand edits and the G5 account.** Lane `b`'s `p05` and lane `o`'s brief builder were edited by hand for G5:
   does each archived file equal its scratch source under the archiver's header with only the edit its marker line
   names, does the marker line give the original text truly (with `<home>` for the home directory), and does the
   edited file build the same strings? Count the G5 markers at `5c27a3a6` (the rewrite tool's and the hand edits'):
   does every statement of the account give 88 (83 and 5), alike?
6. **Round 20's probes and archive.** Each of the 37 new archived files (`…_r20_{a,b,o}_*.py`) compiles, and the
   prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its
   source (`tmp/phase16-round20/lane16PR20A/`, `…/lane16PR20B/`) under the archiver's header with only its recorded
   edits (the CodeQL fixer's, `p05`'s), and each lane-`o` file from `tmp/phase16-round20/o/`. Check
   `probe_archive_runs.md`'s Round 20 section and round 20's record against the run outputs. Does the CodeQL fixer's
   new glob match every round's archived probes and nothing else, and does its self-test pass? Read the ten markers of
   pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`, the revision `.pre-commit-config.yaml` pins) from
   pre-commit's cached copy under `~/.cache/pre-commit/`, read-only: does any file round 20 added hold one whole?
7. **Shape.** Count the cells of every table row in the 9 files against each table's header. Report every line round
   20 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record, or over 140 in the
   parent, and whether round 20's width gate saw it as frozen. Report any added line with an odd count of backticks,
   and any line round 20 added that breaks a sentence over a line shorter than its paragraph's wrap without cause.
   Then grep `5c27a3a6`'s files for every line number round 20's pass and record cite: does each still point at what it
   names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <5c27a3a6's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
