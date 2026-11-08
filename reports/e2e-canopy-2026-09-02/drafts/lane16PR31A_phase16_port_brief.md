# Lane 16P-R31A — replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane `o`, its hand-archived gate script, and the five banners (Phase 16, round 31)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR31_common_brief.md`,
which, with this brief and r30f, are the only working-tree files you may read, apart from round 30's sources named
in it, rounds 19 to 29's `tmp/phase16-round19/` to `tmp/phase16-round29/` (read-only), the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round31/lane16PR31A/`.

Your entry point is **round 30's pass, the spec builder, its test, the fill, the template assembly and generator that
wrote it, the rules that wrapped and grew its windows, the records the pass writes (round 30's record is the last
entry of Phase 16's Consensus record, and the archive record's Round 30 section), round 30's archived probes,
orchestrator scripts and hand-archived gate script, and the five banners round 30 wrote or changed**. Show that each
does what it says, and that every figure round 30 introduces is true. Several of the items below put to you a call the
orchestrator of round 30 made: judge each.

1. **Replay the pass.** Materialise `63129d40`'s copies of the 7 files it touches in a scratch tree, run
   `git show 36f40700:util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py` there from the tree's root, and
   compare each result byte for byte with `36f40700`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly, and whether its list
   of what lies outside the pass is complete against `git diff --name-only 63129d40 36f40700`.
