# Handoff — American spelling sweep: the closing rescan landed; one follow-up PR for the Overtoad's rulings of 2026-12-04 next

**Date**: 2026-12-04 (UTC)
**Arc**: the repository-wide British-to-American spelling sweep of juniper-ml's documents
**Predecessor session**: `purring-singing-scroll` worktree (`juniper-ml/.claude/worktrees/purring-singing-scroll`)
**Predecessor handoff**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_american-spelling-sweep-part-4-landed-closing-rescan-next.md`. Its rulings, per-part procedure and traps still apply; this one records what changed.

---

## Goal

Land the sweep's last PR. It applies the Overtoad's rulings of 2026-12-04, which answer the three readings juniper-ml#2772 stated, and it converts the residue written since #2772. Regenerate it from current `origin/main` just before upload, have two independent agents review it, test it, and merge it. That ends the arc.

The follow-up does four things:

1. **The CAN-015GH design's three `behaviour`**, in `notes/JUNIPER_2026-05-04_JUNIPER-ECOSYSTEM_PHASE-6E-DEFERRED-CAN-015GH-DESIGN.md`:
   - line 466, a code span in the g-PR table's Title column (the design's own planned title for g-5);
   - line 678, a code span in the same column (the planned title for h-0);
   - line 694, the risk row's quotation of that title, `"no behaviour change"`.

   Row 4 of `util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv` keeps line 694: correct it to `convert` in place, because `decide` refuses a contradiction. Code-span hits never reach `review.tsv`, so `decide` cannot record lines 466 and 678 either. Write their rows directly, taking `line_key` and `occurrence` from a `scan`'s `hits.tsv`. A decision row overrides an excluded context.
2. **The agent-written `notes` column of `reports/e2e/<run>/statuses.tsv`**: 34 words in 10 files. The runs are `20260810T002233Z`, `20260811T010700Z`, `20260816T124231Z`, `20260817T093715Z`, `20260817T101500Z`, `20260820T080544Z`, `20260821T212306Z`, `20260824T080426Z`, `20260825T041134Z` and `20260826T215010Z`.
   - Name each file with `--plain-text`, which lays it out as Markdown. A dry run converts 30 words by rule and leaves 4 UNDECIDED in `20260811T010700Z`, all prose: lines 62, 68 and 86, and the first `labelled` on 92. A double quote pairs across rows there. Their convert rows are in the misses review's `fixes.json` (see Evidence below).
   - **Trap**: add those 4 rows only together with `--plain-text` for that file. Otherwise they match no hit, and `apply` fails them as stale.
   - **Check every conversion sits in the `notes` column** (the third), never in `row_id`, `status` or `screenshots`. Compare each changed line field by field.
   - **Consumers**: `util/ad-hoc/e2e_append_statuses.py` appends rows from an agent's `rows.json`. `util/ad-hoc/e2e_matrix_fill.py` and `util/ad-hoc/e2e_row_coverage.py` read only `row_id` and `status`. The tests use fake TSVs.
   - **Pins**: none of the 10 is pinned. Re-check on the unconverted tree. The pin census hashes `.md` and `.txt` files only, so also run the other-digest census (`util/ad-hoc/2026-12-03_british_spelling_sweep_other_digest_pins.py`) on the dry run's manifest.
3. **The tool's record** in `util/ad-hoc/2026-11-28_british_spelling_sweep.py`'s docstring.
   - Its closing-rescan paragraph says `.json and .tsv data files stay data`. Correct it to the rulings below, and add that a planned title in a code span converts.
   - Widen the `--plain-text` help: it says `.txt`, but the tool reads any named text file as Markdown.
4. **Residue since #2772.** The LMU reevaluation's Phase 1 landed after the rescan, in PRs up to juniper-ml#2785. Its session, `abstract-wiggling-beacon-f1`, is still writing. On `main` at `efe1ed38` (2026-12-04), a dry run of every area finds 235 words by rule in 19 Markdown files, plus 9 UNDECIDED:
   - **85 words in 6 files that convert**:
     - `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (65);
     - `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md` (10);
     - `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md` (2);
     - under `reports/2026-12-03_lmu-skill-reevaluation/`: `validation/prereg_round1_record.md` (4), `preregistration_phase1_log.md` (3) and `README.md` (1).
   - **150 words in 13 documents that other files pin.** The run refuses them until `--pinned` names them. Rebuild the pin census on the unconverted tree, and add them to the list.
     - Under `notes/`: the dataset audit and the Voelker implementation audit.
     - Under the reevaluation's `reports/`:
       - the L0 ledger, checks summary and annotations disposition;
       - the L1 protocol, effects tables and papers disposition;
       - the Phase-1 pre-registration and its two frozen copies;
       - the lane-L ledger;
       - the LD note at the rulings freeze.
   - **15 new tracked `.txt` files** hold 149 British words, mostly lane findings under `reports/2026-12-03_lmu-skill-reevaluation/validation/`. Census each one: agent findings convert and tool output keeps. Classify `l1/verify_report.txt` in particular.
   - **4 headings move**: check for links to the old anchors.

   That session will keep adding documents. Regenerate just before upload, and tell it when the PR is open.

