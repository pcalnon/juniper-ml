# Round 1, lane A (numbers) -- the validator's final report, verbatim in substance

Agent: general-purpose, run 2026-12-02 from session 75283d98; scripts and outputs in `validation-laneA/` (copied
from the worktree's `tmp/validation-laneA/`). Reviewed note: sha256 `9ebffc60...df760164`.

No BLOCKER: every headline number re-derives from the raw records. 5 MAJOR, 10 MINOR, 5 NIT.

## MAJOR
1. E.1 and H.2 ("makes theta 42 to 365 far worse"): against S1's service rows the clamp IMPROVES theta 42
   (-106,776 -> -18,290), 63 (-1.387 -> -0.101) and 91 (-0.323 -> -0.098); it is worse only from theta 126
   (-0.37 -> -15.4). Fix: "theta 126 to 365 far worse; theta 42 to 91 improve".
2. F.2 ("current beats previous for every scale-free input"), R3, I.2 ("+0.010 to +0.025"): in g03 vol-features
   `returns` goes -0.0831 -> -181,659 and `logrel` -1.513 -> -1,001.9 (A.5 and D call both scale-free). Among
   ret_range, absret, absret_range and window_z the gain is +0.010 to +0.030 (window_z +0.0299).
3. D ("produced the worst numbers of S2"): multitheta-linear-gcv rows score -1.03e12 to -6.07e12 and logrel +
   current -113,106, worse than the listed -1,792; D's table row for theta_multipliers ("none at a sane readout")
   omits them.
4. D ("moves which training folds see a constant feature ... Part E shows these are the defect") and D's logrel row
   ("turns slow columns into constants"): in g04, const_guard + null_abstain leave current at -295,856, returns +
   current at -208,059, logrel at -31,642.1; per dataset the AAPL blow-ups do not move; with the clamp (g05) still
   -58,719 / -49,737 / -17,919. They are not constant-column failures.
5. E.1 ("std/magnitude 0.1 to 0.2 for orders 1 to 15 ... the probe printed both ratios"): no probe JSON holds such
   a ratio and no committed script computes one. Archive the printout or drop the numbers.

## MINOR
6. Counts: S1's "99 configurations" / "0 of 1,188 cells" are grid points; 95 distinct configurations, 1,140
   distinct cells. Of the 302 ranked configurations only 241 distinct result vectors exist: 61 reproduce another
   bit-for-bit (guards that never trigger, const_guard + null_abstain = null_abstain alone, gamma_scale 1.0,
   theta_multipliers [1.0]). "Best-of-302" overstates the independent tries.
7. C.1 ("predictions are positive everywhere"): hit rate equals the train mean's exactly only for rff 3e4 and 1e5;
   rff 1e4 differs on 2 datasets, linear 1e6 on 5.
8. C.2 bandwidth "monotone": -0.114 at 2 -> -0.110 at 4.
9. C.2 dm_t: the linear curve starts at -4.51 and dips to -5.55 at ridge 100; only RFF starts near -10. Per dataset,
   dm_t reaches +1.60 and pooled R2 vs train mean > 0 in 18 S1 cells; "never" holds for the 12-dataset means only.
10. C.2 fold sizes: the largest single-ticker training fold is 1,263 (1,265 is a pooled eval count); five-ticker
    folds 945 to 6,315; the width peaks (128; 256-512) sit below each universe's smallest fold (189; 945).
11. E.2 ("best combination const_guard + null_abstain"): clamp + const_guard + null_abstain beats it on 14 of 20
    rows (theta axis -0.054 to -18,289; d axis -0.036 to -40.65).
12. B.1 ("only differences ever seen ... 1e-15"): G.3 shows 6.9e-13.
13. B.1 / H.1 ("every prototype switch", "each proven identical"): fast_check never exercised feature_subset or the
    window_z, returns_min, ret_range, absret, absret_range inputs; the guards only in 15 records on one dataset.
14. G.3: all 12 first-run cells got data port 8110; cells a second apart also collided (c010/c011 on 8260);
    teardowns at 01:36:08-09, 01:36:27, 01:36:44-45 and 01:37:03-04, 17 to 19 s after launch.
15. G.1 ("no prototype ranks above it"): no prototype ran with rff ridge > 1000 or linear ridge > 1e4.

## NIT
G.1's gap is in the sixth decimal (-0.0036068 vs -0.0036010); I.1 "within 0.00003" (minimum -0.000034); D's
"9 price-like columns" include volume and two day counts; F.2's theta sweep, benchmark and "best LMU row" are at d 8;
G.1 "not scored by any model": C0 ran /v1/train (in-sample).

## Re-derived and correct
Counts (1,152 / 1,140 / 12 duplicates bit-identical; 1,104 / 912 / 192; 696; 40; 48); no positive cv_r2 / no
dm_t > 2 / no skill cell in any return-target record; selection 302 / 81 / 20 controls, winner -0.0036068, both
sha256s; B.4; every C.1 and E.1 cell; C.2 trends (L1 checked against archived crossval responses); C.3 probe
figures; D rows and IC ranges; F.1, F.2 incl. per-universe; G.2 and G.4 tables (9 of 12, exceptions); B.1 parity
(36 within 5.33e-15, 5 exact; 4/4 native; 36/36 L1; 4/4 held-out; 24/24 fast-check at 12.95x); S1 baseline vs L1
service diagnostics 12/12 within 4.2e-15; B.2 ids/checksums and 3.33e-15; G.3/G.3a comparisons, 10 of 12 failures,
no shared ports in L1 (33 groups) or C0 (8).
