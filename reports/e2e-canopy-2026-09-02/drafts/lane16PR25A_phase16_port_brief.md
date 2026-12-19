# Lane 16P-R25A — replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane `o` and banners (Phase 16, round 25)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR25_common_brief.md`,
which is the only working-tree file you may read, apart from round 24's sources named in it, rounds 19 to 23's
`tmp/phase16-round19/` to `tmp/phase16-round23/` (read-only), `tmp/phase16-round25/orch/r24f_before_banner.md`, the
trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round25/lane16PR25A/`.

Your entry point is **round 24's pass, the spec builder, its test, the template assembly and generator that wrote
it, the rules that wrapped and grew its windows, the records the pass writes (round 24's record is the last entry of
Phase 16's Consensus record, and the archive record's Round 24 section), round 24's archived probes and orchestrator
scripts, and the four banners round 24 wrote or changed**. Show that each does what it says, and that every figure
round 24 introduces is true.

1. **Replay the pass.** Materialise `da8a682d`'s copies of the 8 files it touches in a scratch tree, run
   `git show c356c26c:util/ad-hoc/2026-11-03_phase16_ledger_round24_corrections.py` there from the tree's root, and
   compare each result byte for byte with `c356c26c`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, and whether its list of what lies outside the pass is complete against
   `git diff --name-only da8a682d c356c26c`.
2. **The spec builder, its test, the template and the generator.** In a scratch root that holds `da8a682d`'s 8 files
   at their paths, copies of `tmp/phase16-round24/orch/`'s inputs (`r24_src_{h1025,ledger,parent,rest}.txt`,
   `r24_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `c356c26c`'s copies of the generator, of `…_r24_o_r24_spec_build.py` (as `tmp/phase16-round24/o/r24_spec_build.py`),
   of `…_r24_o_r24_wrap_q.py` (as `tmp/phase16-round24/o/r24_wrap_q.py`) and of `…_r24_o_r24_build_pass.py`, run the
   build with `1,278 1,731 19 0`. Does it reproduce `r24_spec.txt`, `pass_r24_template.py.txt`,
   `r24_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r24_build_stdout.txt` and the frozen pass byte for
   byte?
   - **The builder's change.** Round 24's builder differs from round 23's in a comment only. Diff the two archived
     builders (`…_r23_o_r23_spec_build.py`, `…_r24_o_r24_spec_build.py`) and say whether anything but that comment
     and the docstring changed. Does `…_r24_o_r24_test_builder.py` test what its docstring says (T1 to T5)? Does T5's
     comparison hold only if the code is the same (would it pass a builder whose code differs, or fail one whose
     code is the same)? Do T3 and T4 now assert round 22's builder's failure, and fail for the right reason? Does T1
     assert both `max end` stops in the builder's own stdout? Rerun the test from a scratch copy and compare its output
     with `tmp/phase16-round24/o/r24_test_builder_stdout.txt`.
   - **The windows** (`r24_build_stdout.txt` lists them, at `da8a682d`): the `max end` window (h1025 `:417-421`), the
     long reflows (h1025 `:459-474` and `:601-614`, the ledger `:16119-16150` and `:16304-16314`, the parent
     `:557-583`), the seam window that only rewraps (the ledger `:15828-15829`) and the PR body draft's line split in
     two (`:40`). For each: is its old text verbatim from its file, did it grow as the builder's docstring says, and
     does its new text hold exactly the old words with only the block's phrase pairs changed? Did any rewrap change a
     line's indentation, merge a list item, touch a table row, a fence or a heading, or split a code span? Is any short
     line left at a window's start or end where the next text fits? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - **The appends.** Round 24's record rides on an `EXACT` block in the ledger (`+ R24_RECORD`) and the Round 24
     archive section on one over the archive record's last two lines (`+ R24_ARCHIVE`): is each placed, spaced and
     terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures filled
     before wrapping, so that no line breaks short for a placeholder's width? The docstring's build printed
     `widest 121, over [1]`: which line is that, and does it matter for a `.py` file?
   - **The in-place changes**, outside the windows: the Supersedes line's and the Changed list's names in h1025, and
     the PR body draft's Files. Are only the named phrases changed, and does each `\n` inserted start a line indented
     as its neighbours?
