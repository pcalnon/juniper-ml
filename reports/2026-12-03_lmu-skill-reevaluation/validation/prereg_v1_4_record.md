# Phase-1 pre-registration v1.4 -- fidelity review and landing, record

**Document reviewed**: v1.4's DRAFT, frozen as `validation/frozen/prereg_v1_4_draft.md` (sha256
`a037768221e4469d4cfc1bc53078717e43c2e3768cbea581cc9cb21a711fd80b`, 1071 lines), against v1.3, frozen as
`validation/frozen/prereg_v1_3.md` (sha256 `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, 1058
lines), with the plan's v0.10 change list against the plan's v0.9
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, sha256 `c96f244e...`).
**Result**: `preregistration_phase1.md` v1.4 (sha256 `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`,
1072 lines; the same value is in `preregistration_phase1.sha256` and in the log's v1.4 row) and the plan's v0.10 (sha256
`97bf112b7639b8166078c7966b10b560e13022e51f47db94cf291f1940dcfc11`).
**Dates**: drafted, reviewed and landed 2026-12-12 (UTC).
**Rulings carried**: every row of `preregistration_phase1_log.md` dated 2026-12-11T22:32:51Z, verbatim there; the
candidate texts they adopt are `validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (candidate B of R1, R2 and R4, and
candidate A of R3, A1 and A2; A3 to A5 carry no text). Part 5's own texts beside it, `proposed_prereg_note_part5.txt`,
give v1.4 no words. Below, R1 to R4 and A1 to A5 are the items ruled at 2026-12-11T22:32:51Z, never the rulings R1 to
R12 of 2026-12-08T04:30:09Z.

## 1. How v1.4 was made

1. **The DRAFT** (session 8's drafter, lane D4, 2026-12-12, 00:37Z to 01:22Z): v1.3 amended by every ruling of
   2026-12-11T22:32:51Z, each in the rule it names and labeled post hoc (PR-0.5): 9 changes, each a row of
   `prereg-v1_4-review/drafter/CHANGES.md`: the header 3; PR-2.2 2 (R1, the signal kinds; R4, class 0); PR-2.3 1 (R3);
   PR-5.1 1 (A2, after ruling S1 of 2026-12-10T22:53:54Z); PR-5.2 1 (R2, beside Q5's text); PR-5.6 1 (A1, joined to
   S10's sentence). PR-0.7 is unchanged (no ruling departs from the plan's v0.9, checked ruling by ruling), and so is
   Part 9 (its carry item C3-16 stays true). Applied by `prereg-v1_4-review/drafter/build_draft.py`, whose inversion
   gives v1.3 back byte for byte (`build_report.json`). No number moved. The drafter also wrote the plan's change list
   (`drafter/plan_v0_10.md`: P01 to P05), the log row's draft (`drafter/log_row.txt`), a survey of the scripts that name
   v1.3 (`drafter/script_constants.txt`: 14 hold its sha256, with 39 lines to move; its part B classifies the 43 lines
   of part 4's and part 5's dated line-L1 scripts and the build, 2 of them PRESENT) and a census of every line naming
   v1.3 in the arc's notes and evidence files (`drafter/version_mentions.txt`: 166 mentions, 15 PRESENT, one HISTORICAL
   line the landing extends, and six statements of the L1 note that the rulings make stale).
2. **The adaptations, the reconciliations and the one text no candidate gives** (`CHANGES.md`). Each adaptation is only
   what joining needs: the locator prefixes dropped; first letters capitalized; R2's "under R7 (ii)" written "the input
   depends on", as v1.3's C11 adapted Q5's "under (ii)"; A1 joined at its ellipsis after S10's attribution; R3 placed
   after the hit-rate item's example, so that v1.3's "otherwise it is not mapped" keeps answering its "only if". Two
   reconciliations: R4's "class 0 is" reads "Class 0's stocks are" (class 0 keeps v1.3's US, horizon and sample
   conditions), and R2's sentence gains "however chosen" (without it, a membership chosen by a sample-wide screen would
   be an estimate by Q5's text and none by R2's; candidate B's reason, that a predictor's cross-section membership is
   graded nowhere, decides the overlap). R1 needs none: v1.3 already says "a ticker's own past". One DERIVED text: C03's
   clause telling these R1 to R4 from the rulings R1 to R12 of 2026-12-08T04:30:09Z. Not carried: R4's "like entries
   coded alike", which candidate B's text does not hold (a rule reaches every entry it describes; coding like entries
   is the catalog re-edit's). A3 to A5 carry no text: A3's reading is `l1/protocol_part5.md`'s P5-2, not v1.3's words,
   and its source bears under neither answer; A4 rests on v1.3's "screened at title level"; A5's readings rest on
   v1.3's words or the catalog's coding. No later part needs them stated: line L1's searching is closed. The fidelity
   review added a third reconciliation (V14-1) and appended its corrections to `CHANGES.md`
   (`lane-V14/patched_CHANGES.md`).
