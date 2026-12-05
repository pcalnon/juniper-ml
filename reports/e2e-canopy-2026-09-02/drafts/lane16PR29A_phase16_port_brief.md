# Lane 16P-R29A — replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane `o`, its hand-archived gate script and banners (Phase 16, round 29)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR29_common_brief.md`,
which is the only working-tree file you may read, apart from round 28's sources named in it, rounds 19 to 27's
`tmp/phase16-round19/` to `tmp/phase16-round27/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it
names, and the handoffs it names. Beyond the common brief's transcript allowance, you may read, by a script of your
own, the `type` and `timestamp` keys and the line numbers of the records (nothing else) of two more transcripts, to
check the lines round 28's record cites in them:
`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/ff40b833-34bb-46d5-8cb1-54cb2783c64d.jsonl`
and
`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-moonlit-noodling-papert/61859b4a-13c4-4a05-a074-9e8f8e659d96.jsonl`.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round29/lane16PR29A/`.

Your entry point is **round 28's pass, the spec builder, its test, the fill, the template assembly and generator that
wrote it, the rules that wrapped and grew its windows, the records the pass writes (round 28's record is the last
entry of Phase 16's Consensus record, and the archive record's Round 28 section), round 28's archived probes,
orchestrator scripts and hand-archived gate script, and the five banners round 28 wrote or changed**. Show that each
does what it says, and that every figure round 28 introduces is true.

1. **Replay the pass.** Materialise `c5e1a1bb`'s copies of the 9 files it touches in a scratch tree, run
   `git show 2c433c1b:util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py` there from the tree's root, and
   compare each result byte for byte with `2c433c1b`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly, and whether its list
   of what lies outside the pass is complete against `git diff --name-only c5e1a1bb 2c433c1b`.
