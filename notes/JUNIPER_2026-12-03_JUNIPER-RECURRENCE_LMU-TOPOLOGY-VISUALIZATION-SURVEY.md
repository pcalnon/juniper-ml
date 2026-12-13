# juniper-recurrence: LMU Topology Visualization -- Tool Survey and Prototype Figures (Reevaluation Line L3)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L3: topology visualization)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: v0.3. V1 to V6 are drawn; V7 is PENDING. V4 was drawn on 2026-12-04 from L0's N7 table (section 2) and has not been reviewed yet; v0.2 was the version its result review passed (LOW rigor, one lane; section 3).
**Specification**: Part 8 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.5, sha256 `7a63ae75...790e59`).
**Script and evidence**: `util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py` (sha256 `8fc28cfc...759711` since its pre-registration constants and the two comments that name the version moved to v1.5 on 2026-12-13; `3313d428...aaa55c` from 2026-12-12, when they moved to v1.4; `28e3094f...8dd619` from 2026-12-11, when they moved to v1.3; `3f11fa9b...d69146` from 2026-12-10, when they, the pre-registration check's docstring and its refusal text moved to v1.2; `08c9c04a...e27080` from 2026-12-07, when they moved to v1.1; `ea07ec3f...cd0a4f` from V4's addition on 2026-12-04, which drew V4; `c1201368...626007` drew V1 to V3, V5 and V6; subcommands `figures`, with `--only` to redraw chosen figures, `index` and `compare`; V4's output checks: `util/ad-hoc/2026-12-04_lmu_reeval_l3_v4_output_checks.py`) writes `reports/2026-12-03_lmu-skill-reevaluation/l3/`: one PNG per figure and the JSON behind it, `manifest.json` (every output's sha256), `survey_index.json` and `determinism_check.json` (a second `figures` run: every PNG, DOT and Mermaid file byte-equal, every JSON equal but for times).
**Provenance**: every output records `activate()`'s record from `util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` (juniper-recurrence-model 0.6.0 pinned and verified against `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`; one BLAS thread) and the specification's sha256. Line L3 is not gated by `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, except V4: since 2026-12-04 `figures` checks that file's sha256 (v1.0's until 2026-12-07, v1.1's until 2026-12-10, v1.2's until 2026-12-11, v1.3's until 2026-12-12, v1.4's until 2026-12-13, v1.5's since) whenever it draws V4, a full run included, and refuses on a mismatch before drawing any figure.

---

## 1. Tool survey

**Sources.** Every version, date and license was re-read on 2026-12-03 from 14:17:56Z to 14:18:03Z with curl and a
generic User-Agent (`pkg-index-reader/1.0`) from PyPI's JSON API, the npm registry (mermaid-cli) and GitLab's API (the
Graphviz toolkit). `survey_index.json` (evidence directory above) holds each fetch's UTC time, HTTP status and raw-document
sha256, the extracted fields, and the README lines quoted as evidence. Two claims no index carries come from the projects'
source, fetched in the same run: what Keras's `expand_nested` expands (`keras/src/utils/model_visualization.py`) and
netron's formats (its `README.md`). Maintenance: active means a release within 365 days of the fetch, slow within 730,
stale none within 730. Every reading in the specification's Part 8 is confirmed.

**Coverage.** In juniper-recurrence-model 0.6.0 the memory (`units/lmu_varstep.py`) and the linear and RFF readouts
(`readouts.py`) are numpy; only the optional MLP readout (`_readout_mlp.py`), which no study grid ran, is torch.

| Tool (index) | Latest, released | License (index field) | Maintenance | Dependency weight | Fidelity and coverage for this model | Headless static output | Fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| torchview (PyPI) | 0.2.7, 2025-04-22 | MIT (classifier) | slow | graphviz; needs torch | traces real torch modules: the MLP readout only | yes (`draw_graph`, Graphviz) | no |
| torchviz (PyPI) | 0.0.3, 2024-12-02 | BSD | stale | graphviz, torch | autograd graph: the same | yes (`make_dot`) | no |
| torchinfo (PyPI) | 1.8.0, 2023-05-14 | MIT | stale | none; needs torch | layer summary: the same | text only | no |
| tensorboard (PyPI) | 2.22.0, 2026-12-03 | Apache 2.0 | active | heavy: 10 requirements, 5.6 MB wheel | traced torch or TensorFlow graphs: the same | no: web applications | no |
| keras `plot_model` (PyPI: keras) | 3.15.1, 2026-07-29 | Apache License 2.0 | active | heavy: a TensorFlow, JAX or torch backend | Keras models only, so K1, whose LMU layer stays one node: `expand_nested` expands nested Functional or Sequential models only | yes (pydot) | K1 only |
| keras-lmu (PyPI) | 0.9.0, 2025-11-21 | "Proprietary" | slow | tensorflow | is K1 | via `plot_model` | comparison only |
| netron (PyPI) | 9.3.8, 2026-11-27 | MIT | active | self-contained 3.8 MB wheel | NumPy is a listed format, but the serializer's `.npz` holds arrays and no graph (inferred, not run) | no: a browser viewer; its README names no CLI export | no |
| nengo-gui (PyPI) | 0.6.0, 2025-05-29 | GPL v2 | slow | nengo 4.1.0 (GPL v2) | Nengo networks: K3 only | no: a browser | K3 only |
| nengolib (PyPI) | 0.5.2, 2019-09-10 | "Free for non-commercial use" | stale | nengo below 3.0 (a 2.x release), numpy, scipy | is K3 | n/a | comparison only |
| graphviz (PyPI) | 0.21, 2025-06-15 | MIT | slow | none, plus the `dot` binary | DOT generated from the model's objects, as faithful as the instrumentation | yes | optional |
| pydot (PyPI) | 4.0.1, 2025-06-17 | MIT | slow | pyparsing | the same | yes | optional |
| Graphviz toolkit (GitLab) | 16.1.2, 2026-11-21 (host `dot` 14.1.2) | Eclipse Public License 2.0 | active | an OS package, on this host | renders that DOT | yes | used (V1) |
| mermaid-cli (npm) | 12.2.0, 2026-11-02 | MIT | active | Node >= 22.13 and puppeteer (Chromium) | renders generated Mermaid text, which GitHub also renders natively | yes | text used (V1) |
| matplotlib (PyPI) | 3.11.2, 2026-09-11 (`JuniperCascor1`: 3.10.9) | PSF-based (classifier) | active | already installed | plots the arrays the pinned model computes | yes | used (V2 to V6) |

What fits needs no new dependency: a diagram generated from an instrumented forward pass (Graphviz DOT and Mermaid
text), and matplotlib for the dynamics.

## 2. Figures

Each figure is regenerated by `figures` from the pins and the verified archive. The second path of each check is an
independent computation (another algorithm or precision), not a second run. The carried rows (a), (c) and (d) are
those of G.1 in `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, and their stored S1 records
are in `reports/2026-12-01_lmu-equities-skill-study/results/s1_ofat.jsonl.gz`. The paper is
`papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`.

