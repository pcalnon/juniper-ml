# Phase-1 pre-registration v1.3 -- fidelity review and landing, record

**Document reviewed**: v1.3's DRAFT, frozen as `validation/frozen/prereg_v1_3_draft.md` (sha256
`1e26f3b054a2f397ff74753afb93a0d0b3e718becd0cc3ccd6b0bcd24ed8e74e`, 1058 lines), against v1.2, frozen as
`validation/frozen/prereg_v1_2.md` (sha256 `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, 1013
lines), with the plan's v0.9 change list against the plan's v0.8
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, sha256 `ff7c4174...`).
**Result**: `preregistration_phase1.md` v1.3 (sha256 `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`,
1058 lines; the same value is in `preregistration_phase1.sha256` and in the log's v1.3 row) and the plan's v0.9 (sha256
`c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27`).
**Dates**: drafted, reviewed and landed 2026-12-11 (UTC).
**Rulings carried**: every row of `preregistration_phase1_log.md` dated 2026-12-10T22:53:54Z, verbatim there; the
candidate texts they adopt are `validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (candidate A of Q1 to Q6, the
recommended answer of S1 to S10) and, for S1 to S10, part 4's texts beside it, `proposed_prereg_note_part4.txt`.

## 1. How v1.3 was made

1. **The DRAFT** (session 7's drafter, lane D3, 2026-12-11, 11:03Z to 11:42Z): v1.2 amended by every ruling of
   2026-12-10T22:53:54Z, each in the rule it names and labeled post hoc (PR-0.5): 19 changes, each a row of
   `prereg-v1_3-review/drafter/CHANGES.md`: the header 3; PR-0.7 1 (the new departure (22)); PR-2.2 4 (Q4, Q3, Q1 and
   Q6); PR-2.3 1 (Q2); PR-5.1 1 (S1); PR-5.2 1 (Q5's clarification of R7); PR-5.6 8 (S3 with S4 and S8, S2, S6, S5, S9
   twice, S10, and the next step). Part 9 is unchanged: its carry item C3-16 stays true. Applied by
   `prereg-v1_3-review/drafter/build_draft.py`, whose inversion gives v1.2 back byte for byte (`build_report.json`). No
   number moved. The drafter also wrote the plan's change list (`drafter/plan_v0_9.md`), the log row's draft
   (`drafter/log_row.txt`), a survey of the scripts holding v1.2's sha256 (`drafter/script_constants.txt`) and a census
   of every line naming v1.2 in the arc's notes and the evidence files (`drafter/version_mentions.txt`: 126 mentions,
   13 of them present-tense statements the landing makes false).
2. **The texts no candidate gives** (marked DERIVED in `CHANGES.md`): the next step's sub-bullet of PR-5.6, which carries
   the log row's own words (no v1.2 sentence made L5's pre-registration wait for PR-5.6's rule: the drafter found it,
   the lane re-derived it, and v1.2's fidelity review had found the same, its V12-8 in `validation/prereg-v1_2-review/lane-V12/findings.txt`); the departure (22); S6's "a review
   or survey backward only"; and the header's clause that tells the items' labels apart. S3's "or its high or low over a window", the item's own
   words like S6's clause, came from the lane's V13-1 (`lane-V13/patched_CHANGES.md`). S7's reading and two of S9's
   parts (the twelve key aliases and the no-hit query) carry no text, the ruling giving them none (V13-3).
3. **The fidelity review**: one lane, V13, at high rigor, on 2026-12-11 (11:43Z to 12:13Z): the DRAFT against v1.2 and
   the rulings, the plan's change list against the plan's v0.8, the log row's draft, the census, and the texts the
   landing's script and note editors write (section 2).
4. **The fixes**: all 11 of the lane's fixes (`prereg-v1_3-review/lane-V13/fixes.json`). The 2 on the DRAFT turn it into
   v1.3 byte for byte (applied by the lane's `build_fixes.py` and, independently, by the orchestrator: both give
   `05304d7e...`); the 1 on the plan's change list gives `lane-V13/patched_plan_v0_9.md`, from which the plan's v0.9 was
   applied; the 4 on the log row's draft give `lane-V13/patched_log_row.txt`; the 1 on `CHANGES.md` gives
   `lane-V13/patched_CHANGES.md`; the 3 on the census give `lane-V13/patched_version_mentions.txt`, which the landing
   applied (section 4). V13-7 is procedural, with no fix: the landing ran on 2026-12-11, the date the note editor
   writes. No second review was owed for them; the landing pull request as a whole had a one-lane check before its push
   (section 5).

## 2. The lane

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V13 | fidelity of v1.3 to v1.2 and to the rulings: every difference mapped, the adaptations and the texts no candidate gives, the next step against every v1.2 sentence, PR-0.7 against the plan, the header and Part 9, the plan's change list, the log row, the script and note texts, the version census, the spelling of new text | 7 | 0 | 0 | 4 | 3 | push-with-fixes |

The lane's own diff found 9 hunks (14 line opcodes), each mapped to a ruling, a text no candidate gives or the version
bookkeeping (`lane-V13/my_hunks.txt`, with its checks in `lane-V13/checks/`): no stray byte, no spelling conversion of
v1.2's text, no number moved. Every one of Q1 to Q6 and S1 to S10 that carries text (all but S7 and two of S9's parts: section 1, item 2)
appears in its rule, attributed and labeled post hoc.
The departure (22) is needed: the plan stops line L1 only when the stopping rule is met and gives it no budget. Each of
the change list's old spans occurs once in v0.8. The texts `tmp/reeval/s7/edit_scripts.py` and
`tmp/reeval/s7/note_pin_edits.py` write (archived as `landing/edit_scripts.py` and `landing/note_pin_edits.py`) were
checked true. Spelling: 0 hits, with a control that finds 5.

