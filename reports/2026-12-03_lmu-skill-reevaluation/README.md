# LMU skill-study reevaluation -- evidence

Evidence for the arc planned in
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md)
(the plan). It reevaluates the LMU equities skill study,
[`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`](../../notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md),
whose own evidence is [`reports/2026-12-01_lmu-equities-skill-study/`](../2026-12-01_lmu-equities-skill-study/).

Phase 0 (the design and its adversarial review) is done. Phase 1 has its pre-registration and its pinned environment
(below). Each line of inquiry adds its own subdirectory here when it runs (`ld/`, `l0/` to `l5/`, `s/`; the plan's
Part 4.4 gives the rules).

## The Phase-1 pre-registration

| Path | What it is |
| --- | --- |
| `preregistration_phase1.md` | v1.0: the rules by which LD's, L0's and L1's evidence is read (E0, E1 and E5, the SESOI and the plausible effect size, N8's rule, the factorial), the ratification of the plan's Parts 1.2, 10 and 11, and the use case by horizon table of metrics and thresholds proposed under Q6 for the Overtoad to ratify |
| `preregistration_phase1.sha256` | Its sha256, the constant every LD, L0 and L1 script checks (its PR-0.3, PR-8.1) |
| `preregistration_phase1_log.md` | Its ratification and deviation log, kept outside the hashed file |
| `validation/prereg_round1_record.md` | Review round 1: three lanes (PS statistics, PF fidelity and completeness, PT facts) on v0.1; 86 findings and the editor's merge into v0.2 |
| `validation/prereg_round2_record.md` | The second look: two lanes (S2, F2) on v0.2; 32 findings and the merge into v1.0 |
| `validation/frozen/prereg_v0_1.md`, `validation/frozen/prereg_v0_2.md` | The exact versions each round reviewed (sha256 prefixes `bf3d7d41`, `53afc9c1`) |
| `validation/prereg-r1/`, `validation/prereg-r2/` | Each lane's findings and text fixes, the orchestrator's decisions (`DECISIONS.txt`), the editor's and the hand merges |

## `infra/` -- the pinned environment every in-process run uses

| File | What it is |
| --- | --- |
| `pins_manifest.json` | sha256 of the pinned juniper-recurrence-model 0.6.0 source (the PyPI wheel, equal to its tag), the installed juniper-recurrence 0.8.1 app files, the study harness, the data client's contract module, and the archive |
| `setup_record.json` | How the pins and the archive extraction were built and checked (`util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py`) |
| `smoke_parity.json` | Two stored study cells re-run under the pins: every fold r2 bit-identical at one BLAS thread |

`util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` puts the pinned model first on `sys.path` and refuses to run when any
pinned file, or the pre-registration, differs from its recorded sha256 (the plan's Part 4.3).

## `validation/` -- the design review of the plan

| Path | What it is |
| --- | --- |
| `design_round1_record.md` | Round 1: four lanes (D-A numerics and faithfulness, D-B statistics, D-C coverage, D-D factual re-probe) on v0.1; one row per finding (87), its verdict, and where v0.2 changed |
| `design_round2_record.md` | Round 2: three lanes (R2-X correction fidelity, R2-Y re-probe, R2-Z technical soundness) on v0.2; 60 findings |
| `design_round3_record.md` | Round 3: two lanes on the changes from v0.2 to v0.3 |
| `frozen/plan_v0_1.md`, `frozen/plan_v0_2.md`, `frozen/plan_v0_3.md` | The exact versions each round reviewed (sha256 prefixes `a9efc7e5`, `4dbcdc4d`, `a98eb0c7`; the plan's Part 14 gives the full values) |
| `design-r1/lane-*_findings.txt`, `design-r1/lane-*_fixes.json` | Each round-1 lane's findings and proposed text fixes, as the lane wrote them |
| `design-r1/DECISIONS.txt` | The orchestrator's binding decisions for round 1: what was re-derived before acceptance, the actions taken, how overlapping findings were merged |
| `design-r2/lane-*_findings.txt`, `design-r2/lane-*_fixes.json` | Each round-2 lane's findings and fixes |
| `design-r2/merge_fixes.json`, `design-r2/orchestrator_fixes.json` | The two hand merges of round 2's fixes, and the orchestrator's corrections made before round 3 |
| `design-r3/` | Round 3's lanes' findings and fixes |

The lanes' probe scripts and scratch files are not committed. They stay in the session worktree's `tmp/` under the
retention rule. Every claim that a plan Part relies on was re-derived by the orchestrator with the evidence below or with
the two committed scripts.

## `evidence/` -- the orchestrator's re-derivations during the design review

| File | What it shows | Produced by |
| --- | --- | --- |
| `split_scan_all.out` | Row-to-row jumps in `total_shares` and `market_cap` at stock splits, and zero-filled GOOGL rows, in every archived study dataset (juniper-data#562) | lane D-C's scan, re-run on the study's binary archive (sha256 prefix `6448748aa37d525a`; kept outside git) |
| `zoh_conditioning_probe_DD.out` | The eigendecomposition-route ZOH against `scipy.linalg.expm` at d 8 to 64 (juniper-recurrence#248) | lane D-D's probe, re-run by the orchestrator with identical output |
| `crossing_d_check.out` | The d at which that route's memory error crosses 1e-8 (d 17) and 1e-6 (d 20) | `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py` |
| `mackey_glass_notebooks.txt` | The paper's Mackey-Glass code: the published numbers came from a 15-step recall; the authors' 2020 fix gives a forecast and the 2021 paper's numbers | read from `abr/keras-lmu` branches `paper` and `fix-mackey-glass` |

## Not here, on purpose

- The study's binary archive (third-party price data). It lives outside git, at
  `Juniper/backups/2026-12-01_lmu-equities-skill-study/`.
- Running services, experiment stacks or suites. None was used: the adjacent R1 to R5 arc held the experiment
  interface until juniper-ml#2752 was fixed (juniper-ml#2764, 2026-12-03), and this arc's measurements run in process
  against the pins. The plan's Part 4.3 covers this.
