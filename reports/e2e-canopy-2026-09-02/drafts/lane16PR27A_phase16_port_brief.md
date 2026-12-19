# Lane 16P-R27A — replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane `o`, its two hand-archived gate scripts and banners (Phase 16, round 27)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR27_common_brief.md`,
which is the only working-tree file you may read, apart from round 26's sources named in it, rounds 19 to 25's
`tmp/phase16-round19/` to `tmp/phase16-round25/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it
names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round27/lane16PR27A/`.

Your entry point is **round 26's pass, the spec builder, its test, the template assembly and generator that wrote
it, the rules that wrapped and grew its windows, the records the pass writes (round 26's record is the last entry of
Phase 16's Consensus record, and the archive record's Round 26 section), round 26's archived probes, orchestrator
scripts and two hand-archived gate scripts, and the five banners round 26 wrote or changed**. Show that each does
what it says, and that every figure round 26 introduces is true.

1. **Replay the pass.** Materialise `1956d8d9`'s copies of the 8 files it touches in a scratch tree, run
   `git show bec1f529:util/ad-hoc/2026-11-04_phase16_ledger_round26_corrections.py` there from the tree's root, and
   compare each result byte for byte with `bec1f529`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring now names each change's source truly (Lane 16P-R26A's
   NIT 5), and whether its list of what lies outside the pass is complete against
   `git diff --name-only 1956d8d9 bec1f529`.
