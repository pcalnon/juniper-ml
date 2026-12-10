# Plan v0.8: the changes pre-registration v1.2 forces (draft, lane D)

Written by the v1.2 drafter (brief `tmp/reeval/briefs/PREREG_V1_2_DRAFT.md`) by `tmp/reeval/v1_2/build_draft.py`. The
plan is `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.7, sha256 `d0f177702bff6f0f91e8943bc229b2ed778936a3577445b7cf3b1e1dec52258b`
(frozen copy `tmp/reeval/v1_2/frozen/plan_v0_7.md`). Each old text below occurs exactly once in v0.7; the changes
apply in order (P01 to P03 on the status line, P04 in Part 6, P05 after Part 14.6), and undoing them gives v0.7 back
byte for byte (`build_report.json`, `plan`). `plan_v0_8_APPLIED.md` is v0.7 with them applied, the fill-ins unfilled:
`{DATE}` (the landing date), `{V1_2_SHA256}` (v1.2's sha256) and `{V1_2_RECORD}` (the fidelity review's record,
for example `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_2_record.md`). Nothing else in the plan
changes.

## P01 -- Status line (the version)

Why: v1.2 is recorded in a new Part 14.7 (as v1.1 moved the plan to v0.7)

Old (v0.7):

```text
**Status**: v0.7 -- the design of record
```

New (v0.8):

```text
**Status**: v0.8 -- the design of record
```

## P02 -- Status line (the pre-registration's versions)

Why: v1.2 recorded (brief: the status line, v0.8, Part 14.7)

Old (v0.7):

```text
the Phase-1 pre-registration v1.0 recorded (Part 14.5) and its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6).
```

New (v0.8):

```text
the Phase-1 pre-registration v1.0 recorded (Part 14.5), its v1.1, which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05, recorded (Part 14.6) and its v1.2, which carries the Overtoad's rulings of 2026-12-08, recorded (Part 14.7).
```

## P03 -- Status line (finding N01: the stale sentence)

Why: Finding N01 (`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`, section 4; item 4 of `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`): the sentence is false since Phase 1's lines ran. Sources: the line sections of the evidence README, `reports/2026-12-03_lmu-skill-reevaluation/README.md`, and each line's landing pull request (the log of commits to its `reports/2026-12-03_lmu-skill-reevaluation/` subdirectory, read-only); the Part numbers checked against the plan's headings (5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S).

Old (v0.7):

```text
Nothing in Parts 5 to 11 has been executed.
```

New (v0.8):

```text
Of Parts 5 to 11, these lines have results on main, each indexed in `reports/2026-12-03_lmu-skill-reevaluation/README.md`: L0 (Part 5; juniper-ml#2778), LD (Part 5A; #2775), L1's parts 1 to 3 (Part 6; #2776, #2909, #2924), L2's part A (Part 7; #2912), L3 (Part 8; #2774, figure V4 #2785) and L4's reference environments, its comparisons C1 to C4 and C6 and the paper-alone reference K5 (Part 9; #2787, #2923). Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's part 4, L2's part B, L3's V7, L4's C5, L5 (Part 10) and S (Part 11).
```

## P04 -- Part 6, search protocol (the stopping rule, aligned to PR-0.7 (21))

Why: The new departure (21), aligned in the body as v1.1's (18) to (20) were (Part 6's screen sentence cites "PR-5.2 and PR-0.7 (18)" the same way)

Old (v0.7):

```text
Snowballing stops when two
rounds add no eligible source.
```

New (v0.8):

```text
Snowballing stops when two
consecutive rounds add no eligible source bearing on E5 or PES, each round complete or complete within its stated
keyword filters (the pre-registration's PR-5.6 and PR-0.7 (21)).
```

## P05 -- Part 14.7 (new: v1.2 recorded)

Why: Brief: a new Part 14.7 recording v1.2 in Part 14.6's style, with its new departure and the scripts' move; fill-ins at landing: {DATE}, {V1_2_SHA256}, {V1_2_RECORD}

Old (v0.7):

```text
sha256 hold v1.1's from the same pull request.

---

## Appendix A
```

New (v0.8):

```text
sha256 hold v1.1's from the same pull request.

### 14.7 The Phase-1 pre-registration v1.2 (v0.8, {DATE})

`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.2, sha256 `{V1_2_SHA256}`, after a one-lane
fidelity review (`{V1_2_RECORD}`), replaces v1.1 (sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, Part 14.6), frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md`. It carries the Overtoad's rulings of
2026-12-08T04:30:09Z logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after
line L1's part 3 with the candidate texts whose words it carries
(`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`): before any PES value,
S2 graded over every specification a source's median is taken over (R1), a pretrained model re-trained or re-issued
inside the evaluation period read per forecast, with S1 grading how a specification's architecture and settings were chosen (R2),
an R2 against the historical mean computed from R2 values against a common benchmark (R3), the nearest-horizon
tie-break among a source's effects (R4), the median taken over mapped values (R5) and a sentiment lexicon graded as a
pretrained model (R6); line L1's part-3 regrades confirmed (an input shown available at forecast time only by its time
stamp and its estimation window, R7; individual stocks named without a stated ex-ante selection rule as survivors, R8; the median over a source's
registered hypotheses, R9), with reposted copies admitted and their provenance recorded (R10); before any E5 verdict,
a headline that is the best of the reported specifications widened unless shown fixed before its test (R11) and an
(O1) bound only on the rows of the counted effect (R12); and PR-5.6's stopping rule scoped to additions that bear on
E5 or PES, a round complete within its stated keyword filters counting toward it, with line L1's part 4 snowballing
under it before L5's pre-registration is written. Each is labeled post hoc where its
PR-0.5 requires; none moves a number. It adds one departure from this plan, twenty-one in all (its PR-0.7 (21)): the
stopping rule, where Part 6 had snowballing stop when two rounds add no eligible source (Part 6 now says so). Its
PR-0.7 (1) to (17) stay aligned by reference only, as Part 14.6 records; (18) to (21) are aligned in the body. Its
Part 9 also carries two items for L5's pre-registration, neither a ruling: which value an own-ticker median takes for
a cross-sectionally demeaned R2 (line L1's C3-16) and T1.1's read at each delay's sample center (line L4). The scripts
that held v1.1's sha256 hold v1.2's from the same pull request.

---

## Appendix A
```

## Considered and left unchanged

- Part 6's claim discipline ("its bytes through curl or an API (arXiv, Crossref, the publisher)"): R10 admits a
  reposted copy fetched raw by curl from a location OpenAlex or RePEc lists or an author's page; the parenthesis
  names APIs, not an exhaustive list of hosts, so R10 does not depart from it.
- Part 6's "Surveys find primary sources; they are not the source of a primary result.": agrees with ruling (m) and
  with v1.2's reading that a review never counts toward the stopping rule.
- Part 1.2's E5 row and Part 6's screen sentence ("graded per claim: the pre-registration's PR-5.2 and PR-0.7 (18)"):
  R1, R2, R6, R7 and R8 refine how PR-5.2 grades; none contradicts the row or the sentence.
- Part 4.1's L1 row ("a search protocol with eligibility and a stopping rule"): still true.
- Part 3.3's row "Figure 3 carries a one-step misalignment (L4: C4; L5: T1.1)" ("aligned: theta = T + 0.5"): an
  observation each owning line re-derives (Part 3.3's heading); line L4's corrected reading (aligned at delay T alone;
  read each delay at its sample's center) reaches L5 through v1.2's Part 9 carry item, not a departure, so the
  observation is left as written. The orchestrator may prefer a note there.
- Part 13 (Q1 to Q7): the rulings of 2026-12-08 resolve none of its questions.
- Part 14.6: the record of v1.1, kept as written.