The drafter's flags, as the lane ruled them: Q6's "chosen subset" leaves class 0 as it is; the items' labels (Q1 to Q6,
S1 to S10) are told apart from the plan's Q1 to Q7 and PR-5.2's S1 to S5 by their ruling's time; S4 belongs in PR-5.6
only; the ruling names no one to report the coverage limit, and PR-5.6 carries its words as they are; S6's clause holds
beside v1.2's "each reference and each citer".

`prereg-v1_3-review/lane-V13/SHA256SUMS` is the lane's own: `sha256sum -c --ignore-missing SHA256SUMS` in that directory
verifies its 26 archived files, and `prereg-v1_3-review/drafter/SHA256SUMS` the drafter's 9. Each list also names files
that are not archived, which `--ignore-missing` skips: the lane's Python helpers (`check_review.py`, `make_fixes.py`,
`spelling_input.py`), its record of its inputs' sha256, its fix builder's output and its patched copy of the DRAFT
(equal to v1.3); and the drafter's `analysis/` and `frozen/` copies, its working copies of the DRAFT and the plan, and
its survey and census scripts and their JSON outputs, its new-text file (`new_text.txt`), its v1.2-to-DRAFT diff,
and its spelling check and that check's output. They stay in the arc's scratch (`tmp/reeval-v1_3-review/`,
`tmp/reeval/v1_3/`).

## 3. Findings, one row each

