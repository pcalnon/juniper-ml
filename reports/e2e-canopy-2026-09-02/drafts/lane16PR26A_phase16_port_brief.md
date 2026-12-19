# Lane 16P-R26A — replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane `o` and banners (Phase 16, round 26)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR26_common_brief.md`,
which is the only working-tree file you may read, apart from round 25's sources named in it, rounds 19 to 24's
`tmp/phase16-round19/` to `tmp/phase16-round24/` (read-only), `tmp/phase16-round26/orch/r25f_before_banner.md`, the
trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round26/lane16PR26A/`.

Your entry point is **round 25's pass, the spec builder, its test, the template assembly and generator that wrote
it, the rules that wrapped and grew its windows, the records the pass writes (round 25's record is the last entry of
Phase 16's Consensus record, and the archive record's Round 25 section), round 25's archived probes and orchestrator
scripts, and the five banners round 25 wrote or changed**. Show that each does what it says, and that every figure
round 25 introduces is true.

1. **Replay the pass.** Materialise `c356c26c`'s copies of the 8 files it touches in a scratch tree, run
   `git show 1956d8d9:util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py` there from the tree's root, and
   compare each result byte for byte with `1956d8d9`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, and whether its list of what lies outside the pass is complete against
   `git diff --name-only c356c26c 1956d8d9`.
2. **The spec builder, its test, the template and the generator.** In a scratch root that holds `c356c26c`'s 8 files
   at their paths, copies of `tmp/phase16-round25/orch/`'s inputs (`r25_src_{h1025,ledger,parent,rest}.txt`,
   `r25_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `1956d8d9`'s copies of the generator, of `…_r25_o_r25_spec_build.py` (as `tmp/phase16-round25/o/r25_spec_build.py`),
   of `…_r25_o_r25_wrap_q.py` (as `tmp/phase16-round25/o/r25_wrap_q.py`) and of `…_r25_o_r25_build_pass.py`, run the
   build with `1,329 1,737 21 0`. Does it reproduce `r25_spec.txt`, `pass_r25_template.py.txt`,
   `r25_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r25_build_stdout.txt` and the frozen pass byte for
   byte?
   - **The builder and its test.** Round 25's builder is round 24's with its docstring's round words moved. Diff the
     two archived builders (`…_r24_o_r24_spec_build.py`, `…_r25_o_r25_spec_build.py`) and say whether anything but the
     docstring changed. Does `…_r25_o_r25_test_builder.py` test what its docstring says (T1 to T5)? T3 now asserts
     that round 22's builder, the control, grows through the `>=0.6.0` line to the end of its lines with stop
     `next block` (Lane 16P-R25A's NIT 2): would it fail a control that fails for another reason, and pass the right
     builder only? Does T5's comparison hold only if the code is the same? Rerun the test from a scratch copy and
     compare its output with `tmp/phase16-round25/o/r25_test_builder_stdout.txt`.
   - **The windows** (`r25_build_stdout.txt` lists them, at `c356c26c`): the `max end` window (h1025 `:422-425`), the
     long reflows (h1025 `:147-192`, `:464-480` and `:612-620`, the ledger `:16187-16198`, `:16227-16258` and
     `:16415-16427`, the parent `:543-561`), the short ones (h1025 `:78-87`, `:126-128`, `:427-430`, `:482-484` and
     `:724-726`, the ledger `:14240-14245`) and the banners' (the round-23 reports-in handoff `:10-15`, h1103
     `:13-19`, the round-24 reports-in handoff `:12`). For each: is its old text verbatim from its file, did it grow
     as the builder's docstring says, and does its new text hold exactly the old words with only the block's phrase
     pairs changed (`…_r25_o_r25_block_words.py` prints each block's changed words)? Did any rewrap change a line's
     indentation, merge a list item, touch a table row, a fence or a heading, or split a code span? Is any short line
     left at a window's start or end where the next text fits? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - **The appends.** Round 25's record rides on an `EXACT` block in the ledger (`+ R25_RECORD`) and the Round 25
     archive section on one over the archive record's last two lines (`+ R25_ARCHIVE`): is each placed, spaced and
     terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures filled
     before wrapping, so that no line breaks short for a placeholder's width? The docstring's build printed
     `45 lines, widest 121, over [1]`: which line is that, and does it matter for a `.py` file?
   - **The in-place changes** (`SUBLINES`, no rewrap): h1025's Supersedes line (`:11-28`) and Changed list
     (`:753-754`), and the PR body draft's Files (`:40-41`) and G5 line (`:54`). Are only the named phrases changed,
     and does each `\n` inserted start a line indented as its neighbours?
3. **The banners.** The two new SUPERSEDED banners, outside the pass, of the round-24 frozen handoff and the round-25
   reports-in handoff (`tmp/phase16-round25/orch/banner_r24f{,_q,_repl}.txt` and `banner_r25rp{,_q,_repl}.txt`), and
   the three the pass changes (the round-23 and round-24 reports-in handoffs and h1103): does each reproduce by the
   builder's rule at 117 with its `> ` prefix, one space after `>`? Is every statement in them true at its date: the
   sessions and their transcripts' times and prompts (the common brief allows names, sizes, times, record types, and
   each plain-string prompt's time, length, compaction flag and approval phrase), each handoff's own time
   (`r24f_before_banner.md`'s and `r25rp_before_banner.md`'s `stat`), what was false when written, what was
   overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   owner's answer (the common brief quotes it; you may not read the transcript) and the AskUserQuestion sweep;
   `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:53-70`, `:104-118` and `:136-155`, and each 2026-10-10 leg's
   `ps -o lstart=` (read with `TZ=UTC`) and `build_date` (its `JUNIPER_CANOPY_BUILD_DATE`, read from
   `/proc/<pid>/environ` as the common brief allows, never from the service); the scripts that default a server to the
   trio's ports (`util/ad-hoc/2026-09-08_cascor_leg_swap.bash:71`, `2026-09-08_relay_repair_sequence.bash:53-54`,
   `e2e_canopy_leg_restart.bash:36`, `e2e_f039_relaunch_canopy.bash:39`, `e2e_cascor_leg_restart.bash:22-25`,
   `e2e_cascor_leg_supervise.bash:61-64` and `util/isolated_stack.bash:94-96`); cascor `d042de23`'s
   `src/api/websocket/control_stream.py:106-165` and `:368-377`; `git grep -l` of the demo copies' names and of
   `2026-10-30-trio-stop` at `c356c26c` (22 and 28 files) and of the latter on `main` (the same 6); the eleven
   primaries' HEAD and `origin/main` reflogs (read as files) for 2026-11-04; `main` at `0368c3a2`, its 88 commits and
   319 paths since `f694a450` and their overlap with the branch; `git merge-tree` of `0b256139` with it and its three
   conflicts; the open PRs' paths and those they share with #2360; the merge times of juniper-ml#2399 to #2423 and of
   the sibling PRs; and the transcripts of sessions `6134092a` and `efa7ae40`, as the common brief allows. Then the
   record's figures: the PR's 1,329 paths (`git diff --name-only f694a450 1956d8d9`), the link check's 1,737 files
   (`tmp/phase16-round25/orch/r25_linkcheck.txt`), G5's 3,234 files and the prescreen's 1,112 `.py` paths, the 23 lane
   probes (16 and 7) and 21 + 0 lane-`o` files, the 177 excluded (160 recognised by content and 17 not; by blob 4
   copies and 13 not), the one predicted CodeQL alert and its fix, the two G5 rewrites and their `--reverse`, the
   G-TMP line in lane `o`'s `…_r25_o_r25_archive_reports.py:23`, and how many archived probes there are at `1956d8d9`
   (1,009 at `c356c26c`, 182 and 827: say what each part counts).
