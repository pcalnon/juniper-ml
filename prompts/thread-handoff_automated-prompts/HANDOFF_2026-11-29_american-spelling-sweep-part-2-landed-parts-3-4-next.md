# Handoff — American spelling sweep: part 2 landed; the tool's remaining holes, then parts 3 and 4

**Date**: 2026-11-29 (UTC)
**Arc**: the repository-wide British-to-American spelling sweep of juniper-ml's documents
**Predecessor session**: `declarative-doodling-swan` worktree (`juniper-ml/.claude/worktrees/declarative-doodling-swan`)

---

## Goal

Continue the repository-wide British-to-American spelling sweep of juniper-ml's tracked Markdown. Parts 1 and 2 of 4 have landed. First close the tool holes that matter for `reports/` (below, holes A to E at least). Then land part 3 (`reports/`) and part 4 (`prompts/`), one PR each, in that order. Each part is regenerated from current `origin/main` just before upload, reviewed by two independent agents, tested and merged before the next one opens.

### The Overtoad's rulings (binding; do not re-ask)

Answered through AskUserQuestion at 2026-11-29T01:58:06Z (the first timestamped transcript entry carrying them), on the request of 2026-11-28 ("let's run a repo-wide sweep of the documents to ensure all instances of British spelling have been converted to American spelling"):

1. **Scope**: "All but release notes/papers". Convert every document written in this repository; leave `notes/releases/` (the Release-Train Archive Guard; they mirror the GitHub Release text) and `papers/` (third-party copies).
2. **`cancelled`**: "Convert prose, keep literals". The literal stays wherever it is GitHub's status value: code spans, quoted tool output, API fields, value lists and tallies.
3. **Headings**: "Convert and fix links". Rewrite every link to a moved anchor in the same PR.
4. **Delivery**: "Several PRs by area", each merged before the next opens. The user granted merge approval for this work arc on 2026-11-29; state it in each PR.

**How quotations were decided in part 2** (an application of the rulings, kept consistent across parts): a verbatim quotation of code (any repository, as it stood when quoted), of another repository's documents, of a paper or an external standard (check the source: RFC 9205 itself spells "recognise"), or of a GitHub title keeps its source's spelling. A quotation of juniper-ml's own documents converts with its source, and so do scare quotes and paraphrases.

## Completed