| Id | Severity | Location | Defect (first sentence) | Fixes | Verdict |
| --- | --- | --- | --- | --- | --- |
| V13-1 | MINOR | PR-5.6, "Bearing on E5 or PES", the target list S3 carries; the log row | S3's ruling covers a forecast of an equity's high or low over a window; the carried text does not plainly cover it. | V13-1a to V13-1c, V13-1d | APPLIED: "or its price at a future date or its high or low over a window" (the item's own words) |
| V13-2 | MINOR | PR-2.2, Q3's sentence after R4's; the log row | "whatever their kind" carries Q3's words, but in PR-2.2 "kind" is the signal kind, while the ruling's kind is PR-2.3's, fitted or population. | V13-2a to V13-2c | APPLIED: the attribution names PR-2.3's kind |
| V13-3 | MINOR | the log row; the change list's P06 (Part 14.8) | For S9's key aliases, "v1.2's words hold them" is not true: only line L1's part-4 protocol (`l1/protocol_part4.md`, P4-5 (g)) reads two keys of one report as one. | V13-3a to V13-3c | APPLIED: no text, the ruling giving none |
| V13-4 | MINOR | the L1 note, Part 9, "What remains", items 1 and 3; the census | The note says L5's pre-registration waits for PR-5.6's rule; once v1.3 lands, its PR-5.6 and PR-0.7 (22) say the opposite. | V13-4 | APPLIED: the landing edits both sentences (section 4) |
| V13-5 | NIT | the evidence README, the row of `validation/prereg-v1_3-rulings/`; the census | "v1.3 is to carry the rulings" is a present-tense version statement that neither a search for "v1.2" nor a prefix finder catches. | V13-5 | APPLIED: "v1.3 carries the rulings" |
| V13-6 | NIT | the census and the landing's note editor | Both moved the same four lines of the L2 and L3 notes, in different words. | V13-6 | APPLIED: the census says the note editor moves them; the landing applied the census to the L1 and L4 notes only |
| V13-7 | NIT | the landing's note editor | The landing date is a literal in three texts. | procedural | HELD: the landing ran on 2026-12-11 |

## 4. The landing (2026-12-11)

- **The pre-registration.** v1.2 frozen as `validation/frozen/prereg_v1_2.md` (equal to main's `0058f770...`), the
  DRAFT the lane read as `validation/frozen/prereg_v1_3_draft.md`, v1.3 written to `preregistration_phase1.md`, and its
  sha256 to `preregistration_phase1.sha256`, at 12:14:07Z (`tmp/reeval/s7/install_v13.py`, archived as
  `prereg-v1_3-review/landing/install_v13.py`).
- **The log.** One row, `2026-12-11 (push)`, from the lane's patched draft with its fill-ins, its sentence on the
  scripts corrected to what the script editor changed and to the build labels left to line L1's part 5
  (`landing/log_row.py`).
- **The scripts.** The 14 scripts that held v1.2's sha256 (re-grepped over `util/` and `tests/` before and after: no
  other holder) hold v1.3's (`landing/edit_scripts.py`): 14 sha256 constants and 11 version constants; 12 header and
  comment lines that name the version, the two that list the plan departures adding PR-0.7 (22); and two refusal texts
  that named v1.2, which name v1.3 (five others name it through the version constant, and the rest name only the sha256). Each script's own check accepts
  v1.3 and refuses the frozen v1.2, but `2026-12-04_lmu_reeval_l3_v4_output_checks.py`, which records the
  pre-registration without enforcing it, records the mismatch (`landing/prove_checks.json`; `landing/prove_checks.py`:
  14 of 14). The outputs they wrote before keep the sha256 they recorded, as computed (PR-8.1).

  | script (`util/ad-hoc/`) | sha256 with v1.2's constants (main) | sha256 with v1.3's (this pull request) |
  | --- | --- | --- |
  | `2026-12-03_lmu_reeval_l0_checks.py` | `b99a406ace4ac618448e239cc33574cbc9e5698426084b75e47a015e11230bd5` | `ed03050c6908ceb82b359a4b6cc3b882cb532fe8d5459b6ea60c7e8f13902fdb` |
  | `2026-12-03_lmu_reeval_l0_n8_recompute.py` | `49014716732f2048906f70b344e15073bd7d91b6444027d2bab7c45c447fc385` | `87f994a7de08489fdb8d589f5bcc20af7892bb43c3d2aa08679413c5877a353c` |
  | `2026-12-03_lmu_reeval_l0p_annotations.py` | `a5901a271f28477b8454e32b64195d103eb647dcf2b96890d9cc2960198976c6` | `505831c66797cfd87c361d8e1bd548f458c48663f9552c8ab501ddc1a25169fa` |
  | `2026-12-03_lmu_reeval_l0p_ledger.py` | `686c361081c6f1f3959cb2878cb325f001697a584930fe562cf71703c13c327c` | `2399d9fecd41cf10d4730cfe8a57b91830727ce501130d9d070856757d2d04cf` |
  | `2026-12-03_lmu_reeval_l1_common.py` | `e7bdf05b226f2542c373cb1d5692aa57cfc18c64e55d3dd009ef821d9c5596d5` | `3c650a74dc9cedc1b74de0cf51d6ef7612cf697a61338100f1691419a4a28145` |
  | `2026-12-03_lmu_reeval_l3_topology_viz.py` | `3f11fa9b538a038fdcfb41c3402a95fb3c5d63670ca2b701f29f76239bd69146` | `28e3094f51491bd164023caf93e93fbb01d01f112ef80e197074077ca18dd619` |
  | `2026-12-03_lmu_reeval_ld_common.py` | `c70a52d9ab3ee6b99b6d4a761699072ec6366a5b15119e9a4044ebe36f1c9c39` | `364bac9502e092eb4483d7458901da9aab03d1bda7bb324bd47b1afc082e53cb` |
  | `2026-12-04_lmu_reeval_l2_claims.py` | `570f2fea3f0988368a6d4f3328a811c6dcafecc11849401656541eaf42330342` | `acd10e5af944f381fe4bf6af242f8621cdaa0f984760eb5d71c2673695e15a07` |
  | `2026-12-04_lmu_reeval_l2_common.py` | `8eb27283ce8fcb22f12a313c8ba0fe0cc6370b40e24976a7c5187b4763a745db` | `44c845a98b86a7ff279d89173fb42f52d7bd7c84e80212467e4f25f7914634e4` |
  | `2026-12-04_lmu_reeval_l2_ocr.py` | `4d19e54829ba4a30e7ec25d0c0263845d71388dbea38a6d19daae630f97b0c64` | `e3e974a6542ed8e81b997dde375bf8554d3b6919b49316bca2af6d71325263c0` |
  | `2026-12-04_lmu_reeval_l2_repro_check.py` | `6485e4c8ed405082e2206e0fe82438f0ed22dd686a33aef5845d57f958a4a600` | `99455dc0cce70cfab17a7d69bd4a9ef5d3b746ce7bcacacc7eba0103fc8815fb` |
  | `2026-12-04_lmu_reeval_l3_v4_output_checks.py` | `4a03387deeff50ca14385bc49c95ab6b116dd39c543f9e9ad79b85aab8d43adf` | `52ee6b0c3ca964d43cc82e19e1b1a56ad135a7d50ee50528e94e878016d78e56` |
  | `2026-12-04_lmu_reeval_l4_envs.py` | `191175d57254269912c8396b4548c319cb4f9be92534eca648025f3f2c80c1f4` | `da1c8c214d427aaead51ab862c1f9647cadc3205abe826bf0b62ecf972e14607` |
  | `2026-12-07_lmu_reeval_l4_compare_common.py` | `72c1c622a134a6a8a4f52f4142547e84733e4ab82753a06c91fff149512fc66e` | `650d351f5e16de59e8c1dbc2b54ccf7bd312f3e84da6937b66aace7228f00bd5` |

- **Left to line L1's part 5.** Line L1's build, `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`, holds no sha256 (it
  checks through `2026-12-03_lmu_reeval_l1_common.py`), but 12 of its labels mark the outputs it writes as computed
  under v1.2 (`drafter/script_constants.txt`, part B). Part 5 edits that script and rebuilds those outputs under v1.3,
  so the labels move with it; the outputs on main keep v1.2's labels, as computed. Part 4's five scripts of 2026-12-10
  hold no sha256 and no such label: four check through the same module, and the fifth, a library, is imported only by
  scripts that do.
- **The plan.** v0.9 (`landing/apply_plan_v0_9.py`, from `lane-V13/patched_plan_v0_9.md`; fill-ins: the date, v1.3's
  sha256, this record's path): P01 to P06 and nothing else. Its status line lists line L1's bounded part 5 as not
  yet run, though part 5 started before the push and has no result yet, as v0.8 listed part 4 (v1.2's pre-push
  finding P6-18, `validation/prereg-v1_2-review/prepush/findings.txt`); the plan's next version corrects it.
- **The pins and the collateral.** The L2 note, `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`,
  becomes v0.5: Part D4.10's four script sha256, its sentence on why they moved, the header's note of where v1.3
  replaces v1.2, and a dated entry (`landing/note_pin_edits.py`, archived with the three adjacent string literals of one
  list element in its `l2_entry` joined into one, which CodeQL's `py/implicit-string-concatenation-in-list` would
  flag; the text it writes is unchanged, and the copy that ran is `tmp/reeval/s7/note_pin_edits.py`, sha256
  `8b96e2d3...`). The L3 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, lines 8 and 9: the topology
  script's new sha256 and the versions its `figures` subcommand checks (the same script). The L1 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`: its header's
  sentences on which version line L1's shared module holds and where v1.3 replaces v1.2, Part 9's two sentences on L5's
  pre-registration waiting (V13-4), and a "Landing edits, 2026-12-11 (session 7)" subsection
  (`landing/version_mentions_apply.py`, `landing/l1_note_landing_entry.py`); its status line and Part 9's item 2, which still present
  the rulings of 2026-12-10T22:53:54Z as open, are left to line L1's part 5, whose brief
  (`tmp/reeval/briefs/L1_PART5.md`) assigns them to the note's v0.11. The L4 note,
  `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`: its binding-rules block and
  its Scripts paragraph (`landing/version_mentions_apply.py`). The evidence README,
  `reports/2026-12-03_lmu-skill-reevaluation/README.md`: its intro, the pre-registration table (v1.3's row, the
  sidecar's row, this record, the frozen v1.2 and DRAFT, the review's directory, the rulings' row: V13-5), its `l2/`
  line on the scripts' constants and its `l4/` line on the re-recording (`landing/readme_edits.py`). The LD and L0
  notes are untouched.
- **Line L4's record.** `l4/environments.json` re-recorded under v1.3 at 12:16:13Z, last, after the plan's final edit
  (`--build record`, no rebuild, with the interpreter flags and environment of the earlier re-recordings: `-I -B`,
  `PYTHONDONTWRITEBYTECODE=1`): only the pre-registration's sha256 and version (also in the in-process pin record), the
  script's and the plan's sha256 and the times changed; the disk count did not; the freeze files are byte-identical;
  `--verify` passes (0 mismatches).
- **Line L1's part 5** started at 12:14:50Z under v1.3 as installed in the worktree, before this pull request's push
  (the log's v1.3 row says so). Until this pull request merges it edits none of this pull request's files; it edits the
  L1 note only after the merge (its brief, `tmp/reeval/briefs/L1_PART5.md`).

## 5. The pre-push check (one lane, the whole pull request)

One lane, P7, on 2026-12-11, on a frozen copy of the pull request (75 files: 25 changed, 50 new; equal to the live
files, which it re-checked at 12:43:52Z, and to the base, main at `f4e51b58`, which three later test commits on main
leave unchanged for these paths), against item 1 of session 6's handoff and the sources above: 14 findings, 1 BLOCKER,
0 MAJOR, 3 MINOR and 10 NIT; verdict push-with-fixes. Its files are in `prereg-v1_3-review/prepush/` (`findings.txt`,
`fixes.json`, `LOG.md`, `AGENT_REPORT.txt`).

- **The BLOCKER.** P7-1: the archived note editor (`landing/note_pin_edits.py`) held one list element made of three
  adjacent string literals, which CodeQL's `py/implicit-string-concatenation-in-list` flags, and an unresolved alert
  thread blocks the merge. The lane found it by reading; the CodeQL prescreen
  (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) does not predict that query (it reports no alert on the file as
  it was). Fixed by joining the literals, in the archived copy and its source in the arc's scratch alike: the function's
  output is identical, proven both ways. A token-level check of the pull request's 26 `.py` files then finds no such
  list element; its control, the frozen copy from before the fix, finds two lines.
- **The MINORs.** P7-2: section 1 counted the lane's log-row fixes as 3; they are 4. P7-3: section 2 said every one of
  Q1 to Q6 and S1 to S10 appears in its rule; S7 carries no text. P7-4: the L1 note's status line and Part 9's item 2
  still present the rulings of 2026-12-10T22:53:54Z as open; they are left to line L1's part 5 (its brief), and the
  note's landing-edits subsection and section 4 now say so.
- **Applied.** All 17 of its text fixes, each target's own through the arc's applier in strict mode
  (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`; `landing/apply_prepush_fixes.py`, with the fixes as
  applied in `landing/prepush_fixes_applied.json`). P7-13, procedural: this section, and the lane's files in the archive.
- **What the lane held.** v1.3 is the frozen DRAFT with the fidelity review's 2 fixes, byte for byte; the frozen v1.2
  and the sidecar are right; the plan's v0.9 is v0.8 with P01 to P06 exactly; every recorded sha256 recomputed (section
  4's script table, Part D4.10's rows, the L3 note's line 8, `l4/SHA256SUMS`, the archive's sums); its own re-proof of
  the 14 scripts' checks passes 14 of 14; the log row's counts match line L1's `l1/determinability.json` on main;
  spelling (0 hits; its control 6), links, tables (none malformed), the secret scan (no finding; its control 26), the
  prescreen, the loop-variable check and pyflakes are clean. It read none of line L1's part-5 results.
- **Not checked by the lane**, and run by the orchestrator after its fixes, on the 81 files of the pull request as
  pushed: pre-commit (it passed and changed no file), G-TMP, G-PATH, the CodeQL prescreen (no predicted alert in 26
  files), the loop-variable check, the doc-link check over the tree, and the pinned secret scanner (no finding; its
  control 26); the Sequence Safety probe (no symbol lost; 15 small documentation deletions, each a replaced line, none
  failing); the spelling check on every added line (0 hits). Line L4's `--verify` passed at 12:16Z. CodeQL itself runs
  on the push.

## 6. Left open, for L5's pre-registration or a later ruling

- **Who reports the coverage limit.** The next-step ruling says the coverage is reported as a limit and names no
  reporter; v1.3's PR-5.6 carries its words as they are. Line L1's part 5 reports the stopping rule's state and the
  coverage as a limit (its brief, `tmp/reeval/briefs/L1_PART5.md`), and L5's pre-registration, which proceeds
  whatever that state, is, on lane V13's reading (its flagged item 6), where the limit is carried into the verdicts.
- Carried for L5's pre-registration in Part 9, unchanged and neither a ruling: which value an own-ticker median takes for
  a cross-sectionally demeaned R2 (line L1's C3-16; part 4's own-ticker cells now hold such values:
  `validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`, its last paragraph), and T1.1's read at each delay's sample
  center (line L4).
- Still open from v1.1's and v1.2's records (`validation/prereg_v1_1_record.md` and
  `validation/prereg_v1_2_record.md`, section 6 of each): whether "evaluated" (P1) means an interval or a test;
  whether "measured size" is line L2's synthetic figure or L5's own; PR-3.1's bootstrap, oversized at the forecast
  level too; and, from v1.2's alone, p3-d's and p3-h's own answers, for the counts reported beside the stopping
  rule (neither is among the items ruled at 2026-12-10T22:53:54Z).
