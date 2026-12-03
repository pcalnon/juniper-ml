# LMU Skill-Study Reevaluation -- Design Review Round 1 Record

**Plan reviewed**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`
**Versions**: v0.1 (reviewed; frozen as the worktree scratch file `tmp/reeval-design-r1/plan_v0_1_frozen.md`, 643 lines,
sha256 `a9efc7e58cd81f212dd00b132fa394ac6043a7436bbfffe9ebf62d1c27ca0fc4`) and v0.2 (round-1 corrections applied, 896
lines, sha256 `4dbcdc4d7364523f9b24fecebd0417b4f8d0f3478f1724599e0677cc96309268`)
**Date**: 2026-12-03 (UTC)
**Inputs** (worktree scratch under `tmp/`, not committed): the orchestrator's decisions,
`tmp/reeval-design-r1/DECISIONS.txt`; each lane's `findings.txt` and `fixes.json` under
`tmp/reeval-design-r1/lane-DA/`, `lane-DB/`, `lane-DC/` and `lane-DD/`; the orchestrator's running log,
`tmp/reeval/RUNNING_LOG.md`.

Part and row references below ("1.2 E0", "5 N3", "10 T2.1") are to v0.2 of
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`. "The study" is
`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`.

---

## 1. Summary

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-A | numerics and faithfulness (L0, L4) | 16 | 1 | 7 | 7 | 1 | yes-with-fixes |
| D-B | statistics and experimental design (L5, S) | 21 | 4 | 11 | 5 | 1 | yes-with-fixes |
| D-C | coverage and alternatives (L1, L2, L3, Part 1) | 17 | 1 | 6 | 8 | 2 | yes-with-fixes |
| D-D | factual re-probe, collisions, feasibility (all; 152 statements: 121 confirmed, 29 wrong, 2 unverifiable) | 33 | 3 | 3 | 18 | 9 | yes-with-fixes |
| All | | 87 | 9 | 27 | 38 | 13 | |

The counts are the per-finding severity labels in each lane's `findings.txt`. D-B's own summary line (and the running
log's 05:12:23Z entry, `tmp/reeval/RUNNING_LOG.md`, which repeats it) says 12 MAJOR and 4 MINOR; its labels give 11
MAJOR (DB-5, 6, 7, 9 to 16) and 5 MINOR (DB-8, 17, 18, 19, 21).

**Decision** (`tmp/reeval-design-r1/DECISIONS.txt`, section C): every finding of the four lanes accepted, none
rejected. "MERGED with" in the tables below means accepted and applied together with the findings named. The fixes were
applied as one coherent revision by an editor, not as patches: the orchestrator's mechanical dry run of the D-D, D-B and
D-C fixes applied 89, found 14 targets missing and 2 overlapping (`tmp/reeval/RUNNING_LOG.md`, 05:15:13Z).

**Re-derived by the orchestrator before acceptance** (`tmp/reeval-design-r1/DECISIONS.txt`, section A):

- DD-1: `notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md` 3.4 says "read-in ... Trained (linear
  projection)"; the identity read-in is D-WS4-1, ratified 2026-06-15 in
  `notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md` (line 59); `model.py` lines 8 to 14 cite it.
- DD-2: `JuniperCascor1` imports `juniper_recurrence_model` from the primary juniper-recurrence checkout (editable,
  `__editable__.juniper_recurrence_model-0.6.0.pth`); `juniper_recurrence` (the app) is the 0.8.1 wheel.
- DD-3: `util/safe_merge.py --repo` takes a bare name (default `juniper-ml`); `--owner` defaults to `pcalnon`.
- DD-4 with DA-1: the study's grids use d in {1, 2, 3, 4, 6, 8, 12, 16, 24, 32} (15 grid files); the eigen-route ZOH
  against `scipy.linalg.expm` of the augmented system (theta 44 and 91, gaps 1 and 3, 63 steps of N(0, 1)): relative
  window-end error about 1e-13 (d 8), 8e-12 (12), 2e-9 (16), 6e-5 to 8e-5 (24), 3.6% to 5.4% (32), 19% to 36% (64);
  cond(V) 3.4e3, 6.0e5, 1.1e8, 4.0e12, 8.5e14, 9.9e15 (probe re-run). D-A's extended-precision figures remain D-A's;
  L0 re-derives them.