3. **The fidelity review**: one lane, V14, at high rigor, on 2026-12-12 (01:23Z to 02:01Z): the DRAFT against v1.3 and
   the rulings, the plan's change list against the plan's v0.9, the log row's draft, the script survey, the census, and
   the texts the landing's script and note editors write (section 2).
4. **The fixes**: all 11 of the lane's fixes (`prereg-v1_4-review/lane-V14/fixes.json`). The 2 on the DRAFT (V14-1a and
   V14-4) turn it into v1.4 byte for byte (applied by the lane's `build_fixes.py` and, independently, by the
   orchestrator with the arc's applier, `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`: both give
   `03cfac65...`); the 2 on the plan's change list give `lane-V14/patched_plan_v0_10.md`, from which the plan's v0.10
   was applied; the 4 on the log row's draft give `lane-V14/patched_log_row.txt`; the 1 on `CHANGES.md` gives
   `lane-V14/patched_CHANGES.md`; the 2 on the orchestrator's note editor give the copy that ran
   (`landing/note_pin_edits.py`, equal to the lane's patched copy; the copy before them stays in the arc's scratch as
   `tmp/reeval/s8/note_pin_edits_prefix.py`). No second review was owed for them; the landing pull request as a whole
   had a one-lane check before its push (section 5).

## 2. The lane

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V14 | fidelity of v1.4 to v1.3 and to the rulings: every difference mapped, the adaptations and reconciliations, A3 to A5's no-text claims, no carried text narrowing a ruling's reach, PR-0.7 against the plan, the header and Part 9, the plan's change list, the log row, the script and note texts, the version census, the spelling of new text | 8 | 0 | 1 | 2 | 5 | push-with-fixes |

The lane's own diff equals the drafter's in its changed lines (6 removed, 19 added), and its 8 token-level hunks map to
C01 to C09, the first holding C01 and C02 (`lane-V14/my_hunks.txt`): no stray byte, no spelling conversion of v1.3's
text, no number moved. R1, A1 and A2 are their candidates' texts verbatim but for their locators and final periods; R4,
R2 and R3 carry the reconciliations and adaptations of section 1; each has its time and its post hoc label. The A3 to A5
claims hold (V13-3's error is not repeated). No PR-0.7 departure is missed or added (the plan's Parts 1.2, 5, 6, 10 and
13). Each of P01 to P05's old texts occurs once in v0.9 (`lane-V14/check_plan.out`). The log row's counts match
`l1/determinability.json` (`review5_counts_both_ways`) and `l1/prisma.json` (`coverage_limit_part5`). The texts
`tmp/reeval/s8/edit_scripts.py` and `tmp/reeval/s8/note_pin_edits.py` write (archived as `landing/edit_scripts.py` and,
with V14-6's fixes, `landing/note_pin_edits.py`) were checked true but for V14-6 (`lane-V14/check_edit_scripts.out`,
`lane-V14/check_note_pins.out`): every script header saying that no later version changes its rules names only rules
v1.4 leaves alone. The lane's census (`lane-V14/census_v13.out`) finds 173 mentions against the drafter's 166, the 7
extra all HISTORICAL, and all 15 PRESENT new texts right. Spelling: 0 hits on the new lines before the fixes (131) and
after them (194), with a control that finds 5 (`lane-V14/spelling_check.txt`). The lane computed no PES value, median,
SESOI comparison or E5 verdict and graded no source; reading catalog codes and session 8's probe output displayed
single-source mapped values that `l1/determinability.json` already lists, none used, combined or compared
(`lane-V14/findings.txt`).