2. **The spec builder, its test, the fill, the template and the generator.** In a scratch root that holds `63129d40`'s
   7 files at their paths, copies of `tmp/phase16-round30/orch/`'s inputs (`r30_src_{h1025,ledger,rest}.txt`,
   `r30_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `36f40700`'s copies of the generator, of `…_r30_o_r30_spec_build.py` (as
   `tmp/phase16-round30/o/r30_spec_build.py`), of `…_r30_o_r30_wrap_q.py` (as `tmp/phase16-round30/o/r30_wrap_q.py`)
   and of `…_r30_o_r30_build_pass.py`, run the build with `1,725 1,764 47 0`. Does it reproduce `r30_spec.txt`,
   `pass_r30_template.py.txt`, `r30_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r30_build_stdout.txt`
   and the frozen pass byte for byte? The orchestrator's call: `…_r30_o_r30_move_tools.py`, rewritten for this pass,
   moved six of the copied tools one round on (31 replacements, each required to match once;
   `orch/r30_move_tools_stdout.txt`, the pre-move copies in `orch/pre_move/`), among them the build tool's file set,
   cut to the seven files its spec uses. Does the archived build tool declare those seven and no other, does the pass
   declare and use each of them, and does the archive record say truly what was done by hand?
   - **The fill.** The record's and the archive section's sources are filled from templates
     (`r30_{record,archive}_src_tmpl.txt`) by the archived `…_r30_o_r30_fill_facts.py`. Take the values from the
     filled sources and the templates: does the tool, given them, reproduce both filled sources byte for byte, and
     does each value match what round 30's sources show (the pass's re-reads in `pass_facts/`, the sweeps it names,
     lane `o`'s label in `orch/r30_o_label.txt`, its archive's outputs in `o/` and its fixes in
     `orch/r30_o_codeql_fix.txt`)?
   - **The builder and its test.** Round 30's builder is round 29's with its docstring's round words moved and its
     paragraph on that move rewritten. Diff the two archived builders (`…_r29_o_r29_spec_build.py`,
     `…_r30_o_r30_spec_build.py`): did anything but the docstring change, and is the new paragraph true? Does
     `…_r30_o_r30_test_builder.py` test what its docstring says (T1, T2, T2b, T3 to T5)? Its T1 rebuilds round 29's
     spec from `2c433c1b`'s files in `tmp/phase16-round30/orch/tree_2c43/`: do those equal `2c433c1b`'s, and would T1
     fail if a stop changed? Rerun the test from a scratch copy only (run in the worktree, it rewrites round 30's kept
     specs), and compare its output with `tmp/phase16-round30/orch/r30_test_builder_stdout.txt`; was that output kept
     before the first build (its file time against the first build trial's)?
   - **The windows** (`r30_build_stdout.txt` lists them, at `63129d40`): h1025 `:85-95` (its G5 paragraph),
     `:142-143`, `:173-189`, `:190-196`, `:205-240` (its G-TMP step) and `:471-476`; the ledger `:14241-14246` (its
     Instruments), `:16120-16127`, `:16243-16248`, `:16367-16375`, `:16439-16440`, `:16486-16494`, `:16523-16529`,
     `:16643-16650`, `:16673-16680`, `:16707-16709`, `:16724`, `:16725-16727`, `:16728-16734` and `:16886-16891`; the
     archive record `:1163-1171`, `:1202-1204`, `:1207-1209` and `:1220-1239`; and the banners' (r25f `:24-29`, r28rp
     `:18`, r29rp `:12-13`). For each: is its old text verbatim from its file, did it grow as the builder's docstring
     says, and does its new text hold exactly the old words with only the block's phrase pairs changed
     (`…_r30_o_r30_block_words.py` prints each block's changed words; round 30 never ran it, so run a scratch copy on
     `r30_spec.txt`, and compare the word diffs round 30 kept, `orch/r30_worddiff_{h1025,rest}.txt`)? Did any rewrap
     change a line's indentation, merge a list item, touch a table row, a fence or a heading, or split a code span? Is
     any short line left at a window's start or end where the next text fits, and do any two windows touch? Print
     windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation). The orchestrator's
     call: the no-seam rule made long rewraps (h1025 `:173-196` and `:205-240`, the archive record `:1220-1239`, all
     at `63129d40`). Was each needed, and did each move only the words the block's pairs name?
   - **The appends.** Round 30's record rides on an `EXACT` block in the ledger (`+ R30_RECORD`), and the Round 30
     archive section on the archive record's `:1240-1247` block (`+ R30_ARCHIVE`): is each placed, spaced and
     terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures filled
     before wrapping?
   - **The in-place changes** (`SUBLINES`, no rewrap; lines at `63129d40`): h1025's Supersedes line (`:11-35`) and its
     Changed list (`:823-824`), and the PR body draft's Files (`:45-46`) and its G5 line (`:59`). Are only the named
     phrases changed, and does each `\n` inserted start a line indented as its neighbours?
3. **The banners.** The two new SUPERSEDED banners, outside the pass, of the round-29 frozen handoff (r29f) and the
   round-30 reports-in handoff (r30rp; `tmp/phase16-round30/orch/banner_{r29f,r30rp}_*.txt`), and the three the pass
   changes (r25f, r28rp and r29rp): does each reproduce by the builder's rule at 117 with its `> ` prefix, one space
   after `>`, and does each new-to-the-tree handoff equal its writer's version (`r29f_before_banner.md`,
   `r30rp_before_banner.md`) with only its banner and one blank line inserted? `r30_replace_lines.py` was made to keep
   a replacement's trailing blank line: is the blank line before each **Written** there? Is every statement in the
   banners true at its date: the sessions and their transcripts' times and prompts (the common brief allows names,
   sizes, times, record types, and each plain-string prompt's time, length, compaction flag and approval phrase), each
   handoff's own times (`stat`), what was false when written, what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds**, from the sources its docstring names, among them:
   the round-30 lanes' findings at `63129d40`; the primaries' HEAD and `origin/main` reflogs, read as files, for
   2026-11-06 to 2026-11-08; `main` from `303ccc0b` to `a1ab41af` (juniper-ml#2510, #2511, #2516 and #2518), its 104
   commits and 362 paths since `f694a450` and their overlap with the branch; `git merge-tree` of `0b256139` with
   `a1ab41af`, and the two sides' `unittest` lines and `AGENTS.md` counts; the consolidated plan at `58397dbb`
   (v1.15.14); canopy#797, canopy#802, juniper-data#518 and #519 (`gh api`); the transcripts' lines it cites (by
   records' types and times only); the file times it gives; the four legs' listeners and guards, and the trio's ports
   and guard directory; the open PRs' paths and those they share with #2360; the sibling `main`s; every session's
   AskUserQuestion answers (the common brief reports the sweep); and round 30's archive outputs, CodeQL fixes and
   scans, and the seven excluded files no listing recognises. Then the record's figures: the PR's 1,725 paths
   (`git diff --name-only f694a450 36f40700`), the link check's 1,764 files
   (`tmp/phase16-round30/orch/r30_linkcheck.txt`), the 37 lane probes (28 and 9) and 47 + 0 lane-`o` files, the 325
   excluded (318 recognised by content and 7 not; by blob none a copy; six byte copies of scratch files and one
   header-stripped extraction), the one predicted CodeQL alert in lane `a`'s `a_f6_rebuild92` and its fix, the five in
   lane `o` and their fixes, no G5 or G-TMP line, the open PRs at the final re-read (94; 420 paths counted by PR, 113
   distinct; 68 sharing eight of #2360's paths), and how many archived probes there are at `36f40700` (1,327 `.py`
   files at `63129d40`, 182 and 1,145, with five `.bash` besides: say what each part counts now). The orchestrator's
   call: the record does not name the commit pre-commit's `--to-ref` took, since the record is in the tree that commit
   holds. Does the handoff's `34c60214` exist with tree `cc4dbc86`, the freeze's tree (`git cat-file`), does the run's
   output (`tmp/phase16-round30/orch/r30_precommit.txt`) cover the PR's paths, and does the record say enough of how
   the run was made without the id?
5. **The G5 account.** Round 30 made no G5 rewrite and moved the account to 98 in its three living places. Count the
   G5 markers at `36f40700`: does every statement of the account give 98 (91 by the tool and 7 by hand), alike, and
   does any living statement of it, or of the probes it counts, still say 97?
6. **Round 30's probes, lane `o` and the gate script.** Each of the 84 new archived `.py` files (`…_r30_{a,b}_*.py`
   and `…_r30_o_*.py`) compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
   them. Each lane probe rebuilds from its source (`tmp/phase16-round30/lane16PR30A/`, `…/lane16PR30B/`) under the
   archiver's header with only its recorded edit (the fixer's `_rest` in `a_f6_rebuild92`, the pre-fix copies in
   `tmp/phase16-round30/orch/pre_codeql/`), and each lane-`o` file from `tmp/phase16-round30/o/` with only the fixer's
   edits in `agent_launches`, `ask_options`, `ctx`, `session_activity` and `session_cmds` (their pre-fix copies in
   `tmp/phase16-round30/orch/pre_codeql_o/`). Is any script the orchestrator ran for round 30 missing from lane `o`,
   or any archived one not run (the archive record's 30 by name, seven through another, 11 never)? The gate script
   (`util/ad-hoc/2026-11-08_phase16_r30_o_r30_rebuild_and_gate.bash`): is it its source
   (`tmp/phase16-round30/o/r30_rebuild_and_gate.bash`) below its header, byte for byte, does its third header line
   name round 30, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? Read the ten
   markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only:
   does any file round 30 added hold one whole?
7. **Shape.** Count the cells of every table row in the 7 files and the two new handoffs against each table's header.
   Report every line round 30 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   and any added Markdown line, fences aside, with an odd count of backticks. Report any line round 30 added that
   breaks a sentence over a line shorter than its paragraph's wrap without cause. The orchestrator's call: the record
   and the archive section describe GitHub's ssh target at the round-30 report archive's `:140` rather than write it.
   Is the description true and enough for a reader to find it? Then grep `36f40700`'s files for every line number
   round 30's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <36f40700's ledger copied to scratch>`. Expect 86 /
   64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
