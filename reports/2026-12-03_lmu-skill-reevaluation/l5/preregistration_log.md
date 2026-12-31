# Line L5's pre-registration -- ratification and deviation log

The log of `preregistration.md` beside it (its L5-0.3 (c) and L5-0.4), kept outside the hashed file so that a deviation or a new
version recorded here does not change the bytes every L5 script checks. One row per entry: UTC, version, the change or
deviation, and the results read before it. `SHA256SUMS` beside it lists every other file of the push here and not this
log, whose first row records that file's sha256. Paths that begin with `validation/` are under
`reports/2026-12-03_lmu-skill-reevaluation/`. This log holds no value of line L5's results.

| UTC | Version | Change or deviation | Results read before it |
| --- | --- | --- | --- |
| 2026-12-31 (push) | v1.0 | **v1.0 pushed** as a signed commit, before any run of line L5. sha256 of `preregistration.md`: `403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97` (`preregistration.sha256`). sha256 of `SHA256SUMS`, which lists the other files the push installs here: `3747ad5c2d39fdd76ea401b33c39cacb5b252f25cce4f6a891e0d7f4e6717d45`. Pull request: to be filled in here after the merge. Merge time: to be filled in here after the merge. No deviation is logged with this row. What v1.0 carries: note 1. | No run of line L5 exists: no T1.2 floor, no share, no verdict. The values of record that Part 2 prints had been read, and the results on main of the study and of lines LD and L0 to L4. Which rulings were made after which: note 2. |

## Notes to the rows

1. **What v1.0 carries.** v0.5 with the second look's fixes, the text of ruling L5R-Q6 (recorded 2026-12-31T10:49:48Z) and the
   push-state edits, made by session 16 on 2026-12-31. It follows review round 1 on v0.4 (six lanes, 66 findings:
   `validation/l5_prereg_round1_record.md`) and the second look on v0.5 (two lanes, 20 findings, and a check of both:
   `validation/l5_prereg_round2_record.md`). The Phase-1 file, `preregistration_phase1.md`, stays at v1.5 and governs. The plan's
   v0.12 records this push (its Part 14.11).
   On ruling L5R-Q6: candidate A, the recommended one. E3's presence controls the number of its tests by one Holm family over the units of its supported branch, per target kind and horizon, the unadjusted verdict beside it. It can move that verdict from SUPPORTED toward INCONCLUSIVE only.
2. **What had been read before the push.** The study's published results; the results of lines LD, L0, L1, L2, L3 and L4 on main
   (line L4's comparison C5 has not run); and the values of record, which a separate values lane computed before the review.
   - Made after a result of the values lane's first run, which failed and is not of record, was read: rulings L5V-Q15 to L5V-Q18.
   - Made after the values of record were printed: rulings L5V-Q19, L5R-Q1, L5R-Q3 and L5R-Q6.
   - These eight are labeled post hoc (PR-0.5; the file's L5-12.3 (l)). Ruling L5R-Q2 was also made after the printing and is not
     post hoc, since no T1.2 result existed.
   - The review's own simulations are synthetic and use no L5 data.