The drafter's flags, as the lane ruled them: R3's scope became V14-1. R1's floor and portfolios: accepted (the
single-ticker floor is the trade-off candidate B's "Why not first" put before the Overtoad, and "whatever the
instrument" reads to a portfolio's own past; adding "a portfolio" would put words in the ruling). R2's reach: accepted;
"however chosen" reverses Q5's reading for a predictor's cross-section membership chosen by a sample-wide screen, past
the two cases the Overtoad was shown (both memberships not shown point in time) but not past candidate B's
unconditional words. Class 1's developed-market branch, the labels (v1.3's bare "(rulings R1 and R5)" of 2026-12-08
stays: R5 has no namesake of 2026-12-11), A4's "screened" and R2's no-departure judgment: accepted.

The lane's records give v1.4 1,073 lines (`lane-V14/findings.txt`, `lane-V14/my_hunks.txt`, `lane-V14/build_fixes.out`):
its `build_fixes.py` counts the pieces `split("\n")` returns, one more than the lines of a file ending in a newline.
v1.4 has 1,072 lines (6 removed and 20 added against v1.3).

`prereg-v1_4-review/lane-V14/SHA256SUMS` is the lane's own: `sha256sum -c --ignore-missing SHA256SUMS` in that directory
verifies its 17 archived files, and `prereg-v1_4-review/drafter/SHA256SUMS` the drafter's 12. Each list also names files
that are not archived, which `--ignore-missing` skips: the lane's applier run (`applier/`, 17 files), its Python
helpers, its record of the 14 holders, its diff of v1.3 to the DRAFT, its collections of new lines and its word-hunk
output, and its patched pre-registration (equal to v1.4), note editor (equal to `landing/note_pin_edits.py`, archived
there) and applied plan list; and the drafter's frozen inputs with the script that froze them, its working DRAFT (equal
to `validation/frozen/prereg_v1_4_draft.md`) and applied plan list, its survey and census scripts with their JSON
outputs, and its spelling check with that check's control. They stay in the arc's scratch (`tmp/reeval-v1_4-review/`,
`tmp/reeval/v1_4/`).

## 3. Findings, one row each