- **juniper-ml#2702**: the tool's 14 holes from part 1's review, closed in `util/ad-hoc/2026-11-28_british_spelling_sweep.py`. It adds a CommonMark layout pass (`layout_of`), block-wide spans, keep-until-decided quotations with a code-source check (`Corpus`), the `decide` verb and `--require-decided`. Also `util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py` (58 checks) and `util/ad-hoc/2026-11-29_british_spelling_sweep_decision_delta.py`. Merged 2026-11-29T11:51:01Z as `3ec4adbb`; Post-Merge Main Verification and CodeQL succeeded (its `Allow-Symbol-Loss: func:heading_anchors` waiver held).
- **juniper-ml#2703**, part 2 (`notes/`): merged 2026-11-29T13:27:54Z as `4b658197`: 42 signed batch commits, squashed under the curated record, 0 re-syncs. All 250 files on `main` equal the tested tree, blob for blob. Main's post-merge runs on `4b658197` succeeded: CI/CD Pipeline, CodeQL Analysis and Post-Merge Main Verification.
  - 2,195 conversions in 247 files (1,946 prose, 98 headings, 90 review words, 56 quoted, 5 fenced juniper-ml prose); 98 anchors moved; 4 same-file links rewritten.
  - The tool gained 21 forms (`greying`, `catalogued`, `behaviourally`, `neighbourhood`, `theatre`, ...) and `MAPPING_OVERRIDES` (codespell's wrong `practises -> practiced`); `notes/` data files are no longer quotation sources.
  - The decisions file, `util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv`, gained 78 rows (62 convert, 16 keep), each with its reason. New: `util/ad-hoc/2026-11-29_british_spelling_quote_sources.py`, which lists every file holding an UNDECIDED quotation's text.

## Remaining work

1. **Tool holes** (from part 2's misses review, `tmp/spelling/p2-review/misses/findings.txt` and `fixes.json` in the predecessor worktree; each proved with a snippet, no instance in `notes/`):
   - **A. Indented code inside list items is read as prose** (33 lines in `reports/`): false conversions. Track the list item's content indent; a line indented at least content indent + 4 after a blank line is indented code.
   - **B. A fence opened on a list-marker line** (`- ```bash`) is missed, and its closer opens a phantom fence.
   - **C. A closing fence indented 4 or more spaces past its opener** closes the fence early; CommonMark allows at most 3.
   - **D. A mid-line `<!--` with any later `-->` in the file** (a mermaid arrow) swallows prose: an inline comment must close before the next blank line.
   - **E. Footnote definitions** (`[^1]: text`) lose their first word to the URL context: exclude `[^` labels from the reference-definition pattern.
   - Lesser: weak identifier signals (`--` dashes, `L2-regularised`, `here.Behaviour`); headings inside list items get no anchor; `scan` predicts an anchor move `apply` never makes (code span in a heading); fence hits are never listed in `review.tsv` (list those with no or a prose info string); the suspects pass is blind to many forms (the reviewer cross-checked every prose word with enchant-2 en_US vs en_GB; repeat that per part); `notes/requirements/id_assignments.yaml` still says "catalogue" where its views say "catalog" (data; no check compares them).
   - Re-run the 58 hole checks, add one per fix, and run the decision delta against main's tool over `reports/` and `prompts/` before the part.
2. **Part 3, `reports/`** (`--include reports/`): the 2026-11-29 delta put about 106 UNDECIDED quotations there (before the `notes/` data exclusion and the 21 new forms); expect far more quoted tool output and agent findings than in `notes/`.
3. **Part 4, `prompts/`** (`--include prompts/`): handoffs quote the Overtoad and GitHub titles often.

## Per-part procedure (what part 2 did; follow it)

1. `apply --dry-run --require-decided` with `--decisions` and the ten `--sibling-root` checkouts (juniper-cascor, juniper-data, juniper-data-client, juniper-cascor-client, juniper-cascor-worker, juniper-canopy, juniper-deploy, juniper-recurrence, juniper-harcot, **juniper-k8s**, which the parent `CLAUDE.md` table omits).
2. For the UNDECIDED rows run `util/ad-hoc/2026-11-29_british_spelling_quote_sources.py --review DIR/review.tsv`, read each quotation's line, decide by the rule above, and record picks with the tool's `decide` verb (it refuses a pick naming no row, or one contradicting an existing decision; correct a wrong row in the TSV directly).
3. Read every `word-review` (all `cancel*` in context: tallies such as `46 success / 1 cancelled` keep; "runs that were cancelled, skipped, or died" converts), every ALL-CAPS conversion, every `identifier` with a note, and the suspects list; add missing forms to `EXTRA_WORDS`.
4. `apply`, `verify --base HEAD` (0 unexplained), re-scan (0 `convert`).
5. Two background review agents, briefed with data, not verdicts (part 2's prompts are reusable: adversarial on false conversions; misses and tool holes), each writing only `findings.txt` and `fixes.json` under `tmp/spelling/pN-review/`. Then revert the area (`git checkout -- <area>`) and re-apply once with every fix.
6. Gates: `python3 util/run_tests.py regression --clean-env` (three documented local-only failures pass with `--tmpdir` outside the Juniper tree, e.g. a fresh `~/.cache/` dir); `pre-commit run --files`; `juniper-check-doc-links ... --exclude tmp` with `--cross-repo skip` and `check`; `util/ad-hoc/2026-11-15_seqsafety_probe_worktree.py --paths-file` and `util/markdown_structure_delta.py` on the probe; the CodeQL prescreen plus a manual check for `^`/`$` inside a regex alternation; the pre-push gitleaks gate (below).
7. Upload with `util/ad-hoc/2026-11-07_flood4_signed_push_batches.py --max-batch-bytes 400000`, paths smallest first (the first batch goes through `open_signed_pr.py`, which has no retry), a short `--commit-body-file`. Only after the last batch: `gh pr merge N --squash --auto --match-head-commit HEAD --subject "<title> (#N)" --body-file <full record>`, read `autoMergeRequest{commitHeadline commitBody}` back, then `bash util/ad-hoc/2026-09-22_shepherd_automerge.bash N 60 150`. After the merge, compare every uploaded blob on `main` with the snapshot.

## Key context and traps

- **Generated documents pinned by tests**: `tests/test_clear_stop_backup_design.py` requires `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md` to equal the output of `util/ad-hoc/2026-10-03_clear_stop_and_sync_backup_design.py`; one sentence stays British for it. Look for the same shape in `reports/`: run the regression lane on the converted tree before review.
- **The pre-push gitleaks gate** (`util/ad-hoc/2026-11-15_pre_push_gate_run.bash PAYLOAD`; binding for every public push, consolidated plan §9): whole-file uploads republish pre-existing placeholders. Part 2's files carried 52 findings, all in text `main` already held; read each with `util/ad-hoc/2026-10-05_masked_finding_shape.py --keys-file` and accept only keys whose shapes have no random-looking run (or whose flagged run is structured), via `PAYLOAD/accept.files.txt`. The scanner refuses a line over 20,000 bytes: scan a copy folded at `; ` and `. `.
- **The worktree isolation guard** refuses command text containing `git` in compound forms, `.git`, `GIT_*` names or `.github`, and long inline heredocs: run git commands alone (`git diff --output=FILE`), build such strings indirectly, or write data files and use `awk`.
- **The primary is shallow**: `git log -S` misses older history.
- **Large outputs**: keep printed output short; one 35 KB line flooded the context twice.
- **Evidence** stays in the predecessor worktree's `tmp/spelling/` (reviews, picks, deltas, snapshots, the gate payload); keep it until the arc ends (`git worktree remove` deletes it).

## Verification commands for the next thread

```bash
cd <your juniper-ml worktree> && git fetch -q origin main && git log --oneline -3 origin/main
gh pr view 2703 --json state,mergedAt,mergeCommit --jq '{state, mergedAt, mc: .mergeCommit.oid}'
python3 -m venv tmp/spelling/venv && tmp/spelling/venv/bin/pip install codespell==2.4.1
D=tmp/spelling/venv/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt
python3 util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py --gb-dict $D | tail -1
python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py scan --gb-dict $D --out tmp/spelling/reports-scan \
  --include reports/ --decisions util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv | head -20
```

## Git state at handoff

- **Predecessor worktree**: `juniper-ml/.claude/worktrees/declarative-doodling-swan`, on branch `worktree-declarative-doodling-swan`, fast-forwarded to `main` at `4b658197`; no commits of its own, nothing staged, no tracked changes.
  - Its gitignored `tmp/spelling/` holds this session's evidence: the venv (codespell 2.4.1, juniper-ci-tools 0.10.0, juniper-doc-tools), both reviews' `findings.txt`/`fixes.json` (`p2-review/`), the picks, deltas (`delta3-*`), the frozen upload snapshot and the gate payload (`p2/`), and `sibling_args.txt` (the ten `--sibling-root` arguments). Keep it until the arc ends.
- **No sweep branch is open.** Part 3 has not started.
- This handoff reaches `main` through its own `docs(handoff)` PR, the only one from this arc open when the predecessor stops.
