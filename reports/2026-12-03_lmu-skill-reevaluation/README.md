# LMU skill-study reevaluation -- evidence

Evidence for the arc planned in
[`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`](../../notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md)
(the plan). It reevaluates the LMU equities skill study,
[`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`](../../notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md),
whose own evidence is [`reports/2026-12-01_lmu-equities-skill-study/`](../2026-12-01_lmu-equities-skill-study/).

So far the arc has finished Phase 0 only: the design and its adversarial review. Each line of inquiry adds its own
subdirectory here when it runs (`ld/`, `l0/` to `l5/`, `s/`; the plan's Part 4.4 gives the rules).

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
- Running services, experiment stacks or suites. None was used: the adjacent R1 to R5 arc holds the experiment
  interface until juniper-ml#2752 is fixed. The plan's Part 4.3 covers this.