| Id | Severity | Location | Defect (first sentence) | Fixes | Verdict |
| --- | --- | --- | --- | --- | --- |
| V14-1 | MAJOR | PR-2.3, the directional hit rate, R3's sentence (`CHANGES.md` C06); the log row; the plan's Part 14.9; `CHANGES.md` | R3's text is carried without its locator "PR-2.3 (Q2): ", and on its own it does not stay in Q2's p0 route. | V14-1a, V14-1b, V14-1c, V14-1d+V14-5, V14-1e+V14-4+V14-8 | APPLIED: "unless the source demeaned the target" before R3's attribution (the last words of `l1/protocol_part5.md` P5-1's Q2 sentence), a third reconciliation; read alone, R3's text could unmap the one hit rate the catalog maps through v1.3's demeaned-target route, Wolff and Echterling's, PR-5.4's only value at h 3, 5 and 10 |
| V14-2 | MINOR | the plan's change list, P05 (the new Part 14.9): the re-edit's scope | The parenthetical gives the re-edit part 5's scope only: two review edits undone, and R4 applied to the one entry F5-2 named. | V14-2 | APPLIED: "and each ruling's text applied to like entries in every part" |
| V14-3 | MINOR | the log row, "Read before it": the clause on session 8's read-only probes | It leaves out the third section of `tmp/reeval/s8/r1_r4_scope_probe2.out`, which the orchestrator wrote and read before v1.4 (the row lists the probes' counts at part 5's scope and R1's reach into parts 3 and 4). | V14-3 | APPLIED: R4's text at every entry's scope as an upper bound (116 effects re-coded): no cell's state moves; PR-5.4 holds no value at h 1, 2, 3, 5, 10 and 63 and one at h 21 and 42 |
| V14-4 | NIT | PR-5.2's S2, R2's sentence (`CHANGES.md` C08) | The reconciling words come last, ", however chosen (ruling R2 ...)", after "an estimate the input depends on". | V14-4, V14-1e+V14-4+V14-8 | APPLIED: "The membership of the cross-section a predictor is computed from, however chosen, is not an estimate the input depends on": the same words, the same reach |
| V14-5 | NIT | the plan's change list, P05 (Part 14.9's R2 summary) | The summary leaves out the reconciliation "however chosen". | V14-1d+V14-5 | APPLIED: "computed from, however chosen, no estimate the input depends on (R2)" |
| V14-6 | NIT | `tmp/reeval/s8/note_pin_edits.py`, `l2_edits()`: the pairs for the L2 note's header line 8 and its D4.10 line 206 | Both old texts start after the series' existing "and", so each of the two series would carry a doubled "and". | V14-6a, V14-6b | APPLIED; the three dates the editor hard-codes held: the landing ran on 2026-12-12 |
| V14-7 | NIT | the log row: the scripts' clause | Mixed tense in one clause. | V14-7 | APPLIED: "the 14 changed in" |
| V14-8 | NIT | `CHANGES.md`, C08's note and the Adaptations list | The rulings of 2026-12-11T22:32:51Z hold no R7 (R1 to R4 and A1 to A5), so this half of the reason does not hold. | V14-1e+V14-4+V14-8 | APPLIED: in `CHANGES.md`'s appended section; no text of v1.4 changes |

## 4. The landing (2026-12-12)