2. **The spec builder, its test, the template and the generator.** In a scratch root that holds `1956d8d9`'s 8 files
   at their paths, copies of `tmp/phase16-round26/orch/`'s inputs (`r26_src_{h1025,ledger,parent,rest}.txt`,
   `r26_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `bec1f529`'s copies of the generator, of `…_r26_o_r26_spec_build.py` (as
   `tmp/phase16-round26/o/r26_spec_build.py`), of `…_r26_o_r26_wrap_q.py` (as `tmp/phase16-round26/o/r26_wrap_q.py`)
   and of `…_r26_o_r26_build_pass.py`, run the build with `1,398 1,743 29 0`. Does it reproduce `r26_spec.txt`,
   `pass_r26_template.py.txt`, `r26_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r26_build_stdout.txt`
   and the frozen pass byte for byte?
   - **The builder and its test.** Round 26's builder is round 25's with its docstring's round words moved. Diff the
     two archived builders (`…_r25_o_r25_spec_build.py`, `…_r26_o_r26_spec_build.py`) and say whether anything but the
     docstring changed. Does `…_r26_o_r26_test_builder.py` test what its docstring says (T1 to T5)? Its T1 rebuilds
     round 25's spec from `c356c26c`'s files in `tmp/phase16-round26/orch/tree_c356/`: do those equal `c356c26c`'s?
     Its T3 lines now print the values observed (Lane 16P-R26A's NIT 7): do they, for a control that raises and for
     one that grows? Rerun the test from a scratch copy and compare its output with
     `tmp/phase16-round26/orch/r26_test_builder_stdout.txt`.
   - **The windows** (`r26_build_stdout.txt` lists them, at `1956d8d9`): the merged G-TMP window (h1025 `:156-182`),
     the long reflows (the parent `:558-592`, h1025 `:486-498`), the short ones (h1025 `:132-133` and `:504-506`, the
     ledger `:16093` and `:16352-16357`, the parent `:512-516`, the archive record `:848`, `:874-875` and `:908-909`)
     and the banners' (r24f `:3-15`, r24rp `:3-17`, r25rp `:3-12`). For each: is its old text verbatim from its file,
     did it grow as the builder's docstring says, and does its new text hold exactly the old words with only the
     block's phrase pairs changed (`…_r26_o_r26_block_words.py` prints each block's changed words; its output is
     `tmp/phase16-round26/orch/r26_block_words.txt`)? Did any rewrap change a line's indentation, merge a list item,
     touch a table row, a fence or a heading, or split a code span? Is any short line left at a window's start or end
     where the next text fits? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides
     indentation).
   - **The appends.** Round 26's record rides on an `EXACT` block in the ledger (`+ R26_RECORD`) and the Round 26
     archive section on the block over the archive record's last two lines (`+ R26_ARCHIVE`), which also adds a
     sentence to the Round 25 section: is each placed, spaced and terminated as its neighbours are? Were the
     record's, the archive section's and the docstring's figures filled before wrapping? The docstring's build printed
     `52 lines, widest 121, over [1]`: which line is that, and does it matter for a `.py` file?
   - **The in-place changes** (`SUBLINES`, no rewrap): h1025's Supersedes line (`:11-30`) and Changed list
     (`:782-783`), and the PR body draft's Files (`:42`). Are only the named phrases changed, and does each `\n`
     inserted start a line indented as its neighbours?
3. **The banners.** The two new SUPERSEDED banners, outside the pass, of r25f and r26rp
   (`tmp/phase16-round26/orch/banner_r25f{,_q,_repl}.txt` and `banner_r26rp{,_q,_repl}.txt`; their first placements'
   replacement files in `banner_first/`), and the three the pass changes (r24f, r24rp and r25rp): does each reproduce
   by the builder's rule at 117 with its `> ` prefix, one space after `>`, and does each new handoff equal its
   writer's version (`r25f_before_banner.md`, `r26rp_before_banner.md`) with only its banner and one blank line
   inserted? Is every statement in them true at its date: the sessions and their transcripts' times and prompts (the
   common brief allows names, sizes, times, record types, and each plain-string prompt's time, length, compaction flag
   and approval phrase), each handoff's own time (`stat`), what was false when written, what was overtaken, and the
   merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   parent's C6 and O13 at `1956d8d9` and a search of the living documents with their paragraphs joined; the owner's
   question (the common brief quotes it; you may not read the transcript) and cascor's HEAD reflog, read as a file;
   `tmp/phase16-round25/blobs/` and the wrapper's printed listings; the lanes' `p05` and `p03` and the archived ones;
   `tmp/phase16-round25/o/r25_rebuild_and_gate.bash`'s time and its `:32`, pre-commit's `db.db`, the ten markers of
   the cached pre-commit-hooks copies and the pinned shellcheck on that script; this repository's `origin/main`
   reflog, and whether `pull/2360/head` names #2360's head (you may run `git ls-remote origin refs/pull/2360/head`,
   read-only; never fetch); `util/ad-hoc/e2e_p1wave_redrive.py:638-647`, `e2e_canopy_leg_restart.bash:36`, and
   `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:104-118` and `:150-155`; the banners, Owner questions, facts at
   the freeze and short lines of r24f, r24rp and r25rp (the archived `…_r26_a_short_lines.py` at 118); the eleven
   primaries' HEAD and `origin/main` reflogs (read as files) for 2026-11-04; `main` at `8a6e2213` and then
   `a5eac4e5`, its 91 commits and 322 paths since `f694a450` and their overlap with the branch; `git merge-tree` of
   `0b256139` with each; the open PRs' paths and those they share with #2360; the files of juniper-ml#2438, #2450 and
   #2453; the sibling `main`s, and cascor-client's commits since round 24's freeze; and this round's session's
   transcript, as the common brief allows. Then the record's figures: the PR's 1,398 paths
   (`git diff --name-only f694a450 bec1f529`), the link check's 1,743 files
   (`tmp/phase16-round26/orch/r26_linkcheck.txt`), G5's 3,297 files and the prescreen's 1,173 `.py` paths, the 31
   lane probes (14 and 17) and 29 + 0 lane-`o` files, the 5,894 excluded (5,874 recognised by content and 20 not; by
   blob none a copy, 14 byte copies and 6 controls), the four predicted CodeQL alerts in three lane probes and the
   four in lane `o`, and their fixes, the six G-TMP lines in lane `b`'s two probes and none in lane `o`, and how many
   archived probes there are at `bec1f529` (1,053 at `1956d8d9`, 182 and 871: say what each part counts, and whether
   the two `.bash` files belong in either).
5. **The G5 account.** Round 26 made no G5 rewrite. Count the G5 markers at `bec1f529`: does every statement of the
   account give 95 (88 by the tool and 7 by hand), alike, and does any statement of it, or of the probes it counts,
   say otherwise?
6. **Round 26's probes, lane `o` and the gate scripts.** Each of the 60 new archived `.py` files
   (`…_r26_{a,b,o}_*.py`) compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent
   on them. Each lane probe rebuilds from its source (`tmp/phase16-round26/lane16PR26A/`, `…/lane16PR26B/`) under the
   archiver's header with only its recorded edits (the CodeQL fixer's, in lane `a`'s `g5_markers` and `win_check` and
   lane `b`'s `p11`), and each lane-`o` file from `tmp/phase16-round26/o/` with only the fixer's edits in
   `agent_launches`, `ask_options`, `session_activity` and `session_cmds` (their pre-fix copies in
   `tmp/phase16-round26/orch/pre_codeql_o/`). Lane `o` was archived twice: does each of the 29 differ from its first
   archive (`tmp/phase16-round26/orch/o_archive_first/archived/`) in its first line only, and is every header line now
   at most 512 characters? Is any script the orchestrator ran for round 26 missing from lane `o`, or any archived one
   not run? The two gate scripts (`util/ad-hoc/2026-11-04_phase16_r25_o_r25_rebuild_and_gate.bash`,
   `…_r26_o_r26_rebuild_and_gate.bash`): is each its source (`tmp/phase16-round25/o/r25_rebuild_and_gate.bash`,
   `tmp/phase16-round26/o/r26_rebuild_and_gate.bash`) below its header, byte for byte, as
   `…_r26_o_r26_archive_bash.py` claims, and does the pinned shellcheck pass each as archived (run it on copies in
   your scratch)? Check `probe_archive_runs.md`'s Round 26 section, the sentence round 26 added to its Round 25
   section and round 26's record against the run outputs. Read the ten markers of pre-commit's `detect-private-key`
   (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any file round 26 added hold one whole?
7. **Shape.** Count the cells of every table row in the 8 files and the two new handoffs against each table's header.
   Report every line round 26 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any
   line round 26 added that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep
   `bec1f529`'s files for every line number round 26's pass and record cite: does each still point at what it names,
   or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <bec1f529's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