2. **The spec builder, its test, the fill, the template and the generator.** In a scratch root that holds
   `c5e1a1bb`'s 9 files at their paths, copies of `tmp/phase16-round28/orch/`'s inputs
   (`r28_src_{h1025,ledger,parent,rest}.txt`, `r28_{record,archive}_src.txt`, `template_{head,tail}.txt`,
   `template_doc_src.txt`, `template_mid_consts.txt`) at the same relative paths, round 19's
   `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and `2c433c1b`'s copies of the generator, of
   `…_r28_o_r28_spec_build.py` (as `tmp/phase16-round28/o/r28_spec_build.py`), of `…_r28_o_r28_wrap_q.py` (as
   `tmp/phase16-round28/o/r28_wrap_q.py`) and of `…_r28_o_r28_build_pass.py`, run the build with `1,534 1,753 35 0`.
   Does it reproduce `r28_spec.txt`, `pass_r28_template.py.txt`, `r28_{record,archive}_wrapped.txt`,
   `template_doc_wrapped.txt`, `r28_build_stdout.txt` and the frozen pass byte for byte?
   - **The fill.** The record's and the archive section's sources are filled from templates
     (`r28_{record,archive}_src_tmpl.txt`) by the archived `…_r28_o_r28_fill_facts.py`. Take the values from the
     filled sources and the templates: does the tool, given them, reproduce both filled sources byte for byte, and
     does each value match what round 28's sources show (the final re-read's `pass_facts/r28_facts_final2.txt`, the
     final sweep's `pass_facts/r28_ask_sweep_final.txt`, lane `o`'s label in `orch/r28_o_label.txt`, its archive's
     outputs in `o/` and its fix in `r28_o_codeql_fix.txt`)? Do `r28_src_h1025.txt` and `r28_src_h1025_pre.txt` differ
     only in `@@STEP7@@` filled from `r28_step7_joined.txt`, and does that file equal `r28_step7_wrapped.txt` with its
     line breaks written `\n`, the wrap being the archived `…_r28_o_r28_wrap_q.py --paras` of `r28_step7_src.txt`?
   - **The builder and its test.** Round 28's builder is round 27's with its docstring's round words moved and its
     paragraph on that move rewritten. Diff the two archived builders (`…_r27_o_r27_spec_build.py`,
     `…_r28_o_r28_spec_build.py`): did anything but the docstring change, and is the new paragraph true? Does
     `…_r28_o_r28_test_builder.py` test what its docstring says (T1, T2, T2b, T3 to T5)? Its T1 rebuilds round 27's
     spec from `bec1f529`'s files in `tmp/phase16-round28/orch/tree_bec1/`: do those equal `bec1f529`'s, and would T1
     fail if a stop changed? Is the reason given for T2b true (does any of round 26's or round 27's builds print a
     `max end` stop)? Rerun the test from a scratch copy and compare its output with
     `tmp/phase16-round28/orch/r28_test_builder_stdout.txt`; was that output kept before the first build (its file
     time against `r28_build_trial1.txt`'s)?
   - **The windows** (`r28_build_stdout.txt` lists them, at `c5e1a1bb`): the long reflows (h1025 `:275-294`, item 29's
     bar sentence, and `:498-511`, its Legs bullet; the ledger `:16606-16635`, item 29, and `:16340-16352`, round 27's
     record's "Since the freeze"; the parent `:564-597`, O13), the others (h1025 `:138` and `:764-768`; the ledger
     `:16284-16295`, `:16325-16328`, `:16357-16362`, `:16375-16377`, `:16378-16381`, `:16407-16409` and
     `:16418-16422`; the parent `:512-519`; the archive record `:980-988` and `:1061-1063`) and the banners' (r25rp
     `:3-17`, r25f `:3-23`, r26rp `:3-19`, r27rp `:3-12`). For each: is its old text verbatim from its file, did it
     grow as the builder's docstring says, and does its new text hold exactly the old words with only the block's
     phrase pairs changed (`…_r28_o_r28_block_words.py` prints each block's changed words; its output on the final
     spec is `tmp/phase16-round28/orch/r28_block_words.txt`)? Did any rewrap change a line's indentation, merge a list
     item, touch a table row, a fence or a heading, or split a code span? Is any short line left at a window's start
     or end where the next text fits, and do any two windows touch? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - **The appends.** Round 28's record rides on an `EXACT` block in the ledger (`+ R28_RECORD`) and the Round 28
     archive section on an `EXACT` block over the archive record's last two lines (`+ R28_ARCHIVE`): is each placed,
     spaced and terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures
     filled before wrapping?
   - **The in-place changes** (`SUBLINES`, no rewrap; lines at `c5e1a1bb`): h1025's Supersedes line (`:11-33`), its
     Remaining step 7 (`:699`, one line to ten) and its Changed list (`:800-801`), and the PR body draft's Files
     (`:43-44`). Are only the named phrases changed, does each `\n` inserted start a line indented as its neighbours,
     and is step 7's text greedy-tight at 118 with its continuation indent of 3?
3. **The banners.** The new SUPERSEDED banner, outside the pass, of r28rp
   (`tmp/phase16-round28/orch/banner_r28rp{,_q}.txt`; it was placed twice, the first placement's inputs in
   `banner_first/`), and the four the pass changes (r25rp, r25f, r26rp and r27rp): does each reproduce by the
   builder's rule at 117 with its `> ` prefix, one space after `>`, and does r28rp equal its writer's version
   (`r28rp_before_banner.md`) with only its banner and one blank line inserted? Is every statement in them true at its
   date: the sessions and their transcripts' times and prompts (the common brief allows names, sizes, times, record
   types, and each plain-string prompt's time, length, compaction flag and approval phrase), each handoff's own times
   (`stat`; r28rp was written about 2026-11-06 11:15Z, its file time 11:09:32Z), what was false when written, what was
   overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   round-28 lanes' findings at `c5e1a1bb`; the juniper-ml primary's HEAD and every primary's `origin/main` reflog,
   read as files, for 2026-11-04 to 2026-11-06; the transcripts' lines it cites (by records' types and times only, as
   above; the common brief quotes the owner's question, its options and the acknowledgement); the consolidated plan at
   `8d553b41` and `87181fed` (`git show`); the canopy, cascor and data primaries' pulls of 2026-11-06 and what each
   brought outside its tests (`git -C` on those repositories, read-only); the four legs' listeners, working
   directories (`readlink /proc/<pid>/cwd`) and guards, and the trio's ports and guard directory; `main` at
   `957f0e94`, its 95 commits and 329 paths since `f694a450` and their overlap with the branch; `git merge-tree` of
   `0b256139` with it; the open PRs' paths and those they share with #2360; the sibling `main`s; every session's
   AskUserQuestion answers (the common brief reports the sweep); round 28's archive outputs, CodeQL fixes and scans;
   and the first lane-`o` archives' hand copies in round 26's and round 27's `orch/o_archive_first/`. Then the
   record's figures: the PR's 1,534 paths (`git diff --name-only f694a450 2c433c1b`), the link check's 1,753 files
   (`tmp/phase16-round28/orch/r28_linkcheck.txt`), the 26 lane probes (16 and 10) and 35 + 0 lane-`o` files, the 6,211
   excluded (6,202 recognised by content and 9 not; by blob none a copy, all 9 byte copies of scratch files), the 15
   predicted CodeQL alerts in 7 lane probes and the 5 in lane `o`, and their fixes, no G5 or G-TMP line, the open PRs
   at the final re-read (79; 298 paths counted by PR, 99 distinct; 55 sharing eight of #2360's paths), and how many
   archived probes there are at `2c433c1b` (1,174 `.py` files at `c5e1a1bb`, 182 and 992, with three `.bash` besides:
   say what each part counts now).
5. **The G5 account.** Round 28 made no G5 rewrite. Count the G5 markers at `2c433c1b`: does every statement of the
   account give 97 (90 by the tool and 7 by hand), alike, and does any statement of it, or of the probes it counts,
   say otherwise?
6. **Round 28's probes, lane `o` and the gate script.** Each of the 61 new archived `.py` files (`…_r28_{a,b}_*.py`
   and `…_r28_o_*.py`) compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
   them. Each lane probe rebuilds from its source (`tmp/phase16-round28/lane16PR28A/`, `…/lane16PR28B/`) under the
   archiver's header with only its recorded edits (the CodeQL fixer's in seven files, their pre-fix copies in
   `tmp/phase16-round28/orch/pre_codeql/`), and each lane-`o` file from `tmp/phase16-round28/o/` with only the fixer's
   edits in `agent_launches`, `ask_options`, `ctx`, `session_activity` and `session_cmds` (their pre-fix copies in
   `tmp/phase16-round28/orch/pre_codeql_o/`). Is any script the orchestrator ran for round 28 missing from lane `o`,
   or any archived one not run? (`tmp/phase16-round28/orch/r28_main_3_edits.py`, a one-off the orchestrator wrote in
   `orch/` and ran at about 13:48Z to move four texts from `main`'s second merge to its third, is not in lane `o`:
   judge that.) The gate script (`util/ad-hoc/2026-11-06_phase16_r28_o_r28_rebuild_and_gate.bash`): is it its source
   (`tmp/phase16-round28/o/r28_rebuild_and_gate.bash`) below its header, byte for byte, does its third header line
   name round 28, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? Check
   `probe_archive_runs.md`'s Round 28 section and round 28's record against the run outputs. Read the ten markers of
   pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any
   file round 28 added hold one whole?
7. **Shape.** Count the cells of every table row in the 9 files and the new handoff against each table's header.
   Report every line round 28 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks (round 28's
   record names r28rp's two split code spans as written: are there others?). Report any line round 28 added that
   breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep `2c433c1b`'s files for
   every line number round 28's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <2c433c1b's ledger copied to scratch>`. Expect 86 /
   64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