- **The pre-registration.** v1.3 frozen as `validation/frozen/prereg_v1_3.md` (equal to main's `05304d7e...`), the
  DRAFT the lane read as `validation/frozen/prereg_v1_4_draft.md`, v1.4 written to `preregistration_phase1.md`, and its
  sha256 to `preregistration_phase1.sha256`, at 02:02:47Z (`tmp/reeval/s8/install_v14.py`, archived as
  `prereg-v1_4-review/landing/install_v14.py`). v1.4 is the DRAFT with V14-1a and V14-4 and nothing else: re-applied for
  this record, the two fixes give v1.4's bytes, undoing them gives the DRAFT back, and none of the other nine fixes' old
  texts is in the DRAFT. Its 8 hunks against v1.3 remove 6 lines and add 20; none is in PR-0.7 or Part 9.
- **The log.** One row, `2026-12-12 (push)`: the lane's patched draft with its six fill-ins (the date, v1.4's sha256,
  the script count, this record's path, the review's directory and the sentence on line L1's catalog re-edit) and no
  other change (`landing/log_row.py`; the row as appended, `landing/log_row_final.txt`). The drafter's row already
  carried the scripts' sentence as the script editor changes them, so, unlike v1.3's, it needed no correction.
- **The scripts.** The 14 scripts that held v1.3's sha256 (re-grepped at landing; for this record, 14 files under
  `util/` and `tests/` hold v1.4's sha256 and none holds v1.3's) hold v1.4's (`landing/edit_scripts.py`, given no
  departure to add; it imports session 7's editor, `tmp/reeval/s7/edit_scripts.py`, the bytes of
  `validation/prereg-v1_3-review/landing/edit_scripts.py`, sha256 `7c810f29...`): 14 sha256 constants and 11 version
  constants; 12 header and comment lines that name the version,
  the two that list the plan departures keeping PR-0.7 (22) as their last; and two refusal texts that named v1.3, which
  name v1.4. Each script's own check accepts v1.4 and refuses the frozen v1.3, but
  `2026-12-04_lmu_reeval_l3_v4_output_checks.py`, which records the pre-registration without enforcing it, records the
  mismatch (`landing/prove_checks.json`; `landing/prove_checks.py`: 14 of 14). The outputs they wrote before keep the
  sha256 they recorded, as computed (PR-8.1).

  | script (`util/ad-hoc/`) | sha256 with v1.3's constants (main) | sha256 with v1.4's (this pull request) |
  | --- | --- | --- |
  | `2026-12-03_lmu_reeval_l0_checks.py` | `ed03050c6908ceb82b359a4b6cc3b882cb532fe8d5459b6ea60c7e8f13902fdb` | `8d9198e1360fcf930f76cffba81e9c027579bfd05ca0373b667d5c067f842f32` |
  | `2026-12-03_lmu_reeval_l0_n8_recompute.py` | `87f994a7de08489fdb8d589f5bcc20af7892bb43c3d2aa08679413c5877a353c` | `ea3b590e8edc7d894a21c0cce8009193e31bac9643b60e460dd210e48c808c59` |
  | `2026-12-03_lmu_reeval_l0p_annotations.py` | `505831c66797cfd87c361d8e1bd548f458c48663f9552c8ab501ddc1a25169fa` | `c19672a083eb3a3d9642ad98b277d10e0200a5959ef0885d2a48dc04c7ad5317` |
  | `2026-12-03_lmu_reeval_l0p_ledger.py` | `2399d9fecd41cf10d4730cfe8a57b91830727ce501130d9d070856757d2d04cf` | `c43c129be3714cb97f966e30522be2e59901f9271d9c4fad14eee22259727f36` |
  | `2026-12-03_lmu_reeval_l1_common.py` | `3c650a74dc9cedc1b74de0cf51d6ef7612cf697a61338100f1691419a4a28145` | `226b40092e4217c7d84f6a5417d05d6cb76d3cb7180bfe4f385cbd2af0cd0515` |
  | `2026-12-03_lmu_reeval_l3_topology_viz.py` | `28e3094f51491bd164023caf93e93fbb01d01f112ef80e197074077ca18dd619` | `3313d42829297a837b6172acf7efeac4010fe38592e87e1e03c785bb57aaa55c` |
  | `2026-12-03_lmu_reeval_ld_common.py` | `364bac9502e092eb4483d7458901da9aab03d1bda7bb324bd47b1afc082e53cb` | `33e716209f8a8b2ae4af172fc1b240fb4a225b0bd229ca3e6af572bc1eabda32` |
  | `2026-12-04_lmu_reeval_l2_claims.py` | `acd10e5af944f381fe4bf6af242f8621cdaa0f984760eb5d71c2673695e15a07` | `3a82c991eebebd4bae067799a360449d8e3170ca1dca2bbe57106fe2ea8b2cf0` |
  | `2026-12-04_lmu_reeval_l2_common.py` | `44c845a98b86a7ff279d89173fb42f52d7bd7c84e80212467e4f25f7914634e4` | `d6d0f3c759cd916c7470615aace3ec82b71b995d4ab93c500967a6db7f179ea5` |
  | `2026-12-04_lmu_reeval_l2_ocr.py` | `e3e974a6542ed8e81b997dde375bf8554d3b6919b49316bca2af6d71325263c0` | `7e9f6604d531950c6dc67be519465e1560108abf4b9fd20fd2516c619232d296` |
  | `2026-12-04_lmu_reeval_l2_repro_check.py` | `99455dc0cce70cfab17a7d69bd4a9ef5d3b746ce7bcacacc7eba0103fc8815fb` | `3126d351cfb3207da88f28f0d203cfb1ea92a261f5317e8aa08c25d11fe20b0d` |
  | `2026-12-04_lmu_reeval_l3_v4_output_checks.py` | `52ee6b0c3ca964d43cc82e19e1b1a56ad135a7d50ee50528e94e878016d78e56` | `6f012f3691b487def6fb307349637565580a1f23fd67fea2edecc21f2a939e85` |
  | `2026-12-04_lmu_reeval_l4_envs.py` | `da1c8c214d427aaead51ab862c1f9647cadc3205abe826bf0b62ecf972e14607` | `f45b19b3eda8e0aa8aeb5c5b787b503aeec7a88a2b023ee1b7c86f8cea87a5d1` |
  | `2026-12-07_lmu_reeval_l4_compare_common.py` | `650d351f5e16de59e8c1dbc2b54ccf7bd312f3e84da6937b66aace7228f00bd5` | `22c976dfc63b559c6ff9b9c4181af1d51095c6b3622730a4861fe6a7b02e4c39` |