- DC-1 with DB-14 (a): juniper-data `main`'s `generator.py` (the 0.17.1 wheel that minted the datasets has the same
  statements at lines 881 to 889, 922, 1003 and 925: R2-Y's Y-2) lines 985 to 993 (as-of join of SEC share counts on `filed`, no
  split adjustment), 1026 (`market_cap = close * total_shares`), 1107 (`yf.download(auto_adjust=False)`, `close`
  split-adjusted: `defaults.py` lines 138 to 146) and 1029 (`fundamentals_fill` "zero" fills 0.0; 36 of 36 `datasets.json`
  entries use it, 44 of 44 with `datasets_confirmation.json`: R2-Y's Y-2); the archive scan re-run (`tmp/reeval/ld/split_scan_all.out`): the share and market-cap
  steps and GOOGL's 24 to 272 zero rows of plan Part 3.3. The fold-2 / "mechanism 3" link is D-C's and not re-derived;
  LD settles it.
- DA-3 with DB-4: abr/keras-lmu branch `paper`, `experiments/mackey-glass.ipynb`, `generate_data`: `Y = X[:, :-15]`,
  `X = X[:, 15:]` (a 15-step recall); printed LSTM 7.940, LMU 5.438, hybrid 5.049, baseline 162.274 (the 2019 paper's
  Table 2). Branch `fix-mackey-glass`, commit `9e28b7f683` (2020-01-10, "Add bias to LMU and fix Mackey Glass
  experiment") swaps them (forward); printed LSTM 5.872, LMU 4.873, hybrid 4.473, baseline 162.400 (the 2021
  parallel-LMU paper's Table 3: 0.059, 0.049, 0.045, and the parallel LMU 0.044). The fixed notebook is saved under
  `tmp/reeval/ext/abr-fix-mg/`.
- DC-13: the parallel-LMU paper's Table 3 values and its single-layer model (d 40, theta 50, dense 80, about 18k
  parameters, 500 epochs).

**Actions taken** (`tmp/reeval-design-r1/DECISIONS.txt`, section B; `tmp/reeval/RUNNING_LOG.md`):

- The Overtoad ruled Q1 to Q3 on 2026-12-03 ("defaults approved, continue", 04:45:25Z, in reply to a message listing
  their defaults); Q4 and Q5 defaults stand as written. Recorded in plan Part 13.
- Filed under Q3: juniper-data#562 (split-unadjusted `total_shares` / `market_cap`; GOOGL zero fill) and
  juniper-recurrence#248 (eigen-route ZOH accuracy against d), 05:13:16Z.
- The adjacent R1-R5 session was told both numbers: R1 is to be re-checked against #248 (its threshold of
  about 1e-8 was then put at d >= 24, d >= 17 since round 2's Z-29); R4 is to cite #562 and not fix those two
  columns (R4 is the scale-free price features). The fix for R5's issue, juniper-ml#2752, had not landed; the no-stacks
  hold stands until that session says so.

**Rule slips** (none changed a tracked file):

- D-A: importing `juniper_recurrence_model` from the primary juniper-recurrence checkout regenerated
  `juniper-recurrence-model/juniper_recurrence_model/__pycache__/data.cpython-314.pyc` there (gitignored; left in place)
  (`tmp/reeval-design-r1/lane-DA/findings.txt`, "Rules compliance").
- D-B: importing the study harness created or rewrote
  `util/ad-hoc/__pycache__/2026-12-01_lmu_equities_harness.cpython-314.pyc` in this worktree (gitignored; left in
  place) (`tmp/reeval-design-r1/lane-DB/findings.txt`, "RULE SLIPS").
- D-C: two read-only git commands against the juniper-data checkout (`tmp/reeval/RUNNING_LOG.md`, 05:08:04Z; the lane's
  `findings.txt` has no slip section).
- D-D: none reported; the harness refused one compound command that would have read juniper-recurrence's `.git`
  (`tmp/reeval-design-r1/lane-DD/findings.txt`, "Rule compliance").
- Unattributed (added after round 2, R2-X's X-8 in `tmp/reeval-design-r2/lane-X/findings.txt`): a third gitignored
  file, `util/__pycache__/open_signed_pr.cpython-314.pyc` in this worktree (created 04:45:26Z), which D-B reported as
  not its own (`tmp/reeval-design-r1/lane-DB/findings.txt`, "RULE SLIPS"). `util/push_signed_commit.py` imports
  `open_signed_pr` (its line 100), and D-D ran that tool's `--help` (its statement 95): likely D-D's, not proven.
- Remedy in v0.2: `PYTHONDONTWRITEBYTECODE=1` for every Python process (plan Part 4.4).

**Editorial resolutions in v0.2** (choices the editor made where findings or the decisions left one open):

1. Explanation numbering follows `tmp/reeval-design-r1/DECISIONS.txt` item 1: E0 data integrity, E6 estimation
   variance, E7 non-stationarity. D-B's fix text numbered them E6, E7, E8 and D-C's numbered data E0; D-B's "T1.2 bears
   on E4, E7" became "E4, E6".
2. E2's presence test is T2.1's forward comparison and C5's ablation ladder. DB-1 also named T1.2's non-linear arm;
   DB-7 says T1.2 does not bear on E2, so the arm stays in T1.2 (readout-level detection) but is not an E2 test.
3. T2.1's forward known outcome is the fix branch's printed NRMSE. DA-3 called it an unpublished re-run and DB-4 said a
   forecast has no published LMU number; the orchestrator's re-derivation matched the numbers to the 2021 paper's
   Table 3, which v0.2 cites.
4. LD's result review has three lanes, not D-C's two, so that HIGH rigor means three lanes everywhere (DD-13); the
   third re-runs LD's recomputations.
5. N8 is the recomputation of the study's failing cells (`tmp/reeval-design-r1/DECISIONS.txt` item 3). The readout-gather
   check D-A put in its N8 moved to N5, and the interior zero gap to N4. This move is the origin of R2-X's X-1: N5 then
   required the gather to be exact against `rollout` reads, which the model's `rollout_batch` path cannot meet, so gate
   G1 could not open (corrected in v0.3: N5 compares the gather with the same `rollout_batch` trajectory).
6. The docstrings' "HiPPO-LegT" and "contraction" claims became ledger row J11 (the decisions asked for ledger rows);
   the contraction claim is also in Part 3.3.
7. T3.3 keeps both pools: DB-13's 20-ticker pooled design and DC-14's five-ticker pools.
8. T2.2's gate keeps the ruled Q2 wording and adds DB-18's margin from T2.1.
9. The round-1 lane table moved from Part 4.5 to Part 14.1, where its lens column keeps the v0.1 briefs verbatim
   (including D-B's "E1 to E5") except D-D's, which lost "in this document" (R2-X's X-14 (a)); D-D's v0.1 brief reads
   "factual re-probe and feasibility: every path, line number, symbol, number and quoted claim in this document
   re-derived from source; collisions with the adjacent arc; cost". Parts 3.2 and 3.3 are tables; T1.2's requirements
   sit in its row, as T1.3's do. These keep v0.2 at 896 lines (target about 900).
10. L1's verified finance roots are listed in the plan by author; their identifiers are in the annex below.
11. N3's DEFECT gate was scoped to the cells the study ran ("above 1e-6 at a (d, dt/theta) the study ran a DEFECT",
    DA-1's fix wording), where `tmp/reeval-design-r1/DECISIONS.txt` item 3 grades above 1e-6 a DEFECT at the study's d
    values plus 48, 64 and 100. Recorded after round 2 (R2-X's X-14 (c)); corrected in v0.3 by R2-X's X-6.
12. T1.2's null-arm size criterion: DB-6's fix text says "size at most 0.05", its own evidence about 0.025 (one-sided
    t > 2); v0.2 took "within Monte Carlo error of the criterion's nominal size (about 0.025 for one-sided t > 2)".
    Recorded after round 2 (R2-X's X-14 (c)); replaced in v0.3 by R2-Z's Z-25 (at most the nominal size plus three
    Monte Carlo standard errors, a one-sided check).

---

## 2. Lane D-A -- numerics and faithfulness (`tmp/reeval-design-r1/lane-DA/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| DA-1 | MAJOR | The eigen-route ZOH breaks down at d values the study ran (24, 32); O2 misstated the study's d range; N3 could not grade it | MERGED with DD-4 | 3.2 O2; 3.3 (#248); 5 N3, N8, Risks |
| DA-2 | MAJOR | N4's and C2's tolerances were circular or scale-blind; N4's `rollout` leg shares `V` and `Vinv`; Keras builds K1 in float32 by default | ACCEPTED | 5 N3 gates, N4; 9 K1, C2 |
| DA-3 | BLOCKER | "Mackey-Glass in the paper's setup" is ambiguous: the paper's code runs a 15-step recall, fixed on branch `fix-mackey-glass` | MERGED with DB-4, DC-13, DD-30 | 3.3; 9 K0, C5; 10 T2.1 |
| DA-4 | MAJOR | C4 was ill-posed: Figure 3 encodes theta = T - 0.5, the model cannot compute d 100, no tolerance was stated | ACCEPTED | 3.3; 9 C4 |
| DA-5 | MAJOR | C3 at the real gaps was impossible; only K4 and K5 take a per-step gap | ACCEPTED | 9 C3, K5 |
| DA-6 | MAJOR | C5 did not isolate E2 | ACCEPTED | 9 C5 (the ablation ladder) |
| DA-7 | MAJOR | The paper's own code was neither an L4 reference nor an L0 source | MERGED with DD-18 | 9 K0; 5 Sources |
| DA-8 | MINOR | K1 to K3 and C1 were described inexactly; the TensorFlow constraint was misstated | MERGED with DD-17, DD-18, DD-19 | 9 K1, K2, K3, Environment, C1 |
| DA-9 | MAJOR | N6's pass criterion did not test the memory: the docstring's figures are a sampling floor, and omega's unit was unstated | MERGED with DD-12 | 5 N6 |
| DA-10 | MINOR | N2 is right, but its comparison rule was vacuous at high order and barely touched the code | ACCEPTED | 5 N2 |
| DA-11 | MINOR | N5 proves only the code half of O3, and only through the readout path | ACCEPTED | 5 N5 |
| DA-12 | MINOR | Defect classes no N-check covered; N7 omitted what matters at the operating point | ACCEPTED | 4.1 (eight checks); 5 J4, J7, J10, N3, N4, N5, N7, N8, Result review |
| DA-13 | MINOR | O4, O6 and O7 were imprecise; two docstring claims (HiPPO-LegT, contraction) were missing | MERGED with DD-7, DD-8 | 3.2 O4, O6, O7; 3.3; 5 J11 |
| DA-14 | MINOR | The L5 tier-1 gate was undefined | MERGED with DD-5 | 4.2 gate G1; 10 T1.1 |
| DA-15 | MINOR | The non-goals forbade the recomputation L0 needs to grade a numerics defect | ACCEPTED | 2 Non-goals; 5 N8 |
| DA-16 | NIT | Part 3.1's "reference numerics" are a copy of the model's algorithm | ACCEPTED | 3.1; 5 N6 |

Rule slip: the regenerated bytecode file in the primary juniper-recurrence checkout (section 1).

---

## 3. Lane D-B -- statistics and experimental design (`tmp/reeval-design-r1/lane-DB/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| DB-1 | BLOCKER | E1 to E3's criteria tested whether a cause is present, not whether it explains the missing skill; E1's refutation was unreachable | MERGED with DB-16 | 1.2 (two verdicts; rows E1 to E3); 11 Method |
| DB-2 | BLOCKER | E4 and E5 had the same support condition; no planned measurement separated them | ACCEPTED | 1.2 rows E4, E5 and the closing paragraph; 10 the pooled design |
| DB-3 | BLOCKER | Part 10's inference was invalid both ways: large-effect benchmarks reach the null only through the fitted model's floor | ACCEPTED | 10 Question; 1.2 E4 prior |
| DB-4 | BLOCKER | T2.1's known outcome came from a 15-step recall, not a forecast | MERGED with DA-3, DC-13, DD-30 | 3.3; 10 T2.1 |
| DB-5 | MAJOR | T1.2's R2 range (to 0.02) could not locate the detection floor | MERGED with DD-21, DB-6, DB-7, DB-8 | 10 T1.2 |
| DB-6 | MAJOR | T1.2's known outcome was the measurement itself; the shrunk-oracle bound, the size and the reproduction were missing | MERGED with DB-5, DB-7, DB-8 | 10 T1.2 |
| DB-7 | MAJOR | T1.2's signal, R2 definition, noise and configurations were unspecified; its bearing on E2 was wrong | MERGED with DB-5, DB-6, DB-8 | 10 T1.2; 1.2 E3, E6 |
| DB-8 | MINOR | T1.2 stated no repetition count, Monte Carlo error or compute budget | MERGED with DB-5, DB-6, DB-7 | 10 T1.2; 4.8 |
| DB-9 | MAJOR | T1.3's known outcome depended on open choices and was not usable at the study's sizes | ACCEPTED | 10 T1.3 |
| DB-10 | MAJOR | T1.4's bands were too loose to detect the regression it exists to find | MERGED with DD-6 | 10 T1.4 |
| DB-11 | MAJOR | T3.2 could not identify O3's cost from a recent-lag shortfall, and the study had already measured it | ACCEPTED | 10 T3.2 |
| DB-12 | MAJOR | T3.1 named no model, duplicated L2, and its nested-model test answers a different question | ACCEPTED | 10 T3.1 |
| DB-13 | MAJOR | T3.3 was ill-posed on the study's universes; its known size and its floor were in other units | MERGED with DC-14 | 10 T3.3 |
| DB-14 | MAJOR | Three explanations were missing: (a) input data integrity, (b) estimation variance, (c) non-stationarity | MERGED with DC-1 (part a) | 1.2 E0, E6, E7; 2 G0, G6; 5A; 7 D3; 10 T3.1 (rolling window; both from part c, R2-X's X-14 (b)) |
| DB-15 | MAJOR | The multiple-testing plan and the pre-registration did not prevent post-hoc rescue | ACCEPTED | 10 Pre-registration; 4.5 (its own round) |
| DB-16 | MAJOR | The synthesis could not reach discriminating verdicts | MERGED with DB-1 | 1.2; 11 Method |
| DB-17 | MINOR | T1.1: one outcome was a tautology, the other unquantified, and the task was measured three times | ACCEPTED | 10 T1.1 |
| DB-18 | MINOR | T2.2 cited the wrong comparator for Juniper's architecture and left classification unspecified | ACCEPTED | 10 T2.2 |
| DB-19 | MINOR | The duplication rule did not fit Monte Carlo or TensorFlow-trained numbers; L5 did not say what is new against the study | ACCEPTED | 4.4; 10 tier tables (column "New against the study") |
| DB-20 | NIT | E1's Lines omitted L5; T2.1 attributed the identity and zero values to Table 2; the lane path; V4's unescaped pipes | MERGED with DD-30 (attribution), DD-27 and DC-16 (path) | 1.2 E1; 10 T2.1; 4.5; 8 V4 |
| DB-21 | MINOR | Tiers 2 and 3 had no minimum detectable difference and no negative control | ACCEPTED | 10 Pre-registration; T1.3 |

Rule slip: the bytecode file under `util/ad-hoc/__pycache__/` in this worktree (section 1).

---

## 4. Lane D-C -- coverage and alternatives (`tmp/reeval-design-r1/lane-DC/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| DC-1 | BLOCKER | No line audited the datasets and no explanation was "the data are wrong", yet they carry split-unadjusted share counts and a GOOGL zero fill | MERGED with DB-14 (part a) | 1.2 E0; 2 G0; 3.3 (#562); 4.1; 4.2 gate G2; 5A |
| DC-2 | MAJOR | Part 1.3 promised other model classes as L5 baselines; Part 10 had none, and nothing measured whether any model has skill | ACCEPTED | 1.3; 10 T3.4, T3.5 |
| DC-3 | MAJOR | L1's research questions missed source classes that bear on the study, the readout's own literature among them | ACCEPTED | 6 RQ2, RQ6 to RQ9 |
| DC-4 | MAJOR | L1's search could not reach the finance literature, had no eligibility or stopping rule, and graded by venue | ACCEPTED | 6 Search protocol; annex below |
| DC-5 | MAJOR | The claim discipline could not stop a fabricated citation: "fetched" was undefined and the fetch tool returns a model's summary | ACCEPTED | 6 Claim discipline, Result review; 12 |
| DC-6 | MAJOR | L2's recomputation rule rested on stored predictions that do not exist; its trigger was circular; no lane re-ran a recomputation | ACCEPTED | 7 Method, Result review |
| DC-7 | MINOR | L2's eight domains missed practices that bear on the study and marked none as contested | ACCEPTED | 7 D1, D4, D5, D6, Method (D3's change is DB-14's: R2-X's X-14 (b)) |
| DC-8 | MAJOR | The "required" skill was never defined, and the economic perspective was one word in D4 | ACCEPTED | 1.3; 11 Method; 13 Q6 |
| DC-9 | MINOR | E3 covered the representation of the given inputs, not the information set | ACCEPTED | 1.2 E3 |
| DC-10 | MINOR | V1, V2 and V6 were mis-specified | ACCEPTED | 8 V1, V2, V6 |
| DC-11 | MINOR | L3's coverage criterion understated the problem; V4 and V7 carry inference | MERGED with DD-32 | 4.1; 4.2; 8 Survey criteria, V4, V7 |
| DC-12 | MINOR | The seed corpus omitted two of the 14 PDFs in `papers/` | MERGED with DD-20 | 6 Seed corpus |
| DC-13 | MINOR | T2.1's known outcome rested on one paper; the authors' 2021 paper reports other values and a closer configuration | MERGED with DA-3, DB-4 | 10 T2.1; 1.2 E2 prior |
| DC-14 | MINOR | T3.3's "published sign and size" does not exist for a five-stock daily cross-section | MERGED with DB-13 | 10 T3.3 |
| DC-15 | MINOR | Part 1.1 dropped the study's Newey-West caveat on the positive control | ACCEPTED | 1.1 |
| DC-16 | NIT | Part 4.5's lane output path was not the one this round used | MERGED with DD-27, DB-20 | 4.5 |
| DC-17 | NIT | Part 1.3 attributed four reframings to the study's I.3 | MERGED with DD-10 | 1.3 |

Rule slip: two read-only git commands against the juniper-data checkout (section 1).

---

## 5. Lane D-D -- factual re-probe, collisions, feasibility (`tmp/reeval-design-r1/lane-DD/findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| DD-1 | BLOCKER | The design record's 3.4 says the read-in is trained; D-WS4-1 made the identity read-in deliberate, and v0.1 cited 3.4 for it | ACCEPTED | 3.1 (two rows); 3.2 O4, O5; 5 Sources, J3 |
| DD-2 | BLOCKER | In-process runs import the primary juniper-recurrence checkout, not the pin (a collision with the adjacent arc) | ACCEPTED | 4.3 (pins); 4.4; 12 |
| DD-3 | BLOCKER | The merge command could not work: `--repo` takes a bare name | ACCEPTED | 4.6 |
| DD-4 | MAJOR | The study's d range was wrong, and the numerical cliff lies inside the real one | MERGED with DA-1 | 3.2 O2; 3.3; 5 N3, Risks |
| DD-5 | MAJOR | The Phase 2 gate "after L0's N1 to N5 pass" was undefined for N3 and, read literally, never opened | MERGED with DA-14 | 4.2 gate G1; 5 N3 |
| DD-6 | MAJOR | T1.4 as written writes inside juniper-recurrence and reaches the network | MERGED with DB-10 | 10 T1.4 |
| DD-7 | MINOR | O4: the optional MLP readout trains by Adam, not in closed form | MERGED with DA-13 | 3.2 O4; 5 J6 |
| DD-8 | MINOR | O4: LMU-0 keeps `W_m` (its 500 parameters) | MERGED with DA-13 | 3.2 O4 |
| DD-9 | MINOR | E2 listed "fixed memory" as a departure, though the paper's experiments do not train the memory either | ACCEPTED | 1.2 E2 |
| DD-10 | MINOR | The study's I.3 gives three reframings, not four | MERGED with DC-17 | 1.3 |
| DD-11 | MINOR | Part 3.1 misdescribed the 2026-06-24 full audit's scope and omitted its section 6 claim | ACCEPTED | 3.1; 5 Sources |
| DD-12 | MINOR | N6's pass clause mixed two tests: the docstring's figures come from a delayed sinusoid | MERGED with DA-9 | 5 N6 |
| DD-13 | MINOR | Part 4.5's rigor arithmetic counted lanes inconsistently and called L1 medium | ACCEPTED | 4.5 |
| DD-14 | MINOR | L0's sources omitted the app's `_readout.py`, and the app files were unpinned | ACCEPTED | 5 Sources; 4.3 |
| DD-15 | MINOR | The annotated paper's annotations are ink strokes with no text: render and read them | ACCEPTED | 5 Sources |
| DD-16 | MINOR | Synthetic NPZs need the 3-D sequence contract, not the six flat keys | ACCEPTED | 10 Method |
| DD-17 | MINOR | K1's environment premise was outdated (TensorFlow 2.22.0 has Python 3.14 wheels; keras-lmu declares 2.8 to 2.19) | MERGED with DA-8 | 9 Environment; 12 |
| DD-18 | MINOR | K1's repository redirects to `abr/keras-lmu`, whose `paper` branch holds the paper's notebooks | MERGED with DA-7, DA-8 | 9 K0, K1 |
| DD-19 | MINOR | K3: nengo core has no Legendre delay; nengolib's last release is of 2019 | MERGED with DA-8 | 9 K3 |
| DD-20 | MINOR | L1's seed list omitted two of the papers in `papers/` | MERGED with DC-12 | 6 Seed corpus |
| DD-21 | MINOR | T1.2's R2 range stopped below the one-ticker oracle's 80% point | MERGED with DB-5 | 10 T1.2 |
| DD-22 | MINOR | No cost was stated | ACCEPTED | 4.8 |
| DD-23 | MINOR | The committed registries resolve only through live run directories; read a sha256-verified extraction instead | ACCEPTED | 4.4; 10 Method |
| DD-24 | MINOR | CPU contention also comes from the adjacent arc's in-process harness sweeps | ACCEPTED | 10 Method; 12 |
| DD-25 | NIT | Header: "its handoffs"; the second is the follow-ups arc's first handoff | ACCEPTED | header |
| DD-26 | NIT | "Part 0 header": there is no Part 0 | ACCEPTED | 4.3 |
| DD-27 | NIT | Part 4.5's lane path differed from the layout in use | MERGED with DC-16, DB-20 | 4.5 |
| DD-28 | NIT | `util/ad-hoc/README.md` says "should", not "requires"; G5 was named without its tool | ACCEPTED | 4.4 |
| DD-29 | NIT | The script name pattern fixed one date for a multi-session arc; L0's note name did not end in its document type | ACCEPTED | 4.3; 5 Deliverable; script names in 5A, 8, 9, 10 |
| DD-30 | NIT | T2.1: the identity and zero predictors are in section 3.3's text, not Table 2 | MERGED with DB-20, DA-3, DB-4 | 10 T2.1 |
| DD-31 | NIT | The June evaluation's "tracks" are execution paths | ACCEPTED | 3.1 |
| DD-32 | NIT | L3 has an input (V4 from N7), and T2.1 and C5 (i) were the same runs with no stated owner | MERGED with DC-11 | 4.2 |
| DD-33 | NIT | P13 listed three of section 4's four characteristics | ACCEPTED | 5 P13 |

Rule slip: none reported; one unattributed file (section 1).

---

## 6. Annex: L1's finance entry points as lane D-C reported them

From `tmp/reeval-design-r1/lane-DC/findings.txt` (DC-3, DC-4, DC-7) and its proposed fix text
(`tmp/reeval-design-r1/lane-DC/fixes.json`, DC-4). D-C resolved some of them through raw arXiv, Crossref, NBER and
EconPapers responses (its saved `probe_*.out` files keep part of these); the others are as its findings and fix text
state them. Plan Part 6 requires L1 to re-verify each under its claim discipline before citing it.

| Source | Identifier as reported |
| --- | --- |
| Welch and Goyal | RFS 21:1455-1508, 10.1093/rfs/hhm014; the 2022 update, SSRN 10.2139/ssrn.3929119 |
| Campbell and Thompson | 10.1093/rfs/hhm055 |
| Rapach, Strauss and Zhou | RFS 23:821-862, 10.1093/rfs/hhp063 |
| Gu, Kelly and Xiu (2020) | RFS 33:2223-2273, 10.1093/rfs/hhaa009 |
| Kelly, Malamud and Zhou (2024) | JF 79:459-503, 10.1111/jofi.13298 (NBER w30217) |
| Nagel (2025) | NBER w34104 |
| McLean and Pontiff (2016) | JF 71:5-32, 10.1111/jofi.12365 |
| Harvey, Liu and Zhu (2016) | RFS 29:5-68, 10.1093/rfs/hhv059 |
| Hansen and Lunde | 10.1002/jae.800 |
| Corsi | 10.1093/jjfinec/nbp001 |
| Patton (2011) | J. Econometrics 160:246-256, 10.1016/j.jeconom.2010.03.034 |
| Clark and West | J. Econometrics 138:291-311, 10.1016/j.jeconom.2006.05.023 |
| French and Roll (1986) | JFE 17(1):5-26 (RePEc eee:jfinec:v:17:y:1986:i:1:p:5-26) |
| Jegadeesh (1990) | JF 45:881-898, 10.1111/j.1540-6261.1990.tb05110.x |
| Lehmann (1990) | QJE 105(1), 10.2307/2937816 |
| the M6 competition | IJF, 10.1016/j.ijforecast.2024.11.002; arXiv 2310.13357 |
| Zeng et al. (2023) | arXiv 2205.13504 |
| Chronos | arXiv 2403.07815 |
| TimesFM | arXiv 2310.10688 |
| S4 (for RQ2) | arXiv 2111.00396 |
| HiPPO | arXiv 2008.07669 |
| Bailey, Borwein, López de Prado and Zhu (probability of backtest overfitting) | SSRN 10.2139/ssrn.2326253 |
| Wohlin (snowballing guidelines) | 10.1145/2601248.2601268 |
| PRISMA 2020 statement | 10.1136/bmj.n71 |
