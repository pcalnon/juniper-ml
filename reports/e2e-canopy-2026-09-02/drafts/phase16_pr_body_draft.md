## Summary

**Phase 16 of the canopy E2E ledger** (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`) and the Linux host's Lane A handoff that follows it, `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`.

On 2026-10-10 the Linux host's Lane A session checked canopy#731 live on its merge `25c5c887`, against its first parent `4f69524b`. It recorded the checks as a local "Phase 12" and reviewed that text through ten consensus rounds, but never pushed it. `main` then got its own Phase 12 from turing (juniper-ml#2263, 2026-10-19), followed by Phases 13–15. On 2026-10-23 the owner ruled that the 2026-10-10 work be ported as **Phase 16**. turing's session records items 34 and 20 as Phase 17.

- **F-CANOPY-055, -058 and -068 are verified on the merge, whose `src/` is canopy 0.9.0's apart from two version strings.**
  - F-055's census: APPLIES on the merge (31 of 32), NEVER-APPLIES on the parent (0 of 118).
  - F-058's census: 607 + 381 requests on the merge, none evicted; a same-morning parent control evicted 20, all by F-058's mechanism.
  - F-068: no watchdog on the merge; 7 false fires on the parent.
- **F-CANOPY-070, the pacer's disclosed cost, measured and filed.** One failed request held the merge's lane 30.1–37.1 s, where the parent retried a 500 in 1–4 s. P2 pending a live drive.
- **F-CANOPY-025's allow arm, driven where the old lane fails.** Under 2.5 s of emulated latency: ALLOW LANDS on the merge, ALLOW NEVER on the parent. Phase 12's "a demo drive cannot discriminate" is corrected.
- **New findings:**
  - **F-CANOPY-071:** the manual's fixed cadences and run-state dot colours, against the owner's freshness contract. Drift, P2.
  - **F-CANOPY-072 and -073:** model selections, read from the source. -073 overturns Phase 12's "one lost response". P2 pending drives.
- **Two Phase 1 findings no count had included:** F-CANOPY-016 is counted FIXED (canopy#658, #670), and F-CANOPY-019 as an open P1 (by the source at canopy `afed03f0`; item 37). §5.6.1 point 4's premise turns out to be false in that code as well; canopy#776 has since made an untouched Confirm after the swap re-stage the dataset shown on canopy `main`, meeting point 4's premise but dropping the staged dataset with no word of it (item 37).
- **Triage**: 86 findings, 64 fixed, 1 accepted, 2 withdrawn, 19 open: 0 P0, 5 P1, 14 P2. New items 35–37 and O18.
- **Provenance (the parent's § Context A6, O2).** A6 now lists the holders of every local-only commit the ledger cites, from Phase 6 to this phase. Phases 10 and 11's eleven freezes had been reflog-only since their branches were rebased; git's default gc would have expired their reflog entries from 2026-11-03 to 2026-11-07, and then pruned them. Two local refs on the Linux host, `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, have held them since 2026-10-25. canopy's five reflog-only commits are past the 30-day expiry and have no hold (O2).
- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor was reapable like the four legs, and its data service's venv. Since 2026-10-26 19:26:55Z, during the review's round 8, a guard pid file under the experiment root held each of the trio's listeners until its stop on 2026-10-30, and holds each leg's;
  the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run`, in the run's own environment, prints PROTECT for every Juniper server its filter matches, item 35's included, and WOULD REAP for none of them, repeated before each pass of a caller that reaps more than once, which runs one pass per invocation.
- **The legs still write under `/tmp`** (their logs), which the owner's directive of 2026-10-26 forbids, as the trio did until the owner had it stopped on 2026-10-30 (O13), its logs copied to the juniper-ml primary's `tmp/2026-10-30-trio-stop/`.
  Only a stop, or a restart under the experiment root with an existing `TMPDIR` it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters, ends that: a leg's restart, with its recorded launch settings, is owed before item 35 uses it, and a restart of the trio is the owner's (O13). Nothing that kills by pattern or by port runs while the trio or a leg is up,
  except the owner's restart of the trio, or a later stop of it, through the stack's own `--down` and `--up` on its default ports, with two pid stops (a listener `ss -ltnpH` still shows on a held port after `--down`, and one of the three old pids or cascor's two noted children still alive a minute after it),
  the recurrence port aside, the two commands reaching only the stack's four ports, the trio's and the recurrence port (`:8211` unless set otherwise), run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, set on each command and never exported, never the legs',
  `--up` only once the trio's ports are free; its stop of 2026-10-30 was made so (O13).
- **Consensus**: _ROUNDS_.

## Files

- `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`:
  - Phase 16;
  - the F-CANOPY-016 and -019 headers;
  - a dated paragraph in F-CANOPY-025;
  - Status 2026-10-23 bullets in F-CANOPY-055, -058 and -068;
  - F-CANOPY-067's cadence;
  - a note under Phase 12's heading.
- Handoffs:
  - `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`, `HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`, `HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`, `HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`, `HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md`,
    `HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md`, `HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md`, `HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md`, `HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md`, `HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md`, `HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md`,
    `HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md`,
    `HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`, `HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md`, `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`,
    `HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md`,
    `HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md`,
    `HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md`,
    `HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md`,
    `HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md`,
    `HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md`,
    `HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md`,
    `HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md`,
    `HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md`,
    `HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md`,
    `HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md` and
    `HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md` (new; each SUPERSEDED by it);
  - the two 2026-10-10 handoffs, new here, each with a PORTED banner;
  - a RENUMBERED note, and item 9, on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`;
  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, P6, A4's Apply trigger and leg line, the Lane A traps' fixture line and `auto_merge` check, O18, O2, O13, C6's bracket, its Remaining and its later pulls, the owner batch's header, the goal statement's O1–O18 and Lane A queue, the Documents of record, A1's note on `util/ad-hoc/2026-09-23_a_n2_stack.bash`, A2's landing lines, A9's copy-first step,
    its canopy procedure's steps and its holds, C1's copy-first step, the verification block's triage comment, its trio comment and its C1 comment, the f054 row of its Dispositioned / closed items table, and in § Context A6 seven provenance rows, an amended one, a note of turing's holders, the `[VERIFIED]` tag after its table, and its `gc` note;
  - the P2 row of `HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`.
- `reports/e2e-canopy-2026-09-02/`:
  - `pacer-merged-live/`: the 2026-10-10 evidence, 38 files;
  - `phase16-port/`: the re-derivation records, among them each round's probe-archive run, and turing's 2026-10-25 freeze-check exchange;
  - the 2026-10-10 review's and Phase 16's briefs and verbatim reports, the 2026-10-10 review's PR body draft (`phase12_pr_body_draft.md`, bannered), and this PR body's draft.
- `util/ad-hoc/`:
  - the 2026-10-10 instruments and run wrappers, passes, 182 lane probes and four review tools;
  - repairs to four census instruments (item 24's push-order comparison, T-apply's clamp record, and the shim's docstring);
  - Phase 16's relocator, its G5 rewrite (146 probes: 70 of 2026-10-10, 13 of rounds 8 and 9, 2 of round 11, 1 of round 17's lane `o`, 2 of round 20's lanes `b` and `o`, 3 of round 22's lanes `b` and `o`, 2 of round 23's lane `a`, 2 of round 25's lanes `a` and `b`, 2 of round 27's lanes `a` and `b`, 1 of round 29's lane `a`, 1 of round 31's lane `a`, 8 of round 32's lane `a`, 16 of round 33's lanes `a` and `b`,
    14 of round 34's lanes `a`, `b` and `o`, 6 of round 35's lanes `a` and `b` and 3 of round 36's lanes `a` and `b`;
    the tool's 133 reversible by its `--reverse`, the thirteen by hand by their marker lines, round 34's two giving their value's line as it stood before the marker's own insertion; since round 12 it places the import it adds by `ast`, and since round 13 it refuses three shapes, and since round 14 four, that would leave a probe raising `NameError`), its probe archiver and CodeQL fixer, its round passes and round 34's, round 35's, round 36's and round 37's pre-launch passes,
    its rounds' archived probes, each round's gate script from round 25 on, archived by hand (`…_rNN_o_rNN_rebuild_and_gate.bash`, and the pre-launch passes' `…_r34_o_r34_pre_rebuild_and_gate.bash`, `…_r35_o_r35_pre_rebuild_and_gate.bash` and `…_r36_o_r36_pre_rebuild_and_gate.bash`), and the orchestrator's five gate helpers.
- `conf/tmp_path_literal_baseline.json`: this branch's files that hold a system temp-directory path, or, in a few, only a path under a placeholder root that the gate reads as one, all under `util/ad-hoc/`, listed for gate G-TMP, which `main` has had since juniper-ml#2360 merged, as the owner ruled on 2026-11-12: _BASELINE_; regenerated on this PR's head once it was up to date with `main`, in a signed commit of its own.

Landed from the Linux host through the API as GitHub-signed commits (`util/ad-hoc/2026-09-24_push_phase9_signed_groups.py`, with the ledger alone and last), then brought up to date with `main`, and then the baseline's commit. The local freeze commits stay unsigned and local.

## Requirements

None tracked for the E2E validation ledger applies.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Cm9N5hXyHe2k6sfy8Vh2fL
