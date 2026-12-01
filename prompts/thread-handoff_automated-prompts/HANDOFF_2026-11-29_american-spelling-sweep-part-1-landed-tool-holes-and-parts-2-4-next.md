# Handoff — American spelling sweep: part 1 landed; the tool's open holes, then parts 2 to 4

**Date**: 2026-11-29 (UTC)
**Arc**: the repository-wide British-to-American spelling sweep of juniper-ml's documents
**Predecessor session**: `zippy-swimming-bee` worktree (`juniper-ml/.claude/worktrees/zippy-swimming-bee`)

---

## Goal

Continue the repository-wide British-to-American spelling sweep of juniper-ml's tracked Markdown documents. Part 1 of 4 has landed (juniper-ml#2698, merged 2026-11-29T05:46:55Z as `b8c780a3`). Close the tool's open classification holes first, then land parts 2 (`notes/`, without `notes/releases/`), 3 (`reports/`) and 4 (`prompts/`), one PR each, in that order. Each part is regenerated from current `origin/main` just before upload, reviewed by two independent agents, tested, and merged before the next one opens.

### The Overtoad's rulings (binding; do not re-ask)

The request came on 2026-11-28: "let's run a repo-wide sweep of the documents to ensure all instances of British spelling have been converted to American spelling." The rulings below were answered through AskUserQuestion at 2026-11-29T01:58:06Z; that is the first timestamped transcript entry carrying them:

1. **Scope**: "All but release notes/papers". Convert every document written in this repository: living `notes/` and `docs/`, `reports/` evidence, `prompts/` handoffs, legacy notes, CHANGELOG. Leave `notes/releases/` (the required Release-Train Archive Guard fails an in-place edit, and those files mirror the published GitHub Release text) and `papers/` (third-party copies).
2. **`cancelled`**: "Convert prose, keep literals". `The run was cancelled` becomes `The run was canceled`. The literal stays wherever it is GitHub's status value: code spans, quoted tool output, API fields, value lists such as `{success, failure, cancelled}` or `a failure, cancelled, timed_out or startup_failure run`.
3. **Headings**: "Convert and fix links". Rewrite every link to a moved anchor in the same PR.
4. **Delivery**: "Several PRs by area". The plan the Overtoad accepted merges each PR before the next one opens. The predecessor treated that as merge approval for the sweep PRs, and stated so in each PR.