### The Overtoad's rulings (binding; do not re-ask)

Every earlier ruling stands. The part-3 handoff (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_american-spelling-sweep-part-3-landed-part-4-next.md`) records them, and the predecessor handoff records part 4's two readings. These are new on 2026-12-04. The first three answer juniper-ml#2772's three stated readings (2026-12-04T01:41:29Z); the last answers a clarifying question (07:23:42Z).

1. **"correct as decided"**: a verbatim quotation of a pinned juniper-ml document converts, like any juniper-ml document, while the pinned document itself stays byte-identical. #2772's four quotations of the LMU reevaluation's frozen plan copies stay converted.
2. **"reviewer is correct, let's convert them"**: the CAN-015GH design's planned PR titles in code spans convert, and so does the risk row that quotes one (item 1 above).
3. **"agent written notes should be converted"**: the `notes` column of the e2e `statuses.tsv` files converts (item 2 above).
4. **"Only the .tsv notes"**: the answer when asked whether ruling 3 also reaches agent prose inside `.json` files (31 tracked files, 175 British words, mostly reviewers' fix proposals and verdicts). `.json` files stay data.

## Completed

- **juniper-ml#2772**, the closing whole-repository rescan, merged 2026-12-03T18:01:15Z as `2feca047`.
  - **Upload**: 9 signed batch commits from a frozen snapshot, regenerated on `main` at `b67dbf38`; the shepherd re-synced the branch twice.
    - All 42 files on `main` equal the snapshot except `docs/REFERENCE.md`, which also carries another PR's change. The squash's own hunk there is the one reviewed word.
    - Main's post-merge runs on `2feca047` succeeded: CI/CD Pipeline, CodeQL Analysis, Post-Merge Main Verification, and CI — juniper-ci-tools.
  - **Conversions**: 228 in 39 files.
    - 97 residue words: the two LMU studies and their reports, the plan v1.15.20 review briefs, and a ci-tools CHANGELOG entry.
    - 93 in 13 agent-findings `.txt` files.
    - 24 in the comments and docstrings of parts 1 and 2's code fences.
    - 8 in parts 1 and 2's quotations, re-read under the quotation ruling; decision rows 18, 19, 32, 46, 61 and 70 were corrected.
    - 3 in `util/ad-hoc/2026-10-04_backup-phase-b-round3/RECORD_HEADER.md.in`, and 1 `unmarshaller`.
    - 2 in `notes/requirements/id_assignments.yaml`, by hand.
  - **Pinned**: 55 documents stay byte-identical. The pin census, rebuilt over every area, added six to `util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv`.
  - **Tool**: seven forms joined EXTRA_WORDS, and the `analogue` note now matches its rule. The docstring records part 4's open holes and the five that the rescan's reviews found. The decisions file gained 40 rows.
  - **Reviews**: two independent reviews.
    - 3 false conversions, reverted: two canopy `git log` captures and a quoted service error.
    - 4 misses: 2 converted; the CAN-015GH titles and the `statuses.tsv` notes were kept under readings the Overtoad has now reversed.
- **On `main` at `2feca047`**, a dry run of every area finds 0 conversions and 0 UNDECIDED. The residue in item 4 landed after it.
- The LMU reevaluation session (`abstract-wiggling-beacon-f1`) was told that its plan converted (64 words), and to base its next edit on `main`.

## Key context and traps

- **The isolation guard** refuses `git … $(cat list)`, a command naming `.github/` beside another command, and a heredoc whose text holds `git`. What runs instead:
  - `git restore --source=HEAD --worktree --pathspec-from-file=LIST`;
  - `git diff --name-only HEAD --output=LIST`;
  - the `--include` arguments read from an args file (`$(cat FILE)` passed to a non-git tool).
- **`main` moves often.** Regenerate just before upload; the uploader refuses when `main` has touched a carrier path since its base.
- **HTTP 499 on the uploader's batch 1** left the branch at the base, with no commit and no PR. A `GET` of the ref and `gh pr list --head` confirmed it. Deleting the empty ref and re-running the uploader then worked, and its own retry absorbed a later 499.
- **The gitleaks gate's run log shows a subset of findings.** Read `PAYLOAD/files.log` for all of them. A follow-up that uploads none of `docs/REFERENCE.md` or the three backup notes meets none of #2772's 19 accepted findings.
- **The three local-only regression failures** pass with `--tmpdir` outside the Juniper tree (43 tests), as before.
- **Inert, out of scope**: `util/ad-hoc/2026-10-05_reassemble_phase_b_record.bash:59` holds a British heading literal (code). A reassembly would regenerate it.
- **Evidence** stays in this worktree's `tmp/spelling/`. Keep it until the arc ends.
  - `rescan/`: the dry runs, applies, scans and censuses. Also `inc_args.txt`; `plain_list2.txt`, the 47 `--plain-text` paths #2772 named; and `pr/`, the snapshot and gate payloads.
  - `rescan-review/`: the briefs, and each lens's `findings.txt` and `fixes.json`. `misses/fixes.json` holds the follow-up's 7 decision rows.

## Verification commands for the next thread

```bash
cd <your juniper-ml worktree> && git fetch -q origin main && git log --oneline -3 origin/main
gh pr view 2772 --json state,mergedAt,mergeCommit --jq '{state, mergedAt, mc: .mergeCommit.oid}'
P=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/purring-singing-scroll/tmp/spelling
mkdir -p tmp/spelling && cp $P/sibling_args.txt $P/rescan/inc_args.txt $P/rescan/plain_list2.txt $P/rescan-review/misses/fixes.json tmp/spelling/
python3 -m venv tmp/spelling/venv && tmp/spelling/venv/bin/pip install codespell==2.4.1 markdown-it-py==4.0.0 mdit-py-plugins==0.7.0
D=tmp/spelling/venv/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt
python3 util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py --gb-dict $D | tail -1   # OK: 0 failure(s)
sed 's/^/--plain-text /' tmp/spelling/plain_list2.txt > tmp/spelling/plain_args.txt
python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py apply --gb-dict $D --out tmp/spelling/check0 $(cat tmp/spelling/inc_args.txt) \
  --decisions util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv $(cat tmp/spelling/sibling_args.txt) \
  --pinned util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv $(cat tmp/spelling/plain_args.txt) --dry-run | grep -E '^ERROR|DRY RUN|UNDECIDED hits'
# on 2026-12-04 at efe1ed38: ERROR, 13 files pinned but not named (item 4); files changed 19; conversions 235; UNDECIDED 9
```

Then rebuild the pin census over every area (`util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py`, on the unconverted tree). Add a `--plain-text` for each of the 10 `statuses.tsv` files and for each new `.txt` document, then the follow-up's decision rows.

## Git state at handoff

- **This worktree**: `juniper-ml/.claude/worktrees/purring-singing-scroll`, on branch `worktree-purring-singing-scroll`, fast-forwarded to `main` at `efe1ed38`. It has no commits of its own. Its working changes are this handoff and the updated latest-handoffs list, which this handoff's PR carries.
- **No sweep branch is open.** #2772's branch was deleted on merge. The follow-up has not started.
- This handoff reaches `main` through its own `docs(handoff)` PR.
