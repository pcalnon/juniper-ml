"""Write fixes.json and check that every `old` is an exact substring of its file as it stands, unique in it, and that no
two fixes to one file overlap (round-2 lane a)."""

import json
import os

from vlib import NOTE, OUT, WT

README = os.path.join(WT, "reports", "2026-12-01_lmu-equities-skill-study", "README.md")
S04 = os.path.join(WT, "reports", "2026-12-01_lmu-equities-skill-study", "validation", "validation-laneB", "s04_capacity_and_power.py")
HLOAD = os.path.join(WT, "reports", "2026-12-01_lmu-equities-skill-study", "validation", "validation-laneC", "hload.py")
N = "notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md"
R = "reports/2026-12-01_lmu-equities-skill-study/README.md"

fixes = [
    # ---------------------------------------------------------------- MAJOR 1: rawvol "level, not ranking"
    ("R2-01a", N,
     "- On the confirmation sets it has R2 > 0 on 8 of 8 and skill on 5 of 8. Its pooled IC there is negative on all 8\n  (-0.209 to -0.003) and its mean cv_r2 is -0.071, so it gets each dataset's volatility level right, not the ranking\n  of days.",
     "- On the confirmation sets it has R2 > 0 on 8 of 8 and skill on 5 of 8. Its pooled IC there is negative on all 8\n  (-0.209 to -0.003), but that is the between-fold artefact of C.2: the train-mean predictor's own pooled IC on the\n  same datasets is lower still (-0.220 to -0.056). Within folds the row ranks days the right way: its IC is positive\n  in 36 of 40 confirmation folds (dataset means +0.041 to +0.134; on D, 52 of 60 folds). Its mean cv_r2 (-0.071) is\n  above the train-mean predictor's (-0.075). Its R2 is small (+0.0003 to +0.0101), below a memoryless own-ticker\n  mean's on the C3 pools (+0.028 to +0.063)."),
    ("R2-01b", N,
     "RFF at ridge 1,000 already gets the level of volatility from raw inputs, but ranks days wrongly out of sample (pooled IC < 0 on 8 of 8 confirmation sets), where the scale-free row's IC is +0.43 (F.1, G.2)",
     "RFF at ridge 1,000 on raw inputs has only small skill out of sample (R2 at most +0.010; within-fold IC about +0.07, against +0.28 to +0.36 for the scale-free row) (F.1, G.2)"),
    ("R2-01c", N,
     "on raw inputs RFF at ridge 1,000 gets the level right but not the ranking (F.1, post-hoc)",
     "on raw inputs RFF at ridge 1,000 has small skill and ranks days the right way within folds (F.1, post-hoc)"),
    # ---------------------------------------------------------------- MAJOR 2: H3 verdict and D's H3 row
    ("R2-02a", N,
     "**Supported for the improvement, contradicted for \"most on the pools\".** At linear/1000 the gain is largest on AAPL (+0.234 against +0.071 and +0.037). On returns it is a variance reduction, never skill. On volatility under linear/gcv it is the difference between no skill and skill",
     "**Mixed; contradicted for \"most on the pools\".** `returns_min`, `ret_range` and `window_z` beat raw at linear/1000 and rff/1.0 (at linear/1000 `returns_min` gains +0.234 on AAPL against +0.071 and +0.037 on the pools). `logrel`, one of the two inputs H3 names, is worse than raw at linear/1000 on all three universes (D mean -0.372 against -0.128) and catastrophic under linear/gcv; `returns`, the other, makes both pools worse at rff/1.0. On returns no input reaches skill. On volatility under linear/gcv the return-based inputs (`returns`, `ret_range`, `absret`, `absret_range`) take skill from 1 of 12 D datasets to 9 to 12"),
    ("R2-02b", N,
     "| Per-window scale-free inputs (H3) | large variance reduction at a fixed readout, never skill | linear/1000: raw -0.1283, `window_z` -0.0504, `returns` -0.0634, `ret_range` -0.0212, `returns_min` (log returns alone) -0.0141; rff/1.0: raw -0.0948, `returns_min` -0.0556 |",
     "| Per-window scale-free inputs (H3) | large variance reduction at a fixed readout, never skill; `logrel` is the exception, worse than raw at linear/1000 | linear/1000: raw -0.1283, `window_z` -0.0504, `returns` -0.0634, `ret_range` -0.0212, `returns_min` (log returns alone) -0.0141, `logrel` -0.3717; rff/1.0: raw -0.0948, `returns_min` -0.0556 |"),
    # ---------------------------------------------------------------- MINOR: lag 4 on the held-out partitions
    ("R2-03a", N,
     "That holds at\n  the harness's Newey-West lag of 7. At lag 15",
     "That holds at\n  the harness's Newey-West lag (7 on the cross-validation pools, 4 on the 176-date held-out partitions). At lag 15"),
    ("R2-03b", N,
     "**Supported at the harness's Newey-West lag 7** (12 of 12 D, 8 of 8 C, 9 of 12 held-out)",
     "**Supported at the harness's Newey-West lag** (lag 7: 12 of 12 D, 8 of 8 C; lag 4: 9 of 12 held-out)"),
    # ---------------------------------------------------------------- MINOR: alignment on volatility (window_z dm_t, raw collapse)
    ("R2-04a", N,
     "+0.010 to +0.030 cv_r2 for four scale-free inputs, but lower `dm_t`, and blow-ups for `returns` / `logrel` under linear/gcv (F.2)",
     "+0.010 to +0.030 cv_r2 for four scale-free inputs, but lower `dm_t` for three of them (`window_z`'s rises), and blow-ups for raw, `returns` and `logrel` under linear/gcv (F.2)"),
    ("R2-04b", N,
     "On volatility the alignment changes cv_r2 and R2 measurably, and `dm_t` the other way",
     "On volatility it raises cv_r2 and R2 for four scale-free inputs and lowers `dm_t` for three of them (`window_z`'s rises), and it sinks raw, `returns` and `logrel` under linear/gcv"),
    ("R2-04c", N,
     "  - Under linear/gcv it blows up `returns` (-0.083 -> -181,659) and `logrel` (-1.51 -> -1,002), the same failure\n    as on the return target (Part D).",
     "  - Under linear/gcv it blows up `returns` (-0.083 -> -181,659) and `logrel` (-1.51 -> -1,002), and sinks the raw\n    inputs (-0.934 -> -11.70), the same failure as on the return target (Part D)."),
    ("R2-04d", N,
     "    of 12 for `absret_range`, which then misses `dm_t` > 2 on one dataset.",
     "    of 12 for `absret_range`, which then misses `dm_t` > 2 on one dataset; for `window_z` it raises `dm_t` (+0.05 ->\n    +0.67, lower on 4 of 12)."),
    # ---------------------------------------------------------------- MINOR: R3 "returns: no effect"
    ("R2-05", N,
     "and under linear/gcv it blows up `returns` and `logrel` (F.2); returns: no effect (D)",
     "and under linear/gcv it blows up raw, `returns` and `logrel` (F.2); returns: nothing that helps, and under linear/gcv the worst S2 rows after the several-window ones (-295,856 raw; D)"),
    # ---------------------------------------------------------------- MINOR: F.1 raw-row attribution
    ("R2-06", N,
     "(linear/gcv) has IC +0.18 but a negative R2, driven by the C.3 blow-up on megacap5 (R2 against the train mean -2.20\nand -2.56; sector5 +0.05 to +0.18; K26).",
     "(linear/gcv) has IC +0.18 but a negative R2 on all eight AAPL and megacap5 datasets (R2 against the train mean -0.13\nto -2.56, the worst -2.20 and -2.56 on megacap5; sector5 +0.05 to +0.18; K26); without megacap5's two worst the mean\nis still -0.21, and what drives these failures was not measured."),
    # ---------------------------------------------------------------- MINOR: I.2 theta and universe cells
    ("R2-07", N,
     "the data-driven default (44 at look-back 32, 91 at 64) is at or past its end (F.2)",
     "the data-driven default is inside it at look-back 32 (44) and past it at look-back 64 (91) (F.2)"),
    ("R2-08", N,
     "five-ticker pools score higher, mostly a cross-sectional level effect: a per-ticker mean alone passes A.6 on every D pool;",
     "five-ticker pools score higher by cv_r2, mostly because cv_r2's eval-mean reference ignores the tickers' levels and partly through a cross-sectional level effect (a per-ticker mean alone passes A.6 on every D pool);"),
    # ---------------------------------------------------------------- MINOR: B.5 versions and recomputations
    ("R2-09a", N,
     "Nine harness versions wrote the evidence (`validation/corrections_check_round1.txt`, K18):",
     "Ten harness versions wrote the evidence: the nine in the table below (`validation/corrections_check_round1.txt`, K18)\nand the committed one, which wrote `validation/parity_confirmation_service_threads.jsonl` (lane D's\n`validation/validation-laneD/parity_native_all.jsonl` carries `3de20adb`):"),
    ("R2-09b", N,
     "The committed harness is a tenth version, `28b8f6a3`.",
     "The committed harness, the tenth version, is `28b8f6a3`."),
    ("R2-10a", N,
     "changes a computation, and three recomputations confirm it:",
     "changes a computation; two recomputations confirm it, and a third shows that the versions before the fixes agree:"),
    ("R2-10b", N,
     "- **90 tasks** (lane D): every block of all six sweep versions, re-run from the archived NPZs. Equal except\n  wall-clock.",
     "- **90 tasks** (lane D): every block of all six sweep versions, re-run from the archived NPZs. Equal except\n  wall-clock. This ran with `3de20adb`, before round 1's fixes, so it shows no drift across the six versions but does\n  not test the fixes; its outputs stayed in lane D's scratch directory and are not in the evidence."),
    # ---------------------------------------------------------------- MINOR: archived lane scripts that cannot run where they are
    ("R2-11a", os.path.relpath(S04, WT),
     'ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))',
     'ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))  # archived at reports/<study>/validation/validation-laneB/'),
    ("R2-11b", os.path.relpath(HLOAD, WT),
     'ROOT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver"',
     'ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))'),
    # ---------------------------------------------------------------- MINOR: J.1 "changed no number"
    ("R2-12", N,
     "No finding was rejected. Round 1 changed no number in the first version's tables; it changed what the text claimed\nabout them, added measurements, and fixed code and evidence.",
     "No finding was rejected. Round 1 changed no measured value in the first version's tables except where it added\nevidence (B.1's fast-path row now counts grid `g00e`'s 28 records: 67 of 67, median speed-up 10.7x); it changed what\nthe text claimed about them, added measurements, and fixed code and evidence."),
    # ---------------------------------------------------------------- MINOR: round 2 claimed before it exists
    ("R2-13a", N,
     "**Status**: complete; revised 2026-12-02 after two rounds of adversarial validation. Part J records both rounds:",
     "**Status**: complete; revised 2026-12-02 after round 1 of adversarial validation (round 2 in progress). Part J records each round:"),
    ("R2-13b", R,
     "Two rounds of adversarial validation checked it (note Part J).",
     "Adversarial validation checked it (note Part J; round 2 in progress)."),
    ("R2-13c", R,
     "round-1 corrections; round 2 executed them from a clean extraction of the archive.",
     "round-1 corrections."),
    # ---------------------------------------------------------------- MINOR: power inference
    ("R2-14", N,
     "(F.1). These are upper bounds for a fitted model. The null on returns excludes effects above roughly those sizes;\n  about smaller ones it says nothing.",
     "(F.1). A fitted model needs a larger effect than the oracle for the same power, by a margin not measured (I.3\n  item 2): the null says nothing about effects below those sizes and excludes larger ones only from some unmeasured\n  size above them. The shrunk-oracle figures (0.006; 0.0013) are the binding ones, since a fitted model may shrink too."),
    # ---------------------------------------------------------------- MINOR: reversal out of sample within folds
    ("R2-15", N,
     "The sign holds out of sample; the effect is too weak to beat the train mean.",
     "By pooled IC the sign holds out of sample. Within folds, the test used on D above, it is weaker there: negative in\n28 of 40 confirmation folds for `ret_range` (mean -0.026) and in only 19 of 40 for `returns_min` (mean -0.018). Either\nway the effect is too weak to beat the train mean."),
    # ---------------------------------------------------------------- MINOR: the bandwidth knob is a prototype
    ("R2-16a", N,
     "## Part C -- S1: the knobs the service exposes (99 grid points, 95 distinct configurations, x 12 development datasets)",
     "## Part C -- S1: the knobs the service exposes, plus the RFF bandwidth multiple (99 grid points, 95 distinct configurations, 81 service-supported, x 12 development datasets)"),
    ("R2-16b", N,
     "- **RFF bandwidth (a multiple of the median heuristic) at ridge 1.0: smoother is better, up to a point.**",
     "- **RFF bandwidth (a multiple of the median heuristic; the harness prototype `gamma_scale`, which the service cannot\n  run) at ridge 1.0: smoother is better, up to a point.**"),
    # ---------------------------------------------------------------- MINOR: E.2 generalisation
    ("R2-17", N,
     "and the input fix of Parts D and F: on scale-free\ninputs the linear readout is sane even at ridge 0 (Part F: +0.0555 on the volatility target).",
     "and the input fix of Parts D and F: on `absret_range`\ninputs with `current` alignment the linear readout is sane even at ridge 0 (Part F: +0.0555 on the volatility target),\nthough scale-free inputs do not make linear/gcv safe in general (`logrel` -31,642; `returns` with `current` -208,059; D)."),
    # ---------------------------------------------------------------- MINOR: D's "These"
    ("R2-18", N,
     "linear/gcv: -295,856 raw, -208,059 `returns`, -113,106 `logrel`, -1,792 `window_z`. These are not the C.3\nconstant-column failures, as the first version of this note claimed (K9):",
     "linear/gcv: -295,856 raw, -208,059 `returns`, -113,106 `logrel`, -1,792 `window_z`; `logrel` with `previous`\n(-31,642) ranks between the last two. The guards do act on the several-window rows: on the one set run with them\n([0.1, 0.33, 1.0]) `const_guard` + `null_abstain` take -6.07e12 to -3,930, and the clamp too to -63.5. The `current`\nrows are not the C.3 constant-column failures, as the first version of this note claimed (K9):"),
    # ---------------------------------------------------------------- NITs
    ("R2-19", N,
     "and do not move\n  any of the four AAPL datasets' values;",
     "and move none\n  of the four AAPL datasets' values by more than 2e-4 of itself;"),
    ("R2-21", N,
     "| Fewer raw inputs (`feature_subset`) | the fewer the better |",
     "| Fewer raw inputs (`feature_subset`) | the fewer the better under linear/gcv; flat at rff/1000 (-0.0041 to -0.0040) |"),
    ("R2-22", N,
     "RFF rises from -9.8 (ridge 0.01) to -0.59 (1e5).",
     "RFF rises from -9.8 (ridge 0.01; -9.84 at 0.1) to -0.59 (1e5)."),
    ("R2-23", N,
     "and `dm_t` falls steadily from +3.86 at d 1 to +2.67 at d 32.",
     "and `dm_t` falls from +3.86 at d 1 to +2.67 at d 32, with one uptick (d 8 +3.06, d 12 +3.09)."),
    ("R2-24", N,
     "the train-mean predictor itself scores pooled\n  IC -0.028 to +0.019 on the return target (K12).",
     "the train-mean predictor itself scores pooled\n  IC -0.021 to +0.017 on the return target on D (-0.028 to +0.019 with the confirmation sets; K12)."),
    ("R2-25a", N,
     "window ends 2015-04-06 to 2021-12-29, the same\n    as D's 2015-2022 datasets.",
     "window ends 2015-02-18 (look-back 32) or\n    2015-04-06 (look-back 64) to 2021-12-29, the same as D's 2015-2022 datasets."),
    ("R2-25b", N,
     "(train | val, window ends 2019-02-15 to 2025-04-16)",
     "(train | val, window ends 2019-02-15 at look-back 32 or 2019-04-03 at look-back 64, to 2025-04-16)"),
    ("R2-26", N,
     "whose test partition is 176 trading days, and narrowly",
     "a single ticker's 176 rows (every held-out partition spans the same 176 dates; a pool's holds 880 rows), and narrowly"),
    ("R2-27", N,
     "Every difference seen vanishes when the harness uses the BLAS thread count the service used:",
     "Every difference re-checked vanishes when the harness uses the BLAS thread count the service used (C3's `c001`,\n2.2e-16 apart at 1 thread, could not be re-read):"),
    ("R2-28", N,
     "(The memory knobs were swept on returns only at ridge 1.0; a sweep at a sane ridge is the one\n   untried corner,",
     "(`d` and theta were swept on returns only at RFF ridge 1.0 and under linear/gcv; several windows also at\n   rff/1000, flat at -0.0039 to -0.0040 (D). A `d` / theta sweep at a sane ridge is the one\n   untried corner,"),
    ("R2-29", N,
     "never beats the train mean (D)",
     "never shows skill (D)"),
    ("R2-30", N,
     "On a pool, a memoryless own-ticker mean already passes\n   A.6 on volatility (F.2).",
     "On most pools (13 of 16: every D pool, all four C3 datasets and one C2\n   dataset), a memoryless own-ticker mean already passes A.6 on volatility (F.2)."),
    ("R2-31", N,
     "**Lane B -- conclusions and statistics** (1 BLOCKER, 4 MAJOR):",
     "**Lane B -- conclusions and statistics** (1 BLOCKER, 4 MAJOR, 4 MINOR, 1 NIT):"),
    ("R2-32", N,
     "the same content as the 2026-10-03 mint recorded in\n`notes/JUNIPER_2026-10-05_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-CONSENSUS-VALIDATION.md` (item 1).",
     "the same checksum prefix as the 2026-10-03 Scenario A mint recorded in\n`notes/JUNIPER_2026-10-05_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-CONSENSUS-VALIDATION.md` (section 4.1, item 1, which\nalso records a second, different 2026-10-03 mint under the same id, `037baab7...`)."),
    ("R2-33", N,
     "Suite L1\n  (staggered launches) shared no port between runs alive at the same time, over 33 launch seconds; nor did C0 (8)\n  or the sequential C1 rerun.",
     "Suite L1\n  (36 launches over 33 seconds, one second holding four) shared no port between runs alive at the same time; nor did\n  C0 (9 launches over 8 seconds) or the sequential C1 rerun. In each, a port is reused only in the very second its\n  previous holder was torn down, which second-resolution timestamps cannot order."),
    ("R2-35", N,
     "suite C0 minted them with crossval and predict off (it did run `/v1/train`, an\nin-sample fit).",
     "suite C0 minted them with crossval and predict off (it did run `/v1/train`, an\nin-sample fit; its one cross-validated cell, `c000`, re-measured the development dataset AAPL 2015-2022 at look-back 64)."),
]

out = []
texts = {}
ok = True
spans = {}
for fid, f, old, new in fixes:
    path = os.path.join(WT, f)
    if f not in texts:
        texts[f] = open(path).read()
    t = texts[f]
    n = t.count(old)
    if n != 1:
        ok = False
        print(f"{fid}: old occurs {n} times in {f}")
    else:
        i = t.index(old)
        spans.setdefault(f, []).append((i, i + len(old), fid))
    out.append({"id": fid, "file": f, "old": old, "new": new})
for f, ss in spans.items():
    ss.sort()
    for (a0, a1, ida), (b0, b1, idb) in zip(ss, ss[1:]):
        if b0 < a1:
            ok = False
            print(f"overlap in {f}: {ida} and {idb}")
with open(os.path.join(OUT, "fixes.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print(f"{len(out)} fixes written; every old unique and non-overlapping: {ok}")
