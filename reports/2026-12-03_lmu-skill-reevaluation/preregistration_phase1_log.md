# Phase-1 pre-registration -- ratification and deviation log

The log of `preregistration_phase1.md` (its PR-0.3, PR-0.4, PR-0.5 and Part 10), kept outside the hashed file so that a
ratification or a deviation recorded here does not change the bytes every LD, L0 and L1 script checks. One row per
entry: UTC, version, change, and the results read before it.

| UTC | Version | Change | Results read before it |
| --- | --- | --- | --- |
| 2026-12-03 (push) | v1.0 | Pushed as a signed commit after review round 1 (lanes PS, PF, PT) and the second look (lanes S2, F2); sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (`preregistration_phase1.sha256`). PR-1.3's Q6 table is PROPOSED and awaits the Overtoad's ratification (PR-0.4). | No LD, L0 or L1 result. Disclosed: (a) round 1's lane PT read the study archive's `close` and `adj_close` returns, and LD3's 1e-5 dividend threshold was set from that reading (LD3 states it); (b) the orchestrator read line L3's figure V6 diagnostic (one linear/gcv cell's fold 2: r2 -0.81, a `total_shares` column at \|z\| up to 158) before the push, changed no rule in response, and L3's review later found that attribution unsupported (L3R-2). |
