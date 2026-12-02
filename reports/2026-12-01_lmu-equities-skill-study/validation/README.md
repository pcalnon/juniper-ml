# Adversarial validation of the LMU x equities study

The note's Part J (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`) records both rounds: every
finding, the verdict on it and what changed. This directory holds their evidence.

| Path | What it is |
|---|---|
| `round1_lane{A_numbers,B_conclusions,C_code,D_reproducibility}.md` | round 1's four reports, on the first version |
| `validation-lane{A,B,C,D}/` | round 1's lane scripts and outputs, as they ran |
| `round2_lane{A_numbers,B_code,C_reproducibility}.txt` | round 2's three reports, on the corrected version (the validators' `findings.txt`) |
| `validation-r2-{a,b,c}/` | round 2's lane scripts, fixtures' scripts, outputs and proposed `fixes.json` (text files under 100 KB; the archive extractions and data copies were left out) |
| `corrections_check_round1.txt` | the output of `util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py`, sections K1 to K27 |
| `dm_lags.jsonl` | Newey-West lag sensitivity of `dm_t` (grids `g09_dm_lags_{dev,confirm}.json`) |
| `parity_confirmation_service_threads.jsonl` | C3 at 2 BLAS threads and the C1 rerun at native threads, with the harness then committed (`28b8f6a3`) |
| `recompute_141_after_round1_fixes.txt`, `recompute_141_harness_28b8f6a3.txt`, `recompute_141_final_harness.txt` | lane C's stratified 141-record recompute, three times: right after round 1's fixes (its version was not recorded), with `28b8f6a3`, and with the final harness |
| `rerun_late_evidence.txt` | the late evidence (g10, the own-ticker nulls, `dm_lags.jsonl`) re-run with the final harness |
| `final_harness_checks.txt` | the final harness's re-verification (note B.5) |

## Running the archived lane scripts

The lane scripts are kept exactly as they ran; none was edited after its round. They assume the layout they ran in:

- **Lane B (round 1)**: `validation-laneB/*.py` compute `ROOT` as two directories above their own. Copy them to
  `<checkout>/tmp/validation-laneB/` and run them from there (round 1's corrections and round 2 did so, with identical
  output).
- **Lanes A, C and D (round 1)**: several scripts name the worktree the round ran in,
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver`. Copy them to a scratch
  directory and replace that path with your checkout's (`sed -i 's#<that path>#<your checkout>#'`); round 2 ran
  `validation-laneC/t02_fastpath.py`, `t03_proto_identity.py`, `t07_recompute_sample.py` and `t13_panel_guards.py` that
  way, with the results the note quotes.
- **Round 2**: `validation-r2-{a,b,c}/` scripts expect to sit in `<checkout>/tmp/validation-r2-{a,b,c}/`.
- Most scripts read the NPZs through the registries' absolute paths: on another host, rehome them first (the study
  README, section "Rehome").