- **Part 4's and part 5's dated scripts and line L1's build** hold no sha256: eight of the ten dated scripts call
  `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`, part 4's library is imported only by scripts that
  do, and part 5's snapshot builder runs the build in process, which does. The build,
  `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`, labels its outputs through the version constant; two of its lines
  are left to the catalog's re-edit, which rebuilds the outputs under v1.4 (section 6). The outputs on main keep v1.3's
  labels, as computed.
- **The plan.** v0.10 (`landing/apply_plan_v0_10.py`, from `lane-V14/patched_plan_v0_10.md`; fill-ins: the date, v1.4's
  sha256, this record's path): P01 to P05 and nothing else (re-derived for this record from main's v0.9: equal byte for
  byte). P01 to P04 bring the status line up to date, and P05 adds Part 14.9. The status line lists line L1's catalog
  re-edit as not yet run, though the re-edit started before the push (it has no result on main), as v0.9 listed part 5
  (`validation/prereg_v1_3_record.md`, section 4), which v0.10 corrects.
- **The pins and the collateral.** The L2 note,
  `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`, becomes v0.6: its status
  line, the header's note of where v1.4 replaces v1.3 and where v1.3 is frozen, Part D4.10's four script sha256 and its
  sentence on why they moved, and a dated entry, "v0.6 (2026-12-12)" (`landing/note_pin_edits.py`, with V14-6's fixes:
  each series reads with a single "and"). The L3 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, lines 8 and 9: the topology
  script's new sha256 and the versions its `figures` subcommand checks (the same editor). The L1 note,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, stays v0.12: its
  header's sentences on which version line L1's shared module holds and on where v1.4 replaces v1.3, and a "Landing
  edits, 2026-12-12 (session 8)" subsection (`landing/version_mentions_apply.py`, `landing/l1_note_landing_entry.py`);
  the statements the rulings make stale are left to the catalog's re-edit, as that subsection says (section 6). The L4
  note, `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`: its binding-rules
  block and its Scripts paragraph (`landing/version_mentions_apply.py`). The evidence README,
  `reports/2026-12-03_lmu-skill-reevaluation/README.md`: six census edits (its intro, the pre-registration's and the
  sidecar's rows, the rulings' row, its `l2/` line on the scripts' constants and its `l4/` line on the re-recording) and
  four rows (this record, the frozen v1.3 and DRAFT, the review's directory) (`landing/readme_edits.py`). The LD and L0
  notes are untouched.
- **Line L4's record.** `l4/environments.json` re-recorded under v1.4 at 02:05:36Z, after the plan's v0.10 and the
  scripts' move (`--build record`, no rebuild, with the earlier re-recordings' interpreter flags and environment,
  `-I -B` and `PYTHONDONTWRITEBYTECODE=1`, which the record holds unchanged): 7 leaves changed, the pre-registration's
  sha256 and version (the sha256 also in the in-process pin record), the script's sha256 (`f45b19b3...`), the plan's
  (`97bf112b...`) and two times; the disk count did not; the freeze files are byte-identical (`l4/SHA256SUMS` changes in
  `environments.json`'s line only); `--verify` passed (the arc's running log, `tmp/reeval/RUNNING_LOG.md`).
- **Line L1's catalog re-edit** (lane E8) started at about 02:04Z under v1.4 as installed in the worktree, before this
  pull request's push (the log's v1.4 row says so). It edits none of this pull request's files but the L1 note, and the
  L1 note only after this pull request merges (its brief, `tmp/reeval/briefs/L1_REEDIT_S8.md`, waits on
  `tmp/reeval/s8/V14_MERGED.txt`). This record reads none of its results.