Earlier in the same arc (also binding), the Overtoad approved the README's Research Philosophy text as canonical (#2689) and amended the normalization plan's §9 (#2692). Both are on `main`.

## Completed

- **juniper-ml#2662**: the Overtoad's README revision. Its failing regression came from a reworded lead-in that `util/release_train/propose.py` and `tests/test_pyproject_extras.py` parse; the original wording was restored. Merged 2026-11-26 as `de461dc6`.
- **#2689**: the canonical Research Philosophy note updated, plus two README word fixes. Merged as `9c5ee0ef`.
- **#2692**: the normalization plan's §9 amended, and 13 British spellings converted in the two notes. Merged as `9b107d89`.
- **#2698**, part 1: `docs/`, the root files, the six sub-packages, `.claude/`, `util/`, `scripts/`, `resources/` and `.github/`. That is 281 conversions in 25 files, 5 anchor-link rewrites, `docs/REFERENCE.md` 0.6.89 and the cheatsheet 1.0.76.
  - Merged 2026-11-29T05:46:55Z as `b8c780a3` (signed; 27 files). All 27 files on `main` equal the tested copies, blob for blob.
  - A follow-up commit, `f7fdd82f`, split the regex CodeQL had flagged (see Traps).
  - Main's post-merge CI: all seven runs on `b8c780a3` succeeded. They were CI/CD Pipeline, CodeQL Analysis, Post-Merge Main Verification, and the ci-tools, config-tools, observability and service-core lanes, which its README and CHANGELOG edits triggered.
  - It adds the tool, `util/ad-hoc/2026-11-28_british_spelling_sweep.py` (`scan` / `apply` / `verify`), and its decisions file, `util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv`.

## Remaining work

1. **Close the tool's open holes** (below) in `util/ad-hoc/2026-11-28_british_spelling_sweep.py`, in a small PR of its own or as the first commit of part 2.
2. **Part 2, `notes/`**, run with `--include notes/`. `notes/releases/` is excluded by `ALWAYS_EXCLUDED`.
   - The 2026-11-28 inventory put about 1,870 convertible hits and 242 review hits in 235 files.
   - About 125 heading anchors move; at that time only 4 links pointed at them.
3. **Part 3, `reports/`**: about 814 convertible and 181 review hits in 294 files.
4. **Part 4, `prompts/`**: about 500 convertible and 176 review hits in 234 files.

For each part:

1. Run `scan` with `--include <area>` and `--decisions util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv`.
2. Review every `quoted`, `word-review` and ALL-CAPS hit in `review.tsv` (from `apply --dry-run`), and every `identifier` hit in `hits.tsv`.
3. Append decisions to the decisions file. Use `line_key` and `occurrence` from `hits.tsv`; the key survives conversion.
4. Run `apply`, then `verify` (it must find 0 unexplained changes), then a re-scan with `--decisions` (it must leave 0 hits with decision `convert`).
5. Run two independent agents, one adversarial on false conversions and one on misses and tool holes. Then:
   - the full regression lane;
   - `pre-commit run --files`;
   - `juniper-check-doc-links ... --exclude tmp`;
   - the CI screens on a probe commit.
6. Upload with `util/open_signed_pr.py`. Arm native auto-merge, then run the shepherd.

## The tool's open holes

These come from the second reviewer of part 1 (14 remain; 7 were fixed in #2698). Each was confirmed with the tool's own functions, and the real instances are the reviewer's.

1. **Code spans that wrap a line** are not seen: `CODE_SPAN_RE` works per line.
   - `notes/legacy/METRICS_MONITORING_PROGRAM_CLOSE_2026-05-03.md:481` and `:596` hold a `{success, failure,` / `cancelled}` set.
   - `prompts/thread-handoff_automated-prompts/HANDOFF_2026-08/HANDOFF_2026-08-24_determinism-zero-and-perf-lane-open-surface.md:79`.
   - Fix: detect spans per paragraph (join the lines of a block, map offsets back).
2. **Quotations and printed phrases that wrap**, about 27 hits; same fix.
   - Worst case: `**BEHAVIOUR` / `CHANGE**` at `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md:2772-2773`. That is the literal `util/install_duplicati_service.bash:291` prints.
3. **Quoted text converts by default**, so verbatim quotes of code comments, other repositories and papers change.
   - Fix: keep a quote whose text appears verbatim in tracked non-Markdown files or a sibling checkout. Treat every other quoted hit as "review" (keep until decided).
   - Real instances:
     - `notes/JUNIPER_2026-06-10_JUNIPER-RECURRENCE_RECURSE-OQ4-P5-RECURRENT-OUTPUT-LAYER-EVAL.md:95` (a paper quote);
     - `no behavioural test can tell them apart` (source: `tests/test_service_fork_drift.py:303`);
     - `memoised for the life of the process` (source: `juniper-cascor/src/api/lifecycle/manager.py:128`).
   - Single-quoted literals (`'colour'`) are not detected at all.
4. **ALL-CAPS code literals**: `EQUALISE` is a bucket name in `util/ad-hoc/2026-08-16_h2h_wide_nrot3.yaml`. It is converted at:
   - `notes/...F-P1-3-ROOT-CAUSE.md:431`;
   - `notes/...WIDE-BUDGET-HEAD-TO-HEAD-EVIDENCE.md:97` and `:205`.
   - Add it to a known-literal list. Re-check `CAUGHT-BY-BEHAVIOUR**.` at `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md:8384`: the trailing-period strip may now protect it.
5. **Fences the tool cannot see**: fences indented 4 or more spaces inside list items, and fences inside blockquotes (`> ````).
6. **A closing fence carrying an info string** closes the fence early, although CommonMark does not allow it. Examples: `notes/JUNIPER_2026-05-19_JUNIPER-ECOSYSTEM_README-NORMALIZATION-PLAN.md:298` and `prompts/manual/prompt020_2026-03-03.md:67` and `:257`.
7. **Indented code blocks** are not handled. No real instance yet.
8. **HTML comments and `<pre>` blocks** are read as prose. There are 503 comment lines, none with a mapped word yet.
9. **Link shapes the anchor rewriter misses**: reference definitions (`[x]: #a`), links with a title, `<a href>`, and absolute `github.com/pcalnon/juniper-ml/blob/...#a` links.
10. **Anchors**: setext headings are ignored, and `slug()` is wrong for headings that contain links or HTML.
11. **Front matter**: only a first line of exactly `---` counts, `...` endings are not handled, and an unclosed block hides the whole file. For example, `prompts/manual/prompt038_2026-03-19.md:1` is a thematic break, so all 57 of its lines are skipped.
12. **Lowercase slug identifiers convert**. Example: `no-parametrised-route-shadows-a-later-literal`, a test id in juniper-data, at `notes/JUNIPER_2026-08-14_JUNIPER-ECOSYSTEM_DEFECT-REGISTER.md:1763`.
13. **`literal_cancel` keeps too much prose**: the neighbor rule fires on any nearby failure/success/stale.
    - Real misses:
      - `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md:818`;
      - `reports/2026-09-22_ci-budget-reeval-consensus/round1-laneB2.md:52`;
      - `round2-laneB.md:59`.
    - Quoted cancel words are always kept.
    - The roadmap legend `| Cancelled |` in `notes/templates/TEMPLATE_DEVELOPMENT_ROADMAP.md:127` is not GitHub's value, so convert it.
    - Fix: keep only when the word sits inside a list of conclusion values (`failure, cancelled, timed_out ...`).
14. **`analyses_role`** reads one line and ignores sentence ends. Example: `Phase 4 analyses. All four` at `notes/development/JUNIPER_2026-04-20_JUNIPER-ECOSYSTEM_FINAL-CANOPY-CASCOR-CONNECTION-ANALYSIS.md:1261`.

Also add these:

- **Proper nouns**: `MITRE` (codespell maps `mitre` to `miter`), `Security Centre`, `Ministry of Defence`, the surname `Grey`. None exist yet.
- **More endings for the suspects pass**: `-isable`, `-ant`, `-ence` and `-tre`. That is how `unserialisable` and `dependant` were missed.

## Key context and traps

- **Tooling**:
  - codespell is not installed on the host. Install it into a venv in your worktree's `tmp/`: `python3 -m venv tmp/spelling/venv && tmp/spelling/venv/bin/pip install codespell==2.4.1`.
  - The dictionary lives at `tmp/spelling/venv/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt`.
- **The worktree isolation guard** refuses several command shapes. Write analysis code into the provenance script, or into a file, rather than inline. It refuses:
  - `$(...)` and `xargs` in git arguments;
  - compound commands that mention git;
  - inline Python with backticks.
- **Files you write go in your worktree's `tmp/`**. The Write tool refuses the primary checkout's `tmp/`.
- **Literals the sweep must keep**:
  - `CAUGHT-BY-BEHAVIOUR`, printed by `util/ad-hoc/2026-09-23_f054_mutation_check.py:119`;
  - `BEHAVIOUR CHANGE` (`util/install_duplicati_service.bash:291`);
  - `NEW BEHAVIOUR` (`util/ad-hoc/2026-09-10_screen_test_mutation_check.py:108`);
  - the `unlabelled` caption (`util/experiments/stats_summary.py:353`);
  - GitHub's `cancelled` in value lists.
- **CHANGELOG drift**: 66 part-1 conversions sit in released CHANGELOG sections, which now differ from their `notes/releases/` copies (allowed by the ruling; no CI gate). `util/ad-hoc/2026-09-23_released_section_drift.py` would flag them.
- **Dates**: use `date -u` at upload. The day rolled over mid-arc. `**Last Updated**` lines, and `docs/REFERENCE.md`'s Version History row, take the UTC day.
- **Merging**:
  - `util/safe_merge.py` gave up after 3 BEHIND cycles (#2662) and disarmed the net.
  - Arm native auto-merge (`gh pr merge N --squash --auto --match-head-commit SHA`), then run `bash util/ad-hoc/2026-09-22_shepherd_automerge.bash N 60 150`.
- **Known local-only failures**: three suites fail on this host with `TMPDIR` inside a checkout: `test_workflow_script_paths`, `test_e2e_f037_render_census` and `test_replay_redrive_stack_refusal`. All three pass with `--tmpdir` outside the Juniper tree (`docs/REFERENCE.md`, "Known local-only failures").
- **The markdownlint hook excludes `notes/`, `docs/`, `prompts/` and `CHANGELOG.md`**. Do not claim it linted them.
- **CodeQL flags `^` or `$` inside a regex alternation as "unmatchable"** (`py/regex/unmatchable-dollar` and `-caret`). `util/ad-hoc/2026-10-05_codeql_python_prescreen.py` does not model these: it predicted 0 alerts on #2698, then CodeQL raised 2 and blocked the merge.
  - The fix (`f7fdd82f`) split `PATH_CHUNK_RE` into `PATH_START_RE`, `PATH_EXT_RE` and `PATH_ROOT_RE`. It was proven equivalent on 581,318 chunks, and the threads resolved themselves on the re-run.
  - `IDENTIFIER_CHUNK_RE` has the same shape (`$` and `^` mid-alternation) but was not flagged. Split it too if you edit it.
- **Evidence from part 1** stays in `zippy-swimming-bee`'s `tmp/spelling/`: changes and review logs, manifests, the two reviews' inputs, and `pr1-final/converted.tar`. Keep it until the arc is done; `git worktree remove` would delete it.

## Verification commands for the next thread

```bash
cd <your juniper-ml worktree> && git fetch -q origin main && git log --oneline -1 origin/main
gh pr view 2698 --json state,mergedAt,mergeCommit --jq '{state, mergedAt, mc: .mergeCommit.oid}'
python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py scan --gb-dict <dict> --out tmp/spelling/notes-scan \
  --include notes/ --decisions util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv | head -30
```

## Git state at handoff

- **Predecessor worktree**: `juniper-ml/.claude/worktrees/zippy-swimming-bee`, on branch `worktree-zippy-swimming-bee`.
  - It was fast-forwarded to `main` at `b8c780a3` after #2698. It has no commits of its own, nothing staged and no tracked changes.
  - Its gitignored `tmp/spelling/` holds the part-1 evidence. Keep it until the arc ends.
- **No sweep branch is open**, and part 2 has not started.
- This handoff file reaches `main` through its own `docs(handoff)` PR. That PR is the only one from this arc still open when the predecessor stops.
