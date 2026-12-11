# Phase-1 pre-registration v1.1 -- fidelity review and landing, record

**Document reviewed**: v1.1's FINAL, frozen as `validation/frozen/prereg_v1_1_final.md` (sha256
`fb054b6464deab988c0f47d3fb97e1a52a5ca6fc6373990c43cd5595cd9c431c`, 928 lines), against v1.0, frozen as
`validation/frozen/prereg_v1_0.md` (sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, 822
lines), with the plan's v0.7 change list against the plan's v0.6
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, sha256 `b6e5b82e...`).
**Result**: `preregistration_phase1.md` v1.1 (sha256 `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`,
929 lines; the same value is in `preregistration_phase1.sha256` and in the log's v1.1 row) and the plan's v0.7.
**Dates**: drafted and reviewed 2026-12-05; landed 2026-12-07 (UTC).
**Rulings carried**: every row of `preregistration_phase1_log.md` dated 2026-12-04T01:35:00Z, 2026-12-04T07:21:04Z or
2026-12-05T10:01:10Z, verbatim there.

## 1. How v1.1 was made

1. **The DRAFT** (session 3's drafter, 2026-12-05): v1.0 amended by every ruling of 2026-12-04, each change a row of
   `prereg-v1_1-review/drafter/CHANGES.md` (with the spans considered and left unchanged, and the drafted log row), and
   every moved number computed twice by `prereg-v1_1-review/drafter/numbers.py` (`numbers.json` beside it). The items
   still open went to the Overtoad as candidate texts: `prereg-v1_1-review/drafter/SLOTS.md`, the file the first of the log's rows of
   2026-12-05T10:01:10Z cites at its scratch path.
2. **The FINAL**: the DRAFT with the answers of 2026-12-05T10:01:10Z (the answers section of `CHANGES.md`, F01 to F16).
   No computed number moved.
3. **The fidelity review**: one lane, V11, at high rigor, on 2026-12-05: the FINAL against v1.0 and the rulings, and the
   plan's change list against the plan's v0.6 (section 2).
4. **The fixes**: all 22 of the lane's fixes (`prereg-v1_1-review/lane-V11/fixes.json`). The 16 on the pre-registration
   (`fixes_prereg.json`) turn the FINAL into v1.1 byte for byte; the 6 on the change list (`fixes_plan.json`) give
   `prereg-v1_1-review/landing/plan_v0_7_REVIEWED.md` from the drafter's `plan_v0_7.md`. No second review was owed for them (session 3's handoff,
   `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-05_lmu-reeval-s3-l1p2-landed-l2a-open-rulings-logged-prereg-v1-1-reviewed-land-next.md`,
   item 1); the landing pull request as a whole had a one-lane check before its push (section 5).

## 2. The lane

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V11 | fidelity of v1.1 to v1.0 and to the rulings: every difference mapped, every moved number re-derived by two paths, damage, the spelling of new text; the plan's change list | 17 | 0 | 1 | 5 | 11 | push-with-fixes |

The lane's own diff found 46 line-level hunks, each mapped to a ruling, a number a ruling moves, or the version
bookkeeping (`my_hunks.txt`): no stray byte, no spelling conversion of old text, no lost sentence beyond those a ruling
retires. It reproduced every number v1.0 printed from v1.0's values first, then v1.1's, by closed forms and by
independent numerics agreeing to better than 1e-9 relative: SESOI_U1,h and SESOI_U2,h at all eight horizons, the
crossing near h 1.341, PR-3.4's 0.000169, PR-2.3's "forty" (39.8), the borrow-fee ranges, O2's ratios (0.997, 0.987,
0.947, 0.846), Kiefer and Vogelsang's b = 1 critical value 3.764 (its Monte Carlo: 3.755, standard error 0.018), and
P1's standard-error ratios (`my_numbers.py`, `my_numbers_extra.py`, `my_numbers_o2_mc.py`, `my_se_ratio.py`, each with
its JSON). `prereg-v1_1-review/lane-V11/SHA256SUMS` is the lane's own; `sha256sum -c --ignore-missing SHA256SUMS` in
that directory verifies every archived file but `fixes_prereg.json` and `fixes_plan.json`, the split of `fixes.json`
by target file that the fixes were applied from (an exact partition of its 22 entries; not in the lane's sums). The lane's text-processing helpers and patched copies stay in the arc's
scratch; `prereg-v1_1-review/drafter/SHA256SUMS` is the drafter's, checked the same way.

## 3. Findings, one row each

| Id | Severity | Location (the FINAL) | Defect (first sentence) | Fixes | Verdict |
| --- | --- | --- | --- | --- | --- |
| V11-1 | MAJOR | PR-1.3, U1 metric and U2 threshold: "with its measured size" | The rulings say only "with its measured size" (P1 row); the FINAL's parentheticals equated it with line L2's synthetic figures, settling a reading the rulings left open. | V11-1a, V11-1b | APPLIED: the figures are credited to line L2 ("line L2 measured ..."), leaving open whether L5 measures its own |
| V11-2 | MINOR | PR-1.3, U1 metric: a constant position's drift | The clause moved "in expectation" from the constant position's score onto the drift it earns. | V11-2 | APPLIED |
| V11-3 | MINOR | the proxy's noise floor, named F_h in five places | One symbol, two quantities: PR-2.4 already names a fitted-model floor F_h. | V11-3a to V11-3e | APPLIED: the noise floor is NF_h |
| V11-4 | MINOR | U3 threshold and PR-3.1's theta, citing ruling (d) | The 10:01:10Z (d) row reads ruling (d) "as line L2's D4.3 reads it"; the FINAL dropped that qualifier. | V11-3a+V11-4a, V11-3d+V11-4b | APPLIED |
| V11-5 | MINOR | the change list's P01 (status line) and P10 (Part 13, Q6's row) | Both were written at the draft stage and not updated for the answers of 2026-12-05T10:01:10Z. | V11-5a, V11-5b | APPLIED |
| V11-6 | MINOR | the change list's P07 (Part 1.2's E1 row) | The brief asks for the plan changes v1.1 forces and nothing more; P07 is not forced. | V11-6a to V11-6c | APPLIED: P07 dropped |
| V11-7 | NIT | U2 threshold: the absence claim's upper bound | The drafter's open question 3 (which route gives that bound). | V11-7 | APPLIED: read at the forecast level, by the route U2's verdict takes at h |
| V11-8 | NIT | PR-0.7 (18) | It states "S2 on the inputs of the counted specification" but cites only the ruling of 2026-12-04T07:21:04Z. | V11-8 | APPLIED |
| V11-9 | NIT | U2 threshold: "reversing line L2's decision rule DR-10" | The P2 row says it reverses the last sentence of DR-10, not DR-10. | V11-9 | APPLIED |
| V11-10 | NIT | PR-2.1, SESOI_U2 (O2) | The (O2) row names "the conditional one (Campbell and Thompson's identity)". | V11-10 | APPLIED |
| V11-11 | NIT | PR-2.1, SESOI_U2: "(PR-1.3's values)" | The SESOI_U2 constants changed post hoc (the 07:21:04Z row) carried no post hoc label where they are made, though the version line says each such change is labeled there. | V11-11 | APPLIED |
| V11-12 | NIT | version line and PR-0.1: "the values changed at 07:21:04Z" | Only c and U2's Sharpe ratios changed at 07:21:04Z. | V11-12a, V11-12b | APPLIED |
| V11-13 | NIT | U2 threshold: the nested-model test "beside it" | In v1.0 "it" was the test of the forecasts as made; after v1.1's insertion the nearest antecedent is the method-level test. | V11-13 | APPLIED: "beside the forecast-level test" |
| V11-14 | NIT | the change list's P11 (Part 14.6) | "U1's statistic demeaned by the later blocks' mean" omits the half of P1's definition that makes it drift neutral. | V11-14 | APPLIED, and mirrored in the log's v1.1 row |
| V11-15 | NIT | the version line (630 characters) and the U3 table row (651) | The repository's markdown line length is 512. | none | NOT APPLIED: no gate lints `reports/` (pre-commit's global exclude; no CI step), the table row cannot be wrapped without cutting carried text, and wrapping the version line would change the reviewed bytes |
| V11-16 | NIT | the landing | (a) v1.1 cites the L2 note, not yet landed; (b) the header's Review record names round 1 only; (c) the log's 2026-12-05 rows were uncommitted. | none | MET AT LANDING: (a) #2912 merged 2026-12-05T12:37:48Z; main's L2 note is the copy the lane read (`bd8da238...`); (b) the log's v1.1 row, the plan's Part 14.6 and the README name this record; the Review record line stays v1.0's; (c) landed with #2913 |
| V11-17 | NIT | the change list's P03 to P06, P09 and P12 (the plan's body) | v0.6 aligned v1.0's seventeen departures by reference only; v0.7 rewrites the body for (18) to (20), so the plan carries two practices. | none | THE ORCHESTRATOR'S CHOICE: the body edits stay (session 3's handoff named P03 to P06, P09 and P12), and the plan's Part 14.6 gains the sentence the lane asked for with that choice: (1) to (17) stay aligned by reference, (18) to (20) in the body |

## 4. The landing (2026-12-07)

- **The pre-registration.** v1.0 frozen as `validation/frozen/prereg_v1_0.md`; `preregistration_phase1.md` replaced by
  v1.1 (the reviewed bytes, unchanged); `preregistration_phase1.sha256` rewritten; the log's v1.1 row appended, from the
  drafted row in `CHANGES.md` with its fill-ins (`prereg-v1_1-review/landing/log_row.py`). The FINAL the lane reviewed
  is frozen as `validation/frozen/prereg_v1_1_final.md`.
- **The scripts (PR-0.3).** Thirteen scripts held v1.0's sha256: re-grepped at landing over the repository with `tmp/`
  and `.git/` excluded, the same thirteen the drafter's survey found (`tmp/reeval/v1_1/script_constants.txt`, in the arc's scratch; its sha256 is in `prereg-v1_1-review/drafter/SHA256SUMS`). `validation/l3v4-review/r3_eigen_and_counts.py`, a
  reviewer's archived script, keeps v1.0's by design. Each script's `PREREG_SHA256` moved, with its `PREREG_VERSION`
  where it has one, the two refusal messages that named v1.0 (`l2_claims`, `l2_ocr`) and the header or comment lines
  that named v1.0, which now say "v1.1; written against v1.0" (for the L0 and LD scripts, also that v1.1 changes none
  of the rules they use, but for PR-0.7's three new items): `prereg-v1_1-review/landing/edit_scripts.py`, each
  replacement required to occur exactly once. No other line changed. Each script's own check accepts v1.1 and, pointed at the frozen v1.0, refuses it: 12 of 13, and the thirteenth,
  `l3_v4_output_checks`, which records the pre-registration without enforcing it, records the mismatch (its
  comparison is asserted directly); no script's analysis runs (`l2_ocr`'s `main()` stops at the OCR engine's import,
  and `l2_claims`'s check is its `__main__` block) (`landing/prove_checks.py`, `landing/prove_checks.json`).

| Script (`util/ad-hoc/`) | sha256 before (v1.0's constants) | sha256 after (v1.1's) |
| --- | --- | --- |
| `2026-12-03_lmu_reeval_l0_checks.py` | `375805ba5b201c2b20499b20950a9fdb751f7afd5aacd38984cb542c89249eaf` | `b8c9a2b3f01ed4e7b343f837145911c7df817f201f4838763b0d17ff89be4b68` |
| `2026-12-03_lmu_reeval_l0_n8_recompute.py` | `63eb05ff8435585ba06f92aef80e312d9c75e8f519214ad98994bec590e9ee52` | `2b0627e44ce547bad6e150871b562d7107a39640d4d2eb37ba8626620830b053` |
| `2026-12-03_lmu_reeval_l0p_annotations.py` | `ef1c594f0448fa88d739483e7c473c567b51a123fdec22b3d2050c8bb6936820` | `bf669a69af562ed9cbde6131f21af54e334dfb316a19ef3774b408c48e4d1fbb` |
| `2026-12-03_lmu_reeval_l0p_ledger.py` | `e0c958fc5554a08be3451dec41c4abcd4ac5a27db5df13cf9658f1e6458b8be7` | `7986e1cdf113de467c140b3d345704d30d399536a0bc6c5bb4ccf45dd5ee4d0c` |
| `2026-12-03_lmu_reeval_l1_common.py` | `a9a23ac2713f770ba724e66d53be9520c5e1b95244d7c3bc49ef529432de96ee` | `5eb0f3912d20f0fba3980e1bbfa01ef307dd9fbb84f06767dd3e8305b033101b` |
| `2026-12-03_lmu_reeval_l3_topology_viz.py` | `ea07ec3f5f1e18616121cde7412e0f23570e5616f34bfb1f86f69ff251cd0a4f` | `08c9c04a8c80ad6682abdef8817a087e37f83be8eb679989db8660683be27080` |
| `2026-12-03_lmu_reeval_ld_common.py` | `22749256beb2aeda3b30d222138ea99b0c0862910319832f5914e7cc5f0386c3` | `c6ac4b1d4eccccb3f5557e8fbe9919e3a0f5fb438e9aa69118228ac6732a4e8b` |
| `2026-12-04_lmu_reeval_l2_claims.py` | `8d28b25275914d0a35612f87664d9b40bcf6f150d7b907bc403e6c129b992185` | `09d2f68434df20156deadd75e53627e411b764a60b8d25057792f05acdb66e55` |
| `2026-12-04_lmu_reeval_l2_common.py` | `6f75a1db21fb678557bcdefc04db5ab45107619fc245a11d12b55253e8c7891a` | `a8862406ef918bdbd8e0bc679115a1d293dd7c1cc743ac53fbb5c4a3ff474e0b` |
| `2026-12-04_lmu_reeval_l2_ocr.py` | `636baf7def9ac04f47a3d8b3aef23882c2f14cf543ee35e369402e71d4ba135b` | `12b2cd2ce6a1183d27f592d5a264b050c59316714d95045b7ecf3530241c7373` |
| `2026-12-04_lmu_reeval_l2_repro_check.py` | `4495decd1f530545daeaf27aafbb1942e12d20ada2ffa8823bac4692dfb78433` | `d8d5e7a867f5768a117ca1840283dc726dc6115249d81e29677cc6838bc219df` |
| `2026-12-04_lmu_reeval_l3_v4_output_checks.py` | `3aac84d365588122aa94d00a331afff2130affde0002c488279badb5a18873fb` | `be7ee457b68a72b0c4ea55195f367c735ff853a0d0601b4886b2646cecb88171` |
| `2026-12-04_lmu_reeval_l4_envs.py` | `3806a8775da32e83ffd4b17863536fcf33277330ccf3cfe1587f3a57112fb3cc` | `d10cd5ac66a37c55435221788f130bbd2075724f30fb14098a2c8ffca645e0b4` |

- **Where those sha256 were recorded.**
  - The L2 note's D4.10 table (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`):
    the four L2 scripts' values moved, in its v0.3.
  - The L3 note (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`): the new value
    beside `ea07ec3f`, the version that drew V4.
  - The L0 note (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`) names the
    four L0 scripts' sha256 before this landing (`e0c958fc`, `375805ba`, `63eb05ff`, `ef1c594f`). It is pinned by sha256
    (`validation/l0-review/editor_output_verification.json`), so it is not rewritten: those four values now name the
    scripts as they stood until this landing, and the table above gives each one's successor. The LD note
    (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`) names no moving script's sha256. Both notes' headers name `preregistration_phase1.md` as v1.0, with v1.0's
    sha256; that path holds v1.1 from this landing, and v1.0 is `validation/frozen/prereg_v1_0.md`.
  - Outputs: every output that records the pre-registration's sha256 records v1.0's, and, where it records its
    script's sha256, that script's then (PR-8.1); none is rewritten but line L4's record (below). A re-run records
    v1.1's instead: V4's output checks (`2026-12-04_lmu_reeval_l3_v4_output_checks.py full`) drop the script's and the
    plan's sha256 but not the pre-registration's, so V4's next redraw compares `prereg` as a known difference.
- **Line L4's record.** `l4/environments.json` was re-recorded under v1.1 by
  `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py --build record`, without rebuilding the environments: the record
  changes only in the pre-registration (v1.1), the script's sha256, the plan's sha256, its times and the disk count;
  the three freeze files came out byte-identical; `--verify` passes (0 mismatches; the smoke tests not re-run).
- **The plan's v0.7.** P01 to P06 and P08 to P12 from `landing/plan_v0_7_REVIEWED.md`, applied by
  `landing/apply_plan_v0_7.py` (each old span found exactly once; P11's fill-ins: the date, v1.1's sha256 and this
  record's path), and V11-17's sentence in Part 14.6. The change list's N01 (the status line's "Nothing in Parts 5 to 11
  has been executed.", stale since Phase 1's lines ran) is left: v1.1 does not force it.
- **The rulings recorded elsewhere.** The L2 note's v0.3 records the answers on P1 and P2 and moves every sentence that
  still treated them as open; the L1 note's v0.6 (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`)
  marks its items (g), (h), (i), (l) and (m) ruled; the evidence README (`reports/2026-12-03_lmu-skill-reevaluation/README.md`) lists v1.1, this record and line L2's outputs.

## 5. The pre-push check (one lane, the whole pull request)

One lane, P, on 2026-12-07, on a frozen copy of the pull request (53 files: 23 changed, 30 new; equal to the live
files and to the base, main at `52b072d5`), against item 1 of session 3's handoff and the sources above: 14 findings,
0 BLOCKER, 2 MAJOR, 8 MINOR and 4 NIT; verdict push-with-fixes. Its files are in `prereg-v1_1-review/prepush/`
(`findings.txt`, `fixes.json`, `LOG.md`, `AGENT_REPORT.txt`).

- **The MAJORs.** P-1: the log's v1.1 row said no study cell had been computed before it, though LD's and L0's
  recomputations, L3's instrumented fits and the infrastructure's parity re-runs had computed some, and its "Read before
  it" left out L3. P-3: line L4's record named an intermediate state of the plan.
- **Applied.** All 19 of its text fixes, with the arc's applier in strict mode
  (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`, one target at a time), after archiving the drafter's
  pre-review change list as `prereg-v1_1-review/drafter/plan_v0_7.md` (P-8). P-3: line L4's record was re-recorded
  once more after the plan's last edit, and `--verify` re-run (section 4). P-14: this section and the lane's files.
- **Left.** P-5: two refusal messages, formatted from the moved constants, say the pre-registration is the one the
  script (or V4) "was written against", which PR-8.1's own phrase allows; changing them would move both scripts'
  sha256 again, so they wait for the next edit of either script.
- **What the lane held.** v1.1 equals the reviewed bytes (the frozen FINAL with the review's 16 fixes); the sidecar,
  the frozen v1.0 and the log row's sha256 are right; the 13 scripts rebuild from main's copies changing only their
  constant lines, and the rules each names are unchanged in v1.1; every recorded sha256 recomputed; the plan's change is
  exactly P01 to P06, P08 to P12 and V11-17's sentence; the L0 and LD notes equal their pins; every quotation is
  verbatim; spelling, links, tables and the secret scan are clean, each with a control; G-TMP, G-PATH and the CodeQL
  prescreen are clean.
- **Not checked by the lane.** It re-ran neither line L4's `--verify` nor `prove_checks.py` (both write outside its
  directory), nor pre-commit (its fixers modify files; it reproduced the checks read-only).

## 6. Left open, for L5's pre-registration or a later ruling

- Whether "evaluated" (the ratio of the two U1 statistics' standard errors, P1) means an interval or a test.
- Whether "measured size" is line L2's synthetic figure or L5's own (v1.1 credits the figures to line L2: V11-1).
- PR-3.1's bootstrap is oversized at the forecast level too (route R3 in `l2/size_tables.md`, Table 1: 0.080 at h 1 to
  0.152 at h 63) and still decides the share bounds and U3's threshold: it needs a later ruling.
- The plan's N01 (section 4).
