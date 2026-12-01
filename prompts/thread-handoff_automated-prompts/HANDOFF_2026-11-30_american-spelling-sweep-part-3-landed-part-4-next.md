# Handoff — American spelling sweep: part 3 landed; part 4 (prompts/), then the closing rescan

**Date**: 2026-11-30 (UTC)
**Arc**: the repository-wide British-to-American spelling sweep of juniper-ml's documents
**Predecessor session**: `lexical-waddling-church` worktree (`juniper-ml/.claude/worktrees/lexical-waddling-church`)
**Predecessor handoff**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-2-landed-parts-3-4-next.md`. Its rulings, per-part procedure and traps still apply; this one records what changed.

---

## Goal

Continue the repository-wide British-to-American spelling sweep of juniper-ml's documents. Parts 1 to 3 of 4 have landed. Land part 4 (`prompts/`) as one PR: regenerate it from current `origin/main` just before upload, have two independent agents review it, test it, and merge it. Then open the closing whole-repository rescan PR (below). Each PR merges before the next one opens.

### The Overtoad's rulings (binding; do not re-ask)

The four rulings of 2026-11-29 in the predecessor handoff stand:

- scope "All but release notes/papers";
- `cancelled`: "Convert prose, keep literals";
- headings: "Convert and fix links";
- delivery: "Several PRs by area", with merge approval granted for this work arc and stated in each PR.

The Overtoad ruled on part 3's reviews later on 2026-11-29:

1. **Pinned files** (option a): a document whose exact bytes another tracked file records stays byte-identical, and each PR lists them. The list is `util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv`.
2. **`.txt` documents**: the tool reads named `.txt` documents (`--plain-text`), and agent findings saved as `.txt` convert (the harness refuses a subagent's `.md` write).
3. **Verbatim archives of agents' messages convert**, as every document written in the repository does.
4. **Quotations**: "keep only verbatim quotations of code (not including comments or docstrings), papers, and GitHub titles. convert quotations of other repos' docs."
5. **Part 3's review items**:
   - convert the JSON-fence lane verdicts;
   - convert the blockquoted juniper-data docstring;
   - fix `literal_cancel` so that `runs that were cancelled, skipped, or died` converts;
   - fix `notes/requirements/id_assignments.yaml` (`catalogue`, `catalogued`) in the closing rescan;
   - do the rescan after part 4.

**The Overtoad answered the two clarifications on 2026-11-30:**

- **The 21 pinned `.txt` copies** under `reports/2026-11-23_one-artifact-template-sweep-reviews/`: "the 21 files should be converted and their recorded sha256 values updated". This applies option (b), convert and re-pin, to these 21 only. The 46 pinned Markdown reports and the 3 pinned handoffs stay byte-identical under option (a). Done in part 3's follow-up PR (`docs: American spelling, part 3 follow-up -- ...`): see Completed.
- **Comments inside fenced code**: "comments inside fenced code blocks in md files should be converted". Part 3 already did (`reports/2026-09-02_canopy-selection-deadlock/laneB1.md:790`, `reports/2026-10-05_recurrence-equities-cv-consensus/laneB2.md:266`); part 4 and the closing rescan do the same.

**RFC 9205 counts as a paper** (the Overtoad, 2026-11-30: "the quote from rfc 9205 should be treated as a quote from a paper and not converted"). The repository holds no copy. `notes/JUNIPER_2026-08-13_JUNIPER-ECOSYSTEM_API-DESIGN-AND-IMPLEMENTATION-PRIMER.md` links it (line 188) and quotes its section 4.6 at line 3738, which keeps `recognise` (row 16 of the decisions file).

## Completed

- **juniper-ml#2707**: closed tool holes A to E in `util/ad-hoc/2026-11-28_british_spelling_sweep.py`: indented code in list items, fences on list-marker lines, over-indented closers, inline `<!--` comments and footnote definitions. It also added a CommonMark layout oracle. Merged 2026-11-29T21:43:22Z as `98d41b97`.
- **juniper-ml#2718**, part 3 (`reports/`), merged 2026-11-30T02:32:46Z as `00fb3000`.
  - **Upload**: 15 signed batch commits and one re-sync, squashed under the curated record. All 255 files on `main` equal the tested snapshot, blob for blob. Main's post-merge runs on `00fb3000` succeeded: CI/CD Pipeline, CodeQL Analysis and Post-Merge Main Verification.
  - **Conversions**: 919 in 251 files (733 prose, 115 quoted, 40 review words, 23 headings, 8 fenced). 24 anchors moved, and nothing links to them.
  - **Pinned files stay byte-identical**: 46 reports, 21 `.txt` copies and 3 `prompts/` handoffs. `sha256sum -c` in `reports/2026-09-24_canopy-combined-handoff-consensus/r1/` and both archivers' `--check` pass.
  - **The tool** gained:
    - `--pinned`, with `hash_pins`: a full sha256, or an 8+ hex prefix in either case, of four text forms;
    - `--plain-text` and `verify --pinned`;
    - a whole-list `literal_cancel` (`value_list`);
    - code-sourced quotations and ALL-CAPS `CANCELLED` left to a reader;
    - letter-by-letter `match_case`.

    The hole checks now number 107.
  - **The decisions file** gained 125 rows (123 convert, 2 keep).
- **This handoff's PR** also commits the helpers part 3 ran from a session `tmp/` (the script-placement rule puts them under `util/ad-hoc/`):
  - `util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py`;
  - `util/ad-hoc/2026-11-30_british_spelling_sweep_open_shapes_census.py`;
  - `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py`;
  - `util/ad-hoc/2026-11-30_signed_upload_snapshot.py`;
  - `util/ad-hoc/2026-11-30_pre_push_gate_payload.py`;
  - `util/ad-hoc/2026-11-30_gate_new_token_kinds.py`;
- **Part 3's follow-up PR** (`docs: American spelling, part 3 follow-up -- ...`), on the first answer above:
  - **Converted**: the 21 one-artifact `.txt` copies, 43 words, every one read.
  - **Re-pinned**: each copy's sha256 in `util/ad-hoc/2026-11-26_archive_one_artifact_sweep_reviews.py`. Its new `SOURCE_SHA256_BEFORE_SPELLING` keeps the old values, and the archive's `README.md` is re-rendered with a note. `--check` passes 139 of 139.
  - **The pinned list** drops to 49 entries.
  - **The tool** gained `apply --repin` and `converted_already`: a convert row whose conversion the file already holds is done, not stale, so a re-run over a converted area is clean (all of `reports/`: 0 changes, 0 UNDECIDED). 112 hole checks.
  - `util/ad-hoc/2026-11-30_verify_blobs_against_ref.py`.

## Remaining work

1. **Part 4, `prompts/`** (`--include prompts/`; it holds no `.txt` files). A dry run on 2026-11-30 against part 3's tree found:
   - **By rule**: 573 conversions in 201 files (527 prose, 39 review words, 7 headings); 7 anchors move.
   - **22 UNDECIDED**:
     - 16 quotations: 12 generic, and 4 found in code (3 in juniper-ml, 1 in juniper-cascor);
     - 4 `analyses` after "and" or "or";
     - 2 ALL-CAPS `CANCELLED`. Part 3's third review already read one of them: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-05_recurrence-equities-consensus-round2-p1-wave1-in-flight.md:47` is prose emphasis (`were CANCELLED after ~20 min`), so it converts.
   - **24 fence hits for a reader**: 16 in prose fences and 8 in code fences. Read each:
     - juniper-ml prose inside a fence converts, as part 3's did;
     - quoted tool output keeps;
     - in code, only comments and docstrings convert (ruling 4, and the Overtoad's answer on comments in fenced code).
   - **ALL-CAPS words kept only inside a joined label**: `BEHAVIOUR`, `CANCELLED`, `CHARACTERISATION`, `EQUALISE`, `JUDGEMENT`, `MITRE`. Read each.
   - **3 pinned handoffs** withhold 8 hits. Before the part, re-run `util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py GB_DICT OUT prompts` on the UNCONVERTED tree, and add any new entries to the list. On 2026-11-30 it found the same 3. `apply` refuses an unlisted pinned file anyway.
2. **Closing rescan PR** (every area):
   - residue in documents written after their part landed;
   - parts 1 and 2's kept quotations, re-read under ruling 4: comments, docstrings and other repositories' documents (such as the juniper-k8s primer) now convert. Row 18 of the decisions file, for example, keeps a `behaviour` quoted from a juniper-cascor-client docstring. RFC 9205's quotation keeps (above);
   - comments in fenced code in parts 1 and 2's areas, such as the API primer's code at lines 2773, 8480 and 8488;
   - `notes/requirements/id_assignments.yaml`: `catalogue` (about line 2550) and `catalogued` (about line 21343). Check `tests/test_requirements_consolidate.py` first;
   - the five shapes the tool's docstring records as still open. None changed a decision on 2026-11-29; re-check with `util/ad-hoc/2026-11-30_british_spelling_sweep_open_shapes_census.py`.

## Per-part procedure (what part 3 did)

As in the predecessor handoff, with these changes:

1. **Dry run**: `apply --dry-run --require-decided` with:
   - `--decisions` and the ten `--sibling-root` checkouts;
   - `--pinned util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv`;
   - `--plain-text PATH` for each `.txt` document in the area.
2. **Decide**: settle every UNDECIDED row by ruling 4 and the `cancelled` ruling, with the `decide` verb (`--review DIR/review.tsv --picks PICKS.tsv --decisions ...`). Picks are TSV rows: path, line, word, occurrence, convert|keep, reason.
3. **Apply and verify**:
   - run `apply`;
   - `verify --gb-dict $D --pinned <list>` must find 0 unexplained changes and every pinned file unchanged;
   - a re-scan must find 0 `convert` outside pinned files.
4. **Gates**: as before, plus:
   - the pin checks;
   - the cross-file anchor census, `util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py`. `juniper-check-doc-links` never checks a link into another file's heading.
5. **Gitleaks gate**: build the payload with `util/ad-hoc/2026-11-30_pre_push_gate_payload.py`, including the PR body, the commit body and the squash body as text.
   - The masked read flags long mixed-case paths and the decisions file's `line_key` digests as random-looking.
   - `util/ad-hoc/2026-11-30_gate_new_token_kinds.py ADDED_LINES --base <base sha>` sorts every new flagged token. Tokens in documents must already be on the base; new ones must be digests or paths.
6. **Upload**:
   - freeze a snapshot with `util/ad-hoc/2026-11-30_signed_upload_snapshot.py`;
   - upload with `util/ad-hoc/2026-11-07_flood4_signed_push_batches.py --max-batch-bytes 400000`;
   - arm auto-merge with `--match-head-commit` and the curated squash body;
   - shepherd it;
   - after the merge, run `util/ad-hoc/2026-11-30_verify_blobs_against_ref.py <merge sha> PATHS --root <snapshot>`.

## Key context and traps

- **The three local-only test failures** fail when the temp dir is inside the Juniper tree: `tests/test_workflow_script_paths.py`, `tests/test_e2e_f037_render_census.py` and `tests/test_replay_redrive_stack_refusal.py`. `python3 util/run_tests.py --failed --clean-env --tmpdir ~/.cache/<fresh dir>` passes them (43 tests).
- **Write British examples in code spans** in any new document, as this handoff does: the sweep excludes code spans, and a quoted example is UNDECIDED. `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py GB_DICT DRAFT.md` exits 0 only when a draft adds no convert and no UNDECIDED hit.
- **The worktree isolation guard** refuses any command that names `git` together with other commands. It also refuses a long inline `python3 -c` or heredoc: write scripts to files.
- **Evidence** stays in the predecessor worktree's `tmp/spelling/`. It holds:
  - the venv (codespell 2.4.1);
  - the three part-3 reviews (`p3-review/`, `p3-review2/`);
  - the part-4 dry run (`p4v3-dry1/`);
  - the frozen snapshot and gate payload (`p3pr/`);
  - `sibling_args.txt` and `p3_plain_args.txt`.

  Keep it until the arc ends.

## Verification commands for the next thread

```bash
cd <your juniper-ml worktree> && git fetch -q origin main && git log --oneline -3 origin/main
gh pr view 2718 --json state,mergedAt,mergeCommit --jq '{state, mergedAt, mc: .mergeCommit.oid}'
P=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/lexical-waddling-church/tmp/spelling
mkdir -p tmp/spelling && cp $P/sibling_args.txt tmp/spelling/
python3 -m venv tmp/spelling/venv && tmp/spelling/venv/bin/pip install codespell==2.4.1
D=tmp/spelling/venv/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt
python3 util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py --gb-dict $D | tail -1   # OK: 0 failure(s)
python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py apply --gb-dict $D --out tmp/spelling/p4-dry1 --include prompts/ \
  --decisions util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv $(cat tmp/spelling/sibling_args.txt) \
  --pinned util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv --dry-run | tail -8
```

## Git state at handoff

- **Predecessor worktree**: `juniper-ml/.claude/worktrees/lexical-waddling-church`, on branch `worktree-lexical-waddling-church`, fast-forwarded to `main` at `00fb3000`. It has no commits of its own and nothing staged; its only working changes are this handoff and the seven helper scripts, which this handoff's PR carries.
- **No sweep branch is open.** Part 4 has not started (a dry run only).
- This handoff reaches `main` through its own `docs(handoff)` PR, the only one from this arc open when the predecessor stops.