3. **The banners.** The round-24 reports-in handoff's new SUPERSEDED banner (outside the pass,
   `tmp/phase16-round24/orch/banner_r24rp{,_q,_repl}.txt`) and the three the pass changes (the round-21 and round-23
   reports-in handoffs and h1103): does each reproduce by the builder's rule at 117 with its `> ` prefix, one space
   after `>`? Is every statement in them true at its date: the sessions and their transcripts' times and prompts (the
   common brief allows names, sizes, times, record types, and each plain-string prompt's time, length, compaction flag
   and approval phrase), each handoff's own time (`r24rp_before_banner.md`'s `stat`), what was false when written,
   what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: `git grep
   -l` of the demo copies' names and of `2026-10-30-trio-stop` at `da8a682d` (17 and 23 files), and the round handoffs
   and records that name the demo copies; the eleven primaries' HEAD and `origin/main` reflogs (read as files) for
   the fetches of 2026-11-03, the pulls since 2026-10-20 and the stamps of 2026-10-30; canopy `25c5c887`'s
   `src/backend/cascor_service_adapter.py:1022-1032` and `src/frontend/components/connection_indicator.py:102-108`,
   and cascor `d042de23`'s `src/api/websocket/control_stream.py:108-163`, `control_security.py:84-143` and
   `src/api/settings.py:641-643`; `util/ad-hoc/e2e_cascor_leg_restart.bash:22-25` and
   `e2e_cascor_leg_supervise.bash:61-64`; the transcripts of sessions `9adbbd54` and `e58a9d38`, for the prompts that
   carried the merge approval; `main` at `6201f94b`, its 80 commits and 299 paths since `f694a450` and their overlap
   with the branch; `git merge-tree` of `96c54b9f` with it and its three conflicts; the open PRs' paths (66 counted by
   PR, 64 distinct); canopy, cascor and data `main`; and the round-24 handoff's copy. Then the record's figures: the
   PR's 1,278 paths (`git diff --name-only f694a450 c356c26c`), the link check's 1,731 files
   (`tmp/phase16-round24/orch/r24_linkcheck.txt`), G5's 3,189 files and the prescreen's 1,067 `.py` paths, the 31
   lane probes (16 and 15) and 19 + 0 lane-`o` files, the 5,616 excluded (5,604 recognised by content and 12 not; by
   blob 5 copies and 7 not), the four predicted CodeQL alerts in four files and all four fixed, the 2 G-TMP lines in
   lane `b`'s `p03`, and how many archived probes there are at `c356c26c` (959 at `da8a682d`, 182 and 777: say what
   each part counts).
5. **The G5 account.** Round 24 made no G5 rewrite and no hand edit. Count the G5 markers at `c356c26c`: does every
   statement of the account give 93 (86 and 7), alike, and does any statement of it say otherwise?
6. **Round 24's probes and archive.** Each of the 50 new archived files (`…_r24_{a,b}_*.py`, `…_r24_o_*.py`) compiles,
   and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds
   from its source (`tmp/phase16-round24/lane16PR24A/`, `…/lane16PR24B/`) under the archiver's header with only its
   recorded edits (the CodeQL fixer's four), and each lane-`o` file from `tmp/phase16-round24/o/`. Is any script the
   orchestrator ran for round 24 missing from lane `o`, or any archived one not run? Check `probe_archive_runs.md`'s
   Round 24 section and round 24's record against the run outputs. Read the ten markers of pre-commit's
   `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any file round 24
   added hold one whole?
7. **Shape.** Count the cells of every table row in the 8 files and the new handoff against each table's header.
   Report every line round 24 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any
   line round 24 added that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep
   `c356c26c`'s files for every line number round 24's pass and record cite: does each still point at what it names,
   or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <c356c26c's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