5. **The G5 account.** Round 25 made two G5 rewrites by the tool and no hand edit. Count the G5 markers at
   `1956d8d9`: does every statement of the account give 95 (88 by the tool and 7 by hand), alike, and does any
   statement of it, or of the probes it counts, say otherwise?
6. **Round 25's probes and archive.** Each of the 44 new archived files (`…_r25_{a,b}_*.py`, `…_r25_o_*.py`)
   compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane
   probe rebuilds from its source (`tmp/phase16-round25/lane16PR25A/`, `…/lane16PR25B/`) under the archiver's header
   with only its recorded edits (the CodeQL fixer's one, in lane `b`'s `p07`; the G5 tool's two, in lane `a`'s `p05`
   and lane `b`'s `p03`), and each lane-`o` file from `tmp/phase16-round25/o/`. Is any script the orchestrator ran
   for round 25 missing from lane `o`, or any archived one not run? Judge the gate script `r25_rebuild_and_gate.bash`,
   written after lane `o` was archived and left out of it, as its freeze message says. Check `probe_archive_runs.md`'s
   Round 25 section and round 25's record against the run outputs. Read the ten markers of pre-commit's
   `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any file round 25
   added hold one whole?
7. **Shape.** Count the cells of every table row in the 8 files and the two new handoffs against each table's header.
   Report every line round 25 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any
   line round 25 added that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep
   `1956d8d9`'s files for every line number round 25's pass and record cite: does each still point at what it names,
   or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <1956d8d9's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