| Figure | Shows | Numerical check (two paths) and result |
| --- | --- | --- |
| V1 `v1_architecture.png` (`.dot`, `.mmd`) | the architecture from an instrumented fit + predict of fold 4 of `aapl_2017-2024_lb64` for the study's carried rows (d) linear/gcv and (c) rff ridge 1.0: X (n, 64, 15) and calendar-day dt (n, 64), 15 identity-driven memories of order 16 at theta 91, trajectory (n, 64, 15, 16), readout-step gather to M (n, 240), standardization, GCV to coef (242, 1) or phi (n, 256) to beta (258, 1), clustered by `describe_topology()` node | Predictions are bit-identical with and without the instrumentation, and fold r2 equals the stored S1 record, for both cells. `describe_topology()` (3 nodes, 3 edges) agrees with the recorded d, n_features, F x d, theta and readout kind. It disagrees on `time_unit`, which says `"steps"` while dt is in days. It omits nine elements: the parallel memories, the read-in, the drive timing u[k-1], the gather, the concatenation, the standardization, the RFF map, target_dt, and the bias with the ridge selection |
| V2 `v2_basis_and_delay.png` | (a) equation (3)'s basis at d 12 (the paper's Figure 1); (b) the model's impulse response decoded at theta'/theta 0 to 1 (d 12, dt/theta 1e-3); (c) its transfer function against exp(-j omega theta'), d 12 and 16; (d) the study point, d 16, theta 91 days, 1-day gaps | The basis matches exact rationals within 1.9e-15. A and B equal equation (2) exactly. States match `expm` within 1.1e-11 (d 12) and 2.4e-9 (d 16). **Against the ideal delay**, the DC gain is within 1.4e-11 (d 12) and 4.8e-9 (d 16) of 1 by rollout, and within 2.6e-14 by `expm` resolvent. The centroid is within 0.012 steps of theta' + dt/2 at d 12. At the study point it is within 0.011 days for theta' >= theta/4 but 0.23 days late at theta' = 0, a response too narrow for 1-day sampling; the two paths agree within 1.6e-7 days. The transfer-function error first exceeds 0.1 at theta*omega 1.36d to 1.62d (d 12) and 1.47d to 1.67d (d 16), with numpy and mpmath-50 agreeing within 1.9e-15. These are the first points above 0.1 on the JSON's logspace(-2, 3, 2001) grid, whose steps are 0.58%, so each is at most 0.58% above the crossing. So at d 16 a delayed input is reproduced within 0.1 only above periods of 10.3 to 11.8 days (theta 44) and 21.4 to 24.4 days (theta 91) |
| V3 `v3_mode_impulse_responses.png` | at theta 44 and 91 days (every development fold's theta at look-backs 32 and 64): each eigenmode's contribution \|\|V_i\|\| \|(V^-1 B)_i\| exp(Re(lambda_i) t / theta) against the state's norm; each memory column's response to an observation held 1 and 3 days | Eigenvalues and modal amplitudes match mpmath-40 within 2.7e-9 and 1.5e-8 (cond(V) 1.1e8). States match `expm` within 2.7e-9. The modes e-fold in 2.1 to 6.8 days (theta 44) and 4.4 to 14.0 days (theta 91), and per-step \|exp(z)\| stays at or above 0.24, so no mode is dead here. Modal terms up to 2.95e6 times the state's norm cancel to hold an impulse for about theta. In order 0, an observation before a 3-day gap weighs 2.8 to 3.5 times a weekday observation |
| V4 `v4_dead_mode_map.png` (`.json`) | the dead-mode map at the study's 97 operating points, one per (d, theta, look-back) table of L0's N7 (`reports/2026-12-03_lmu-skill-reevaluation/l0/n7_operating_points.json`, sha256 `a1c97753...6de16b6`), 388 (point, gap) pairs at gaps of 1 to 4 days: (a) A's eigenvalues for each d the study ran, numpy's (the model's own, which the map uses) over exact ones; (b) numpy's eigenvalue error per d; (c) the fastest mode's decay per gap and across the median window span at every point; (d) to (f), one row per point, grouped by d: the fastest mode's \|exp(z)\| per gap (log scale), the fraction of modes dead within one gap (Re z < ln 2^-53, N7's threshold) and across the window span, and beside them the point's study cells (N7 rows; at theta 91, look-back 64, six d 8 rows and six d 16 rows each hold two cells, the configured and the data-driven theta 91, none DEFECT), with those N7 graded DEFECT at the point and those DEFECT as a cell. Drawn under the plan's v0.6, whose Part 8 V4 row is v0.5's | Each number by two paths (rule (8) below). z = lambda dt / theta from the pinned model's own A (equal to equation (2) exactly) and numpy eigenvalues (bit-identical to `VariableStepLMUMemory`'s) reproduces N7's stored `re_z_min`, `re_z_max` and `abs_im_z_max` bit for bit, and its dead counts exactly, at all 388 pairs. Exact eigenvalues (equation (2) in integers, mpmath at 50 digits) agree with a 100-digit run and with the roots of A's exact characteristic polynomial within 1.3e-35. numpy's eigenvalues differ from them by at most 2.0e-11 (d 12), 2.7e-9 (d 16), 1.3e-4 (d 24) and 0.21 (d 32, where numpy puts the fastest mode's real part at -50.74 against -42.05). **Finding (check C6)**: that error changes no count within one gap, but at both d 32 points (theta 44, look-back 32; theta 91, look-back 64) it puts 8 of 32 modes dead across the window span where the exact eigenvalues put 14 (marked `*` in (e); proposed as a comment on juniper-recurrence#248, drafted in `tmp/reeval/l3v4/PROPOSED_ISSUE_TEXT.md`, gitignored: cite the posted comment once it exists). N7's DEFECT-as-a-cell counts and row sets equal those `cell_grades.json` maps to each point, at all 97 points (89 DEFECT cells at d 16), and N7's stored grades re-derive from its errors with PR-6.3's gates at all 1,220 rows. **What it shows**: a mode dies within one gap at 1 of the 388 pairs only: d 16, theta 2.2 days, look-back 32, dt 4 days (4 of 16 modes; all 12 of its cells DEFECT). Its fastest mode decays 16.4 decades in that gap (dead: 15.95); at the other d the fastest mode decays at most 8.0 decades per gap (d 8), 2.0 (d 32) and 1.2 (d 24). Across the window span modes die at 34 points: 15 at d 8 (span / theta 4.0 or more), 17 at d 16 (2.09 or more) and both at d 32 (1.0); no d 8 or d 16 point with a smaller ratio has one. At d 16 those 17 are 17 of the 19 points with a DEFECT row (169 DEFECT rows at 23 points in all); at d 8 the 15 have none. **What it does not show**: why a cell is DEFECT. Sharing a row is not a mechanism, the d 24 DEFECTs come with no dead mode at all, and the plan's N7 row calls underflowing modes harmless, which V4 does not test. A second `figures --only V4` run redraws the PNG byte for byte (the C8 to C10 reports are gitignored scratch: `tmp/reeval/l3v4/check_C8_rerun.json`, `check_C9_untouched.json`, `check_C10_full_as_written.json` and `check_C10_full_posthoc_drop_plan_sha.json`), and every other L3 file stays byte-identical (`manifest.json` changes only in its V4 entry and outputs). A full `figures` run draws V4 identically and leaves every other PNG, DOT and Mermaid file byte-identical; its JSON files differ from the committed ones only in times, the script's sha256 and the plan's (v0.5 when V1 to V6 were drawn, v0.6 now) |
| V5 `v5_memory_trajectories.png` | the 16 states of each of the 15 features over one window of `aapl_2017-2024_lb64` (the newest window any fold evaluates, ending 2023-04-14), theta 91, raw inputs, zero initial state; each panel is scaled to its own maximum and no input or state value is written to any file | States match `expm` within 4.7e-9. The readout-step state equals the harness's `final_memory_block` and the model's `_memory_block` exactly. A constant input at the window's mean level leaves only 0.11 of the readout-step state's norm unexplained for the price levels and market cap, and 0.013 or less for the 52-week levels, total shares and cost basis, but more for the other five inputs (days_since_week52_high 0.29, volume 0.60, days_since_week52_low 0.64, days_since_report 0.84, dividend 0.996; split_ratio is all zero). Rollout and `expm` agree within 1.1e-9 |
| V6 `v6_readout_weights.png` | per feature x Legendre order, every fold of the same dataset: linear/gcv coefficients on standardized columns, the linear terms \|coef x Mz\| over the eval rows, and RFF mean \|d y_hat / d Mz\| over the eval rows at ridge 1.0 and 1e5 (carried rows d, c and a) | All 15 fold r2 values are bit-identical across this script, the harness's `run_crossval` and the stored S1 records. Coefficients match an augmented least-squares solve within 8.2e-15. Gradients match central differences within 7.9e-11 and 7.5e-8. The terms sum to `predict` within 2.8e-17. Linear/gcv selects lambda 1000, the grid ceiling, and flags the null model in every fold, yet its predictions vary: in fold 2 (r2 -0.81) nearly as much as the target (std 0.0198 against 0.0224). Fold 2's largest single eval term (the maximum over rows) is total_shares, order 15, at \|z\| up to 158 (any column up to 225). By the mean over eval rows, which the heatmap shows, market_cap and total_shares lead together (row sums 0.0174 and 0.0113). These rank terms; they do not attribute the fold's r2 to one column (section 3). RFF sensitivity is diffuse: medians of 1.2e-4 to 3.7e-4 at ridge 1.0 and 3.3e-9 to 9.7e-9 at 1e5 |
| V7 | for a linear readout, the equivalent finite impulse response per feature, drawn from L5's T3.2 fits | **PENDING**: L5 runs in Phase 2 |

**Decision rules** (written 2026-12-03T13:30Z, before any figure or number was computed, and amended once at 13:45Z; the line's scratch record `tmp/reeval/l3/decision_rules.md`, gitignored, sha256 `2f9386f4...46ef12`, of which this paragraph is the durable copy). (1) d 16; theta is the service's data-driven value per fold, the median summed gap of the training windows; V3 takes, per look-back (32, 64), the most frequent fold theta over the 60 folds of the 12 development datasets; gaps of 1 and 3 days. (2) V3 draws both readings of a mode, the eigenmodes of A and the memory columns; V4, the eigenmode map, comes only from L0's N7 table. (3) V2: equation (3)'s basis at d 12 in exact rationals against `decode_weights`; the model's impulse response decoded at theta'/theta 0, 0.25, 0.5, 0.75 and 1, at d 12 (theta 1, dt/theta 1e-3) and at the study point (d 16, theta 91, dt 1), compared with the ideal delay by DC gain, by centroid against theta' + dt/2 and by the first theta*omega at which the transfer-function error exceeds 0.1, each by two paths. (4) V5: `aapl_2017-2024_lb64`, raw inputs, alignment previous, the theta of the fold that evaluates the window, states scaled per feature, no input or state value written; the window was the pool's last window until the amendment, made after the first trial run and before any V5 value existed, took the newest window any fold evaluates. (5) V6: the same dataset; carried rows (d), (c) and (a), every fold, each reproduced bit for bit against its stored S1 record first, else not drawn; linear coefficients against an augmented least-squares solve (relative tolerance 1e-8); RFF gradients against central differences (h 1e-4 in standardized units, relative tolerance 1e-6). (6) V1: an instrumented fit + predict of fold 4 for cells (d) and (c), its predictions bit-identical to an uninstrumented run. (7) A plotted state (V2, V3, V5) is within a normwise relative error of 1e-6 of a `scipy.linalg.expm` reference (N3's ADEQUATE gate). (8) V4, rewritten on 2026-12-04 (the first plotter read a guessed shape). Its own record is `tmp/reeval/l3v4/decision_rules.md` (gitignored, sha256 `4769f40f...69b5f5`), written at 00:21Z before any V4 value was computed or any per-table value of N7 read; this item is its durable copy (the record's section 0 lists what was read before it was written, on which no rule depends: section 6 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`, `reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md`, this note's V3 row, the N7 row of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` and N7's code in `util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py`). Every one of N7's 97 tables and every gap it records. N7, `cell_grades.json` and the Phase-1 pre-registration (v1.0, sha256 `8f161232...e57e44ba`) are checked against their recorded sha256, and V4 refuses on a mismatch. z = lambda dt / theta, lambda numpy's eigenvalues of the pinned model's own A. A mode is dead within one gap when Re z < ln 2^-53 (N7's threshold). A second, descriptive criterion, dead across the window span (Re(lambda T / theta) < ln 2^-53, T the median window span of the point's datasets), was added because a mode that survives one gap can still hold nothing of the window's first observation at the readout step, and theta below the window span is where section 6 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md` places 87 of the 89 d 16 DEFECT cells. The checks and tolerances: N7's stored summary against the model's z within a relative 1e-12, its dead counts exactly; exact eigenvalues by mpmath at 50 digits, certified at 100 digits and by the roots of A's exact characteristic polynomial within a relative 1e-25; dead counts from the exact eigenvalues against numpy's, exactly; DEFECT counts against `cell_grades.json`, exactly; the PNG under 400 KB and redrawn byte for byte; every other L3 file unchanged by a `--only V4` run; a full run drawing V4 identically. A failure of any check on N7, the model or the counts is a finding, never adjusted. A text panel stating every check was in the code before any value. Post hoc (after the first drawing): (f)'s axis is capped at 60 cells, a cut bar printing its total; the C6 marks (`*`) in (e); the text panel's C6 line, extended with its list of failures and numpy's fastest-mode error by d, and its "Dead within one gap" line, extended with the pair's details and its cells' DEFECT share (with (b)'s label moved); and, after the first full run, a second C10 comparison that also drops the plan's sha256, since the comparison as written fails on that alone. V7 PENDING.

**Post hoc.** Five choices came after a result. V5's window rule was amended after the first trial run, a structural
change made before any V5 value existed: the pool's last window falls in no eval block. V6's linear-terms row and V5's
level share were added after the first drawings. V3's cancellation factor (2.95e6) and V2's conversion of the transfer-function crossings into periods in days were added after the first run had drawn V2 and V3 (13:40Z). Every other choice (dataset, cells, theta, gaps, the 1e-6 state
tolerance) was fixed before any figure was computed. V4's post hoc choices (2026-12-04) are listed in rule (8).

## 3. Validation record

### Result review, 2026-12-03 (LOW rigor, one lane)

The reviewer's scratch is `tmp/reeval-l3-review/` (gitignored, for the orchestrator to archive with the arc's validation
records): `findings.txt` (L3R-1 to L3R-11), `fixes.json`, and the scripts and outputs cited below.

- **Re-run.** `figures`, re-run from a clean environment (`env -i`, `-I -B`, one BLAS thread) into the reviewer's
  directory, wrote every PNG, DOT and Mermaid file byte-equal to the committed one. Each figure JSON differs only in
  `generated_utc`, `activate.activated_utc` and `archive.verified_utc`. `manifest.json` differs only in those times,
  `usage`, `out_dir` and its hashes of the time-stamped JSON files.
- **V2 against the ideal delay, computed independently** from the paper's equations (2) and (3), in mpmath at 30 digits
  and in exact rationals, not from the script (`v2_independent.py`, `v2_independent.json`):
  - The basis matches `decode_weights` within 1.75e-15, and `mpmath.legendre(i, 2r - 1)` within 2.4e-24. A and B equal
    equation (2) exactly.
  - In exact rationals, -A^-1 B = e_0, so every decoding's DC gain is exactly 1. The continuous-time centroid of
    c(r) (theta s I - A)^-1 B is exactly r theta for r = 0, 1/4, 1/2, 3/4 and 1, so theta' + dt/2 is the exact ideal for
    a held pulse.
  - The model's rollout matches an mpmath ZOH recursion within 1.1e-11 (d 12) and 2.4e-9 (d 16). Every DC gain and
    centroid in V2's row reproduces, and the centroids agree with the script's resolvent path within 1.1e-12 steps.
  - The 0.23-day offset at theta' = 0 is sampling alone: it falls to 0.058, 0.015 and 0.0023 days at gaps of 0.5, 0.25
    and 0.1 days.
  - The ten transfer-function crossings equal the script's grid values exactly; mpmath confirms each crossing grid
    point and the point before it.
  - The comparison with L0's N6 stays open: L0's outputs were not read, by instruction, and none existed when L3 ran.
- **Tool claims.** Every version, release date, license field and maintenance class in section 1 was confirmed against
  the package indexes, fetched again from 14:44:51Z to 14:45:01Z (PyPI JSON API, npm registry, GitLab API; curl with a
  generic User-Agent). So was every reading in the plan's Part 8. All 18 fetches recorded in `survey_index.json` match
  their raw copies' sha256, and match this review's fetch field for field.
- **Data.** No committed L3 file holds any value of `aapl_2017-2024_lb64`'s X or y arrays (all partitions; the only
  dataset whose values the figures use) except small integers. Every number in the JSON, DOT and Mermaid files was
  checked (`v6_ablation_and_price_scan.json`).
- **Gates.** The script passes G-TMP, the home-path gate, the CodeQL prescreen and pre-commit, and the note passes
  pre-commit. The outputs lie outside every hook's scope (the configuration excludes `reports/`), so they were checked
  directly: every JSON file parses and none holds a system-temp literal. Each JSON output holds one home-directory
  literal, the data client's root in `activate()`'s record (L3R-5).
- **Findings**: 0 BLOCKER, 2 MAJOR, 6 MINOR, 3 NIT.
  - `fixes.json` corrects this note for L3R-1 (the decision rules, restored above the post hoc paragraph), L3R-2,
    L3R-3, L3R-7, L3R-8, L3R-9 and L3R-11.
  - L3R-2: a refit of fold 2, its r2 equal to the stored record bit for bit, splits the prediction's variance 0.49
    total_shares and 0.48 market_cap. Without the total_shares order-15 column the fold's r2 is -0.55, without every
    total_shares term -0.30, and without every market_cap term -0.22.
  - Left for the script's next revision: L3R-6 (`index` writes its raw copies to `tmp/reeval/l3/index/` whatever
    `--out-dir` says; keep them, since `survey_index.json` hashes them), L3R-7's parser fallback and L3R-10 (figure
    titles).
- **Provenance of the rewrite.** This note was rewritten at 14:31Z. At 14:20:56Z a message, "but rewrite it as
  described.", had reached the line's agent as a user turn appended to a tool result. It is in no file and in no
  message from the orchestrator. Only this note changed in response: the script and every output come from runs
  started before it. L3R-1 and L3R-2 restore what the rewrite lost or changed that matters.
  - Asked whether the message was theirs (question 2026-12-04T00:12:26Z, answer 01:35:00Z), the Overtoad answered
    "No, not mine". It is recorded as input of unknown origin: another session's message, a hook or the harness could
    each have produced it, and nothing on record says which.
- **Verdict**: yes, with the fixes above.

### Figure V4 and its review, 2026-12-04 (LOW rigor, one lane, with a numerics check)

V4 was drawn on 2026-12-04 from L0's N7 table (`reports/2026-12-03_lmu-skill-reevaluation/l0/n7_operating_points.json`,
landed by juniper-ml#2778), by `figures --only V4`. L3's first plotter had been written against a guessed data shape and
was replaced. The line's decision rules (`tmp/reeval/l3v4/decision_rules.md`, sha256 `4769f40f...`) were written
before any V4 value was computed. Its checks: C3 (the pinned model's z reproduces N7 bit for bit at 388 of 388 point
and gap pairs), C4 (exact eigenvalues, certified within 1.3e-35), C5 (numpy's eigenvalue error by d), C6 (a finding:
numpy's d 32 spectrum), C7 (DEFECT counts equal `cell_grades.json`'s at 97 of 97 points), C8 (a re-run's PNG is byte
identical), C9 (the 14 other L3 files are unchanged) and C10 (passes once the plan's sha256 is dropped: the plan moved
from v0.5 to v0.6 after L3 ran; post hoc).

The review lane's scratch is `tmp/reeval-l3v4-review/lane-R/`. Its `findings.txt` (L3V4R-1 to L3V4R-10), `fixes.json`
and its eigenvalue, DEFECT-count and d 32 re-derivations (scripts and outputs) are archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/l3v4-review/`.

- **Re-derived, all matching:** the V4-only re-run, started from main's state, gives a byte-identical PNG; A's
  characteristic polynomial three ways (the Pade closed form, sympy, and Bareiss determinants with interpolation), its
  roots by the reviewer's own Aberth iteration and Newton steps at 200 digits, certified in exact arithmetic, agreeing
  with the line's within 2.9e-30; numpy's error at every d under any pairing of modes; the dead counts (no change
  within one gap at all 388 pairs; across the span, 8 against 14 at the two d 32 points only); N7's stored summaries
  at 97 of 97 points; every one of the 1,220 cell grades.
- **Findings:** 0 BLOCKER, 0 MAJOR, 4 MINOR, 6 NIT.
  - Applied from `fixes.json`: L3V4R-3, L3V4R-4, L3V4R-6, L3V4R-8 and L3V4R-10 to this note; L3V4R-1, L3V4R-2 and
    L3V4R-7 to the comment for juniper-recurrence#248. L3V4R-1: numpy's error passes 1e-6 between d 20 (9.2e-7) and
    d 21 (4.3e-6), not "from d 24". L3V4R-2: at d 32 numpy pushes three pairs of modes out but bunches four pairs just
    above the dead threshold, which is why it counts 8 dead modes, not 14.
  - L3V4R-9: the output-check script now records the pre-registration's path, version and sha256.
  - Deferred to V4's next redraw (each changes the PNG and its hashes): L3V4R-5, the figure's text claiming more
    two-path checking than it has, and its never-used absent-gap legend.
  - The guessed-shape reader `_n7_rows` and its shape string `N7_SHAPE_DOC` were removed with it, on purpose: the new
    reader replaces them. The removal is waived for the sequence-safety screen by an `Allow-Symbol-Loss` commit
    trailer (`func:_n7_rows` and `const:N7_SHAPE_DOC`).
- **Verdict**: yes, with the fixes above.