- **What the pull request carries.** 25 changed files (the plan and the L1 to L4 notes; the evidence README; the
  pre-registration, its sidecar and its log; line L4's `environments.json` and `SHA256SUMS`; the 14 scripts) and new
  files: the frozen v1.3 and DRAFT, this record and the archive `validation/prereg-v1_4-review/`
  (`tmp/reeval/s8/archive_review.py`; `drafter/` 13 files, `lane-V14/` 18 and `landing/` 12 when this record was
  written, each a byte copy of the file read or run; the pre-push check's files go in `prepush/`).
  `tmp/reeval/s8/pr_files.py` writes the explicit list after this record.

## 5. The pre-push check (one lane, the whole pull request)

One lane, P8, on 2026-12-12 from 02:35Z to 03:15Z, on a frozen copy of the pull request (71 files: 25 changed, 46
new; equal to the live files, and to the base, main at `cea85bc7`, which two later commits of another arc on main,
juniper-ml#2941 and #2942, leave unchanged for these paths), against item 1 (a) of session 7's handoff and the sources
above: 10 findings, 0 BLOCKER, 0 MAJOR, 4 MINOR and 6 NIT; verdict push-with-fixes. Its files are in
`prereg-v1_4-review/prepush/` (`findings.txt`, `fixes.json`, `LOG.md`, `AGENT_REPORT.txt`). It re-derived v1.4 from the
DRAFT and the two fixes, the log row's counts and rulings, the 39 script lines, every recorded sha256 and line L4's
record (seven permitted values changed), replayed the plan, the notes, the README and the scripts byte for byte from
main's files, and re-ran the scripts' checks (14 of 14).

- **The MINORs.** P8-1: section 6 gave as R1's reach only part 4's eight unmapped own-ticker index effects, leaving out
  the eight index effects of parts 3 and 4 coded market-wide only that the log row names. P8-2: the "six statements" of
  the L1 note the rulings make stale are not all of them (the note's lines 18, 3266 to 3277, 3949 and 4346 on main also
  state the review's edits as current); section 6 now says the list is not exhaustive, and the orchestrator passed the
  lines to the re-edit's lane. P8-3: v1.4's header says its sha256 is recorded in the arc's running log, which held only
  its prefix: the full value was appended (2026-12-12T03:14:50Z). P8-4: the log row's sentence on the catalog re-edit
  now names who had read what: the lane reads the entries and sources it re-codes; the orchestrator had read none of
  its results when v1.4 was pushed.
- **The NITs.** P8-5: the plan's v0.10 status lists the re-edit, running when v1.4 was pushed, as not yet run
  (disclosed in this record and the log row; no change). P8-6: the log row discloses only the build half of the
  deliberate departure; this record and the L1 note's landing subsection disclose the rest (no change). P8-7: the
  archived `landing/apply_plan_v0_10.py` named "P01 to P06" in its docstring (now "P01 to P05"). P8-8: the log row cites
  the session-8 probes by their scratch paths (kept: the scratch is retained under the arc's rule). P8-9: the commit
  body's "refuse" now says that one script, which only records the version, records the mismatch. P8-10: the archived
  `landing/edit_scripts.py` imports session 7's editor from the scratch; section 4 now names its archived copy.

All six fixes were applied with the arc's applier in `--strict` mode (`landing/apply_prepush_fixes.py`, its record
`landing/prepush_fixes_applied.json`).

## 6. Left open, for L5's pre-registration or a later ruling

- **Line L1's catalog re-edit to the rulings** (lane E8, running since about 2026-12-12T02:04Z under v1.4 as installed;
  its brief, `tmp/reeval/briefs/L1_REEDIT_S8.md`): it undoes the part-5 review's edits that R1 and R2 reverse (C5-1
  with F5-14; F5-5), applies R4, a new coding where F5-2 kept class 0, and keeps R3 and A1 to A5 as edited. Its scope is
  the orchestrator's decision (`tmp/reeval/briefs/COMMON_RULES_S8.md`; the running log at 00:37:08Z), stated in the
  plan's Part 14.9 since V14-2: each ruling's text applied to like entries in every part, not to part 5's entries alone
  (R1's reach includes the eight index effects of parts 3 and 4 coded market-wide only that predict an index's return
  from its own past, which, coded alike, move no cell's state and no PR-5.4 row (the log's v1.4 row), and part 4's
  eight unmapped own-ticker index effects, which session 7's handoff had kept as coded and which gain market-wide where
  they lack it; R4's, all 116 effects coded as US large-capitalization stocks). Each edit is decided from v1.4's text
  and the source, never from the count it moves; the counts are recorded four ways (as part 5 delivered; as its review
  edited; the rulings at part 5's scope; the rulings in every part), and the scope goes to the Overtoad, to confirm or
  amend, as the first item of the re-edit's own list.
  Then a one-lane check, the L1 note's v0.13 and the re-edit's own landing (item 1 (b) of session 7's handoff, in
  `prompts/thread-handoff_automated-prompts/`:
  `HANDOFF_2026-12-11_lmu-reeval-s7-prereg-v1-3-and-l1p5-landed-rulings-logged-prereg-v1-4-and-catalog-reedit-next.md`).
- **Left to the re-edit.** Two lines of line L1's build that a rebuild under v1.4 would make false
  (`drafter/script_constants.txt`, part B; the build's lines 1832 and 1934 on main): the label of `l1/prisma.json`'s
  `outside_filters_known_is` (in `stopping_rule.rounds`) saying that the sets taking part 5's later counts of all
  citers do not meet v1.3's S10 as worded, which A1's text makes them meet, and `part5_moves`'s docstring ("under
  v1.3"). Six statements of the L1 note that the rulings make stale (`drafter/version_mentions.txt`, its "made stale"
  section; v0.12's lines 27, 3280, 3785, 3953, 4387 and 4401 on main): the status line's sentence on the open readings
  and Part 9's items 1 and 2, with new texts in the census, and Part 5's, Part 6's and Part 7's sentences on the
  readings listed for the Overtoad, tied to the counts the re-edit computes. That list is not exhaustive: the note's
  other present-tense accounts of the review's edits that R1, R2 and R4 reverse (lines 18, 3266 to 3277, 3949 and 4346
  on main, among them an index's own past "is the market-wide kind only") also describe the catalog as the review
  edited it, as the note's landing entry says of the stale statements in general (the pre-push check's P8-2). Two lines
  of the part-5 review's editor also still call F5-2's reading open
  (`util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py`, lines 38 and 258):
  lane E8's brief leaves that landed script unedited, so they stay as the review's record; R4 decides the reading.
- **The coverage limit's reporter**, as v1.3's record left it (`validation/prereg_v1_3_record.md`, section 6): v1.4's
  PR-5.6 keeps v1.3's words on the coverage, and no ruling of 2026-12-11T22:32:51Z names who carries the limit into the
  verdicts. Line L1's part 5 reported it (`l1/prisma.json`, `coverage_limit_part5`: 2,599 records coded at title level
  without being read, which A4 counts in it, 48 kept records retrieved and not assessed, and 847 reports not
  retrieved), and session 7's handoff gives carrying it into the verdicts to L5's pre-registration (its item 2).
- Carried for L5's pre-registration in Part 9, unchanged and neither a ruling: which value an own-ticker median takes
  for a cross-sectionally demeaned R2 (line L1's C3-16, which stays true after R1 and R4: the log's v1.4 row), and
  T1.1's read at each delay's sample center (line L4).
- **A chosen subset of non-US developed-market large-capitalization stocks.** v1.3's class 1 also names
  developed-market large-capitalization stocks; R4 places a chosen subset of US large caps in class 2, and no ruling
  addresses a chosen subset of the others (the drafter's ambiguity 4, `drafter/CHANGES.md`; lane V14: no ruling touches
  non-US subsets).
- Still open from v1.1's and v1.2's records (`validation/prereg_v1_1_record.md` and `validation/prereg_v1_2_record.md`,
  section 6 of each), none of them among the items ruled at 2026-12-11T22:32:51Z: whether "evaluated" (P1) means an
  interval or a test; whether "measured size" is line L2's synthetic figure or L5's own; PR-3.1's bootstrap, oversized
  at the forecast level too; and p3-d's and p3-h's own answers, for the counts reported beside the stopping rule.
