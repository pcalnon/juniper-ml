# Juniper ecosystem — consolidated development plan

- **Project**: Juniper ecosystem (all repositories; the plan lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-10-04 (state re-probed 2026-10-05, 2026-10-08 and 2026-10-10; corrected 2026-10-24; P12's rows and the releases they name re-probed 2026-10-25; juniper-ml 0.11.2's publish probed 2026-10-26, `[servers]`'s patch path corrected the same day, 0.11.3's publish probed later that day, juniper-recurrence-client 0.3.1's publish probed 2026-10-27, ml#2064's close and juniper-cascor 0.13.0's gate and publish probed 2026-10-28, the cascor primary 2026-10-29, deploy's pin and the trio 2026-10-30, and the consumers' juniper-data and data-client caps, canopy#788, juniper-config-tools 0.1.1's publish, and the W0.1 simulation 2026-11-04; W0.1's run and juniper-recurrence 0.8.1's publish probed 2026-11-06; the `[recurrence]` floor, juniper-recurrence#230 and juniper-ml 0.11.4's cut probed later that day; 0.11.4's publish, and the parent `AGENTS.md` paragraph it moves, probed 2026-11-07; R-OBS-SC-2's cut, publish, second lock round and the trio's environments probed 2026-11-09; R-OBS-SC-2's follow-ups, juniper-ml 0.11.5's publish, `APD-ECO-016`, the juniper-cascor 0.14.0 and juniper-canopy 0.10.0 cuts and publishes, juniper-deploy's pins and the parent `AGENTS.md` edit probed 2026-11-15; the one-artifact publish (juniper-cascor#763 and #767, the eight PRs after them, the audit, the identity check and the two indexes' files) and the template sweep's order probed 2026-11-23; the template sweep, its port checker and the 15 ports, and the entries ml#2619 lists as done, probed 2026-11-26; the CodeQL alerts v1.15.18's landing opened, and fix pass 12, probed 2026-11-29; the first Release through a swept publisher, the R-OBS-SC-2 news of 2026-11-29 and the Overtoad's rulings of 2026-11-30, probed 2026-11-29 and 2026-11-30)
- **Version**: 1.15.20
- **Status**: Rounds 1–14 of consensus validation are reconciled, and validation has ended by the Overtoad's ruling of 2026-10-24 (no round 15). Round 14's dispositions are in `EX/round14-reconciliation.md`.
  - v1.12.1 was landed as a record of v1.12.0's text through ml#2214 (merged 2026-10-10T20:19:43Z, `7638be7f`); v1.13.0 is the re-baseline, and v1.14.0 applies round 14's corrections to it.
  - v1.13.0 takes in the drift from the 2026-10-08T22:16Z census to the final census of 2026-10-10T21:30Z (Snapshot). v1.14.0 takes in none after it, and is stale (Snapshot).
  - Round 14, a narrow round on round 13's corrections and the drift, ran on 2026-10-10. It found one MAJOR that is not a pin (R14A-01, applied), seven MAJOR pins (R14B-01..07, listed limits) and 18 MINORs and NITs, all applied (Validation record). It **sampled** v1.13.0's changes (80 items and 52 cases) rather than reading each one, so a row outside that sample is unverified unless its own citation says otherwise.
  - The Overtoad's four rulings of 2026-10-10 are applied:
    1. Fix-forward releases are owed for R-OBS-SC (P3-07, then observability 0.4.2 and service-core 0.7.2) and R-DATA (P3-03 with P3-09, then data 0.17.2 unless the Overtoad withdraws 0.17.1), each cut after its fix validates (§5).
    2. H-23 narrows to the window before P0 step 10 completes and to step 11's restore (§11). v1.14.0 ends that window at step 10's restart and adds Procedure B's Repair (R14B-13, R14B-15).
    3. A round whose only MAJORs are the line read's pins may end validation, with those MAJORs recorded as listed limits (Validation record).
    4. The plan landed first as a record (v1.12.1, ml#2214), and v1.13.0 re-baselined it.
  - The Overtoad's ruling of 2026-10-24: correct and land, with no round 15. v1.14.0 applies R14A-01's correction and every MINOR and NIT, records Lane B's 12 surviving mutants as listed limits, and is then gated, landed and merged (Validation record).
  - v1.15.0 (2026-10-25) is a record of the recurrence × equities arc (P12) since the final census: W1.13's four releases and W1.14 (2026-10-17), the Overtoad's P12 rulings of 2026-10-17 and 2026-10-18, P12's W5 items, and juniper-ml 0.11.0 and 0.11.1 (XC-P12; §5). It re-probes the release rows those touch, and adds R-ML-TOOLS (shipped) and R-ML-SERVERS (next) to §5.
    - It is not a validation round: validation ended by the Overtoad's ruling of 2026-10-24, so no round checks v1.15.0, and each fact it adds names the probe or the record it came from. Every other path keeps v1.14.0's state and its staleness (Snapshot).
  - v1.15.1 (2026-10-25) records the P12 session that landed ml#2320 (ml#2210), and one Overtoad ruling. ml#2320 merged and its post-merge re-check passed (XC-P12); its out-of-scope finding is ml#2330, asked in §6 Group C; R-ML-SERVERS's floors merged as ml#2326; and the Overtoad ruled the next juniper-ml cut **0.11.2**, over the 0.12.0 that `util/release_train/detect.py` proposes (§5). Like v1.15.0, no round checks it.
  - v1.15.2 (2026-10-26) records juniper-ml 0.11.2's publish, which ships R-ML-SERVERS (§5), and the Overtoad's ruling on ml#2330 with its fix, ml#2345 (XC-P12; §6 Group C). Like v1.15.0, no round checks it.
  - v1.15.3 (2026-10-26) corrects how §5 says `[servers]` got the shared security patches: through canopy 0.9.0 since juniper-ml 0.11.0, with cascor 0.12.0 a second path from 0.11.2. So R-ML-TOOLS reached only `[tools]` installs without `[servers]`, and R-ML-SERVERS's security content is cascor 0.12.0's own fixes. It also points at juniper-ml 0.11.3, at the Overtoad's gate (§5; XC-P12). Like v1.15.0, no round checks it.
  - v1.15.4 (2026-10-26) records juniper-ml 0.11.3's publish, which ships ml#2062's fix, ml#2333, and the Overtoad's ruling on P4 D-1 (§4; §5; §6; XC-P12). Like v1.15.0, no round checks it.
  - v1.15.5 (2026-10-27) records juniper-recurrence-client 0.3.1's publish and P12's follow-ups of 2026-10-26/27, the Overtoad's rulings of 2026-10-26 on the archive cap and the false `succeeded` index row, the 0.11.2 erratum, and APD-ML-002's cascor train / val half, merged under the Overtoad's four rulings of 2026-10-26 (§2; XC-P12; §4; §5; §6; §8; §9; Appendices A and B). Like v1.15.0, no round checks it.
  - v1.15.6 (2026-10-28) records P5-11's close (ml#2381 closed ml#2064) and juniper-cascor 0.13.0, which carries cascor#731, at the Overtoad's `pypi` gate, so APD-ML-002's `test_accuracy` has its producer and its column on `main` (§2; XC-P12; §4; §5; §6; §8; §9; Appendices A and B). Like v1.15.0, no round checks it.
  - v1.15.7 (2026-10-28) records juniper-cascor 0.13.0's publish: the Overtoad approved its `pypi` gate, and PyPI serves the wheel, which carries cascor#731's `compute_classification_accuracy`. juniper-deploy and the experiment stack's default `src/` do not carry cascor#731 yet, so `test_accuracy` is not filled by default (XC-P12; §4; §5). Like v1.15.0, no round checks it.
  - v1.15.8 (2026-10-29) records that the cascor primary carries cascor#731 from 2026-10-29 20:48:58Z (fast-forwarded to `e8e8bf4d`, cascor `main`), so the experiment stack's default `src/` serves it for the canonical checkout, while juniper-deploy still pins 0.12.0 (XC-P12; §4; §5). Like v1.15.0, no round checks it.
  - v1.15.9 (2026-10-30) records the Overtoad's answers of 2026-10-29 and 2026-10-30 and what followed: juniper-deploy pins cascor 0.13.0 (deploy#266), a run on the cascor primary's `src/` filled `test_accuracy`, so APD-ML-002's close condition is met (the close is the Overtoad's), the trio is stopped, juniper-data#501 adds juniper-canopy to the notify matrix, and index row 483 says `failed` (Overview; §2; XC-P12; §4; §5; §8; Appendix A). Like v1.15.0, no round checks it.
  - v1.15.10 (2026-11-01) records register row APD-ML-002's close on the Overtoad's word (35 rows open), and the parent `Juniper/AGENTS.md` edit the Overtoad approved, which names juniper-deploy#266's cascor 0.13.0 pin (§2; XC-P12; §4; §5; Appendices A and B). Like v1.15.0, no round checks it.
  - v1.15.11 (2026-11-04) records the Overtoad's eight rulings of 2026-11-03 on P12's open questions: R-DATA-2 is juniper-data 0.18.0; DC-0.6's numbers (R-DC-PATCH-6 is data-client 0.6.1, P5's W5 0.7.0 and W11 0.7.1), so A9 is ruled in full; O13's pull rule; W0.1's widened refresh; juniper-config-tools 0.1.1, shipped 2026-11-04; canopy#778, closed by canopy#788; the P12 worktree cleanup; and the `MEMORY.md` compaction (Overview; §2; XC-MEM; XC-P12; §4; §5; §6; §9; Appendix A). Like v1.15.0, no round checks it.
  - v1.15.12 (2026-11-06) records the Overtoad's four rulings of 2026-11-06 (the data-client caps widen to `<0.8.0`; R-DATA-2's lock gate stands; P3 D-07 is a retro-note in 0.18.0; P3 D-12 is answered), W0.1's run of 2026-11-04 and the model-core floor bug it exposed, juniper-recurrence 0.8.1's publish, which fixes that floor, and the P12 worktree cleanup's completion (XC-P12; §5; §6). Like v1.15.0, no round checks it.
  - v1.15.13 (2026-11-06) records what followed the 2026-11-06 rulings: juniper-ml's `[recurrence]` floor `juniper-recurrence>=0.8.1` (ml#2473); juniper-recurrence#230, whose model publish smoke now installs the package's own model-core range, with a drift test; and juniper-ml 0.11.4's cut, which carries the floor (Overtoad ruling 2026-11-06; R-ML-RECURRENCE-FLOOR, §5). It also narrows O13's 2026-11-03 ruling to the four primaries its question named, by the Overtoad's answer of 2026-11-06: who may pull the canopy primary stays open (XC-P12; §6 A5). Like v1.15.0, no round checks it.
  - v1.15.14 (2026-11-07) records juniper-ml 0.11.4's publish, with `[recurrence]` floored at `juniper-recurrence>=0.8.1`: the Overtoad approved its `pypi` gate, and PyPI serves the build TestPyPI took (R-ML-RECURRENCE-FLOOR shipped). It also records two edits the Overtoad approved that day, the parent `Juniper/AGENTS.md` and `docs/QUICK_START.md`'s sample (ml#2510), and brings §2's P4 and P12 rows and XC-P12's action 5 up to date (§2; XC-P12; §5). Like v1.15.0, no round checks it.
  - v1.15.15 (2026-11-09) records R-OBS-SC-2 from P3-07 to the second lock round: P3-07 merged after three validation rounds (ml#2523), ml#2514's `Retry-After` fix carried (ml#2524), observability 0.4.2 and service-core 0.7.2 cut on 2026-11-08 and published on 2026-11-09 when the Overtoad approved both `pypi` gates, and the second lock round merged in all four consumers (data#525, cascor#748, canopy#806, recurrence#233). Like v1.15.0, no round checks it.
    - It records the Overtoad's rulings of 2026-11-08 and 2026-11-09, and what R-OBS-SC-2 leaves: query strings, Sentry Logs and exception values wait for 0.4.3 (R-OBS-SC-3); no consumer has cut a release from the new locks; and the trio's environments differ (Overview; §2; XC-SENTRY; XC-P12; §4; §5; §6; §7; §8; §9; §12; Appendix A).
  - v1.15.16 (2026-11-15) records R-OBS-SC-2's follow-ups (§5, the note on R-OBS-SC-2's follow-ups). The Overtoad ruled on 2026-11-09, 2026-11-13, 2026-11-14 and 2026-11-15; rulings 6 and 7 of 2026-11-13 change the trio's restart gate and extend O13 to the juniper-ml primary. juniper-ml 0.11.5 floors `[tools]` on R-OBS-SC-2 (R-ML-TOOLS-2, published 2026-11-14). Like v1.15.0, no round checks it.
    - The three services that keep their own copies of service-core's security code (data, cascor and canopy, "the forks") gained FastAPI's telemetry opt-out and a `Retry-After` that rounds up (cascor#755, canopy#816, cascor#757, canopy#817, data#537). `APD-ECO-016`, the register's row for the old truncation, is filed FIXED, with a fork-drift guard ENFORCED (ml#2576).
    - Those fixes are on `main`, in cascor 0.14.0 and canopy 0.10.0 (both cut on 2026-11-15 and published the same day, at 05:24Z and 05:17Z, when the Overtoad approved their `pypi` gates), and in no data release before 0.18.0. juniper-deploy pins both images since deploy#278 (05:48:57Z); restarting the juniper-deploy stack is the Overtoad's.
    - On 2026-11-15 the Overtoad directed that PyPI receive the very files TestPyPI took, checked by hash, and ruled that the fix go to juniper-cascor first and then to every other publish workflow (ruling 2 of 2026-11-15); the fix is a session's work in progress (v1.15.17: it reached all 18 publishers by 2026-11-16; §5, the note on the one-artifact publish). The parent `Juniper/AGENTS.md` was edited for the two releases (ruling 3 of 2026-11-15).
    - v1.15.16 also records the findings the arc left open and what stays with the Overtoad (Overview; §2; XC-SENTRY; XC-P12; §4; §5; §6; §7; §8; §9; §12; Appendix A).
    - A draft v2, `notes/JUNIPER_2026-11-12_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN-V2.md` (ml#2550, not validated), proposes to replace §2, §4 and §6; this plan stays the record until the Overtoad rules (v2's §6.4 item 20). The v2 lines this record makes stale are listed in §5, the note on R-OBS-SC-2's follow-ups.
  - v1.15.17 (2026-11-23) records the one-artifact publish (§5, the note on the one-artifact publish). All 18 publish workflows of the 8 repositories that publish now give PyPI the very files TestPyPI took, checked by sha256: juniper-cascor#763 and #767 fixed cascor's three on 2026-11-15, and seven ports and a release-train fix (ml#2592) merged by 2026-11-16. No Release had run them by 2026-11-23 (v1.15.18: one started on 2026-11-26). Like v1.15.0, no round checks it.
    - It records the Overtoad's rulings of 2026-11-15 (the directive, the fix's scope and the recovery ladder) and of 2026-11-16 (the template sweep's two questions), the audit, each PR's review, the identity check, the findings, and the sweep's 27 items with their dispositions.
    - On 2026-11-23 the sweep's order was set around the PRs that rename "owner" to "Overtoad": juniper-cascor#772 first, then the cascor sweep PR, then the ports. Three client rename PRs merged at 12:30Z, touching no publish file; recurrence's, #237, had already rewritten comments in its three publishers on 2026-11-20.
    - The rename's substitution had also rewritten files on disk in sibling worktrees; the arc's 26 uncommitted scripts were restored, proved against their sha256 manifests, and land with this version.
    - `docs/REFERENCE.md` moves to 0.6.78 for ml#2592's edit, which had no version row (SWEEP item 18). What stays with the Overtoad is in §5, the note on the one-artifact publish and in §6's mid-wave sitting.
  - v1.15.18 (2026-11-26) records the template sweep and its ports (§5, the note on the template sweep). juniper-cascor#777 carried the sweep to cascor's three publishers on 2026-11-24, after four review rounds of its writer's tree, and the 15 ports in 7 repositories merged on 2026-11-26, each after an independent review. Like v1.15.0, no round checks it.
    - The port checker took seven rounds of its own and two of the Overtoad's rulings ("Pin exact scripts (Recommended)", "Pin template SHAs (Recommended)") before round 12 found no BLOCKER or MAJOR; on every `main` it then passed all 18 publishers ("18 of 18 pass").
    - The note also records the residuals the checker and the reviews leave, SWEEP items 28 and 29, and the first Release since the one-artifact publish, juniper-observability-v0.4.3, whose PyPI job waits at its `pypi` gate (v1.15.20: approved 2026-11-27).
    - It records the entries `…REMAINING-TASKS.md` (ml#2619) lists as done or superseded: cascor#772 merged, juniper-deploy#284 pins juniper-recurrence 0.8.1, seven worktrees were archived and removed, the parent `AGENTS.md` backups are restored, and R45 to R52 are done. It marks the passages that still gave 0.4.3 to R-OBS-SC-3, which the Overtoad moved to 0.4.4 on 2026-11-24 (v1.15.20: and to 0.4.5 on 2026-11-29).
    - The arc's scripts land with it; its record, briefs and reviews, and this record's validation, are archived in `reports/2026-11-23_one-artifact-template-sweep-reviews/`, and the sweep's proof drivers in `juniper-ml/tmp/worktree-archive-2026-11-26/`. What stays with the Overtoad is in §5, the note on the template sweep and in §6's mid-wave sitting.
  - v1.15.19 (2026-11-29) records fix pass 12 (§5, the note on the template sweep). Like v1.15.0, no round checks it.
    - v1.15.18's landing, juniper-ml#2685, opened two CodeQL alerts on `main` in files it landed byte for byte, and no check had flagged them when it merged (the PR's own analyses raised both, then read 0): #1145 (`py/uninitialized-local-variable`, an error) in the port checker and #1144 (`py/unused-local-variable`, a note) in the round-2 probes.
    - On the Overtoad's choice of 2026-11-29, one statement fixes each, and nothing either file returns, raises, writes or prints changed. The proof lands with the fix, `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash` pins the new checker, and the done-check still reads "18 of 18 pass".
    - It does not carry the news `…REMAINING-TASKS.md` records on 2026-11-29 (ml#2695) into the plan's other passages: juniper-observability 0.4.3 has been on PyPI since 2026-11-27, and R-OBS-SC-3 moves to 0.4.5 by the Overtoad's ruling of 2026-11-29. Only the "What remains" list of §5, the note on the template sweep, is marked.
      - v1.15.20 carries it into them.
  - v1.15.20 (2026-11-30) records the first Release through a swept publisher and the Overtoad's five rulings of 2026-11-30, and carries `…REMAINING-TASKS.md`'s news of 2026-11-29 into the plan's passages (Overview; XC-SENTRY; §4 Wave 1; §5; §6; §7.1; §12). Like v1.15.0, no round checks it.
    - juniper-ci-tools-v0.10.0 (2026-11-29 01:55:33Z, the run_tests rollout's) ran juniper-ml's swept `publish-ci-tools.yml`, its install job included, and PyPI serves TestPyPI's files, the build's SHA256SUMS: gap 16's check is done. Nothing has run the republish job yet: it runs only on a dispatch, and no swept publisher has had one.
    - From `…REMAINING-TASKS.md` (ml#2695, ml#2705): 0.4.3 has been on PyPI since 2026-11-27, with TestPyPI's files; R-OBS-SC-3 moves to 0.4.5, 0.4.4 being a profiling patch (the Overtoad's ruling of 2026-11-29); R21's second pass and R22 are done; and R15's floor PRs merged, while no cascor release should precede cascor's port. The passages that said otherwise are marked.
    - The rulings (§6, mid-wave sitting): M11-C's pre-build scripts are pinned in fix pass 13; M11-E's image digest is recorded and its tag accepted; six worktrees' `tmp/` and one scratch directory are archived, and the worktrees are to go (R41, R16, R17).
      - The five that hold uncommitted files outside `tmp/` go with `--force` once those files are archived and verified, by a fifth ruling (09:41:46Z); and this record's PR merges when green, once its independent review leaves no BLOCKER or MAJOR open (the Validation record).
    - v1.15.19's writer's `--check` exits 1 since juniper-ml#2703: that spelling sweep respelled one word of its section 5 note three times (British to American), and nothing else in the note differs. On v1.15.20 it also refuses its Date, Version and Validation-record anchors, which this revision supersedes, and writes nothing; run v1.15.20's writer instead.
  - Planning only: this plan changes no code, authorizes no merge, release or host action, and carries no approval.
- **Owner**: Paul Calnon
- **Template**: `notes/templates/TEMPLATE_DEVELOPMENT_ROADMAP.md`, adapted to a program that spans twelve paths
- **Snapshot**:
  - Extraction probes ran 2026-10-04T20:52Z–21:18Z; round-1 probes ran 21:27Z–22:00Z, and round-2 probes 22:03Z–22:27Z.
  - State was re-probed on 2026-10-05 at 10:25Z and 22:33Z, on 2026-10-08 at 10:13Z, 12:05Z, 13:38Z, 14:02Z, 15:21Z, 17:01Z, 17:26Z and 22:16Z, and on 2026-10-10 at 18:32Z, 18:40Z, 20:12Z, 20:30Z, 20:45Z and 21:30Z (`util/ad-hoc/2026-10-05_ecosystem_live_census.py`).
  - For open PRs, merges, releases and PyPI (the live census's scope), state statements hold **as of 2026-10-05T10:25Z**, except where they name a later re-probe.
  - Between 10:25Z and 22:33Z, P12's Phase 1 wave 1, the canopy ledger's Phase 10 and the W5.1 review merged, and the Cursor fleet grew from 42 drafts to 104. By 2026-10-08 the backup arc's Phase B handoff and record had merged (ml#2179), dependency bumps had landed, the fleet had reached 115, and no release had been cut.
  - v1.7.0 takes in the drift that changes an action: §2's P1, P2 and P12 rows, XC-PRESERVE rows a and b, XC-P12, XC-FLEET, the Tier-1 recovery, §5's R-DC-PATCH, §6 A1, A2, A9 and A10, and H-23.
  - v1.8.0 takes in two changes that were on `main` before the 10:13Z re-probe and that v1.7.0 missed (round 8): P2's handoff of 2026-10-05 (`…phase11-owed.md`, ml#2157), and the two compactions of the auto-memory index on 2026-10-05 (XC-MEM). It also takes in a 12:05Z re-probe: ml#2129 closed, canopy#721 merged (S0.5), and a fleet consolidation under way outside this plan (XC-FLEET).
  - v1.9.0 takes in drift after 12:05Z that round 9 found or the 13:38Z and 14:02Z re-probes measured. No release was cut.
    - canopy#729 merged (12:25Z) and closed A10's canopy rows; cascor#709 consolidated six cascor fleet PRs (12:51Z).
    - ml#2183, P2's Phase 11, merged (12:55Z) with its census evidence.
    - ml#2182 merged (13:37Z), and the nine A10 juniper-ml rows it carried were closed (13:40–13:41Z; XC-FLEET, Wave 1's Tier-1 item 1).
    - data#454 turned FastAPI's native telemetry off in juniper-data (13:33Z; S0.11), and data#475 merged (13:41Z).
  - v1.10.0 takes in no drift: the 15:21Z re-probe found no merge since 14:02Z, no release, and 22 open PRs, all juniper-ml Cursor drafts.
  - v1.11.0 takes in the fleet's end, all after v1.10.0's freeze: ml#2181 closed by the Overtoad at 16:10:16Z (`EX/round11-laneA-reprobe.md`); ml#2184 merged at 16:40:27Z, carrying or closing the other 21 (`EX/round12-laneA-reprobe.md` R12A-06); and the Overtoad's record of the flood, `…CURSOR-FLOOD-3-DISPOSITION.md`, merged as ml#2185 at 17:17:37Z (XC-FLEET, S0.7, A10).
  - v1.12.0 takes in no drift: the lanes' censuses to 18:22Z and the reconciler's at 22:16Z found no open PR in the nine repositories, no merge since 17:26Z and no release.
  - v1.13.0 takes in the drift from 2026-10-08T22:16Z to the final census (2026-10-10T21:30Z). Phase B and B9 merged (ml#2199, ml#2203); R-OBS-SC and R-DATA were cut ahead of their gates, and their fix-forwards are owed; the P12 chain's first cuts wait at the `pypi` gate, data-client 0.6.0 with F-S10 unfixed; W1.11, Phase 1 wave 2 and P2-06 merged; and cascor's 0.12.0 bump merged ahead of its gates (cascor#712).
  - v1.14.0 takes in no drift after 2026-10-10T21:30Z, and it is **stale**. By 2026-10-24T04:55Z juniper-ml's `main` was 91 commits past `6f5de915` (ml#2216, the last commit round 14 read), at `f694a450`.
    - Among them are W1.13's cap and floor PRs (ml#2232, ml#2260, ml#2292), juniper-ml 0.11.0's release proposal (ml#2306), the `[tools]` floors on observability 0.4.1 and service-core 0.7.1 (ml#2314) and the flood-3 record's update (ml#2315). None is taken in.
    - Every gate, cut and open PR named here as waiting or open may have moved: re-probe it before acting.
  - v1.15.0 takes in P12's drift to 2026-10-25, and the state of every release its rows name, from three sources:
    - the live census (`util/ad-hoc/2026-10-05_ecosystem_live_census.py`), run with `--since 2026-10-10T21:30:00Z` and re-run at 2026-10-25T19:56Z with `--since 2026-10-25T18:12:00Z` to catch late drift. It found one open PR in the nine repositories, ml#2271, a settings change;
    - `util/ad-hoc/2026-10-25_p12_arc_state_reprobe.py` (2026-10-25T19:56:36Z): 22 PyPI versions, 11 requirement lines, 4 publish runs and 16 issues and PRs. Every one of the 46 rows with an expected state matched it (exit 0); the other 7 are reported only;
    - `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.7.16 (ml#2317), whose Progress and "Ruled" blocks record the arc's work and the Overtoad's rulings. v1.15.0 cites them rather than re-deriving them.
    - It takes in ml#2232, ml#2260, ml#2292, ml#2306 and ml#2314 above, and ml#2319 and ml#2321 (juniper-ml 0.11.1). The rest of the drift (P1, P2, P3, the turing host plan, flood 3's record) is not taken in, so those rows stay stale.
  - Other state carries the date of the probe that measured it. Live state moved several times during validation, so re-probe every status before acting.
- **Evidence**:
  - `reports/2026-10-04_consolidated-development-plan/`: ten extraction reports (`extraction-*.md`, one per path), the validation lane reports (`round*-lane*.md`) and the reconciliations (`round*-reconciliation.md`). Cited here as `EX/<file>`.
  - The verification tools are in `util/ad-hoc/`, dated 2026-10-04 to 2026-10-10 (Validation record, "Instruments").

## Documents referenced

Short forms used below. `HO/` = `prompts/thread-handoff_automated-prompts/`; `SW/` = `reports/2026-11-23_one-artifact-template-sweep-reviews/` (v1.15.18).

| Short form | File |
| --- | --- |
| `…INDEX_consolidated-development-paths.md` | `HO/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md` |
| `…fold-in-pending.md` | `HO/HANDOFF_2026-10-03_backup-phase-b-fold-in-pending.md` (P1's Phase B handoff until 2026-10-05) |
| `…round3-fold-in-pending.md` | `HO/HANDOFF_2026-10-04_backup-phase-b-round3-fold-in-pending.md` (P1's Phase B handoff from ml#2179 until `…phase-b-merged-b9-next.md`) |
| `…phase-b-merged-b9-next.md` | `HO/HANDOFF_2026-10-08_backup-phase-b-merged-b9-next.md` (P1's current handoff, from ml#2201, after Phase B merged as ml#2199) |
| `…PHASE-B-CONSENSUS-RECORD.md` | `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_BACKUP-PHASE-B-CONSENSUS-RECORD.md` (Phase B's rounds 2–3, the ml#2115 fix-forward lanes, two briefs and the handoff validations, verbatim: 16 sections; ml#2179. ml#2199 added 26 sections, rounds 4–7 among them: 42 in all) |
| `…backup-arc-consolidated.md` | `HO/HANDOFF_2026-10-03_backup-arc-consolidated.md` |
| `…canopy-consolidated.md` | `HO/HANDOFF_2026-10-03_canopy-consolidated.md` |
| `…phase11-owed.md` | `HO/HANDOFF_2026-10-05_canopy-phase10-five-rounds-pr-open-census-ran-live-phase11-owed.md` (P2's handoff from ml#2157; superseded on 2026-10-08) |
| `…phase11-landed.md` | `HO/HANDOFF_2026-10-08_canopy-phase11-landed-f058-live-f068-filed-redesign-next.md` (P2's handoff from ml#2183 until `…phase12-owed.md`) |
| `…phase12-owed.md` | `HO/HANDOFF_2026-10-08_canopy-pacer-731-landed-phase12-owed.md` (P2's current handoff, after canopy#731) |
| `…round-42-consolidated.md` | `HO/HANDOFF_2026-10-03_defect-register-round-42-consolidated.md` |
| `…harness-consolidated.md` | `HO/HANDOFF_2026-10-03_dynamic-workflow-harness-consolidated.md` |
| `…equities-p0-executed-go-verdict-p1-next.md` | `HO/HANDOFF_2026-10-04_recurrence-equities-p0-executed-go-verdict-p1-next.md` (P12's handoff until 2026-10-05) |
| `…p1-wave1-in-flight.md` | `HO/HANDOFF_2026-10-05_recurrence-equities-consensus-round2-p1-wave1-in-flight.md` (P12's handoff from ml#2168; superseded) |
| `…w1-13-owner-next.md` | `HO/HANDOFF_2026-10-10_recurrence-equities-w1-11-done-w1-13-owner-next.md` (P12's handoff until 2026-10-17; later P12 handoffs supersede it) |
| `…0-11-1-published-servers-floors-next.md` | `HO/HANDOFF_2026-10-25_recurrence-equities-juniper-ml-0-11-1-published-servers-floors-next.md` (P12's current handoff, landed with v1.15.0) |
| `…RECOVERY-PLAN.md` | `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md` |
| `…INTEGRATED-DESIGN.md` | `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md` |
| `…BACKUP-CERTIFICATION.md` | `notes/JUNIPER_2026-08-25_JUNIPER-ECOSYSTEM_DUPLICATI-YAMAGUCHI-BACKUP-CERTIFICATION.md` |
| `…DEFECT-REGISTER.md` | `notes/JUNIPER_2026-08-14_JUNIPER-ECOSYSTEM_DEFECT-REGISTER.md` |
| `…E2E-VALIDATION-EVIDENCE.md` | `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the canopy ledger) |
| `…E2E-CLICK-BY-CLICK-TEST-MATRIX.md` | `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-CLICK-BY-CLICK-TEST-MATRIX.md` |
| `…WS-MIGRATION-PLAN-JR-CAN-PERF-004.md` | `notes/JUNIPER_2026-08-27_JUNIPER-CANOPY_WS-MIGRATION-PLAN-JR-CAN-PERF-004.md` |
| `…PARTITION-PROVENANCE-SPEC.md` | `notes/JUNIPER_2026-09-22_JUNIPER-ECOSYSTEM_PARTITION-PROVENANCE-SPEC.md` |
| `…TRAIN-EVAL-TEST-PARTITION-DESIGN.md` | `notes/JUNIPER_2026-08-29_JUNIPER-ECOSYSTEM_TRAIN-EVAL-TEST-PARTITION-DESIGN.md` |
| `…LOGGING-REDESIGN-ROADMAP.md` | `notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md` |
| `…DYNAMIC-WORKFLOW-HARNESS-DESIGN.md` | `notes/JUNIPER_2026-09-22_JUNIPER-ML_DYNAMIC-WORKFLOW-HARNESS-DESIGN.md` |
| `…GROUNDING-INVENTORIES-RECORD.md` | `notes/JUNIPER_2026-09-23_JUNIPER-ML_DYNAMIC-WORKFLOW-HARNESS-GROUNDING-INVENTORIES-RECORD.md` |
| `…WORKTREE-CLEANUP-PROTOCOL-V3-DESIGN.md` | `notes/JUNIPER_2026-09-12_JUNIPER-ML_WORKTREE-CLEANUP-PROTOCOL-V3-DESIGN.md` |
| `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` | `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` (read at v1.2.0. v1.3.0 on `main` since ml#2130, which added F-P8, W5.8 and W5.9; ml#2151 then added F-S10 and W1.14 without changing the label. v1.4.1 since ml#2168, which records Phase 1 wave 1 and re-files F-P8 as Major) |
| `…EQUITIES-CV-BLOWUP-INVESTIGATION.md` | `notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md` (P12's W5.1 note) |
| `…MODEL-PERSISTENCE-DESIGN.md` | `notes/JUNIPER_2026-09-16_JUNIPER-RECURRENCE_MODEL-PERSISTENCE-DESIGN.md` |
| `…CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md` | `notes/JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md` |
| `…CONSENSUS-PROCEDURE.md` | `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` |
| `…CURSOR-FLOOD-3-DISPOSITION.md` | `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` (the Overtoad's record of the third Cursor flood; ml#2185) |
| `…ci-tools-0-9-1-at-pypi-gate.md` | `HO/HANDOFF_2026-10-10_flood3-followups-released-ci-tools-0-9-1-at-pypi-gate.md` (the flood-3 follow-ups' handoff) |
| `…CURSOR-FLOOD-4-DISPOSITION.md` | `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` (the Overtoad's record of the fourth Cursor flood, "flood-4"; its §8 lists rulings 1–14; v1.15.18: 1–49, since ml#2635 and ml#2677) |
| `…flood4-record-merged-fixes-corrected-landing-next.md` | `HO/HANDOFF_2026-11-09_flood4-record-merged-fixes-corrected-landing-next.md` (flood-4's handoff; its item 3 lists the four fixes of flood-4's ruling 17) |
| `…four-ruled-four-open.md` | `HO/HANDOFF_2026-11-12_r-obs-sc-2-follow-ups-four-ruled-four-open.md` (R-OBS-SC-2's follow-ups: round 1's rulings and round 2's questions, verbatim) |
| `…five-prs-validated-opening-next.md` | `HO/HANDOFF_2026-11-12_r-obs-sc-2-follow-ups-five-prs-validated-opening-next.md` (the five PRs of 2026-11-13) |
| `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md` | `HO/HANDOFF_2026-11-13_r-obs-sc-2-follow-ups-0-11-5-at-pypi-gate-guard-cuts-plan-next.md` (the rulings of 2026-11-13, with its "Update, 2026-11-14") |
| `…guard-pr-plan-v1-15-16-next.md` | `HO/HANDOFF_2026-11-15_r-obs-sc-2-cascor-0-14-0-canopy-0-10-0-at-pypi-gates-guard-pr-plan-v1-15-16-next.md` (the two cuts of 2026-11-15) |
| `…one-artifact-landed-ports-plan-v1-15-17-next.md` | `HO/HANDOFF_2026-11-15_r-obs-sc-2-cascor-one-artifact-landed-ports-plan-v1-15-17-next.md` (cascor's fix: #763 merged and #767 merging; dialog 2's answer verbatim; ml#2591) |
| `…8-prs-open-reviews-then-merge-plan-v1-15-17-next.md` | `HO/HANDOFF_2026-11-15_one-artifact-ports-8-prs-open-reviews-then-merge-plan-v1-15-17-next.md` (the eight PRs and their reviews; ml#2594) |
| `…sweep-ruled-brief-cascor-plan-v1-15-17-next.md` | `HO/HANDOFF_2026-11-16_one-artifact-ports-merged-verified-sweep-ruled-brief-cascor-plan-v1-15-17-next.md` (the merges, the identity check, the rulings of 2026-11-16; ml#2603) |
| `…land-after-cascor-772.md` | `HO/HANDOFF_2026-11-23_one-artifact-sweep-plan-v1-15-17-merged-round-4-majors-fix-pass-3-round-5-land-after-cascor-772.md` (the sweep's rounds 1 to 4 and fix pass 3's brief; session `11a98f94`; ml#2614) |
| `…round-7-then-ports-plan-v1-15-18.md` | `HO/HANDOFF_2026-11-24_one-artifact-sweep-cascor-777-merged-checker-round-6-blocker-fix-pass-5-round-7-then-ports-plan-v1-15-18.md` (juniper-cascor#777 merged, round 6's BLOCKER; session `d935c226`; ml#2620) |
| `…fix-pass-7-round-9-then-ports.md` | `HO/HANDOFF_2026-11-24_one-artifact-sweep-owner-rules-pin-exact-install-scripts-fix-pass-7-round-9-then-ports.md` (the "Pin exact scripts" ruling; ml#2630) |
| `…fix-pass-11-final-ports-next.md` | `HO/HANDOFF_2026-11-25_one-artifact-sweep-port-checker-cleared-round-12-fix-pass-11-final-ports-next.md` (round 12 cleared the checker; ml#2658) |
| `…18-of-18-plan-v1-15-18-next.md` | `HO/HANDOFF_2026-11-26_one-artifact-sweep-all-ports-landed-18-of-18-plan-v1-15-18-next.md` (the ports and juniper-cascor-client#207; session `3792e0cc`, ListAgents `moonlit-percolating-sun-fa` [b71989]; ml#2676) |
| `…seven-worktrees-archived.md` | `HO/HANDOFF_2026-11-23_r-obs-sc-2-owner-items-recurrence-pin-0-8-1-seven-worktrees-archived.md` (juniper-deploy#284, the housekeeping and the restored backups; session `2222e504`, ListAgents [9660dc]; ml#2616) |
| `…recurrence-deploy-next.md` | `HO/HANDOFF_2026-11-23_overtoad-rename-repair-ml-2606-recurrence-deploy-next.md` (the rename-repair line's handoff, with the "Symlinks" answer; ml#2624) |
| `…REMAINING-TASKS.md` | `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md` (ml#2619's inventory of R-OBS-SC-2's remaining tasks; its group C's R28 to R41, its group E and §4's gaps 1 to 9 are this lane's (`plan_v1_15_18_inputs.md`), and this record also takes in gaps 11, 16 and 17) |
| `…2026-09-09_ci-budget-…md` | `HO/HANDOFF_2026-09/HANDOFF_2026-09-09_ci-budget-instrument-corrected-and-the-fleet-slack-deficit.md` |
| `…2026-09-11_ci-tools-…md` | `HO/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md` |
| `pr2114.md`, `pr2115.md` | `.claude/worktrees/cached-swinging-summit/util/ad-hoc/2026-10-03_backup-phase-b-validation/pr2114.md` and `…/pr2115.md` (untracked lane reports; archived verbatim since ml#2179 as `…PHASE-B-CONSENSUS-RECORD.md`'s "Round 2, the ml#2114 lane" and "Round 2, the ml#2115 lane") |
| the ecosystem guide | `/home/pcalnon/Development/python/Juniper/AGENTS.md` (unversioned; outside every repository) |
| the live census | `util/ad-hoc/2026-10-05_ecosystem_live_census.py`, this plan's state re-probe |
| the gate | `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py`, the pre-push scan (§3 XC-PRESERVE) |

---

## Overview

On 2026-10-03, nineteen handoffs were consolidated into eleven development paths, P1–P11 (`…INDEX_consolidated-development-paths.md`).

This plan adds a twelfth, P12: the recurrence equities plan, `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`. It merged after the consolidation, and none of the eleven references it. The plan follows each path's references, re-probes live state, and orders all of the work into one queue.

Four things dominate. Everything else is a well-defined queue behind Overtoad decisions, quiet host windows and the account's usage windows.

1. **No backup has completed since 2026-09-18.**
   - Tier 2 has failed since 09-07, and Tier 3 was never built.
   - The 09-17/09-18 filesets survive and are the A0 recovery source (`…RECOVERY-PLAN.md` §1, O-2).
   - The next backup is an Overtoad host action that needs nothing from P0 (`…RECOVERY-PLAN.md` §6.3 step 8).
   - The watchdog checked no job: ml#2134 fixed it on `main`, and the primary checkout was synced on 2026-10-05, but the installed unit passed no `--backup-id`, so each 12:00 check recorded `JOB_MISSING` until the Overtoad's `--backup-id 2` deploy (`…round3-fold-in-pending.md`).
     - ml#2199's body and `…phase-b-merged-b9-next.md` (2026-10-09) still list that deploy as owed. That it ran on 2026-10-05 is recorded outside the repository on 2026-10-10; the Overtoad confirms at the sitting (§4 Wave 0, sitting item 5).
   - Phase B's round 3 found that the first backup after recovery would delete most of job 2's 9 filesets, on Dropbox too (R3B DEFECT-1, the "Round 3, lane B" report in `…PHASE-B-CONSENSUS-RECORD.md`).
     - The Overtoad ruled on 2026-10-08 (ml#2199): P0 step 10 removes retention, and step 11 restores it as `2W:1D,6M:1W,2Y:1M,5Y:2M` after AC-4's first drill in `…INTEGRATED-DESIGN.md`. That pass deletes 5 of the 9 old filesets if it runs by 2027-02-27 (more after that date, by the port's list), 09-18's among them, after their dlists are copied aside (H-23).
   - Host state was not re-probed for this plan.
2. **Three credential-safety gaps are open.**
   - **Sentry key capture.** An unhandled exception during a keyed request can record the caller's API key in Sentry.
     - Three PRs were owed for round 42's F-fixes (P3): juniper-ml with service-core (P3-07), cascor (P3-08) and data (P3-09). P3-07 merged on 2026-11-08 (ml#2523) and ships in R-OBS-SC-2 (v1.15.15); P3-08 and P3-09 have no PR, nor does P3-03, which P3-09 follows (2026-11-09).
     - Consumer images install juniper-observability and juniper-service-core from their lockfiles. All four consumers' locks moved to 0.4.1 and 0.7.1 on 2026-10-10 (recurrence#199, data#478, cascor#711, canopy#739), which stop frame-local capture but not F2 (§5). The second lock round moved all five locks to 0.4.2 and 0.7.2 on 2026-11-09 (§5), which stop F2 and the header and cookie leaks found beside it, but not query strings, Sentry Logs or exception values (0.4.3; v1.15.15; v1.15.18: 0.4.4).
       - v1.15.20: that release, R-OBS-SC-3, is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch (§5, the note on the template sweep).
     - data's 0.17.1 image (GHCR, 2026-10-10 20:37Z) is the first cut from them, and cascor's 0.12.0 image (GHCR, 20:56Z; run 38085392650) the second; juniper-deploy still pins data 0.17.0, whose image locks 0.4.0 and 0.7.0, and cascor 0.11.0 (`EX/round14-laneA-reprobe.md` R14A-01). Since deploy#258 (2026-10-23) it pins data 0.17.1 and cascor 0.12.0 (re-probed 2026-10-25). deploy#266 pins cascor 0.13.0 from 2026-10-30, whose lock pins the same 0.4.1 and 0.7.1 (v1.15.9; §5).
     - The stack trio runs from conda environments. It has been stopped since 2026-10-30 (§4 Wave 1's trio route; v1.15.9).
     - So a running service stays exposed to F2 until it runs an environment holding R-OBS-SC-2, or an image built from a lock on it, and restarts; an image also needs a release and juniper-deploy's pin, and only cascor and canopy have one (0.14.0 and 0.10.0, 2026-11-15), pinned by deploy#278; its stack's restart is the Overtoad's (v1.15.16). Even then, 0.4.2 leaves query strings, Sentry Logs and exception values to 0.4.3, so XC-SENTRY's (a) and (b) stay in force (§4 Wave 1; §5; v1.15.15).
       - v1.15.18: R-OBS-SC-3 is now juniper-observability 0.4.4 (the Overtoad's ruling of 2026-11-24); 0.4.3 is the sentry-sdk 3.x port, at its `pypi` gate since 2026-11-26. Its Release lists three exposures as Known Issues (the client address in five proxy headers, canopy's `authkey` on sentry-sdk 2.x, Sentry Logs' extra fields), so (a) and (b) outlast 0.4.3 too (`…REMAINING-TASKS.md`).
       - v1.15.20: R-OBS-SC-3 is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch, and 0.4.3 has been on PyPI since 2026-11-27 (`…REMAINING-TASKS.md`).
     - The shell exports `SENTRY_SDK_DSN` (`~/.bashrc:152`).
   - **The data client's error text can carry the data API key (P12 F-S10, widened by validation).**
     - Suppose `JUNIPER_DATA_API_KEY` is set through an environment variable and has leading whitespace or a line break. `requests` then refuses the header, and the client's error message quotes the key.
     - juniper-recurrence's `map_data_error` relays that text in the 502 bodies of its train, predict and crossval routes, and logs it. On `main` since W1.5, `GET /v1/training/status` also serves a failed run's detail in a 200 body (`EX/round11-laneB1-safety.md` R11B1-06).
     - juniper-cascor relays the same text in 409 and 502 bodies (`routes/training.py:130`, `:337`) and in a 200 status body after a failed auto-start (`api/lifecycle/manager.py:3361`), and it does not strip the environment-variable key (`api/secrets.py:42`).
     - juniper-canopy relays cascor's 409 onward. Its start-training path logs the error at ERROR and returns its text, because `outbound_error_text` passes any error that carries a status code (canopy `src/backend/cascor_service_adapter.py:1114–1116`, `src/outbound_errors.py:61`). canopy#702 hides 5xx detail only.
       - Canopy also has its own data-client relay. At tag `v0.8.1`, `src/demo_mode.py` builds a `JuniperDataClient` with canopy's own data key (L1037–1039) and logs each failure at ERROR with the raw exception (L1065, L1079), and `src/settings.py` has no outbound-key screen.
       - A second path, `regenerate_dataset_from_generator`, builds another client with the same settings key (L1958–1962) and logs the raw exception at ERROR too (L1970). Both read the key from settings, so one screen covers both (`EX/round14-laneA-reprobe.md` R14A-05).
       - That screen reached canopy `main` with canopy#683 and #685, after 0.8.1. So the relay is open in canopy 0.8.1 and any canopy before them, juniper-deploy's `ghcr.io/pcalnon/juniper-canopy:0.8.1` among them (`EX/round13-laneB2-schedule.md` R13B2-02).
       - canopy 0.9.0 is the first release with that screen: its `[0.9.0]` section names #683 and #685, PyPI serves it since 2026-10-17, and juniper-deploy pins it since deploy#249 (2026-10-18; re-probed 2026-10-25).
     - juniper-ml's own experiment driver copies the text too (`EX/round11-laneB2-schedule.md` R11B2-01; `EX/round12-laneA-reprobe.md` R12A-03; `EX/round12-laneB1-safety.md` R12B1-09; `EX/round12-laneB2-schedule.md` R12B2-09):
       - `util/experiments/run_experiment.py` keeps 500 characters of an error body (`_detail`) in each run's manifest (`phases.*.error`, `collect_errors`, `acceptance.reasons`), its `logs/run_experiment.log` and its console output (the `reasons` line, and the degraded-outcome line at ERROR);
       - `util/experiments/stats_summary.py` copies `collect_errors` into `stats.json`'s `provenance.degraded_notes`, which `summary.md` prints;
       - `util/experiments/run_suite.py` copies the phases into the suite's `registry.jsonl` and `REPORT.md` ("Degraded cells"), and stores the tail of a failed driver's or launcher's output as a row's `error`.
       - The section of `docs/REFERENCE.md` that ml#2184 carried from ml#2152 ("Recurrence Upstream Error Text", its "Operator rule") lists the same files.
     - Sentry also receives it, by service. juniper-observability 0.4.0 sets `enable_logs=True`, so cascor's WARNING and ERROR lines and canopy's ERROR line reach Sentry as log records. sentry-sdk's default logging integration also sends each ERROR line as an error event (`EX/round7-laneA-reprobe.md` R7A-06).
     - Cascor's 502s, captured as 5xx errors, also carry the text in their chained `__cause__`, and in any frame's local variables until the service runs R-OBS-SC's observability 0.4.1 or later, which turns their capture off. Recurrence starts no Sentry. The scrubber removes request headers only (`juniper_observability/sentry.py`).
     - Recurrence's fix, W1.14, was accepted by the Overtoad on 2026-10-17 and ships from recurrence 0.6.0 (recurrence#203; §5). It closes recurrence's relay only: cascor's and canopy's pass-through close with the data-client fix or a cascor fix, and canopy's own relay with canopy#683/#685's screen.
       - So H-22 lifts relay by relay (`EX/round12-laneB2-schedule.md` R12B2-04), and only for text produced after the restart that loaded each fix (`EX/round13-laneB1-safety.md` R13B1-01).
       - A fix at the source, in the data client, covers every consumer only if it also drops the chained cause, and only once each consumer runs the patched client (§5). data-client 0.6.0 was cut on 2026-10-10 without it (§5). PyPI serves 0.6.0 since 2026-10-17, and has no 0.5.1 or 0.6.1 (2026-10-25).
   - **Secret scanning is weak.**
     - **All nine Juniper repositories are public.**
     - The gitleaks configs of juniper-data, juniper-canopy and juniper-deploy define no rules (re-read 2026-10-10). Measured with gitleaks v8.30.1 (`util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py`), each finds 0 of 1 planted fake tokens; the default rules find 1.
     - juniper-ml's loads the defaults and one content rule since ml#2203 (2026-10-10). It had zero rules from 2026-08-13.
     - juniper-recurrence runs no gitleaks at all.
     - GitHub's own secret scanning and push protection are off in juniper-deploy. The non-provider patterns, which catch passphrase-style secrets, are off in all nine.
     - CI's gitleaks action scans only a PR's own commits.
3. **The release train restarted ahead of its gates.**
   - No repository published to PyPI or cut a GitHub Release after juniper-data 0.16.0 (2026-09-24) until 2026-10-08 (`EX/round14-laneA-reprobe.md` R14A-07).
   - Then observability 0.4.1, service-core 0.7.1 and data 0.17.0 were cut on 2026-10-08, on the Overtoad's instruction and ahead of §5's gates, and served on 2026-10-10.
   - ci-tools 0.9.1, recurrence-model 0.4.0, data-client 0.6.0, data 0.17.1 (floors and lock only) and cascor 0.12.0 were cut on 2026-10-10 and wait at the `pypi` gate. The fix-forwards are owed (Overtoad ruling 2026-10-10; §5).
     - By 2026-10-25 the Overtoad had approved all five gates: PyPI serves model 0.4.0 from 2026-10-13, data-client 0.6.0 from 10-17, ci-tools 0.9.1 from 10-21, data 0.17.1 from 10-23 and cascor 0.12.0 from 10-25 (18:13Z). PyPI serves R-OBS-SC-2's fix-forwards, observability 0.4.2 and service-core 0.7.2, since 2026-11-09 (v1.15.15), and juniper-ml 0.11.5's `[tools]` floors both since 2026-11-14 (v1.15.16); the data fix-forward is still owed (R-DATA-2, which the Overtoad ruled 0.18.0 on 2026-11-03; §5).
     - The P12 chain then published recurrence 0.6.0 and canopy 0.9.0 (2026-10-17), recurrence 0.6.1, 0.7.0 and 0.8.0 and model 0.5.0 and 0.6.0 (10-18 to 10-20), and juniper-ml 0.11.0 and 0.11.1 (10-21, 10-25; §5).
   - By the final census (2026-10-10T21:30Z), juniper-cascor 0.12.0 was cut ahead of its gates (cascor#712; Release at 20:51:38Z; its image published at 20:56Z, run 38085392650; its PyPI publish waits at the gate, run 38085392643), and canopy#740 proposed canopy 0.9.0 (open).
   - Published canopy 0.8.1 still carries the F-CANOPY-059 P0. `main` fixed it and verified the fix live on 2026-10-04. canopy 0.9.0 is the first release with the fix (canopy#740 merged on 2026-10-16; PyPI since 2026-10-17): its `[0.9.0]` section names F-CANOPY-059.
4. **Some work exists in only one copy.**
   - At least seventeen artifacts exist only in a worktree, on tmpfs, in a git-excluded directory, in a directory outside every repository, or in transcripts that expire.
   - Tier 2 archives the ten repositories' working trees and `.git`, but excludes `.claude`, `.amp` and `reports` (`util/juniper-backup.bash:142`). So it would protect only rows a (its committed half) and f of §3.

Three coordination facts matter now:

- **The Cursor fleet grew, then the Overtoad consolidated it.** It had 12 drafts on 2026-10-04 at 21:40Z, 42 on 2026-10-05 at 10:25Z, 104 at 22:33Z, and 115 on 2026-10-08 at 10:13Z: juniper-ml 47, juniper-canopy 23, juniper-data 23, juniper-cascor 9, juniper-data-client 7, and juniper-cascor-client, juniper-cascor-worker and juniper-deploy 2 each.
  - After the consolidation PRs, 22 were open at 14:02Z, all in juniper-ml, and none at 17:01Z: ml#2184 (16:40Z) carried or closed the last of them, and ml#2185 (merged 17:17Z) records all 116 (XC-FLEET). The fleet keeps running, and the Overtoad's sweeper un-drafts and arms PRs.
- **P12 ran ahead of the Overtoad's rulings; the Overtoad took them on 2026-10-17 and 2026-10-18.**
  - Phase 0 merged between 21:19Z and 22:31Z on 2026-10-04, during the validation rounds: recurrence#189 and #190, ml#2130 (a "GO" verdict), ml#2145 (W0.3 and W0.4), canopy#702 (W0.5), ml#2139 (W0.2) and ml#2151 (the P0 close-out).
  - Phase 1's wave 1 merged on 2026-10-05, 14:00Z–21:52Z, applying R2 as recommended, a reading of R3, R8's alternative and R1's default half, all "pending the Overtoad's ruling": data-client#222 (W1.4), recurrence#191 (W1.3 and W1.4's model half), canopy#722 (W1.6, W1.7), data#451 (W1.1a, W1.8), deploy#242 and recurrence#193 (W1.12), recurrence#192 (W1.5's service half) and ml#2164 (W1.9, W1.10). ml#2168 then recorded it, with the W5.1 review, in `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.4.1.
  - Phase 1's wave 2 merged on 2026-10-09 (ml#2195, canopy#732, canopy#733), canopy#733 applying R7 pending the ruling; W1.11 is done, and W1.13's release chain started on 2026-10-10 (XC-P12; §5).
  - **Phase 1 is done** (v1.15.0): W1.13's four releases are served and W1.14 shipped in recurrence 0.6.0 (2026-10-17). Every pin and floor that follows them is on `main` (XC-P12).
  - The Overtoad ruled R1–R8 as shipped, R5's amended band, W1.14 for 0.6.0, the dates and W5.8 (B) (§6 A1, A9), and DC-0.6's two numbers on 2026-11-03 (§5). P6 OD-2, canopy#685 call (a) and F-S10's data-client and cascor fixes remain.
  - P12 continues from `…0-11-1-published-servers-floors-next.md`.
- **`.claude/worktrees/curious-plotting-hummingbird` must never be swept.** It holds S-7, a cleartext copy of both backup passphrases (`…backup-arc-consolidated.md` L283). It also holds the only *in-backup* copy of `PASSPHRASE_OLD` (`…BACKUP-CERTIFICATION.md` L1683–1684).

### Scope & Timeframe

- **Timeframe.**
  - **Waves 0–1**: three to five weeks, a judgment (§7.1). Consensus rounds set the floor: at least 18 rounds of at least five agents, run one at a time, which take 9–18 days. Fix authoring between rounds, Overtoad sittings and merges fill the rest.
  - **Each Wave 2 lane**: its own exit.
  - **Long arcs**: to 2026-12.
  - **P12**: its own horizon is 2027-01-15. The Overtoad confirmed its dates on 2026-10-18: M0 2026-10-24, M1 2026-11-21, M2 and M3 2026-12-12, M4 2027-01-15.
- **Inputs.** Each extraction agent read its handoff in full and followed its references, in full or in part (each report's §0 says which).
  - P1: `…fold-in-pending.md` and `…backup-arc-consolidated.md`. Since then, `…round3-fold-in-pending.md` and then `…phase-b-merged-b9-next.md` have superseded the first.
  - P2: `HO/HANDOFF_2026-10-04_canopy-replay-player-fixed-and-live-verified-p2-items-2-to-7-next.md` and `…canopy-consolidated.md`. Since then, `…phase11-owed.md`, `…phase11-landed.md` and then `…phase12-owed.md` have superseded the first.
  - P3: `…round-42-consolidated.md`
  - P4 and P11: `HO/HANDOFF_2026-10-03_release-and-distribution-consolidated.md` and `HO/HANDOFF_2026-10-03_k8s-primer-consolidated.md`
  - P5: `HO/HANDOFF_2026-10-03_partition-arc-decision-12-consolidated.md`
  - P6: `HO/HANDOFF_2026-10-03_perf-lane-consolidated.md`
  - P7: `HO/HANDOFF_2026-10-03_logging-arc-consolidated.md`
  - P8: `…harness-consolidated.md`
  - P9 and P10: `HO/HANDOFF_2026-10-03_ci-budget-arc-consolidated.md` and `HO/HANDOFF_2026-10-03_ci-tools-reevaluation-consolidated.md`
  - P12: `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` (v1.2.0) and `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-PLAN-CONSENSUS-VALIDATION.md`. Since then, `…equities-p0-executed-go-verdict-p1-next.md`, `…p1-wave1-in-flight.md` and later handoffs have superseded P12's status; the current one is `…0-11-1-published-servers-floors-next.md`.
- **Size.**
  - The extraction reports hold 375 item IDs: P1 26, P2 41, P3 37, P4 46, P5 32 (plus P5-01a..j), P6 39, P7 42, P8 27, P9 17, P10 10, P11 3, P12 55. They also hold about 140 Overtoad-decision rows.
  - Validation added six item IDs and two cross-cutting items, all marked *(v)* in Appendix A.
  - Appendix B merges the rows that recur across paths. Appendix A places every ID in a tier, or records it as done; `util/ad-hoc/2026-10-04_plan_id_coverage.py` checks that every extraction ID appears in the plan (anywhere, so it does not check the tier).
  - Items that P12 added after extraction (F-S10/W1.14, F-P8, W5.8, W5.9, W5.10, W5.11) are placed under P12.

### Out of Scope

- **Executing anything.** This plan orders work; it does not perform it.
- **Authority.** These belong to the Overtoad:
  - host actions: backup tooling, `systemctl`, Duplicati, restarts and environment changes of running services, the stack trio;
  - secrets, repository settings (secret scanning, push protection, rulesets), Actions secrets, and Sentry project settings;
  - deleting branches or worktrees;
  - release cuts, and approving any deployment gate.
- **Merge grants.** A merge needs a grant given in the session that merges (§11 H-2). No handoff carries one, and neither does this plan.
- **Replacing the path handoffs.** Each path's handoff, together with its extraction report's §4, remains its operating manual. §10 lists where they are now wrong.
- **Tracking status.** Do not update item statuses in this file. Record outcomes in the path's own records, and re-plan after Wave 1.

---

## Goals

- **Stop the loss exposure.**
  - Get a backup running: Tier 2 now; Tier 1 through Phase B and Phase D.
  - Redeploy the watchdog.
  - Preserve every single-copy artifact before any cleanup.
- **Close the credential gaps.**
  - Make secret scanning real (XC-LEAKS).
  - Mitigate the Sentry capture now (XC-SENTRY), and fix F-S10 (the fixes §6 A1 accepts).
  - Write, validate and release the F-fixes; then move each consumer's image lock and environment.
- **Restart the release train** in an order the Overtoad can approve in a few sittings.
- **Spend Overtoad time in batches.** One packet (§6) replaces some 140 scattered asks.
- **Keep in-flight work from decaying.** That means the P7, P9, P5 and P8 reconciliations and rounds, and P3's owed validations.

### Success metrics

| Metric | 2026-10-05 (10:25Z) | Target | Source |
| --- | --- | --- | --- |
| Days since the last completed backup, any tier | 16+ (since 09-18) | 0, then ≤1 | `EX/extraction-P1-backup.md` §7 |
| Single-copy artifacts not yet preserved | ≥17 (§3, rows a–r) | 0 | §3 XC-PRESERVE |
| Public repos whose gitleaks has zero rules, or no gitleaks at all | 5 (ml, data, canopy, deploy; recurrence has none); 4 on 2026-10-10 (ml fixed by ml#2203) | 0 | §3 XC-LEAKS |
| Known credential-leak paths unfixed | 5 (round 42's Sentry capture; F-S10's relays through recurrence, cascor and canopy's pass-through of cascor's 409; F-S10's route into Sentry, by exception chain and log record); recurrence's relay is fixed from recurrence 0.6.0 (W1.14), for a service that runs it | 0 | §3 XC-SENTRY; XC-P12 |
| Running services on fixed observability/service-core | 0 (still 0 on 2026-10-10) | all | §3 XC-SENTRY |
| Open Cursor drafts with no recorded disposition | 115 open at 10:13Z on 2026-10-08 (ml 47, canopy 23, data 23, cascor 9, data-client 7, cascor-client 2, worker 2, deploy 2), none dispositioned then; 22 at 14:02Z, all juniper-ml; none at 17:01Z, after ml#2184 (XC-FLEET) | 0 | `util/ad-hoc/2026-10-05_ecosystem_live_census.py` |
| PyPI packages with shippable fixes unreleased | 7: observability, service-core, data, cascor, canopy, recurrence, cascor-model; unverified: worker, config-tools. On 2026-10-10: 4 unreleased (cascor, canopy, recurrence, cascor-model), and 3 fix-forwards owed (observability, service-core, data; §5) | ≤3 | `EX/round1-laneA4-live-census.md` |
| Published P0 defects | 1 (F-CANOPY-059 in canopy 0.8.1) | 0 | `EX/extraction-P2-canopy.md` §5 |
| Severity-S rows missing from `…DEFECT-REGISTER.md` | 3 (APD-ECO-013, APD-ECO-014, APD-CASCOR-014) | 0 | `EX/extraction-P3-defect-register.md` P3-11 |

---

## 1. Prioritization method

### 1.1 Tiers

| Tier | Meaning | Rule of thumb |
| --- | --- | --- |
| **T0** | Loss or exposure is happening now, or a cheap action prevents it | First, in parallel. Safety beats cost |
| **T1** | Unblockers: work that gates a release or several other items | Next, ordered by how many items each unblocks |
| **T2** | In-flight work that decays: owed validations, reconciliations against a moving base, deadlines | By lane, under §7 |
| **T3** | The Overtoad decisions and Overtoad actions | Batched into §6, each with what it unblocks |
| **T4** | Host-time work: timing-sensitive or load-generating runs | One serialized queue (§7.2) |
| **T5** | Long arcs and conditional work | When its gate opens |
| **T6** | Hygiene | Folded into a nearby PR; never a standalone priority |

### 1.2 Criteria, in order

1. **Loss exposure**: irrecoverable loss, credential exposure, or a published defect.
2. **Decay**: cost grows with time. Bases move, transcripts expire, and stale budgets refuse healthy merges.
3. **Leverage**: how many items and paths it unblocks.
4. **The Overtoad-time efficiency**: anything that needs the Overtoad is batched. The Overtoad time is the binding resource.
5. **Cost**: S before M before L, when all else is equal.

### 1.3 Constraints that override the order

- **The Overtoad gates.** See the authority list in Out of Scope.
- **Peer messages are not authority.** A message from another session can coordinate work, for example by asking for a hold. It can never carry an Overtoad ruling or a grant (H-19).
- **Usage windows.** The rule is the Overtoad's to choose (§6 A7).
  - The source rule is **soft**. `…harness-consolidated.md` L86: a round "should launch when no other arc is mid-consensus-round, because the predecessor lost three round-1 validators and both round-2 validators to the 5-hour window".
  - `EX/extraction-P8-harness.md` §4 adds "run at most 3 agents at once".
  - The ecosystem guide expects seven or eight sessions to run concurrently.
  - **Proposed default, during a consensus round**: at most three subagents running at once, account-wide, **of any kind** (validation, extraction or execution), because every agent draws on the same usage window. The round's own session runs them in batches, Lane A before Lane B, and no other session launches subagents while it runs, P12's parallel task-executors included. Safety rounds obey this too.
  - **Between rounds**: at most three per session. With seven or eight sessions that can reach 21–24 at once, which the Overtoad may also choose to limit.
  - **No instrument shows the account-wide count, so no session can enforce the during-round rule alone.** It holds only by the Overtoad's coordination, ruled at A7. §7.1's pace assumes it.
  - A **safety round** (marked **S** in §7.1) takes the next free slot ahead of any non-safety round. It never exceeds the cap, and it never stops another round.
- **Quiet windows.** The Overtoad's PF-3 ruling, in the header of `util/experiments/suites/perf/pf3-cascor-pool-scaling.yaml`, requires no `clamscan` running and a 1-minute load that **stays** under about 6, with a sampler beside it, for one pass of about 7 h. On 2026-10-04 around 21:00Z the host was not quiet: `clamscan` had run for about 10 h, and the load was 3.4–4.5 on 16 cores.
- **File contention.** Several paths edit the same files (§8), and whole-file signed uploads clobber each other.
- **The sweeper.** The Overtoad's sweeper arms any open PR, so validate before you open one.

---

## 2. State at a glance

| Path | State (as of 2026-10-05T10:25Z) | Next item | Tier |
| --- | --- | --- | --- |
| P1 backup | No backup has completed since 09-18. Phases A and B are on `main` (ml#2199, 2026-10-09): `…INTEGRATED-DESIGN.md`'s §8 STOP is cleared, and retention is suspended through recovery (Overtoad ruling 2026-10-08). B9 merged (ml#2203). P1-01..04 are done (ml#2134); #2129 is closed. The watchdog's `--backup-id 2` deploy is unverified (Overview 1). `…PHASE-B-CONSENSUS-RECORD.md` is on `main` (ml#2179, ml#2199), not yet gated (S0.3). | The Overtoad sitting (§4); P1-18 after Phase C | T0/T1 |
| P2 canopy | The replay fix shipped in canopy 0.9.0 (10-17) and 0.10.0 (11-15). `…E2E-VALIDATION-EVIDENCE.md`'s Phase 10 (ml#2157) filed F-060..067 (P1 064; 065 awaits a ruling) and recorded 061/062 FIXED by canopy#685; Phase 11 (ml#2183) recorded P2-05's census (F-058 live, F-068 filed; 23 open, 7 P1). P2-06 merged as canopy#731 (10-09; evidence: ml#2196); Phase 12 is owed (`…phase12-owed.md`). Y2 wave 2 stalled at round 15 (W1.10 and W1.12 landed parts; XC-P12). | P2-03; Phase 12 | T0/T1 |
| P3 defect register | P3-07 merged on 11-08 (ml#2523) and shipped in R-OBS-SC-2 (observability 0.4.2, service-core 0.7.2; 11-09). data 0.17.0 shipped without P3-03 and P3-09, and R-DATA-2 is owed (Overtoad ruling 2026-10-10; §5). The data fix-forward branch has no PR: 2 ahead and 24 behind `v0.17.0` (26 behind `main` after data#479), and data#454 and data#475 also edit three of its files. Three S rows are unfiled. APD-ECO-016 filed FIXED 11-15 (ml#2576); data's fix waits for 0.18.0. | S0.4; P3-01 | T0 |
| P4 release | Served on 10-10: observability 0.4.1, service-core 0.7.1, data 0.17.0. All five then gated were served by 10-25: model 0.4.0, data-client 0.6.0, ci-tools 0.9.1, data 0.17.1, cascor 0.12.0. P12 added canopy 0.9.0, recurrence 0.6.0–0.8.1, model 0.5.0–0.6.0, juniper-ml 0.11.0–0.11.4, recurrence-client 0.3.1. Then cascor 0.13.0, R-OBS-SC-2 (11-09), juniper-ml 0.11.5, cascor 0.14.0 and canopy 0.10.0 (11-15). R-DATA-2 is owed. P4's Wave 4 waits on Docker Hub secrets (10-10). | §5's cuts | T1 |
| P5 partition | Spec v3 has not started. #434's round-3 fixes exist only in a worktree. ml#2064 is fixed: since ml#2381 (10-28), a cascor run's eval scalars are its labeled final evaluation. | S0.1 row c; P5-01 | T1/T2 |
| P6 perf | Every perf PR has merged. PF-2 axis 1 needs a cascor field; PF-3 needs a quiet window. APD-ML-002's cascor train / val half merged under the Overtoad's rulings of 10-26 (ml#2369, 10-27; XC-P12), and its `test_*` columns (ml#2381, 10-28); a run filled `test_accuracy` on 10-30, and the register row closed 11-01 (XC-P12); 003..006 wait on one owner menu. | P6-01 | T2 |
| P7 logging | Round 2's reconciliation is not on `main`. A static replication of P7's marker census finds 39 consumers (`util/ad-hoc/2026-09-22_p04_log_marker_census.py` itself was not run). P2.1 has not started. #679 is live at non-default levels. | P7-01 | T2 |
| P8 harness | v3 is on `main` (ml#2110). Round 2 has not been relaunched. Inventory and round-1 transcripts expire from about 10-22. | P8-10; P8-03 | T2 |
| P9 CI budget | P9's round 6 was launched on 09-23 and killed before reporting. Budgets were last measured 09-22/23; four sit at the 3300 s ceiling. The weekly lockfile PR exists (ml#2154, 2026-10-05 08:32Z), so P9-14 can run. | S0.10 (P9-13); P9-14 | T0/T2 |
| P10 ci-tools | The banner edit is owed at its new path. The recurrence 6f floor can start now. X7 is undiagnosed. | P10-04 | T2 |
| P11 k8s | Closed in juniper-ml: ml#2101, then moved to the private juniper-k8s (ml#2104). | — | — |
| P12 equities | 2026-10-25: Phase 1 is done. W1.13's releases are served and W1.14 shipped in recurrence 0.6.0 (10-17), then the pins and floors. The Overtoad ruled most of A1 and A9 on 10-17/18. P12's W5 items are on `main`; their model and service halves ship in recurrence 0.7.0/0.8.0 and model 0.5.0/0.6.0, and W5.7 (data#486) waits for R-DATA-2. juniper-ml 0.11.0–0.11.5 carry the floors; client 0.3.1 served (10-27). W0.1 ran 11-04 (XC-P12). | R-DATA-2, as data 0.18.0 (Overtoad ruling 11-03; §5); §6 A1 | T1/T2 |

---

## 3. Cross-cutting items

Each item spans paths and replaces the per-path rows listed in Appendix B.

### XC-PRESERVE (T0): copy every single-copy artifact before any cleanup, reboot or expiry

| # | Artifact | Where | Lost by | Path / item |
| --- | --- | --- | --- | --- |
| a | Phase B's commits are on `main` (ml#2199) and in two bundles in `Juniper/backups/`. Still single-copy: round 3's untracked drafts and `util/ad-hoc/2026-10-04_ml2115_fix_forward/` (`…phase-b-merged-b9-next.md`). The earlier `wip/backup-phase-a` (`6a1514e4`) stays too: its carry was not checked | `.claude/worktrees/sorted-stargazing-garden`; `…/cached-swinging-summit` | Sweep. The bundles and Tier 2 hold only the committed half | P1 hazard 1 |
| b | Phase B lane reports. Done for rounds 2–7: `…PHASE-B-CONSENSUS-RECORD.md` holds every report verbatim (ml#2179, ml#2199), and `util/ad-hoc/2026-10-05_reassemble_phase_b_record.bash --check` reproduces it. `golden-floating-willow`'s loose copies are not the durable copy (`…phase-b-merged-b9-next.md`) | `main`; loose copies untracked in `golden-floating-willow` | — (done) | S0.3's after-the-fact read |
| c | #434's round-3 test and changelog fixes, uncommitted | `worktrees/juniper-data--fix--arc-agi-task-ids-unicode-429--20260923-1422--ce436819` | Sweep (it sits outside the ten repos) | P5-09 |
| d | Lane A's four reconciliation hunks | `.claude/worktrees/temporal-snacking-zebra` | Sweep | P7-01 |
| e | Y2 wave-2 state: rounds 1–15 and the frozen commit bodies | `.claude/worktrees/idempotent-jumping-sparkle` and the two Y2 worktrees | Sweep | P2 Lane B |
| f | Canopy commits `78c057e2`, `26bf27b3`, `96e7b105`, `b07943d6`, held only in reflogs and worktree HEADs (REST does not have them) | canopy worktrees (in `.git`, so in Tier 2 once it runs) | Sweep | P2-22 (O2) |
| g | Four executor spec files and `primer-venv` | the tmpfs scratchpad of session 2fba4397 | Reboot | P3-02 |
| h | The raw P0.1 profiling corpus (32 `.prof` files) | `~/.local/state/juniper-experiments/p01-logging-at8065ca0f-v3/prof/` | Disk loss | P7 hazard 4 |
| i | 103 audit evidence files, including the frozen `equities_seq-6.0.0-15505731cba5b86d.{npz,meta.json}`; a second npz is in `.amp/in/scratch/data-store/` | the git-excluded `.amp/in/` of the primary checkout | `git clean -x`, re-clone | P12 hazard 3 |
| j | Transcripts behind `…GROUNDING-INVENTORIES-RECORD.md` (do these first) and behind P8's five round-1 reports | `~/.claude/projects/…` | Expiry from about 2026-10-22 20:40 CDT | P8-10 |
| k | Transcripts of two rounds archived nowhere: the round 1 of `…RECOVERY-PLAN.md` (three lanes), and Phase A's narrow lane | `~/.claude/projects/…` | Expiry about 11-02. `…INTEGRATED-DESIGN.md` release limit 2 requires a verbatim record merged to `main` before any transcript purge (`…RECOVERY-PLAN.md` L224) | Its own archive PR, not P1-10's |
| l | Transcripts that P3's archiver (`util/ad-hoc/2026-09-24_archive_round42_reports.py`) re-verifies (09-23/24 sessions) | `~/.claude/projects/…` | Expiry about 10-23 | P3-04 |
| m | P6 retained state: the baselines `~/.local/state/juniper-experiments/baselines/{pf1-2026-09-04,pf1-2026-09-04b,pf1-2026-09-23-blas2,cascor-micro}`, the `…0d2d826b` pin and `…67d7ea35` cap64 worktrees, and the `shadow-ec-cap64/juniper-cascor` symlink | host | Sweep, disk loss | P6 hazards |
| n | P9 lane scratch: 109 `.py` files, 8 of them tracked, on which the 857 and 733 readings rest | `.claude/worktrees/ancient-yawning-biscuit` | Sweep | P9-16 |
| o | P10's untracked files | the `luminous-inventing-crystal` worktree | Sweep | P10-06 |
| p | Contents never verified: `cryptic-juggling-truffle`'s staged copies; `rippling-wobbling-torvalds` | worktrees | Sweep | P4-23, P5-31 |
| q | This plan's own files. Done for the record's 81 files (ml#2214, 2026-10-10). v1.13.0's and v1.14.0's files ride v1.14.0's PR; `unified-orbiting-fountain`'s copies are stale and are not a source (`EX/round13-laneB1-safety.md` R13B1-02) | `.claude/worktrees/concurrent-gathering-biscuit`, untracked until v1.13.0's PR merges | Sweep | — |
| r | The F-058 census v2: six scripts (`2026-10-04_f058_census_v2_{shim,synth_app,synth_check,live,debug_probe,analyze}.py`) and `run/` (live transcript, logs, host load, synthetic check, `2026-10-05_RESULTS.md`) | `~/Development/python/Juniper/backups/2026-10-05_f058_census_v2_final/`, outside every repo | Disk loss | Done except its manifest (ml#2183, merged 2026-10-08, with logs; §4 Wave 2): S0.1's actor writes the source's sha256 manifest against the merge (`EX/round11-laneB2-schedule.md` R11B2-13) |

**Method** (validation rounds 1–10):

- **One actor per row.**
  - Each row goes to a session started **inside** that worktree, because isolated sessions are refused git in other worktrees, or to the Overtoad.
  - Do the tmpfs row (g) first.
  - Copy the transcript rows (j, k, l) **locally** now, because they expire.
- **Preservation copies are local and never public.**
  - Copy to an Overtoad-named durable target that is not backup media. Nothing under `/mnt/Backups/Ubuntu/` may be written.
  - Prefer the nvme root `/`, because `/home` is on a different disk.
  - Use an age-encrypted archive if a copy leaves the host.
  - A `wip/` preservation branch is never pushed to a public repository, and all nine are public.
- **Rows meant for `main` get there only through their own PRs.**
  - Row a's commits and row b's rounds 4–7 went through P1-10 (ml#2199).
  - Row k gets its own archive PR: the lane reports' final text, extracted from the transcripts. The transcripts themselves never go into a repository (H-21).
  - Rows c and d go through P5-09 and P7-01. Row r went in through P2's Phase 11 (ml#2183), logs included; S0.13's after-the-fact read covers it, A10 rules on the logs, and later evidence follows §4 Wave 2's rule (`EX/round10-laneB1-safety.md` R10B1-15).
- **Each such PR needs:**
  - an Overtoad-approved file list;
  - before every signed upload, because each one publishes at once, a local scan of scratch copies of exactly the files being pushed, plus every other text the session publishes, as files: the commit message, the PR title and body, and any comment, review reply or Release body.
    - Paths and ref names are public too and the gate never scans them, so the pushed file list, the branch name, any Release title and tag name, and any issue title and body go into a file as well (`EX/round9-laneB1-safety.md` R9B1-14; `EX/round10-laneB1-safety.md` R10B1-14).
  - The scan uses `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py --scan-dir`, given once and run unpiped, because a pipeline reports its last command's status. **Only exit 0 passes.** Exit 2 means it found something not accepted, and exit 3 means the gate could not run; both block the push.
  - A finding the session has read on its lines, and judged not to be a credential, may be accepted with `--accept KEY`. KEY is exactly as the gate prints it, `PATH:LINES:COLUMN:RULE:HASH`. LINES is the line, or START-END when the match spans lines, and the value can sit on the last of them. HASH covers the matched lines, so an edit invalidates it. The PR body lists each accepted KEY.
    - The line read's KEY mode prints every line of the KEY's range whole, masked, with the finding's offset (`EX/round12-laneB1-safety.md` R12B1-10).
  - A read of every added line that names a credential (a B9 name or an env-style name, below) for a value beside, above or below it, whatever the gate says, because the gate is a screen and each round has found forms it misses. For a PR that carries backup-arc or transcript-derived text (P1-09, P1-10, row k, and row r's census files), a read of every added line.
    - This plan's own PR (row q) carries agent-written reports, written under briefs that forbid real values: it gets the named-line read, and every line an `--all` pass counts as random-looking (`EX/round10-laneB1-safety.md` R10B1-16).
    - A value of words or symbols scores 0, and so does a short random value (under about 20 characters), so that count is a selector, not a proof (`EX/round11-laneB1-safety.md` R11B1-02). Since round 12 it counts a hex key of 32 or more digits and a UUID, which scored 0 before (`EX/round12-laneB1-safety.md` R12B1-11).
  - Read without printing a value. `util/ad-hoc/2026-10-05_masked_finding_shape.py --names` lists every such line in a set of scratch copies, and every line that carries a credential with no name (`aescrypt`, `openssl`'s password arguments in shell or argv-list spelling, a private-key line, the refusal texts).
    - It prints each listed line whole, the nearest non-blank line above it and the five non-blank lines below it, masked (`EX/round9-laneB1-safety.md` R9B1-02, R9B1-08..10; `EX/round12-laneA-reprobe.md` R12A-08; `EX/round12-laneB1-safety.md` R12B1-05, R12B1-14).
  - Round 10 found that read blind where text followed the name, or the value sat three lines down, or a name was written as separate words, and found it printing some values in clear (`EX/round10-laneA-reprobe.md` R10A-01, R10A-02; `EX/round10-laneB1-safety.md` R10B1-02, R10B1-03, R10B1-07).
    - Its docstring now states its contract in four clauses: what it lists; each listed line whole, with the nearest non-blank line above and the five non-blank lines below; every run of letters, digits or other characters masked on every printed line; and how it numbers lines and what it refuses.
  - Round 11 found the read printing windows rather than lines, numbering lines unlike the gate, missing dotted and three-word names and passing an empty root (`EX/round11-laneA-reprobe.md` R11A-02; `EX/round11-laneB1-safety.md` R11B1-01..04, R11B1-08). It was fixed, its masking now covers punctuation (`EX/round11-laneB1-safety.md` R11B1-02), and a mutation run shows the regression's contract check catching each of 23 mutants of it (`EX/round11-reconciliation.md`).
  - Round 12 found 23 more mutants that survived both checks, 20 of them distinct since both lanes found three (`EX/round13-laneA-reprobe.md` R13A-05), each breaking a part of a clause no case exercised (`EX/round12-laneA-reprobe.md` R12A-01; `EX/round12-laneB1-safety.md` R12B1-01..04, R12B1-11).
    - It also found a name's words kept in clear printing any value that is or contains a credential word, such as a weak passphrase built on one (`EX/round12-laneA-reprobe.md` R12A-02; `EX/round12-laneB1-safety.md` R12B1-06).
    - And, in `EX/round12-laneB1-safety.md`: KEY mode reading through a symlink, hanging on a FIFO and printing windows that missed a value (R12B1-04, R12B1-10); `openssl`'s argv-list spellings, `-password` and `HTTP_AUTHORIZATION` unlisted (R12B1-05); and hex keys scoring 0 (R12B1-11).
    - Each is fixed. Names are masked like everything else, so nothing prints in clear but blanks. KEY mode prints its range's lines whole and refuses by `lstat`. (Round 12 also printed `names=` and `markers=` counts; round 13 removed them.)
    - Each is pinned: the contract check has a case per surviving mutant and checks that no printed line shows a character in clear. `util/ad-hoc/2026-10-08_line_read_mutation_run.py`, kept so the claim can be re-run, shows the check catching all 57 entries of `EX/round12-mutants.json` (53 distinct reads; R13A-05): round 11's 23, round 12's 23 and 11 of the new code (`EX/round12-reconciliation.md`).
  - Round 13 found 17 more mutants that survived both checks (`EX/round13-laneA-reprobe.md` R13A-01..04; `EX/round13-laneB1-safety.md` R13B1-03..07). It also found, in `EX/round13-laneB1-safety.md`, a `names=` count that restored a credential word inside a value (R13B1-09), a malformed KEY echoed in clear on stderr (R13B1-10), and env-style names the gate reads that `--names` did not list (R13B1-08).
    - Each is fixed (`EX/round13-reconciliation.md`). The read prints no `names=` or `markers=` count, and only ASCII spaces and tabs print as they are; every other blank prints as a tag (R13B1-14). `BAD KEY` names the keys-file line or the argument's position and prints the masked shape only, and the keys-file is checked by `lstat` as a KEY's file is (R13B1-11). KEY mode names a START after its END and refuses a column past the line (R13B1-17).
    - Env-style names may start after underscores, and bare upper-case `TOKEN=`, `PASSWORD=` and `SECRET=` lines are listed. A refusal names the file and the reason on stderr.
    - Each is pinned. Both checks read stderr as well as stdout, apply the in-clear and planted-value tests to it, and check each output line's prefix against its exact form (R13B1-03, R13B1-04): each line's form, not each field's value, as round 14 showed (R14B-01, R14B-02, below). New cases cover `-passin` and `-passout`, KEY paths with `..`, an absolute path, a symlinked `--root` and line 0, and two listed lines in one window, with no line number printed twice in a file's group.
    - The mutation run counts every entry, and an entry with no replacement is BUILD-FAIL (R13B1-12). Over `EX/round13-mutants.json` (81 entries, deduplicated by the read each builds), the baseline passes and all 81 are caught (`EX/round13-reconciliation.md`).
  - Round 14 found 12 more mutants that survived both checks, all pins (`EX/round14-laneB-attack.md` R14B-01..07; `EX/round14-mutants-laneB.json`, re-run by round 14's reconciler: 12 built, 12 distinct reads, 12 SURVIVED). They fall in four classes:
    - numeric fields held to their form, not their value: `random-looking=`, `offset=` and the summary's counts could carry up to eight of a line's digits;
    - refusal reasons held by their first words, with a whole-value planted test: a NUL or column refusal could carry all but one character of a line;
    - one malformed KEY shape, with no colon: a YAML or JSON line could print in clear;
    - layouts planted once: lower-case prefixed `TOKEN`, `SECRET` and `API_KEY` names, `-pass`'s spellings after a double quote or as argv items, a run of two or more tagged blanks, and a KEY whose END is past the file's end.
  - By the Overtoad's rulings (2026-10-10: a round whose only MAJORs are pins may end validation; 2026-10-24: correct and land, with no round 15) these are **listed limits of the checks**, written into the read's docstring. The frozen read does as its clauses say on each (`EX/round14-laneB-attack.md`'s demos), so the limit is on what the checks would catch. Any edit to the read re-runs the mutation run over `EX/round14-mutants-laneB.json` as well, and an edit to one of those parts adds its case first.
    - Round 14 also found the mutation run's accounting open twice. An entry with the id `BASELINE` took the baseline's branch, unbuilt and in no tally, and an id `..` wrote outside `--out` (R14B-08); a JSON object holding one id twice lost an entry (R14B-09).
    - Both are fixed: such an entry is BUILD-FAIL, a file with a repeated member name is refused, and the run fails unless its tallies add up to the entry count. Over `EX/round13-mutants.json` the baseline passes and all 81 are still caught (`EX/round14-reconciliation.md`).
    - And two more limits of the read, now in its docstring: the PATH field prints a file's name as it is, control characters included (R14B-10), and `--names` misses a lower-case bare key and a URL query's `authid` (R14B-11; the gate's list below).
  - `--all` prints every line, masked, for the every-line read. For files a PR changes, copy each changed hunk with ten context lines (`git diff -U10`), so that a name above a changed value comes too, and check the read's count of files against the PR's changed-file list: the read refuses an empty root, but not a short one (`EX/round11-laneB1-safety.md` R11B1-08).
- **The gate is a screen, not a proof of absence.** Its docstring lists some of what it does not cover: prose, a value on a different line from its name, a credential written with no name beside it, and names outside its sets, among others. It runs two scans and reports their union (rewritten after each of rounds 4–9).
  - Scan 1 uses gitleaks v8.30.1's default rules, with no repository allowlist. CI runs gitleaks-action's 8.24.3 with each repository's own allowlists.
  - Scan 2 uses interim rules on their own, without `[extend]`. With `[extend]`, the default global allowlist would drop any value that starts "true", contains "false" or ends "null".
  - Its B9-class rules match B9's names (`PASSPHRASE`, `SETTINGS_ENCRYPTION_KEY`, `DUPLICATI_WEB_CREDENTIAL`, `webservice-password`) in any case, with `_`, `-` or no separator inside the three multi-word names (`--settings-encryption-key`, `settingsEncryptionKey`), any prefix, and `_` or `-` suffixes.
  - They match `=` or `:` after a quoted (also JSON-escaped) or bare key, a code span, a `**bold**`, `*italic*` or `__underscored__` label, or a parenthesized qualifier (`PASSPHRASE (tier 2):`); and a type annotation, unions included (`passphrase: str | None =`).
  - They also match a space after a command-line flag; `aescrypt`'s argv, as a command line or a list; a table or pipe row whose first cell is a short label; a quoted pair (argv lists, SQL `Option` rows); and Duplicati's `"Name"`/`"Value"` settings, in JSON or a Python dict. B9's own `NAME=` text misses all of these but a bare `NAME=`.
  - Scan 2 also carries line-bounded rules for env-style credential names (`*_API_KEY`, `*_API_KEYS`, `*_TOKEN`, `*_PASSWORD` and `*_SECRET`, as assignments, `environ["X"]` subscripts, JSON-list values, labels and table rows) and for the three refusal texts that quote an API key verbatim (F-S10), in their plain form and behind blanks, one or two backslash escapes and numeric HTML references (`EX/round9-laneB1-safety.md` R9B1-07).
  - The default rules' separators cross line breaks, so an empty `JUNIPER_DATA_API_KEY_FILE=` line hid the key below it (`EX/round7-laneB1-safety.md` R7B1-02).
  - What it is tested on is the case list of `util/ad-hoc/2026-10-05_gate_regression.py`. Variants of those forms (other quoting, escaping, separators or wrappers) can still be missed, which is why the line read above is required.
  - Every B9-class rule matches within one line; only the Name/Value rules span line breaks, at most three.
  - An empty `PASSPHRASE_FILE=` swallowed the secret after it: in round 6 on the next line (`EX/round6-laneA1-gate.md` R6A1-01), in round 7 on the same line (`EX/round7-laneA-reprobe.md` R7A-01), in round 8 when the second name had a prefix or followed with no blank (`EX/round8-laneA-reprobe.md` R8A-01), and in round 9 whenever the `_FILE` key itself followed a separator, because the path skip dropped the whole match (`EX/round9-laneB1-safety.md` R9B1-01).
  - A dedicated rule finds an assignment that starts right after another one's separator, with or without a blank and with any prefix, and since v7 the path skip no longer applies to a match that holds a second assignment.
  - Like B9, they skip placeholder values, but only when the whole value has a placeholder shape (`<name>`, `$VAR`, `${VAR:-}`, `{x}`, `***`, `Field(default=None)`, and `your-…` ending `here`, `key` or seven other words), is itself a credential name, or is a credential name assigned such a placeholder (an example's swallowed half; `EX/round9-reconciliation.md`, row 3).
    - Under an env-style name they also skip a value of lowercase words joined by hyphens, which is prose (`EX/round9-laneB1-safety.md` R9B1-11), and with it a single lowercase run of any length (`EX/round10-laneB1-safety.md` R10B1-05).
  - They skip the value of a key ending `_file`, `_path` or `_dir` (or with `-`) when that ending closes the key, before its separator or cell, or before a blank and a path, and no second assignment follows in the match. So a real value shaped like a placeholder, a name or prose is skipped, a known limit (`EX/round6-laneA1-gate.md` R6A1-10); the line read lists it.
  - Round 10 listed more misses, each of which the line read lists: a B9 name written as separate words in a label or table row, an `openssl` password quoted or after `-k`, the swallow with `:` for `=`, a path key's value that starts at a JSON `\n` escape, a `$`-led mixed-case value after an empty path key, a value wholly in braces, and a single lowercase run under an env-style name (`EX/round10-laneB1-safety.md` R10B1-03..05).
    - It over-reaches on an argv list or tuple holding a path key and a path, and on a compose item whose path holds a query-style `=` (`EX/round10-laneB1-safety.md` R10B1-06); `--accept` clears each after reading.
  - Round 11 listed more: a Kubernetes `value:` before its `name:`, now inside the read's contract (it prints the line above); and, outside it too, `openssl`'s value on a continuation line, a `.netrc` line or a lowercase password key assigned words, and `http.client`'s refusal text (`EX/round11-laneB1-safety.md` R11B1-11; `EX/round12-laneA-reprobe.md` R12A-09). The contract check's `--all` cases now hold all of these (R12A-14).
  - Round 12 listed more: `openssl`'s password as an argv-list item, pkcs12's `-password`, and the `Authorization` header plain or as `HTTP_AUTHORIZATION`, which the read now lists; and an env-style name with a digit after its credential word or a kebab-case key, which neither lists (`EX/round12-laneB1-safety.md` R12B1-05, R12B1-12).
  - Round 13 listed more, which neither lists: `openssl`'s `-pass=pass:` and `--pass=pass:`, an argv item with a string prefix, a camel-case header key and `DB_PASS=`, now among the read's listed limits (`EX/round13-laneB1-safety.md` R13B1-13); and, for the read, a `--root` under a symlinked ancestor (R13B1-17).
  - Found by round 13's reconciler, and a listed limit: KEY mode reads any line that has a KEY's form as a KEY, and a refusal names the KEY's path part, as clause 4 requires (R13A-04). So a line of an env file or a log that happens to end like a KEY prints its path part in clear. `--keys-file` holds only the gate's own KEYs (`EX/round13-reconciliation.md`, R13B1-10's row).
  - Round 14 found more that `--names` does not list but the gate reports when the value looks random, so KEY mode reads them: a lower-case bare key (`password:`, `token:`, `api_key =`) and a Duplicati `TargetURL` whose query holds an `authid` (`EX/round14-laneB-attack.md` R14B-11). Assigned words, the bare key is in neither (round 11's limit).
- **The gate fails closed.**
  - It pins gitleaks v8.30.1 by the tarball's sha256, re-verified on every run.
  - It refuses (exit 3) a missing or empty directory, a symlink, a non-regular file, an unreadable file or directory, a file that is not UTF-8 text (a UTF-16 or UTF-32 byte-order mark included), a line over 20,000 bytes, and a second `--scan-dir`. The scanner would skip the first kinds silently and read an over-long line in pieces.
  - It stages every file as flat text parts under the scanner's 100,000-byte read chunk, numbering lines by LF as `sed` does. Each part repeats the previous part's last lines: up to 9 when they fit in 20,000 bytes, and never fewer than 3. So a match spanning up to 9 line breaks (3 when the lines are long) is never cut at a part boundary. No path allowlist and no source-root `.gitleaksignore` applies; a pushed `.gitleaksignore` is scanned as text.
  - It runs a canary of thirty-two planted classes through the same staging and scans, and every class must be found.
  - It passes `--ignore-gitleaks-allow`, so an inline allow marker hides nothing.
  - It accepts only the scanner's "clean" and "leaks found" exit codes, each with a matching JSON report, and it requires the scanner's byte count to equal the staged bytes.
  - Each run works in its own directory, so two runs never share a report.
- **Measured 2026-10-08, gate v7** (`EX/round9-reconciliation.md`, `EX/round10-reconciliation.md`, `EX/round12-reconciliation.md`):
  - `util/ad-hoc/2026-10-05_gate_regression.py` builds 181 cases from rounds 4–12, checks of the line read and of its contract among them, and all 181 behave as expected on round 12's final tools. This plan's own PR passes with one key accepted after reading: a placeholder example quoted verbatim at L29 of `EX/round8-laneB1-safety.md`.
  - On 40 real backup files the gate raises 49 findings in 13 files, each with its own `--accept` key, the same keys as gate v6. By shape none is random-looking: `EX/round7-laneA-reprobe.md` classified v4's 37, `EX/round7-reconciliation.md` v5's eight new ones and `EX/round8-reconciliation.md` v6's six, with `util/ad-hoc/2026-10-05_masked_finding_shape.py`.
  - Re-measured 2026-10-10 on round 13's final tools: the gate's rules are unchanged (`4e2158c8b6fc15e8`), the regression's 181 cases all behave as expected, and the gate on the 40 real files of round 6's sample gives the same 49 keys as v6 (`EX/round13-reconciliation.md`).
    - Round 14's reconciliation left the gate unchanged. In the regression it renamed only three synthetic keys, which CodeQL had read as credentials on v1.14.0's PR, and it re-ran the regression on its edited read, harness and regression (`EX/round14-reconciliation.md`). The scan of the PR that lands v1.14.0, with v1.13.0's changes, is recorded in that PR's body.
- **The scan gates every public push, permanently.** CI scans only commits that are already public. The tool reached `main` with this plan's record, ml#2214 (2026-10-10; §9).
- `util/ad-hoc/2026-10-04_markdown_secret_shape_scan.py` is a tripwire, not a screen.
- **Row f is the Overtoad's O2 ruling.** Provenance refs need the original SHAs.
- **"Done" means a sha256 manifest of the source that matches the preserved copy.**
- **Until every row is done, no worktree cleanup runs anywhere** (XC-CLEAN).

### XC-LEAKS (T0, *(v)* found during validation): make secret scanning real

**Measured on 2026-10-04:**

- **Zero-rule configs.** Each `.gitleaks.toml` in juniper-data, juniper-canopy and juniper-deploy defines no rules (0 `[[rules]]` and 0 `[extend]`, re-read on 2026-10-10), and each finds 0 of 1 planted tokens. juniper-ml's did too, until ml#2203.
  - Instrument: gitleaks v8.30.1 run on scratch copies of each `main` config.
  - CI's gitleaks-action v3.0.0 defaults to gitleaks 8.24.3, which auto-loads the repository's config and has no fallback for empty rules.
- **Configs that work.** juniper-cascor and juniper-cascor-client extend the defaults, and so does juniper-ml since ml#2203 (2026-10-10), with 32 commit-scoped ignores; its `workflow_dispatch` rescan is green.
- **No gitleaks at all.** juniper-recurrence has no config, no workflow step and no hook.
- **GitHub's native scanning.** Secret scanning and push protection are on in eight repositories and **off in juniper-deploy**. `secret_scanning_non_provider_patterns` is off in all nine.
- **What CI rescans.** The action scans only a PR's own commits (`base^..head`), and a push scans one commit. But a `schedule` or `workflow_dispatch` run scans full history.
  - juniper-data runs a daily cron. Eight of the nine repositories run the action on `workflow_dispatch`, all but recurrence (`EX/round6-laneA2-claims.md` R6A2-04; `EX/round7-laneA-reprobe.md` R7A-05).
  - In juniper-data, juniper-canopy and juniper-deploy those rescans use zero rules today (juniper-ml's did until ml#2203). juniper-cascor and juniper-cascor-client extend the defaults, and juniper-cascor-worker and juniper-data-client have no config, so their rescans use the default rules.

**Work, in this order.** The order matters. Every history rescan runs with `-v`. juniper-data's daily scheduled run scans full history. gitleaks-action v3.0.0 runs it with `-v` hard-coded (`src/gitleaks.js` L96 at `e0c47f4f`), so each hit's file, line and commit print in the public job log.

Its job summary also links each hit as a public `blob/<sha>/<file>#L<line>` URL (`src/summary.js` L30; `EX/round3-laneB-attack.md` R3B-03). Rules must not reach that run, or a `workflow_dispatch` run in any of the eight, before the hits are rotated.

| Step | Who | What |
| --- | --- | --- |
| 1 | Session | Local full-history scans of each public repository (`gitleaks git`) on a fresh `--mirror` clone, with the defaults, the gate's interim rules and the exact config step 3 will ship, each on its own, under both v8.30.1 and CI's 8.24.3 (note 1). Report to an owner-only `0600` path, created before the scan (note 1), outside every repository; shared records carry counts and rule IDs only |
| 2 | The Overtoad | Rotate every real hit. A baseline file needs an Overtoad ruling |
| 3 | Session | Per repository, an ordinary validated PR: `[extend]` with `useDefault = true`, plus the B9-class rules (`…RECOVERY-PLAN.md` B9; P1-11), required because the defaults miss the passphrase class, written so that the config passes the gate (note 3). `GITLEAKS_VERSION: 8.30.1` in the action's env. Recurrence also gets a gitleaks step, a config and P1-11's pre-commit hook. juniper-data goes last (note 2) |
| 4 (independent) | The Overtoad (§6 A3) | Secret scanning and push protection in juniper-deploy; non-provider patterns in all nine repositories. GitHub's alerts are private, so this does not wait for steps 1–3: Wave 0's sitting item 7 does it in the first sitting |
| juniper-ml, done out of order (ml#2203) | Session | One PR scanned, baselined and shipped. Still owed for juniper-ml: step 1's v8.30.1 and `b9.toml` runs and its text export; step 2's rotation of S-1, which P0's re-key retires; and the Overtoad's ruling on the 32-entry baseline. It ships one rule, not twelve. It pins 8.24.3 in both the hook and CI with a drift test, so moving to 8.30.1 moves both |

1. **Step 1's instrument.** Use the two configs that `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py` writes to its `--workdir` (`defaults.toml` and `b9.toml`), and the config step 3 will ship; the tool's own `--scan-dir` cannot scan history.
   - Scan a fresh `--mirror` clone. CI's rescans read every branch its checkout fetched (`EX/round7-laneB1-safety.md` R7B1-10), and a stale local clone misses some.
   - Pass `--redact`, `--ignore-gitleaks-allow`, an empty `--gitleaks-ignore-path` and an explicit `--exit-code`. Any exit code other than 0 or that one is a failed scan.
   - Create the report first with `install -m 600 /dev/null <path>`, or run under `umask 077`. gitleaks creates it with mode 0666 less the umask (0664 under this session's 0002), and `--redact` masks the secret and the match but not the commit message it records (`EX/round8-laneB1-safety.md` R8B1-17).
   - Build note 2's fingerprints from the shipped config's run, since that is the config CI will rescan with.
   - Also run each config under CI's 8.24.3, which covers a step-3 PR that merges without its `GITLEAKS_VERSION` pin.
   - **What history mode does not read** (`EX/round9-laneB1-safety.md` R9B1-04). `gitleaks git` keeps each commit message only as finding metadata and skips binary blobs, and a repository's other public text (PR titles and bodies, issue, review and comment text, Release bodies) is in no git history.
   - So also export, per repository, every commit message from the mirror (`git log --all` with a body format) and that text (paginated `gh api` GETs), and each annotated tag's message, into an owner-only `0700` directory, one decoded raw-text file per message, body or comment: compact JSON puts a page on one line, over the gate's 20,000-byte limit, and turns each line break into `\n` (`EX/round10-laneB1-safety.md` R10B1-11).
     - Run them through `--scan-dir` and the masked read; every hit goes to step 2. List committed binaries for a separate read.
     - Discussions are on in juniper-ml, juniper-data-client and juniper-canopy, and wikis in all but juniper-deploy. A wiki is a repository of its own (`<repo>.wiki`) that a mirror of the code repository does not hold, and discussions have no REST read: export both, or record them as a gap (`EX/round11-laneB1-safety.md` R11B1-12).
2. **Every repository whose gitleaks job rescans history**: all but recurrence on `workflow_dispatch`, and data's daily `schedule`. For ml, data, canopy and deploy this is part of step 3's PR. cascor, cascor-client, cascor-worker and data-client already rescan with the default rules, so after step 2 each gets a small PR of its own for any hit step 1 finds there. Rotated hits stay in history, so each such PR either:
   - adds a `.gitleaksignore` of the rotated hits' fingerprints (the Overtoad's baseline ruling, step 2). This is recommended, because it keeps the history rescan. The fingerprints name commit, path and line of hits that are already public and already rotated. The pre-push gate scans that file as text; or
   - stops that repository's history rescans, `schedule` and `workflow_dispatch` alike. If every repository does so, no repository rescans history. The PR records the lost coverage.

   Otherwise each such run fails. Turning off the summary and artifact alone does not stop the `-v` log.
3. **What CI keeps missing.**
   - In a repository config, the B9-class rules sit beside `[extend] useDefault = true`, so CI inherits the global-allowlist gap (values with "true", "false" or "null"). The local pre-push gate covers it.
   - CI's git-mode scans read each diff hunk whole, so the read-chunk limit binds only the local gate, which stages around it.
   - Those hunks hold the added lines only (`-U0`), so a Name/Value pair whose Value line alone changed is not matched there. The local gate reads whole files (`EX/round7-laneB1-safety.md` R7B1-10).
   - **The shipped config.** Each ships all twelve of the gate's interim rules (`b9.toml`, scan 2), the env and header-refusal rules among them; step 1's run of that exact config shows what each costs.
     - juniper-ml's, merged first as ml#2203, ships one content rule, `juniper-secret-assignment` (`.gitleaks.toml` L105), beside `[extend] useDefault = true` (L39–40). Its history scan ran under engine 8.24.3 with `--redact` over every remote head and tag, with no v8.30.1 run, no interim rules, no `--mirror` clone, no `0600` report and no text export (ml#2203's body).
   - Written as the gate writes them, the config trips the gate: its own `b9.toml`, scanned as text, gives 44 findings under v7 (43 `juniper-b9-pipe-cell` on the `|`-joined alternations, which v7's placeholder-assignment entry repeats in each rule block, and one `juniper-header-refusal`), 32 under the final v6 and 28 under v5 (`EX/round9-laneA-reprobe.md` R9A-02; `EX/round10-laneA-reprobe.md` R10A-03).
     - So write each B9 name and refusal phrase so that it never appears whole (`PASS[P]HRASE`, `in header[ ]value:`), as the gate's source does by joining parts (`EX/round8-laneB1-safety.md` R8B1-19).

### XC-SENTRY (T0, Overtoad, *(v)*): interim mitigation of the Sentry key capture

Releases reach running services only through Overtoad action. Images move with their lock PRs, then a release cut from them and juniper-deploy's pin; the trio's conda environments move only when upgraded and restarted (`JuniperCascor1`'s observability and service-core move with the juniper-ml primary's checkout, being editable installs of it since W0.1; XC-P12). Until then, the Overtoad chooses one or both:

- **(a)** a Sentry-side scrubbing rule for the key pattern, which must cover Sentry Logs as well as events (observability 0.4.0 to 0.4.2 send log records: `enable_logs=True`, `sentry.py` L135 in 0.4.1 and L186 in 0.4.2);
- **(b)** blank Sentry DSNs on the running services at their next restart, decided together with O13 (the trio).

After R-OBS-SC-2: the Overtoad's environment upgrade, the session's recorded pass (since ruling 6 of 2026-11-13, the second lock round's per-lock probe, re-run per environment), then the Overtoad's restart on P3-05 with blank DSNs (§4 Wave 1, Security step 5; `EX/round12-laneB2-schedule.md` R12B2-13). That step drives the "running services" metric. R-OBS-SC's 0.4.1 and 0.7.1 (on PyPI since 2026-10-10) stop frame-local capture, not F2; whether the trio takes them now as well is the Overtoad's (mid-wave sitting).

**R-OBS-SC-2 is on PyPI since 2026-11-09** (v1.15.15) and in every consumer lock, so the 0.4.1-first choice is moot, but it does not end this item. 0.4.2 leaves query strings (canopy's `?api_key=`, sent under the default `send_pii=False`), Sentry Logs and exception values to 0.4.3 (R-OBS-SC-3), so (a) and (b) stay in force.

- v1.15.18: R-OBS-SC-3 is now juniper-observability 0.4.4 (the Overtoad's ruling of 2026-11-24); 0.4.3 is the sentry-sdk 3.x port, not that design (§5, the note on the template sweep).
- v1.15.20: R-OBS-SC-3 is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch; 0.4.3 has been on PyPI since 2026-11-27 (§5, the note on the template sweep).

- The trio's environments differ: `JuniperData` and `JuniperCanopy1` hold observability 0.4.0 and service-core 0.5.0 and need the upgrade, while `JuniperCascor1` imports the juniper-ml primary's code (§4 Wave 1, Security step 5). On 2026-11-15 that is `eeb5c694` on `main`: observability 0.4.2's code, and service-core 0.7.2's plus ml#2531, #2534, #2547 and #2557, bound for 0.8.0, while pip reports 0.4.1 and 0.7.1 (v1.15.16).
  - v1.15.18: since R21 (2026-11-24 22:30Z) `JuniperData` and `JuniperCanopy1` hold observability 0.4.2 and service-core 0.7.2; its second pass, to 0.4.3, and R22's probe follow 0.4.3 on PyPI. At 21:54:57Z on 2026-11-26 the primary is on `main` at `557490fb`, whose observability is 0.4.3's code (§5, the note on the template sweep).
  - v1.15.20: both done on 2026-11-29: R21's second pass took `JuniperData` and `JuniperCanopy1` to observability 0.4.3 at 02:00Z (sentry-sdk still below 3), and R22 passed in all three environments at 02:01Z (§5, the note on the template sweep).
- Whether the per-lock probe may stand in for S0.11's relay run at the restart was the Overtoad's: **ruled 2026-11-13** ("Probe per environment", ruling 6 of 2026-11-13). After the Overtoad's upgrade a session re-runs the probe in each environment and records it, and the restart proceeds on that record, on P3-05 and with blank DSNs (v1.15.16).
  - That settles (b) for the trio: blank DSNs at its restart. (a), and (b) for the other services, stay open.
- R-OBS-SC-3's design goes to its own thread (ruling 4 of 2026-11-13). Its start prompt, `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`, landed with ml#2568. No design is on `main` yet, and the Overtoad launches the session that writes it (v1.15.16).

**Every session**, for every service launch and suite run, sets these six variables to `""` and never unsets them: `SENTRY_SDK_DSN`, `SENTRY_DSN`, `JUNIPER_CASCOR_SENTRY_DSN`, `JUNIPER_DATA_SENTRY_DSN`, `CANOPY_SENTRY_DSN` and `JUNIPER_CANOPY_SENTRY_DSN` (`…round-42-consolidated.md` L126; H-14). Whether the running services actually send to Sentry was not probed until 2026-11-12 (v1.15.16):

- **Probed 2026-11-12**, by variable name only (`…four-ruled-four-open.md`, Q2's "New since"): the juniper-deploy stack's cascor, canopy and data containers run with empty DSNs, and recurrence has none. cascor `v0.14.0`'s `_resolve_sentry_dsn` still reads environment variables only, as `v0.13.0`'s did, so a mounted DSN file initializes nothing.
- The trio is stopped (its ports closed on 2026-11-15). Not probed: the four canopy E2E legs (`:8052`, `:8053`, `:8058`, `:8059`), listening on 2026-11-15.
  - v1.15.18: none of those four ports listened at 21:54:57Z on 2026-11-26, and no Juniper container existed at 22:49:02Z (`docker ps -a`) (§5, the note on the template sweep, R65).

### XC-FLEET (done by the Overtoad on 2026-10-08; S0.7 checks for a new flood)

The fleet had 42 drafts at 10:25Z on 2026-10-05, 104 across eight repositories at 22:33Z, 115 on 2026-10-08 at 10:13Z, and 22 at 14:02Z after the Overtoad's consolidation, all in juniper-ml. None was open at 17:01Z.
The Overtoad disposed of the whole flood outside this plan, with merge approval granted for the set. ml#2185, merged at 17:17:37Z, added the flood-3 record, `…CURSOR-FLOOD-3-DISPOSITION.md`: 116 drafts in eight repositories (data#454, from Copilot, among them). 25 merged as themselves, 78 were carried by six consolidation PRs (ml#2182, ml#2184, data#475, canopy#729, cascor#709, data-client#230), 10 were superseded and 3 were closed as wrong (its §5).

What became of the rows this plan carried:

| PR | Outcome | Notes |
| --- | --- | --- |
| ml#2129 | Closed unmerged at 11:52Z on 2026-10-08 | Superseded by ml#2134 |
| ml#2121, #2124, #2127, #2138, #2140, #2147, #2149, #2150, #2159 | Closed at 13:40–13:41Z, after ml#2182 merged (13:37Z) | ml#2182 carries their suites with corrections (`EX/round9-laneB2-schedule.md` R9B2-01). Phase B's fold-in, merged as ml#2199, had to keep its nine backup suites green (§4 Wave 1, Tier-1 item 1), and P2-16 keeps its preflight and launcher suites green (§8) (`EX/round10-laneA-reprobe.md` R10A-04) |
| ml#2125, #2152, #2177 | Carried by ml#2184 (merged 16:40:27Z), each corrected against `main`, then closed | Two of the carried sections owe a correction (below) |
| ml#2119, #2122, #2128, #2137 | Closed after ml#2184 merged: #2119, #2122 and #2137 superseded, and #2128 closed as wrong (`…CURSOR-FLOOD-3-DISPOSITION.md` §5). Their checked pieces were folded into the sections carried from #2125 and #2177: #2119's `duplicati_api.py` row and #2128's and #2137's job-2 helper list into #2177's. #2128 documented the export bug ml#2134 fixed | ml#2184's body (`EX/round12-laneA-reprobe.md` R12A-07; `EX/round12-laneB2-schedule.md` R12B2-14) |
| ml#2181 | Closed unmerged by the Overtoad at 16:10:16Z: its installer steps conflict with "stop, never restart" | ml#2184's body; `EX/round11-laneA-reprobe.md` |
| canopy #698–#701, #704 | Carried or superseded by canopy#729 (merged 12:25Z), all closed by 12:30Z | canopy#729 carried #698, #699, #701 and #704 (the last on canopy#722's 401 wording) and superseded #700 |

What the fleet's end adds:

- **Two carried sections of juniper-ml's `docs/REFERENCE.md` go stale on a scheduled fix.**
  - ml#2152's, "Recurrence Upstream Error Text", documents `map_data_error`'s relay and the experiment driver's copy of it (Overview 2). W1.14 is a juniper-recurrence change and cannot carry it, and W1.14 stales only part of it: the section also describes released 0.5.0's relay, and the driver's records it lists hold cascor's relays too (`EX/round13-laneA-reprobe.md` R13A-13).
    - So it gets its own juniper-ml docs PR, opened by S0.11's actor after W1.14 merges and after S0.3's small PR (§8). That PR adds W1.14's fixed phrase as the post-fix behavior, adds cascor's relays, which the section does not describe, and keeps the operator rule for released 0.5.0, the recurrence primary and cascor's relays until H-22 lifts for each (`EX/round12-laneA-reprobe.md` R12A-15; `EX/round12-laneB2-schedule.md` R12B2-03).
    - Records already written stay covered until the key is rotated (H-22; `EX/round13-laneB1-safety.md` R13B1-01). The PR edits the section that holds `docs/REFERENCE.md`'s gate finding, so it reads every finding in that section anew with KEY mode, the old key and any new one, and its body lists the keys it accepts (`EX/round13-laneB2-schedule.md` R13B2-05).
  - ml#2177's, "Yamaguchi Duplicati Server Client", documents the server client, its credential, its API, the watchdog and the deploy, which Phase B changed (`…round3-fold-in-pending.md` L118–119, L150; `EX/round10-laneB2-schedule.md` R10B2-10). ml#2199 did not touch it: its `docs/REFERENCE.md` diff is the suite lists only.
    - So it needs its own juniper-ml docs PR, written against ml#2199's artifacts (wrapper 2.4.0, installer 1.5.1, re-key 1.3.0, snapshot 1.2.0), under the gate, after S0.3's small PR (§8).
    - Its watchdog-codes table and its "Operator pitfalls" give `yamaguchi_server_api.py resume` as the remedy for PAUSED_WITH_QUEUE (L720 and L779 at `81d3fbb3`, the same at `d14b86e5`), which is wrong before P0 step 10's restart (H-23). Those two lines, with the watchdog's alert text, get a small juniper-ml docs PR of their own in S0.3, now that this plan's record has merged (ml#2214), ahead of the section's own PR (`EX/round12-laneB2-schedule.md` R12B2-01; `EX/round13-laneB2-schedule.md` R13B2-14).
- **`…CURSOR-FLOOD-3-DISPOSITION.md`'s §4 lists the defects the evaluation found on `main`.** P3's register takes in the open ones, in S0.6's PR or the next register PR (§8; `EX/round12-laneB2-schedule.md` R12B2-16).
  - Five were fixed on 2026-10-08 (ml#2187, cascor#710, data#476, canopy#730 and the Sequence Safety docs PRs; `…ci-tools-0-9-1-at-pypi-gate.md`): `FailedAuthThrottle` in all three copies, the cleanup tool's empty lost-commit list (`util/worktree_cleanup.bash` 1.1.1), fenced `#` read as a heading, Sequence Safety documented as advisory, and canopy's dependabot comment.
  - Two more are already this plan's: the cascor headline accuracy columns (`…DEFECT-REGISTER.md` §4.9), and the non-ASCII-key and Sentry frame-locals fixes (ml#2086, data#440).
  - `…CURSOR-FLOOD-3-DISPOSITION.md` left the cut of those releases to the Overtoad. They were released on 2026-10-08 on the Overtoad's instruction (observability 0.4.1, service-core 0.7.1 and data 0.17.0, all served 2026-10-10) without their gates, and the Overtoad ruled the fix-forwards owed on 2026-10-10 (§5's R-OBS-SC-2 and R-DATA-2).
  - Its other two Overtoad decisions are settled (`…CURSOR-FLOOD-3-DISPOSITION.md` §8): `ANTHROPIC_API_KEY`, the `@claude` secret, is set in the seven repositories that lacked it, and data-client's `t`/`dt` tolerance is accepted as written (Overtoad ruling 2026-10-08).
- **ml#2185 published tooling.** One script, `util/ad-hoc/2026-10-08_extract_agent_final_report.py`, writes an agent's final message from its transcript to a file, and H-21 treats transcripts as a secret sink.
  - Its output is transcript-derived text, so it gets the read of every line before it is published (`EX/round12-laneB1-safety.md` R12B1-08).
  - Its 49 files were `…CURSOR-FLOOD-3-DISPOSITION.md`, a `CHANGELOG.md` entry and 47 `util/ad-hoc/` files, with no extracted report among them (GETs at 17:05Z and after the merge); S0.13 reads them.

Dispositions are merge, fix, close or supersede. "Hold" is not one of them, because a draft is not held (H-1).
The fleet keeps running by Overtoad decision (`…CURSOR-FLOOD-3-DISPOSITION.md` §8), and its floods have come about monthly (its §0 names rounds 1 and 2). S0.7 therefore recurs: a census before each sitting and at the start of every session that works this plan, in any wave, then triage by file before the sweeper arms a draft (`EX/round12-laneB2-schedule.md` R12B2-10; `EX/round13-laneB2-schedule.md` R13B2-07). Consolidation is the default for docs drafts, which conflict by construction.

### XC-CRED (T0, Overtoad): rotate exposed credentials

- **The TestPyPI token** captured in a 09-21 transcript (P1-17, O-11).
- **`HF_TOKEN`, `JUNIPER_ML_PYPI` and `JUNIPER_ML_TEST_PYPI`**, which leaked into transcripts (P2-39, O10).
- **`JUNIPER_DATA_API_KEY`**, if its environment-variable value ever had leading whitespace or a line break. In that case recurrence (F-S10), cascor and canopy relay it into response bodies and logs, and juniper-ml's experiment driver into run manifests, suite registries and reports (Overview 2).
  - S0.14 runs a count-only search for the three refusal texts before sitting item 6, over the shared run index's tree (`~/.local/state/juniper-experiments/`), the run directories of every worktree, and the suite registries and reports, and records the counts, never the output, in a file of their own (`EX/round13-laneB2-schedule.md` R13B2-03).
    - If the counts are not ready by sitting item 6, item 6 rules XC-CRED as if the count were zero, the question open, and takes the counts at the mid-wave sitting.
    - A non-zero count settles that the condition occurred, and the key is rotated. A zero count does not settle that it never did: run directories are pruned or live in worktrees and tmpfs stacks, and the services' logs and Sentry are not searched. §12's question then stays open, and the Overtoad rules on rotation knowing that (`EX/round12-laneB1-safety.md` R12B1-07; `EX/round12-laneB2-schedule.md` R12B2-08).
    - Until the key has been rotated after a text was written, H-22 keeps that text banned, whatever its relay now runs (`EX/round13-laneB1-safety.md` R13B1-01).
  - A service with a Sentry DSN sends it as a log record, as an error event for each ERROR line, and, for cascor's 502s, in an exception chain.
- **`ANTHROPIC_API_KEY`**, for the Overtoad to judge: a validation call put it in a `curl` argv (`…ci-tools-0-9-1-at-pypi-gate.md`).

The TestPyPI token and `JUNIPER_ML_TEST_PYPI` may be one credential. No rotation is recorded.

### XC-MEM (T0, Overtoad ratification): the auto-memory index was compacted ahead of the ruling

`MEMORY.md` measured 25,695 characters at 22:16Z on 2026-10-04, against a ceiling of about 25,000 (`feedback_memory_index_target_is_20kb.md`, auto-memory). Lines past the ceiling are not loaded. The Overtoad's target is 20 KB, reached by retiring entries and never by stripping hazard hooks (ruled 2026-09-15).

**Two sessions compacted it on 2026-10-05, ahead of A6**, as P12's merges went ahead of A1 and A9 (XC-P12):

- the P2 session, with `util/ad-hoc/2026-10-05_memory_index_compaction.py` (on `main` since ml#2157): 25,695 → 24,880 characters, three rows retired and a fact each moved into a topic file (`…phase11-owed.md`);
- the P12 session: "index compacted to 18 KB via hub files" (`…p1-wave1-in-flight.md`).

On 2026-10-08 the index measured 18,416 characters at 10:36Z, and 18,521 after another session's write at 11:21Z, under both the ceiling and the target.

That day, by this session's link count, 75 of its 318 topic files were reachable from neither the index nor another topic file; some were retired by earlier passes. No independent check has confirmed that the 2026-10-05 passes kept every hazard hook: the P2 pass's script records its own (`util/ad-hoc/2026-10-05_memory_index_compaction.py`, on `main` since ml#2157), and the P12 pass records none. The existing gates cannot read hook text.

1. **S0.12** lists what each 2026-10-05 pass moved out of the index (the P2 script's record; the P12 session's hub files) and checks each against the hook rule. It compares the link set with the last index a transcript records (`reference_memory_index_is_recoverable_from_transcripts.md`, auto-memory).
2. **A6**: the Overtoad ratifies or reverts those passes, and rules whether such snapshots stand in for P6-34's gate fix (P6 OD-12).
3. The net-negative rule for index edits lapsed when the index fell under the ceiling, and it returns whenever the index nears the ceiling again: reverting the P12 pass would put it back near 24,900 characters (`EX/round9-laneB2-schedule.md` R9B2-08). Topic files may grow.

**Compacted again on 2026-11-04** (v1.15.11), on the Overtoad's ruling of 2026-11-03: session `ff40b833` retired closed arcs' index lines into a hub file, `project_closed_arcs_hub.md`, taking the index from 21,218 to 19,608 bytes with its link set preserved (XC-P12).

Running sessions keep the index they loaded at start, stale lines included.

This session corrected the backup entry's false "Phase A/B landed; STOP cleared", the first half of P1-22. On 2026-10-08 it also changed one count in the index (a hub's "26 one-liners" to 27), which `EX/round8-laneB2-schedule.md` (R8B2-02) took for another session's write.

### XC-GRANT (a rule, not work)

There is no standing grant: each path session asks the Overtoad in its own first turn.

`…fold-in-pending.md` L9 says "Merge approval for this arc's PRs was granted by the Overtoad on 2026-10-03". That grant does **not** carry. The grant given to the session that wrote this plan covers this plan's PR only.

### XC-P12 (T0): P12's phase 0 and Phase 1 waves 1 and 2 merged ahead of the Overtoad's rulings

**Phase 0 merged**: recurrence#189 (W0.1 recipe), recurrence#190 (W0.6, W0.7), ml#2130 (W0.8/W0.9 measured, "GO", plan v1.3.0), ml#2145 (W0.3 and W0.4), canopy#702 (W0.5), ml#2139 (W0.2) and ml#2151 (P0 close-out).

- ml#2145 applied R6 "pending the Overtoad's ruling". Its W0.4 is APD-ML-002's **recurrence** half.
- canopy#702 keeps the 4xx detail, which amounts to canopy#685 call (a) = keep. Kept 4xx detail includes cascor's 409 text, which carries F-S10's key when the key condition holds (Overview 2).

**Phase 1 wave 1 merged** on 2026-10-05, between 14:00Z and 21:52Z (the 22:33Z re-probe; `…p1-wave1-in-flight.md`):

- data-client#222 (W1.4) applies R2 as recommended, "pending the Overtoad's ruling". It is a breaking contract change on data-client `main`, which moves R-DC-PATCH (§5).
- recurrence#191 (W1.3, and W1.4's model half) applies R8's alternative: the default stays `auto`, because a `reg` default rejects every juniper-data synthetic.
- data#451 (W1.1a, W1.8) applies R3 pending the ruling, departing from R3's literal wording in one place it flags for the Overtoad. Its W1.1a also answers data#409's default question, which proposes no change to the defaults ("I am not proposing a change to the defaults"), by documenting the bundle while #409 stays open, so R1's default half is applied pending too (`EX/round8-laneA-reprobe.md` R8A-05).
- canopy#722 (W1.6, and W1.7's version half), recurrence#192 (W1.5's service half), ml#2164 (W1.9, W1.10), and deploy#242 with recurrence#193 (W1.12).
- W1.10 and W1.12 are parts of P2's Y2 wave 2 (2c and 2b), which O7 holds, and they landed without O7's ruling. Y2's 2c sets the same `JUNIPER_RECURRENCE_SNAPSHOTS_DIR` to a different path, so whichever lands second reconciles the name (`…p1-wave1-in-flight.md`).
- ml#2168 recorded wave 1, and the W5.1 review (action 3), in `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.4.1.

**Phase 1 wave 2 merged** on 2026-10-09: ml#2195 (W1.5's driver half), canopy#732 (W1.5's canopy half and W1.7's display half) and canopy#733 (W1.2), which applies R7 pending the ruling. canopy#731, #732 and #733 all edit `dashboard_manager.py`.

**W1.11 is done** (deploy#243, deploy#245, ml#2190; 2026-10-10), and W1.13's release chain started on 2026-10-10: recurrence-model 0.4.0 and data-client 0.6.0 are cut and wait at the `pypi` gate (§5).

**W1.13 and W1.14 are done, and P12 went on to its W5 items** (v1.15.0, from `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.7.16; every release re-probed 2026-10-25):

- **W1.14** was accepted by the Overtoad on 2026-10-17 and merged as recurrence#203 (`aeccd35f`) before recurrence 0.6.0's cut: vehicle (b). The published 0.6.0 wheel serves fixed 5xx phrases and refuses a padded key at load; the 0.5.0 control relays the key in its 502 detail.
- **W1.13's four releases** are served: model 0.4.0 (2026-10-13), data-client 0.6.0 (10-17 05:16Z), and recurrence 0.6.0 and canopy 0.9.0 (10-17 22:08Z). The Overtoad delegated the last two cuts and approved every gate (Ruled 2026-10-17).
- **recurrence 0.6.0 shipped without the Overtoad's floors ruling of 2026-10-10** (model `>=0.4.0`, data-client `>=0.6.0`), so an upgrade over 0.5.0 kept the old pair. recurrence#206 raised them, and 0.6.1 serves them (2026-10-18 19:02Z).
- **The pins and floors followed.** juniper-deploy#249 pinned recurrence 0.6.0 and canopy 0.9.0 after both deploy smokes passed on its head (8/8 and 3/3, by GHCR digest); #251, #255 and #257 moved recurrence to 0.6.1, 0.7.0 and 0.8.0. In juniper-ml, #2232 widened the `[recurrence]` ceilings and floored canopy `>=0.9.0` and recurrence `>=0.6.0`; #2243, #2260 and #2292 then raised them step by step, to recurrence `>=0.8.0,<0.9.0` and model `>=0.6.0,<0.7.0`.
- **2c's name is settled** (Overtoad ruling 2026-10-18): `${RUN_DIR}/snapshots`. juniper-ml's `util/isolated_stack.bash` sets it, and juniper-canopy#751 (open) has canopy Lane B adopt it.
- **P12's W5 items.** W5.10 (recurrence#208), W5.9 and W5.8 (B) (recurrence#209, #212), W5.2 (recurrence#214, #215; the bench row #219), W5.4 with R5's band (ml#2262), and W5.5 and W5.6 (ml#2273) merged. Their model and service halves were released in model 0.5.0 and 0.6.0 and recurrence 0.7.0 and 0.8.0 (2026-10-19, 10-20); the juniper-ml items are driver tooling, which no package ships. W5.7 merged as data#486 and waits for juniper-data's next release (§5).
- **juniper-ml 0.11.0 to 0.11.3** carry the meta-package's floors (2026-10-21, 2026-10-25, and 0.11.2 and 0.11.3 on 2026-10-26; §5). The driver follow-ups filed on 2026-10-10 merged: ml#2211 as ml#2316, and ml#2210 as ml#2320. ml#2316's post-merge re-check passed on `main` `899796d2`.
  ml#2320 (`f7a1442d`, 2026-10-25T18:12Z; v1.15.1) makes `run_suite` refuse a suite, before its first `--up`, whose `per_run_timeout_seconds` does not exceed a cell's worst-case driver budget. The driver's `worst_case_budget` sums the health waits, dataset creation, every wall-bounded phase and `save_model`, or cascor's teardown settle and `snapshot_at_end`.
  The nine recurrence suites, at 3900 s against 1200–1800, now carry 4500; the 20 cascor suites already cleared theirs. Its post-merge re-check passed on `main` `c86a5e5e`, four merges later. Its out-of-scope finding, E-C's wall budget, is ml#2330 (§6 Group C).
  The Overtoad chose ml#2330's option 1 on 2026-10-26 (v1.15.2). ml#2345 (merged as `278c6139`) sets E-C's `execution.max_wall_seconds` to 5400, so its worst-case driver budget is 5,850 s against a 7,200 s `per_run_timeout_seconds`; its cell ids and `config_sha256` are unchanged, and a CI test pins both bounds.
- **P12's follow-ups of 2026-10-26/27** (v1.15.5; `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.7.23). deploy#264 closes deploy#250: the recurrence snapshot smoke pulls a missing image and never builds one. canopy#776 closes canopy#735 and #736, and canopy#777 closes #737 with a daily juniper-data schema-drift check; neither is in a canopy release yet (v1.15.16: both ship in canopy 0.10.0, published 2026-11-15). cascor#729 corrects a staging comment.
  The Overtoad ruled on 2026-10-26 that the release-train archive cap is 1,000,000 B (ml#2364), after a GitHub-hosted runner accepted every GraphQL body it tried, up to 16,777,216 B (run 40410086979).
  On the Overtoad's word of 2026-10-29 (v1.15.9; that plan's v1.7.24), juniper-data#501 (`95163c47`, merged 2026-10-30) adds juniper-canopy to `notify-consumers.yml`'s matrix, so a data release also dispatches canopy's drift check. The `workflow_dispatch` with version 0.17.1 (run 41027844552) succeeded, and so did canopy's `juniper-data Schema Drift` run 41027857909 and recurrence's bench run 41027858881: `CROSS_REPO_DISPATCH_TOKEN` covers canopy.

**The Overtoad's rulings of 2026-11-03** (v1.15.11; session `ff40b833`). R-DATA-2's number and DC-0.6's two are in §5 and §6 A9, and W0.1's widened refresh is action 5. The rest:

- **O13, who pulls the primaries: guarded session pulls, for the cascor, data, data-client and recurrence primaries.** A session may fast-forward one of those four primary checkouts to `origin/main` only after `ss`, `/proc/<pid>/cwd` and the run directories' pid files show that no live stack imports it, and it names the pull (the time, and the from and to SHAs) in its summary. Both unattributed cascor-primary pulls stand (§5, R-CASCOR's 0.13.0 notes). A trio `--up` still waits for P3-05 (§4 Wave 1, the trio route). **Narrowed 2026-11-06** (v1.15.13): the ruling covers the four primaries its question named, and who may pull the canopy primary stays open under O13 (the Overtoad's answer of 09:40:25Z to session `0b8fa86a`'s question). **Extended 2026-11-13** (ruling 7 of 2026-11-13; v1.15.16): guarded pulls of the juniper-ml primary too, only when it is on `main` and clean, and never a branch switch (below, R-OBS-SC-2's follow-ups).
- **juniper-config-tools 0.1.1, now: shipped 2026-11-04.** The published 0.1.0 wheel lacks `py.typed`, which ml#1237 added on 2026-08-22: its wheel lists no `py.typed`. A session cut the GitHub Release, and the Overtoad approved the `pypi` gate.
  - The release landed as two PRs, because the required Release-Train Archive Guard refuses a PR that mixes `notes/releases/` with other paths: ml#2408, the bump and CHANGELOG (merged 11:09:03Z, `733929fb`), and ml#2411, the release notes (11:22:02Z, `2c4a24f0`).
  - Release `juniper-config-tools-v0.1.1` (11:22:41Z) targets `2c4a24f0`. Its publish run, 41820362912, passed TestPyPI and then PyPI, and PyPI serves 0.1.1 from 11:47:23Z.
- **canopy#778** (mnist's declared parameters): a session-spawned agent opened juniper-canopy#788, the mnist declared-param entry, and it merged under the Overtoad's approval as `af650373` (2026-11-04T10:48:31Z). canopy#778 closed at 10:48:33Z. Canopy `main` still reads 0.9.0, so no release carries it yet (v1.15.16: canopy 0.10.0 does, published 2026-11-15).
- **The P12 worktree cleanup.** Six worktrees' `tmp/` (three canopy, three juniper-ml) were archived on 2026-11-04 to `juniper-ml/tmp/worktree-cleanup-2026-11-03-p12/`. A worktree-isolated session may not run git on another worktree, so the Overtoad runs `util/ad-hoc/2026-11-04_p12_worktree_cleanup_check.bash`: first as a report, then with `--remove`, which removes a tree only when it is clean and either has no commits off `origin/main` or has a merged PR and no open one. A git or gh read that fails keeps the tree. It never uses `--force` and deletes no branch.
- **`MEMORY.md`** was compacted on 2026-11-04 by retiring closed arcs' index lines into a hub file: 21,218 → 19,608 bytes, link set preserved (XC-MEM).

**The Overtoad's rulings of 2026-11-06** (v1.15.12; session `ff40b833`), with what followed the 2026-11-03 rulings:

- **The data-client cap width: `<0.8.0`.** Before P5's W5 Release (data-client 0.7.0), canopy's `juniper-data` extra and recurrence's dependency widen from `<0.7.0` to `<0.8.0`, which admits W5 (0.7.0) and W11 (0.7.1) and nothing later (`…PARTITION-PROVENANCE-SPEC.md` §11.2 and §16, its v0.2.2). Until this ruling the width was an agent's inference (v1.15.11).
- **R-DATA-2's lock gate stands**: data's second image lock PR follows R-OBS-SC-2, so 0.18.0 waits for observability 0.4.2 and service-core 0.7.2 on PyPI (§5). **Met 2026-11-09** (v1.15.15): both are on PyPI, and data#525 merged.
- **P3 D-07: a retro-note.** #437 (`equities_seq` 6.0.0, `task_type` `regression`) shipped unmarked in 0.17.0. 0.18.0's release notes carry a correction naming it a contract break, and juniper-data's `CHANGELOG.md` `[0.17.0]` entry gains a BREAKING tag. Neither the 0.17.0 Release body nor its artifacts change (§5).
- **P3 D-12: answered** by the 2026-11-03 ruling. A session cuts 0.18.0 once its gates clear, and the Overtoad approves the `pypi` gate as for every release (§5).
- **W0.1 ran on 2026-11-04** (~14:40Z, at the Overtoad's word), no listening service or live process importing `JuniperCascor1`: six editable `--no-deps` reinstalls, preflight and `pip check` clean. The recurrence bench then failed 4 of 41: the env held juniper-model-core **0.2.0**, and recurrence 0.8.0's `_folds.py` passes `walk_forward_folds(groups=)`, which model-core has only from **0.3.0**, so every `POST /v1/crossval` answered 500. 0.8.0's floor (`>=0.2.0`) admitted it and `pip check` could not see it. On the Overtoad's word, model-core 0.3.2 went into the env (bench 41 of 41).
- **juniper-recurrence 0.8.1** carries the floor fix: recurrence#229 (`2a467adb`) floors `juniper-model-core[crossval]>=0.3.0,<0.4.0`, with a test that the range admits neither 0.1.0 nor 0.2.0. The Overtoad approved the patch; Release `juniper-recurrence-v0.8.1` was cut, its notes are ml#2454 (`8d553b41`), its image run 41935261283 succeeded, and its PyPI run 41935261358 passed the Overtoad's gate. PyPI serves 0.8.1 with that floor (probed 2026-11-06). Owed: juniper-ml's `[recurrence]` floor to `>=0.8.1`, at the Overtoad's word, and the stale smoke pin `juniper-model-core>=0.1.0,<0.2.0` at recurrence's `.github/workflows/publish-recurrence-model.yml:173`.
- **The P12 worktree cleanup is done** (2026-11-04): the six trees are removed, five of them with `--force` on the Overtoad's word after `util/ad-hoc/2026-11-04_dirty_worktree_files_landed_check.py` showed every dirty file already on `main` or in a commit of its merged PR (canopy#776, #777); `util/ad-hoc/2026-11-04_p12_force_remove_landed_worktrees.bash` refused any tree without its archive.

**What followed the 2026-11-06 rulings** (v1.15.13; session `61859b4a`):

- **juniper-ml's `[recurrence]` floor: `juniper-recurrence>=0.8.1,<0.9.0`** (ml#2473, merged 2026-11-06 as `84569b4a`, on the Overtoad's go-ahead of that day). recurrence 0.8.0 admits juniper-model-core 0.2.0, whose `walk_forward_folds` takes no `groups=`, so an environment holding it answers 500 on every `POST /v1/crossval`; 0.8.1 floors `juniper-model-core[crossval]>=0.3.0`. A fresh install already resolved 0.8.1, so the floor moves an environment that holds 0.8.0. Pre-flighted against PyPI: `[recurrence]` resolves in 32 packages and `[all]` in 95 on Python 3.12, 3.13 and 3.14.
- **juniper-ml 0.11.4 carries it** (Overtoad ruling 2026-11-06: a patch, cut now). `util/release_train/detect.py` proposed 0.12.0, so the manifest's version was set to 0.11.4, as for 0.11.2. The proposal was ml#2482 (merged as `957f0e94`), with `docs/REFERENCE.md`'s co-changes from `util/ad-hoc/2026-11-06_juniper_ml_0_11_4_cut_cochanges.py`. Release `v0.11.4` was cut at 14:03:58Z on `957f0e94`; its archive is ml#2497, and publish run 42230617125 waited at the Overtoad's `pypi` gate (§5, R-ML-RECURRENCE-FLOOR).
  - **Published 2026-11-07** (v1.15.14): the Overtoad approved the gate, and PyPI serves 0.11.4 from 22:59:23Z, with the sha256 TestPyPI took. ml#2497 merged on 2026-11-06 as `d5152008` (§5).
- **juniper-recurrence#230** (merged 2026-11-06 as `3529dfd9`, Overtoad-approved): `publish-recurrence-model.yml`'s TestPyPI import smoke installed `juniper-model-core>=0.1.0,<0.2.0` while the package requires `>=0.2.0,<0.4.0`. model 0.6.0's publish (run 39197693617) installed model-core 0.1.0, printed pip's incompatibility error and passed. The smoke now installs the package's own range, `juniper-recurrence-model/tests/test_publish_smoke_pins.py` fails when the two disagree, and the model CI's change filter names the publish workflow. It first applies to the next model release's publish.
- **O13 narrowed** (the Overtoad's answer of 2026-11-06 09:40:25Z, "Four primaries only", to the question session `0b8fa86a` asked on 2026-11-05 at 01:08:12Z; relayed by the canopy Phase 16 session): the 2026-11-03 ruling, guarded session pulls, covers the cascor, data, data-client and recurrence primaries, the four the question named. Who may pull the canopy primary stays open under O13. v1.15.11 and v1.15.12 recorded the ruling as covering every primary.

**What followed 0.11.4's publish** (v1.15.14; session `a02ac3a2`, on the Overtoad's answers of 2026-11-07 23:56:36Z to its question of 23:08:12Z):

- **The parent `Juniper/AGENTS.md`** (unversioned) now names juniper-ml 0.11.4 as the latest on PyPI, with its `[recurrence]` floor, and juniper-recurrence 0.8.1's model-core floor. Its re-probe date moved to 2026-11-07 only after `util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py` re-read all eleven packages the paragraph names: exactly those two had moved. It moved on to 0.11.5 on 2026-11-14 (v1.15.16; below).
  - `util/ad-hoc/2026-11-07_parent_agents_md_juniper_ml_0_11_4.py` made the edit and refuses any input but the approved one (sha256 `29e375ff…`, unchanged since 2026-11-01). The result is `48e2568a…`; both versions are in `juniper-ml/tmp/2026-11-07-parent-agents-md-backup/`.
    - v1.15.18: the rename's substitution rewrote both on disk; they were restored to `29e375ff…` and `48e2568a…` on 2026-11-23, each rewritten copy kept beside it (§5, the note on the template sweep).
- **`docs/QUICK_START.md`'s sample `pip list`** shows what `juniper-ml[all]==0.11.4` resolves on 2026-11-07 (ml#2510): `juniper-cascor` 0.13.x and `juniper-ml` 0.11.4; the other 16 lines are unchanged. It showed 0.10.0's resolution of 2026-10-20, whose cascor 0.11.x is below `[servers]`' floor since 0.11.2. ml#2568 moved it to 0.11.5's (v1.15.16; below).

**R-OBS-SC-2's follow-ups** (v1.15.16; §5, the note on R-OBS-SC-2's follow-ups):

- **O13 extended to the juniper-ml primary** (ruling 7 of 2026-11-13, "Guarded session pulls (Recommended)", answered 10:10:51Z to session `218ff61e`'s question of 02:41:20Z). A session may fast-forward it to `origin/main` only when it is on `main` and clean, after listening ports, process working directories and the run directories' pid files show that no live stack imports it, and it records the pull (time, from and to commits).
  - Sessions never switch its branch. For this primary only, it lifts the pull half of the handoffs' "never pull or switch a primary checkout"; the branch half stands, and who may pull the canopy primary stays open.
  - Its reflog (`juniper-ml/.git/logs/HEAD`) shows six fast-forward pulls of `main` since the ruling, the last `4a786c81` → `eeb5c694` at 2026-11-15 02:04:55Z. None appears in a session transcript written since 2026-11-13 10:00Z, so none is a session pull recorded under ruling 7 of 2026-11-13; the Overtoad's own moves stay free. `JuniperCascor1` imports that `eeb5c694` (XC-SENTRY).
- **The parent `Juniper/AGENTS.md`** (unversioned) names juniper-ml 0.11.5 as the latest on PyPI, with observability 0.4.2 and service-core 0.7.2, since 2026-11-14 23:54:29Z: `util/ad-hoc/2026-11-14_parent_agents_released_paragraph_0_11_5.py` (ml#2568) made the edit on the Overtoad's "Edit it (Recommended)" (22:59:11Z, session `1b4fec84`), sha256 `90df2783…` → `f3f69b34…`.
  - `util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py` ran first (exit 0, `…guard-pr-plan-v1-15-16-next.md`). The prior copy is `juniper-ml/tmp/2026-11-14-parent-agents-md-backup/AGENTS.md.before-2026-11-14-edit` (sha256 `90df2783…`), copied there on 2026-11-15 from worktree `buzzing-growing-whale`'s `tmp/s2/`.
  - **Edited again 2026-11-15** for cascor 0.14.0 and canopy 0.10.0 (ruling 3 of 2026-11-15, "Edit it once both publish (Recommended)"; v1.15.16): `util/ad-hoc/2026-11-15_parent_agents_released_paragraph_cascor_0_14_0_canopy_0_10_0.py` wrote it at 05:49:09Z (its mtime), sha256 `f3f69b34…` → `3009c3f4…`, after `util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py` with five `--expect` exited 0, and its `--check` then printed "nothing pending".
    - It dates the paragraph 2026-11-15 (Last Updated and the re-probe date) and says deploy#266 pinned the `0.13.0` image until deploy#278. Its floors sentence now has cascor 0.14.0, canopy 0.10.0 and juniper-ml 0.11.5's `[tools]` floor the patches, and data 0.17.1 and recurrence 0.8.1 floor 0.4.1 and 0.7.1 until their next releases.
    - A new bullet covers the two releases. Both copies, before and after, are in `juniper-ml/tmp/2026-11-15-parent-agents-md-backup/`.
- **`docs/QUICK_START.md`'s sample `pip list`** shows what `juniper-ml[all]==0.11.5` resolves on 2026-11-15 (ml#2568, `7ce8d365`): only the `juniper-ml` line moved.

**Actions:**

1. **The Overtoad ratifies or reverts** R6, the APD-ML OD-2 (ordering) and canopy#685 call (a) (§6 A1), and the rulings Phase 1 applied: R2, data#451's reading of R3, R8's alternative and R1's default half in wave 1, and R7 in wave 2's canopy#733 (§6 A9). O7's ruling now also covers what remains of Y2 wave 2 after W1.10 and W1.12 (§6 A5).
   - **Ruled 2026-10-18** (`…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`, "Ruled 2026-10-18, turing deploy-smokes session"): R1–R8 are confirmed as shipped, R6 stands as applied, and R1's preset is not commissioned. The APD-ML OD-2 and canopy#685 call (a) are not among those rulings, so they stay open (§6 A1).
2. **F-S10.** The Overtoad rules three things (§6 A1):
   - whether to accept W1.14, recurrence's fix;
   - whether to also fix the source, in the data client:
     - its error text must never quote a header value, **and** it must raise without the original exception as its cause (`from None`, or a sanitized cause), because Sentry records the whole chain;
     - that covers cascor's 409 and 502 relays, and canopy's pass-through of the 409, once cascor runs the patched client;
     - data-client `main` carries W1.4 since 2026-10-05, and was cut as 0.6.0 on 2026-10-10 without the fix, so that patch comes from a branch off `v0.5.0`, and its forward-port targets a 0.6.x patch (§5);
     - cascor's own loader returns the env-var key unstripped (`src/api/secrets.py:42`), so the Overtoad may also ask for a cascor fix;
   - which release carries the recurrence fix:
     - **(a)** 0.5.1, cut from the `juniper-recurrence-v0.5.0` tag with only the fix. This is an exception to §5's clean-`origin/main` rule.
     - **(b)** the P12-chain recurrence release. Recurrence `main` already holds #172 and #190 (features), so a cut from `main` is a minor bump to 0.6.0, and it is held to that row's gates. That means W1.13, the last item of Phase 1, which started on 2026-10-10: recurrence 0.6.0 carries W1.14 only if W1.14 merges before that cut (§6 A1). For `juniper-ml[recurrence]` users, R-ML-a's `[recurrence]` caps, widened before that cut (§5), admit 0.6.0.

   A session then implements whatever is accepted (S0.11). A fix reaches a running service only through §4 Wave 1's "F-S10 delivery" routes.

   **Ruled 2026-10-17**: W1.14 is accepted, and vehicle (b) carries it: recurrence 0.6.0 and every later release. Still open: the source fix in the data client and a cascor fix (cascor 0.12.0, served on 2026-10-25, names none, nor do 0.13.0, cut on 2026-10-28, and 0.14.0, cut on 2026-11-15 (v1.15.16): `src/api/secrets.py` is unchanged from `v0.12.0` in both).
3. **`…EQUITIES-CV-BLOWUP-INVESTIGATION.md`**, the W5.1 note covering ml#2130's measurement, has had its consensus review: three rounds, GO upheld (ml#2168, 2026-10-05). R5 was ruled on 2026-10-18 (the amended band, re-measured on W5.2's population), and W5.4 encoded it (ml#2262).
4. **APD-ML-002's cascor half** (P6-08) remains, with a trap: a one-level unwrap harvests 2 of 6 names and looks fixed. Ship it after P6 OD-3, with the first registry-`metrics` tests.
   - **Its train / val half landed 2026-10-27 as ml#2369 (`8467225b`), ahead of P5-11 (ml#2064)**, under the Overtoad's four rulings of 2026-10-26, recorded in `…DEFECT-REGISTER.md` §4.9. Ruling (1) answers what P6 OD-3 asked (v1.15.5). cascor#731 (`752a797f`, 00:11Z), the `test_accuracy` producer, merged the same day.
   - ml#2369 reads `train_accuracy` and `val_accuracy` from `cascor.final` (`val_accuracy` keeps its name and is selected-on), refuses `final_accuracy`, adds `run_suite.py --reaggregate`, which re-renders a suite's reports from disk and launches nothing, and fails every acceptance band on a NaN or infinite value. It ships the column tests the register's sequencing constraint asks for.
   - `test_accuracy` stays an accepted band metric with no producer: cascor#731 computes the final evaluation's accuracy and is in no cascor release (the Overtoad's call), and ml#2064's labeled block must carry it into `stats.json`. The register row stays open until then. **Moved 2026-10-28** (v1.15.6): ml#2064 is closed, and Release v0.13.0 carries cascor#731, its PyPI leg at the Overtoad's gate. **Published 2026-10-28** (v1.15.7): PyPI serves 0.13.0 from 11:43:24Z. **Filled 2026-10-30** (v1.15.9): below.
   - ml#2381 (`c77b7be5`, 2026-10-28) closed ml#2064. `stats.json`'s `cascor.eval_scalars` is the final evaluation, labeled with its split, n and `held_out` (schema `juniper-experiment-stats/2`), and the in-loop values are kept, labeled, as `eval_scalars_in_loop`. `run_suite.py` fills `test_accuracy`, `test_f1`, `test_precision`, `test_recall` and `test_roc_auc` only from a final block on `test`.
   - juniper-cascor 0.13.0 carries cascor#731: its image is on GHCR, and PyPI serves its wheel from 2026-10-28 11:43:24Z (run 40608671287; §5). `test_accuracy` fills once a cascor carrying cascor#731 serves a run with a test split. juniper-deploy pins 0.13.0 from 2026-10-30 (deploy#266; v1.15.9), and the experiment stack's default (the cascor primary's `src/`, for the canonical checkout) carries cascor#731 from 2026-10-29 20:48:58Z (v1.15.8). ml#2381 left the register row's close to the Overtoad.
   - **Filled 2026-10-30** (v1.15.9): `util/ad-hoc/2026-10-30_test_accuracy_731_smoke_suite.yaml`, one spiral-smoke cell on the cascor primary's `src/` at `e8e8bf4d`, ran as `20261030T084056Z-0ac7` (index row 484). Its final evaluation is on `test` with `accuracy` 0.575, and the suite's `aggregate.csv` carries it as `test_accuracy`. So the register row's close condition, "until that column exists", is met by a run. The five-touch close is the Overtoad's.
   - **Closed 2026-11-01** (v1.15.10), on the Overtoad's word: register row APD-ML-002 is FIXED (ml#2145, ml#2369, cascor#731, ml#2381), with a §5.1 verification row on run `20261030T084056Z-0ac7`. `util/ad-hoc/register_open_set.py` reads 35 open, and `util/ad-hoc/register_status_crosscheck.py` AGREE.
5. **W0.1's service-core half**, the environment swap of the shared `JuniperCascor1`, is an OWNER-ACTION. The `:8202` cascor that imported from it stopped with the trio on 2026-10-30, and no listening service runs from it, though short-lived processes do: it is this host's `python3` and the experiment stack's default cascor env (§4 Wave 1; §8; v1.15.9). Ruled 2026-10-18: the Overtoad runs it at the next cascor restart on the original host, and M0 closes on its date (2026-10-24) with it as an Overtoad follow-up.
   - **Widened 2026-11-03** (v1.15.11): the Overtoad runs a widened refresh, editable `--no-deps` reinstalls of juniper-service-core, juniper-observability, juniper-recurrence-model, juniper-recurrence, juniper-recurrence-client and juniper-data-client, and then a session re-runs `util/recurrence_env_preflight.bash`. It had not run as of 2026-11-04.
   - `util/ad-hoc/2026-11-01_simulate_w0_1_env_refresh_pip_check.py` predicts one preflight finding before the refresh (recurrence 0.5.0's metadata requires juniper-service-core `>=0.6.0`, and the environment holds 0.5.0) and none after. Re-run on 2026-11-04, it gives the same.
   - **Ran 2026-11-04** (~14:40Z, at the Overtoad's word; v1.15.12): it exposed the model-core floor bug that juniper-recurrence 0.8.1 fixes (the 2026-11-06 block above). v1.15.11's "had not run" was written earlier that day.
6. **Do not dispatch W0.1–W0.9, Phase 1 (W1.1–W1.14) or the done W5 items again.** Further P12 work follows the **Next** bullet of `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` (v1.7.24): R-DATA-2, as juniper-data 0.18.0, with W5.7 (§5) and the Overtoad's open items (§6 A1; A9 is ruled). The juniper-ml 0.11.2 cut is done (R-ML-SERVERS; v1.15.2), 0.11.3, recurrence-client 0.3.1, 0.11.4 and 0.11.5 are published (§5; v1.15.4, v1.15.5, v1.15.14, v1.15.16), and the W1.11 and W1.12 smokes passed on the 0.8.0 image (2026-10-25; that plan's v1.7.17).

### XC-CLEAN (T6, Overtoad signal): one cleanup pass, behind its gates

**Gates:**

- XC-PRESERVE is done.
- P2's O2 (provenance refs) is ruled.
- P7's D4 (p01's five ignored `.h5` files) and D5 (the WIP branch) are ruled.
- P8-02 has run: the six local-only evidence branches stay until round 2.
- P9-01 has run: `ancient-yawning-biscuit` stays until P9's round 6.
- P3-29's keep-until conditions hold: the data worktree until P3-03, and the cascor shortfall worktree until P3-05.

Diff every dirty worktree and check its ignored files first. Since ml#2187 (`util/worktree_cleanup.bash` 1.1.1, 2026-10-08), the tool's refusal lists the commits that would be lost; before it, that list was always empty (`EX/round10-laneB2-schedule.md` R10B2-24). It does not cover dirty or ignored files.

**KEEP:**

- `.claude/worktrees/curious-plotting-hummingbird` (H-16);
- the P6 pin and cap64 worktrees, and `shadow-ec-cap64/`;
- `…perf--logging-hot-path…`;
- the spec-v2 pin worktree (`…90ad035e`).

Never run `util/remove_stale_worktrees.bash`. The item IDs this pass covers are in Appendix B row 16.

### XC-PATHS (T6): ml#2117 moved older handoffs

ml#2117 (`8b6edddd`, 2026-10-04 11:16Z) moved older handoffs into month folders (`HO/HANDOFF_2026-09/`, …). Several consolidated handoffs now cite predecessors at paths that no longer exist, and some verification commands read as "done" when they are not (§10). Use the current paths; a PR that repoints them can ride P9-15.

---

## 4. The program

For any item, read its path's handoff **and** its extraction report's §4, which carries the hazards found on 2026-10-04.

### Wave 0 — now (T0)

**The Overtoad sitting, in this order.** The rulings that gate the host steps come first, because each takes minutes. `…RECOVERY-PLAN.md` §6.3's "In this order" covers only its steps 1–9, which this sitting runs as items 2–4. Nothing needs preparing before item 1, so the host steps never wait on session prep. Items 4–8 go ahead while item 3's runs complete unattended, since those last hours.

Four session items come before **sitting item 8**: S0.9 (A1's asks, A9's menu and O7's remainder for A5), S0.10 (the CI budgets that A8 depends on), S0.12 (A6's compaction list) and S0.13 (the reads of ml#2183, ml#2185 and ml#2196, for A10). S0.3's R3B DEFECT-1 menu is done: the Overtoad ruled on 2026-10-08, and ml#2199 folded it in.
S0.13 gates only A10's limbs, which move to the mid-wave sitting if S0.13 is not done; the rest of item 8 does not wait for it (`EX/round11-laneB2-schedule.md` R11B2-08). S0.7 no longer feeds it: the fleet rows are done (XC-FLEET).
One session item comes before **sitting item 6**: S0.14, the count-only search for XC-CRED (`EX/round12-laneB2-schedule.md` R12B2-08; `EX/round13-laneB2-schedule.md` R13B2-03). If its counts are not ready, item 6 rules XC-CRED as if the count were zero, the question open, and takes them at the mid-wave sitting.

1. **The rulings the host steps need**, none of which needs session prep. O-10's gate is in `…RECOVERY-PLAN.md` §6.6; N-1 and N-2 come from `EX/extraction-P1-backup.md`, and O13 from `EX/extraction-P2-canopy.md`:
   - from A2: O-10 (item 4), N-1 (item 5's watchdog default) and N-2 (item 3's Tier-2 scheduler);
   - A5's O13, which item 6's XC-SENTRY (b) needs.
2. **Phase C, steps 1–7** of `…RECOVERY-PLAN.md` §6.3, in order, about 20 min.
   - Step 1 includes `sudo rm -r /home/duplicati/bin`.
   - Step 3 removes `…/curious-plotting-hummingbird/.env`, the file only, after the S-7a fingerprint reconciliation. Never remove the worktree.
3. **Tier 2 install** (`…RECOVERY-PLAN.md` §6.3 step 8).
   - Run it as the installer prints (`util/install_juniper_backup_timer.bash:205-214`): first OK with **both** sticks mounted, then SKIPPED, then the class-1 drill.
   - `…RECOVERY-PLAN.md` §6.3 step 8's text on `main` (L255) and `…INTEGRATED-DESIGN.md` L2277 prescribe SKIPPED first, with one stick. That is wrong (`pr2114.md` BLOCKER-1; §10).
4. **`…RECOVERY-PLAN.md` §6.3 step 9**: if O-10 is yes, `disable --now` the T0 snapshot timer. Phase B merged first (ml#2199), so the step stays P0.5a item 2's, before P0 (`…INTEGRATED-DESIGN.md` L2828).
   - That the timer has copied the empty database over the recovery snapshot since 2026-10-09, running the primary checkout's script that ml#2199 re-pointed, is recorded outside the repository on 2026-10-10; the Overtoad confirms at the sitting.
5. **Watchdog redeploy** (ml#2134): the primary checkout was synced on 2026-10-05 (`…round3-fold-in-pending.md`); confirm it is still current, then run `bash util/ad-hoc/yamaguchi_watchdog_deploy.bash --backup-id 2`. Every check then records `ALERT UNREACHABLE` until the web credential exists, which is the intended signal, and the deploy is re-run after `…RECOVERY-PLAN.md`'s Procedure B.
   - ml#2199's body and `…phase-b-merged-b9-next.md` list this deploy as owed. That it ran on 2026-10-05 is recorded outside the repository on 2026-10-10; the Overtoad confirms at the sitting, and runs it if it has not run.
   - H-23: until P0 step 10's restart, the PAUSED_WITH_QUEUE alert's "resume" is wrong; do not resume (`EX/round12-laneA-reprobe.md` R12A-05). S0.3's small PR corrects the alert's text; a deployed watchdog takes it only after a primary sync and a redeploy.
6. **XC-SENTRY** (a) or (b) or both; **XC-CRED**, with S0.14's search counts, or, if they are not ready, as if the count were zero (XC-CRED). Ruling 6 of 2026-11-13 settles (b) for the trio (blank DSNs at its restart); (a), and (b) for the other services, stay open (v1.15.16).
7. **XC-LEAKS settings**: secret scanning and push protection in juniper-deploy, and non-provider patterns in all nine repositories. Unchanged on 2026-10-10 (GETs): deploy's scanning and push protection are off, and non-provider patterns are off in all nine (`EX/round14-laneA-reprobe.md` R14A-08).
8. **The other Group A rulings**:
   - A1's remainder: P6 OD-2, canopy#685 call (a), and F-S10's data-client and cascor fixes (§6 A1). The rest of A1 was ruled on 2026-10-17 and 2026-10-18;
   - the rest of A2: O-2, O-7, O-8 and O-12, and Phase D's O-1, O-13 and O-14. O-1, O-2, O-7, O-13 and O-14 gate Phase D (P1-18), none gates a host step here, and none needs prep (`EX/round7-laneB2-schedule.md` R7B2-01). Phase B (ml#2199) merged with O-12 open, implementing O-7's and O-8's recommendations with no ruling recorded on either (`…RECOVERY-PLAN.md` L368–369, L373); the Overtoad rules or confirms them here;
   - A4;
   - the rest of A5: O2, O7, P4 D-4/D-5 (ruling 5 of 2026-11-13 answers D-4, and D-5 for cascor 0.14.0 only; §6 A5);
   - A6, the 2026-10-05 `MEMORY.md` compactions (ratify or revert);
   - A7, the concurrency rule and its enforcement;
   - A8, if P9-13 triggers it;
   - A9: ruled in full, DC-0.6's two numbers on 2026-11-03 (§6 A9) and the rest on 2026-10-18;
   - A10: the limbs for ml#2183, ml#2185 and ml#2196, on S0.13's reads (the fleet rows are done: XC-FLEET).

**Sessions, in parallel lanes, under §1.3:**

- **S0.1 — XC-PRESERVE**, by row and by actor (§3).
- **S0.2 — XC-LEAKS session work**: the config PRs of data, canopy and deploy; recurrence's step, config and hook; juniper-ml's owed scans (§3 XC-LEAKS, the juniper-ml row); and the local full-history scans with `--redact`. P1-11's hook is in juniper-ml since ml#2203.
- **S0.3 — P1 follow-through.** P1-01..P1-04 merged as ml#2134, and P1-05..P1-10 as ml#2199 (§4 Wave 1, Tier-1 item 1). #2119 and #2128 were closed after ml#2184 merged, #2119's `duplicati_api.py` row and #2128's corrected job-2 helper list folded into the section carried from #2177, and #2129 before them (XC-FLEET; `EX/round12-laneA-reprobe.md` R12A-07). P1-25, `pr2115.md`'s nits, is hygiene (T6).
  - **This plan's record merged (ml#2214, 2026-10-10)**, so the gate is on `main`. A small juniper-ml docs PR, under the pre-push scan, corrects `docs/REFERENCE.md`'s two lines that prescribe a resume for PAUSED_WITH_QUEUE (L720 and L779 at `d14b86e5`) to: "not before P0 step 10's restart: a resume runs the first start's queued copy, with the old retention (H-23)" (`EX/round14-laneB-attack.md` R14B-15).
    - The same PR corrects the watchdog's alert text (`util/ad-hoc/yamaguchi_watchdog.py` L231), which advises the same resume, to "not before P0 step 10's restart", with its pin in `tests/test_yamaguchi_watchdog.py` if any. A deployed watchdog takes it only after a primary sync and a redeploy (`EX/round13-laneB1-safety.md` R13B1-16).
    - It also qualifies the watchdog docstring's "Always a fault, whatever the uptime" (L29–31) for that window, in which a held queue is the expected state (`EX/round14-laneB-attack.md` R14B-16).
    - The rest of that section waits for its own PR (XC-FLEET; `EX/round12-laneB2-schedule.md` R12B2-01). §8 orders the three `docs/REFERENCE.md` PRs, this one first.
    - Every upload of that file meets the gate finding keyed `docs/REFERENCE.md:6200:121:juniper-header-refusal:617fbd3a74` at `81d3fbb3`, a placeholder in a fenced block, read and accepted (`EX/round12-laneA-reprobe.md` R12A-13).
    - At `d14b86e5` (and on `main`, `6f5de915`) the gate prints two keys on L6228, columns 120 and 121, HASH `617fbd3a74` unchanged: a line two staged parts share. Read it once and accept both, or the gate fails closed; the gate re-keys the line before each upload (`EX/round14-laneA-reprobe.md` R14A-03).
  - **R3B DEFECT-1 (H-23)**: done. The Overtoad ruled on 2026-10-08, and ml#2199 folded the ruling in (§11 H-23).
  - **Now that the gate is on `main`**, check what ml#2179 published before it was: its 37 files as merged (`…PHASE-B-CONSENSUS-RECORD.md`, `…round3-fold-in-pending.md` and the round-3 harness among them), its commit message and its PR body.
    - They are backup-arc text, so run the gate, the `--names` read and the read of every line (`--all`) over them (§3 XC-PRESERVE method).
      - `…PHASE-B-CONSENSUS-RECORD.md` alone had 3,618 lines before ml#2199; the line read listed 69 of them before round 9's widening and 71 after; the widenings of rounds 10, 11 and 12 add none (re-measured; round 12's read prints 36 lines above and 218 below them), and the read now prints the nearest non-blank line above and the five non-blank lines below each (`EX/round11-laneA-reprobe.md` R11A-04; `EX/round13-laneA-reprobe.md` R13A-08).
        - Gates v6 and v7 flag the same seven of that record's lines and nine findings on six lines of three harness scripts, none credential-shaped by masked shape (`EX/round8-reconciliation.md`; `EX/round9-laneB1-safety.md` R9B1-03; `EX/round10-laneA-reprobe.md` R10A-06).
    - Record the accept keys and the read's counts, never its output, in the body of S0.3's docs PR (P1-10's PR merged without them, as ml#2199), and send any real value to XC-CRED (`EX/round9-laneA-reprobe.md` R9A-05; `EX/round9-laneB2-schedule.md` R9B2-04).
  - **The same, for ml#2184's backup-arc lines**: it also published before the gate was on `main`, and the section it carried from #2177 is backup-arc text with a credential subsection (62 of its added lines hold a credential word, 18 of them in that section's 141; `EX/round13-laneA-reprobe.md` R13A-06).
    - Run the gate, `--names` and `--all` over its added hunks with ten context lines, built with `git diff -U10 959748c5 1da05a92`, since the API omits `docs/REFERENCE.md`'s patch, and over its commit message, title and PR body (`EX/round13-laneB1-safety.md` R13B1-15; `EX/round13-laneB2-schedule.md` R13B2-10). Record keys and counts the same way (`EX/round12-laneB2-schedule.md` R12B2-12).
  - **And ml#2199 and ml#2201**, which merged before the gate reached `main` (ml#2214), ml#2199's body recording no pre-push scan: ml#2199's 63 files as merged (2,824 new lines of verbatim backup-arc reports), its head commits `fa5bd8f8` and `6c5c94e4`, its message and its body; and ml#2201's handoff, `…phase-b-merged-b9-next.md`. Same reads; keys and counts only.
- **S0.4 — P3's Sentry F-PRs**, one at a time, each validated before it reaches a branch, with H-14 applied:
  1. P3-07: juniper-ml F2 `before_send_transaction`, F6, F9 and F10, plus service-core F3 and F5. **Merged 2026-11-08** as ml#2523, after rounds short of §7.1's top cell (v1.15.15; §5, the note on R-OBS-SC-2).
  2. Then P3-08: cascor F3, F4 (the conftest DSNs), F5, F7 and F9.
- **S0.5 — P3-06.** The validation round on canopy#685 runs now, from a fresh tree, sized as §7.1 sets out. The fix-forward, and its own round, wait for A1 (call (a)) and A4 (calls (b) and (c)) to set the scope (P3 D-04 "can change scope"). canopy#702 has since changed related detail handling, and canopy#721 (merged 2026-10-08) ships the `outbound_errors` module that #685 added but left out of the wheel; the round covers both.
- **S0.6 — P3-11.** The closes PR files APD-ECO-013, APD-ECO-014 and APD-CASCOR-014 as OPEN, with note 1's residue from `EX/extraction-P3-defect-register.md`. It also takes in the open defects of `…CURSOR-FLOOD-3-DISPOSITION.md`'s §4, the five fixed on 2026-10-08 excluded (XC-FLEET), or names the register PR that will (`EX/round12-laneB2-schedule.md` R12B2-16).
- **S0.7 — XC-FLEET check, recurring.** §3's table is done, but the fleet keeps running. Before each sitting and at the start of every session that works this plan, in any wave, run a census (this plan's census tool, on `main` since ml#2214, or ml#2185's `util/ad-hoc/2026-10-08_fleet_flood3_census.py`), and triage any new draft by file before the sweeper arms it (H-1) (`EX/round12-laneB2-schedule.md` R12B2-10; `EX/round13-laneB2-schedule.md` R13B2-07). At 20:30Z on 2026-10-10 no fleet PR was open.
- **S0.8 — P2-16.** Fix F-ML-002 on current `main` (ml#2139 changed `util/isolated_stack.bash`), keeping ml#2182's preflight and launcher suites green (§8; `EX/round10-laneB2-schedule.md` R10B2-04).
  - **Hazard**: a test of `--down` with the default environment kills the trio's ports, and deletes the snapshots under whatever `JUNIPER_E2E_PROJECT_DIR` names.
  - Set all four `JUNIPER_E2E_*_PORT`, `JUNIPER_E2E_RUN_DIR` **and** `JUNIPER_E2E_PROJECT_DIR` to scratch values.
  - Run `--dry-run` first, and check the `rm` path it prints.
- **S0.9 — XC-P12, before sitting item 8.** Prepare the ratify-or-revert asks for phase 0 (A1) and Phase 1's waves 1 and 2 (A9, R7 among them), and A9's menu. The consensus review of `…EQUITIES-CV-BLOWUP-INVESTIGATION.md` is done (ml#2168), so R5 joins Group B's P12 asks. Overtaken: the Overtoad ruled those asks, R5 among them, in the P12 sessions of 2026-10-17 and 2026-10-18 (XC-P12).
  - Also derive what remains of Y2 wave 2 for A5's O7: compare 2b's and 2c's frozen bodies (XC-PRESERVE row e) with ml#2164 and deploy#242/recurrence#193, and settle the snapshot-directory name (`…p1-wave1-in-flight.md`). The name is settled (`${RUN_DIR}/snapshots`, Overtoad ruling 2026-10-18; juniper-canopy#751); the frozen bodies' comparison is not re-probed.
- **S0.10 — P9-13, before sitting item 8.** Re-measure all nine CI budgets, report only. Re-pins wait for P9 OD-2 (A8). A stale budget makes `util/safe_merge.py` refuse healthy PRs on every path.
- **S0.11 — F-S10**, for whatever the Overtoad accepts at §6 A1. W1.14's part is done: it merged with its tests (recurrence#203) and ships from recurrence 0.6.0. What remains is the data-client and cascor fixes, if A1 accepts them.
  - **The test.** Plant a fake key with a leading blank and a line break, since F-S10 fires only on such a key, and search for its core and for its repr and JSON escapes, not for the planted value as written (`EX/round9-laneB1-safety.md` R9B1-06). Each test builds the Sentry event the service would send (`sentry_sdk.utils.event_from_exception`), under the service's options: observability 0.4.0's, R-OBS-SC's 0.4.1, then R-OBS-SC-2's. It fails if the key appears anywhere in the event.
  - **And the log records.** That event holds only `level` and `exception`, but log lines reach Sentry three more ways: as Sentry log records (`enable_logs=True` in observability 0.4.0 and 0.4.1, and in this repository's `juniper-observability/juniper_observability/sentry.py`), as an error event for each ERROR line, and as breadcrumbs on later events.
  - So each test also drives every relay path with the fake key, and fails if the key reaches any response body, raw and JSON-decoded (the 409, 502 and status bodies), or any log record the path emits (`EX/round9-laneB1-safety.md` R9B1-05).
    - Search `vars(record)`, not only `getMessage()`, `args` and `exc_text`: sentry-sdk also sends every `extra=` attribute (`EX/round8-laneB1-safety.md` R8B1-07; `EX/round9-laneB1-safety.md` R9B1-06).
    - Capture with a handler on each relay logger, at the production level or lower, or by hooking `Logger.callHandlers` as sentry-sdk does: cascor's `juniper` logger does not propagate to the root logger, where `caplog` listens (`EX/round9-laneB1-safety.md` R9B1-06).
  - **Canopy**, the last hop, gets its own test whatever A1 accepts upstream: drive its start-training path with a cascor 409 that carries the fake key, and check the body, the ERROR record and the event (`EX/round9-laneB1-safety.md` R9B1-05).
    - The test also drives canopy's own data-client paths (`src/demo_mode.py`'s client at L1037–1039 and `regenerate_dataset_from_generator`'s at L1958–1962, two log sinks; `EX/round14-laneA-reprobe.md` R14A-05) with a padded fake data key, on canopy 0.8.1 and on `main` with canopy#683/#685's outbound-key screen, and checks the same (Overview 2; `EX/round13-laneB2-schedule.md` R13B2-02).
  - **FastAPI's native telemetry.** data#454 (merged 2026-10-08) turned it off in juniper-data's app factory; its body says FastAPI 0.142 turns it on by default. On `main` that day, cascor locked FastAPI 0.142.2 and canopy 0.142.4, neither set the option, and each lock held `opentelemetry-api` with no SDK, so the spans had no exporter; recurrence locked 0.141.1 (`EX/round9-reconciliation.md`, "Drift taken in"). cascor#755 and canopy#816 set it on 2026-11-13 (v1.15.16).
    - The trio runs from conda environments, not locks: `JuniperCascor1`, `JuniperCanopy1` and `JuniperData` held FastAPI 0.137.0 and no OpenTelemetry distribution (`EX/round10-laneB1-safety.md` R10B1-08).
    - So run each relay test under each lock's FastAPI (the images) and in each trio environment, before and after its upgrade, and record the setting. If a lock or an environment gains an OpenTelemetry SDK, a configured provider or an exporter, the spans become another path and the test drives it.
  - **What that event holds.** sentry-sdk walks the chain the way `traceback` does (`__cause__`; else `__context__` unless `__suppress_context__` is set). For each link it reads `.message` and `.detail` before `str()`, and appends `__notes__`. It also sends every frame's local variables unless `include_local_variables` is off, which observability 0.4.0 does not do and 0.4.1 does (`EX/round7-laneB1-safety.md` R7B1-07).
  - `raise … from None` inside an `except` keeps the original on `__context__`, which that walk skips.
  - **Recurrence (W1.14)**: `map_data_error` builds its `HTTPException` with a fixed phrase and the upstream status. The three routes raise it `from None` (`routers/training.py:60`, `predict.py:62`, `crossval.py:76`), and their WARNING lines one line above stop logging the error text.
    - The settings loader refuses a key with leading whitespace or a line break. Test `map_data_error`, the three routes and the loader, and on `main` (since W1.5) drive `GET /v1/training/status` after a failed training run, through the recorder's mapped and unmapped branches (`EX/round11-laneB1-safety.md` R11B1-06).
    - After W1.14 merges, this item's actor opens the juniper-ml docs PR that corrects the `docs/REFERENCE.md` section carried from ml#2152, keeping its operator rule for every relay H-22 still covers and for records written before the key's rotation (XC-FLEET; `EX/round12-laneB2-schedule.md` R12B2-03; `EX/round13-laneB1-safety.md` R13B1-01).
  - **Data-client fix at the source**: its error text never quotes a header value, and it raises with no cause or a sanitized one.
  - **Cascor fix, if accepted**: refuse a data key with leading whitespace or a line break (`EX/round7-laneB1-safety.md` R7B1-11).
    - Check the value that `get_secret` (`src/api/secrets.py`) returns from both its branches: the file branch (L35) strips only the ends, so an inner line break survives.
    - Raise for the data-key callers only (`src/api/app.py` L517, `src/api/lifecycle/manager.py` L4922), outside pydantic, with a message that carries no value. Returning `None` would let the data client re-read the raw variable, and an error raised in the inbound-key path's pydantic validator would echo the settings input.
    - Plant a fake inbound key in the test as well.
    - The relays drop the upstream text and the chained cause: `src/api/lifecycle/manager.py:4353`, `:4955` and the WARNING at L189–195; `src/api/routes/training.py:129–130`, `:337`; and `src/api/app.py:589–591`, whose `auto_start_failure` reaches a 200 status body (`manager.py:3361`). It rides R-CASCOR (§5).
- **S0.12 — A6's list, before sitting item 8.** List what the two 2026-10-05 compactions moved out of `MEMORY.md`, each entry with its hook text, checked against the hook rule (XC-MEM step 1), for the Overtoad to ratify or revert.
- **S0.13 — the after-the-fact reads of ml#2183, ml#2185 and ml#2196, before sitting item 8** (the gate is on `main` since ml#2214). ml#2183 published 170 files (165 added), among them canopy leg logs, census recordings and validator reports extracted from agent transcripts, before the gate was on `main`; round 9 gated four of them with v6 and read six with the pre-widening read (`EX/round10-laneB1-safety.md` R10B1-01; `EX/round10-laneB2-schedule.md` R10B2-02).
  - It was squash-merged from nine head commits, which stay public through its pull ref, with their messages and the earlier versions of four scripts (`EX/round11-laneB1-safety.md` R11B1-09).
  - Run the gate, `--names` and `--all` over its files as merged (the census evidence first), every version of every file in its head commits, its merge and head commit messages, its branch name, its title, its PR body, its issue comment and its review comments. Record keys and counts, never output, in A10's ask; send any real value to XC-CRED (`EX/round12-laneB1-safety.md` R12B1-13).
  - The result is A10's input for ml#2183's limb, with the options and recommendation A10 gives (`EX/round10-laneB2-schedule.md` R10B2-09).
  - **ml#2185, the same way**: it merged before the gate was on `main`, from five head commits, with agent-written evaluations (`…CURSOR-FLOOD-3-DISPOSITION.md` and a 1,183-line verdicts JSON) and the transcript-extraction tool. Run the gate, `--names` and `--all` over every version of its files in its head commits, and its messages, branch name, title, body, its review's body and its review comments (`EX/round13-laneB2-schedule.md` R13B2-10). Its result goes to A10 beside ml#2183's.
    - Round 12's Lane B1 ran them over the merged text only (gate exit 0; `--names` 6 lines, none value-shaped), which does not cover the head commits (`EX/round12-laneB1-safety.md` R12B1-08; `EX/round12-laneB2-schedule.md` R12B2-12).
  - **ml#2196, the same way**: before the gate was on `main` it published canopy#731's evidence, live census recordings and logs (`reports/e2e-canopy-2026-09-02/pacer-live/`) and condensed validator reports derived from transcripts (`reports/e2e-canopy-2026-09-02/consensus/2026-10-08_validator_reports_canopy731_pacer_rounds1-3.md`). Whether they carry relay text was not read (H-22). S0.13 reads it, and A10 rules on it.
  - The same may apply to earlier PRs that archived transcript-extracted reports before the gate (not checked).
- **S0.14 — XC-CRED's count-only search, before sitting item 6.** It has no A1 dependency. Search for the three refusal texts over the shared run index's tree (`~/.local/state/juniper-experiments/`), the run directories of every worktree, and the suite registries and reports, and record the counts, never the output, in a file of their own (XC-CRED; `EX/round13-laneB2-schedule.md` R13B2-03).
  - If the counts are not ready by sitting item 6, item 6 rules XC-CRED as if the count were zero, the question open, and the mid-wave sitting takes the counts.

### Wave 1 — unblock the release train (T1)

**Security delivery.** Done out of order: R-OBS-SC was cut as observability 0.4.1 and service-core 0.7.1 (2026-10-08; served 2026-10-10) without P3-07, and then the first lock round merged in all four consumers: recurrence#199, data#478, cascor#711 and canopy#739 (2026-10-10). data#478's body records no relay run, and no lock PR names S0.11 (cascor#711 and canopy#739 were not read in full). Now:

1. P3-07 validated and merged. **Merged 2026-11-08**: ml#2523 (`a67061bd`), after rounds of three, two and one agents, short of §7.1's top cell (§5, the note on R-OBS-SC-2).
2. Mid-wave sitting: P3 D-03. D-02's version is set by the Overtoad's ruling of 2026-10-10: a patch, which every consumer cap admits, so no cap PR comes first. **Ruled 2026-11-08 for the lock PRs**: "This arc opens them" (step 4). Who opens the floor PRs was not asked then: **ruled 2026-11-09** ("In release PRs (Recommended)"), so each consumer's next release PR raises them, as cascor#758 and canopy#818 did (v1.15.16; §5, the note on R-OBS-SC-2's follow-ups).
3. **R-OBS-SC-2**: observability 0.4.2 and service-core 0.7.2 (§5). **Shipped 2026-11-09**: a session cut both on 2026-11-08 on the Overtoad's "Approve both cuts", where §5's rules have the Overtoad cut, and they were published when the Overtoad approved both `pypi` gates.
4. The second lock round: each consumer's **image** lock PR (P3-18), each carrying S0.11's relay run. Cascor moves both `requirements.lock` and `requirements-cpu.lock`. **Merged 2026-11-09**: data#525, cascor#748, canopy#806 and recurrence#233, each carrying the per-lock probe the Overtoad ruled in place of S0.11's relay run, whose tests are unwritten (§5). It came before any data-client fix; if A1 accepts one, another lock PR follows its release.
5. The Overtoad: upgrade the trio's environments (XC-SENTRY), from R-OBS-SC-2, or from 0.4.1 and 0.7.1 now and again after R-OBS-SC-2 (the Overtoad's choice, at the mid-wave sitting). A session then runs S0.11's relay tests (since ruling 6 of 2026-11-13, the per-lock probe) in each upgraded environment, with the six Sentry DSNs set to empty, and records FastAPI's telemetry setting; then the Overtoad restarts. Step 4's image lock PRs carry the same run (`EX/round11-laneB2-schedule.md` R11B2-07).
   - Each environment's package versions are recorded before the upgrade, and the restart waits for a recorded pass. A failure holds the restart: under stop-first, the Overtoad reinstalls the recorded versions before any restart; under the clone option, a smoke import and the relay test's fast subset (since ruling 6 of 2026-11-13, the per-lock probe) run in the live environment after its upgrade and before the restart (`EX/round13-laneB2-schedule.md` R13B2-06).
   - Name the interpreter per environment. `JuniperData`'s `pytest` runs a `python3.14` that lacks FastAPI and sentry-sdk, which sit in its `python3.14t`; any test-only install there is the Overtoad's, inside the upgrade (§8).
   - The trio keeps serving from the environment being changed, so stop it before the upgrade, or run the session's tests in a clone of each environment and upgrade the live one at the restart (`EX/round12-laneB2-schedule.md` R12B2-06). The trio has been stopped since 2026-10-30 (the trio route below; v1.15.9), so this applies again only if it restarts before the upgrade.
   - **2026-11-09** (v1.15.15): R-OBS-SC-2 is on PyPI, so the 0.4.1-first option is moot, and step 4's PRs carried the per-lock probe, not S0.11's run. The environments differ: `JuniperData` (its `python3.14t`) and `JuniperCanopy1` hold observability 0.4.0 and service-core 0.5.0 from PyPI, and need the upgrade.
   - `JuniperCascor1` holds both as editable installs of the juniper-ml primary (W0.1, 2026-11-04; XC-P12). On 2026-11-09 that checkout, on another session's feature branch, held 0.4.2's and 0.7.2's code, while pip reported 0.4.1 and 0.7.1. So its input is that checkout, not PyPI: record the commit it runs, not pip's version. O13 did not name the juniper-ml primary. **Ruled 2026-11-13** (ruling 7 of 2026-11-13; XC-P12; v1.15.16): guarded session pulls cover it, on `main` and clean, never a branch switch.
   - Until ruling 6 of 2026-11-13, the restart waited for a recorded pass of S0.11's relay tests, which are unwritten: canopy's needs no A1 ruling, while the data-client and cascor parts wait on A1's open limbs. A pass for cascor and canopy might also have needed those fixes or 0.4.3, since 0.4.2 does not scrub exception values. It now waits for the per-lock probe's recorded pass in each environment (next bullet).
   - **Ruled 2026-11-13** (ruling 6 of 2026-11-13, "Probe per environment", 02:40:52Z; v1.15.16): after the Overtoad upgrades the three environments, a session re-runs the per-lock probe in each and records the result, and the restart proceeds on that record, on P3-05, and with the six Sentry DSNs blank. F-S10's relays stay untested until S0.11's tests exist.
     - The ruling names only what stands in for the relay tests, so the rest of this step holds: record the commit the editable installs run, not pip's version. On 2026-11-15 the trio was still stopped, `JuniperData` and `JuniperCanopy1` still held observability 0.4.0 and service-core 0.5.0 (read in place), and `JuniperCascor1` imported the primary at `eeb5c694` (XC-SENTRY).
       - v1.15.18: `JuniperData` and `JuniperCanopy1` hold observability 0.4.2 and service-core 0.7.2 since R21 (2026-11-24); its second pass, to 0.4.3, and R22's probe wait for 0.4.3 on PyPI, and the primary's `main` carries 0.4.3's code (§5, the note on the template sweep).
       - v1.15.20: both done on 2026-11-29: the second pass took both to observability 0.4.3 at 02:00Z, and R22 passed in all three environments at 02:01Z (§5, the note on the template sweep).
6. **The consumer releases** (ruling 5 of 2026-11-13, "cascor + canopy now (Recommended)", 02:28:23Z; v1.15.16). This is the image path: it follows step 4 and runs beside step 5, the trio's. juniper-cascor 0.14.0 and juniper-canopy 0.10.0 were cut from `main` on 2026-11-15, each raising its floors in its release PR (round 1's ruling 1). The Overtoad approved both `pypi` gates, and PyPI serves canopy's wheel since 05:17Z and cascor's since 05:24Z. 0.14.0 is not R-CASCOR, whose gates stand.
   - **Pinned 2026-11-15** (v1.15.16): cascor's gate was approved on ruling 1 of 2026-11-15, whose file-by-file check passed at 05:41:45Z. juniper-deploy#278 then moved cascor to 0.14.0 and canopy to 0.10.0, and `util/safe_merge.py` squash-merged it at 05:48:57Z (`db7b7cb4`) under the Overtoad's merge approval, once its required checks were green (§5, the note on R-OBS-SC-2's follow-ups).
     - The Overtoad restarts the juniper-deploy stack (ruling 6 of 2026-11-13 governs only the trio's restart).
       - v1.15.18: no Juniper container exists (`docker ps -a`, 22:49:02Z on 2026-11-26), so this is a bring-up (R25), with the DSNs XC-SENTRY's (b) decides for those services (R9; `…REMAINING-TASKS.md`).
     - data waits for 0.18.0 (R-DATA-2), and recurrence for its next release. #278 left `docker-compose.yml:598` at `juniper-recurrence:0.8.0` while 0.8.1 is published (PyPI since 2026-11-06, and GHCR), so juniper-deploy's `scripts/verify_published_images.py --fail-on-stale` still exits 1 on it. Whether recurrence's pin moves is the Overtoad's.
       - v1.15.18: it moved: juniper-deploy#284 (2026-11-23 20:55:09Z, `7e996845`) pins 0.8.1 on the Overtoad's "Move it now (Recommended)", and `--fail-on-stale` exits 0.

**F-S10 delivery** (for the fixes accepted at A1). Every route starts with the fixes validated (§7.1 item 3) and merged. After that the three routes are independent.

A fix merged to a maintenance branch (R-DC-PATCH's `v0.5.0` branch, or vehicle (a)'s branch from its tag) has no ruleset there, and no PR-triggered CI: data-client's `ci.yml` runs on PRs to `main` and `develop`, and recurrence's `ci-recurrence-app.yml` on PRs to `main` (`EX/round8-laneB2-schedule.md` R8B2-04). So:

- open its PR only after §7.1 item 3's round;
- label it `stacked-pr`, for the base-branch guard;
- run the repository's CI on the branch head by `workflow_dispatch`, or its suite locally where the workflow lacks that trigger;
- read the result before the cut.

The routes:

- **The trio** (conda environments). `JuniperCascor1` holds data-client 0.5.0 and cascor 0.11.0 as **editable installs of the primary checkouts** (`EX/round6-laneA2-claims.md` R6A2-01). A restart runs whatever those checkouts hold, so PyPI is not the input. The Overtoad:
  - either syncs the data-client primary to the fix on a `v0.5.0` maintenance branch, or swaps that editable install for R-DC-PATCH's 0.5.1 wheel. data-client `main` carries W1.4's breaking contract since 2026-10-05 (XC-P12), so a pull of the primary to `main` puts W1.4, not the fix alone, into the trio at its next restart;
  - brings an accepted cascor fix into the cascor primary (O13 governs that pull). Cascor has no maintenance branch, so a pull to `main` brings cascor `main` whole into the trio: R-CASCOR's unreleased content, #683's BLAS-2 default with its deployment note, and #690, which awaits P3-05 (§5). So pull only after P3-05, with #683's deployment note applied, or apply the fix to the primary's own commit on a local branch (`EX/round9-laneB2-schedule.md` R9B2-10);
  - restarts, which can share Security step 5;
  - verifies the code, not the version: pip reports 0.5.0 for an editable checkout whatever it holds.
  - **Stopped 2026-10-30** (v1.15.9), on the Overtoad's word: `util/isolated_stack.bash --down`, run from the juniper-ml primary with the trio's guard dir as `JUNIPER_E2E_RUN_DIR`, stopped data `:8101`, cascor `:8202` and canopy `:8051` at 08:25:52Z. The canopy E2E session was told first; its no-hold reply had arrived, and was read only after the stop.
    - The logs are kept in `juniper-ml/tmp/2026-10-30-trio-stop/`. Who pulls the cascor, data, data-client and recurrence primaries stayed open under O13 until 2026-11-03, when the Overtoad ruled guarded session pulls (XC-P12). Who may pull the canopy primary stays open (the Overtoad's answer of 2026-11-06; v1.15.13).
    - The cascor primary is cascor `main` whole (§5), which this route pulls only after P3-05, with #683's deployment note applied, and a later `--up` runs it as it stands.
    - The four canopy legs of 2026-10-10 (`:8052`, `:8053`, `:8058`, `:8059`) stay up; `:8052` and `:8053` have no cascor or data behind them now.
- **Images**: R-DC-PATCH, then the consumers' lock PRs. Cascor moves both locks, which pinned `juniper-data-client==0.5.0` (they pin 0.6.0 since the lock moves in cascor 0.13.0, and 0.6.0 carries F-S10 too); its image installs `requirements-cpu.lock`. Then R-CASCOR, which also carries a cascor fix, then juniper-deploy's image pins and a restart. The second lock round (Security step 4) picks up R-DC-PATCH only if it is on PyPI before its PRs open; otherwise another lock PR follows. It was not (v1.15.15).
- **Recurrence**: W1.14, then the vehicle ruled at A1. Its image builds at that Release, and a deployed stack also needs juniper-deploy's image pin moved, and a restart. `JuniperCascor1` also holds recurrence as an editable install of its primary checkout, and the launchers start recurrence legs from it, so a host leg needs that primary to hold the fix first (`EX/round7-laneB1-safety.md` R7B1-12).
  - **Done for PyPI and the image** (v1.15.0): vehicle (b), recurrence 0.6.0 and every later release; juniper-deploy pins 0.8.0 (deploy#257). Whether the recurrence primary in `JuniperCascor1` holds W1.14 was not re-probed, so host legs follow the bullets below.
  - Under vehicle (a), apply W1.14 to the primary's own commit on a local branch (`be081fae` in `…p1-wave1-in-flight.md`), and never sync the primary to the 0.5.1 tag's branch. The primary is 19 commits past the `v0.5.0` tag, among them #172's snapshot routes, #177's bench fix and #176's credential exclusions, so that branch would roll it back (`EX/round9-laneB2-schedule.md` R9B2-03).
  - Under vehicle (b), W1.14 merges to `main`, and the same local port to `be081fae` is open to the Overtoad: apply it, or host recurrence legs run unfixed until everything that imports the primary takes wave 1 (§6 A1; `EX/round10-laneB2-schedule.md` R10B2-17).
  - `main` past W1.14 also carries wave 1: recurrence#191's `target=`, and #192's 409 `detail`, now an object, whose canopy half is wave 2. The canopy E2E stack imports from that primary (`…p1-wave1-in-flight.md`), so move it to `main` only once everything that imports it takes wave 1.
- **Every local port is validated before the restart that loads it.** W1.14 on `be081fae` and a cascor fix on the cascor primary's own commit are different diffs from what merged: recurrence `main` was 5 commits past `be081fae` on 2026-10-08, through W1.14's routers, and cascor `main` carried 57 unreleased commits at the 2026-10-05 snapshot and 63 at v1.10.0's freeze.
  - Each port passes the fix's own S0.11 tests run on that commit, driving every relay that commit has, with the six Sentry DSNs set to empty, and the result is recorded beside the code check (`EX/round10-laneB2-schedule.md` R10B2-01; `EX/round11-laneB1-safety.md` R11B1-06; `EX/round11-laneA-reprobe.md` R11A-13).

**Data.** R-DATA shipped as data 0.17.0 without P3-03 and P3-09 (§5); R-DATA-2 is owed (Overtoad ruling 2026-10-10).

1. P3-01 (round 2 on `94ce8b1f`, rebased: the branch is 2 ahead and 24 behind `v0.17.0`, and data#476–#479 all touch `CHANGELOG.md`), then P3-02 if needed, then P3-03. The PR keeps the `Allow-Symbol-Loss:` line; then merge.
2. P3-09 and P5-09's PR, which share `[Unreleased]`.
3. Done: recurrence#195 raised recurrence's `[bench]` and `[bench-equities]` caps to `<0.18.0` (2026-10-10, after 0.17.0's cut).
4. P3 D-12 and D-07: 0.17.0 shipped on the Overtoad's instruction of 2026-10-08 without a BREAKING marker, and whether the Overtoad counts either as answered is not recorded, so both are asked at the mid-wave sitting. **Ruled 2026-11-06** (v1.15.12): D-07 is a retro-note (0.18.0's release notes name #437 a contract break, and `[0.17.0]` gains a BREAKING tag); D-12 is answered by the 2026-11-03 ruling.
5. Data's image lock PR: the first is done (data#478); the second merged on 2026-11-09 (data#525; Security step 4), so R-DATA-2's lock gate (Overtoad ruling 2026-11-06) is met.
6. **R-DATA-2**: data **0.18.0** (Overtoad ruling 2026-11-03), a minor, because W5.7 changes a default; cut once its gates clear (P3-03, P3-09). Before its Release, recurrence's `[bench]` and `[bench-equities]` caps (`<0.18.0`, item 3) are widened (§5).

**Cascor**: P3-05 validates cascor#690, and P3-08 merges; neither waits on the other (`EX/extraction-P3-defect-register.md`, P3-08's row). **R-CASCOR** follows both. Cascor's image lock PR is Security step 4's: the first merged as cascor#711, and the second as cascor#748 (2026-11-09, both locks), which waited on neither (`EX/round7-laneB2-schedule.md` R7B2-08).

- By the final census (2026-10-10T21:30Z), juniper-cascor 0.12.0 was cut ahead of P3-05 and P3-08: cascor#712, then Release v0.12.0 at 20:51:38Z, whose PyPI publish waits at the gate (run 38085392643; §5). Whether a fix-forward is owed for it is the Overtoad's (mid-wave sitting).
- cascor 0.12.0 and 0.13.0 shipped on locks that pin observability 0.4.1 and service-core 0.7.1, so a cascor image carries R-OBS-SC-2 only from a later cascor release; whether a fix-forward is owed stays the Overtoad's (v1.15.15).
- That later release is cascor 0.14.0 (v1.15.16): cascor#758 (2026-11-15 01:14:13Z, `bf6f0108`) raised the floors, and Release `v0.14.0` (01:28:19Z) was cut on ruling 5 of 2026-11-13, again ahead of P3-05 and P3-08. Its image is on GHCR, and its wheel is on PyPI since 05:24Z, the Overtoad having approved the `pypi` gate on ruling 1 of 2026-11-15 (run 43663237489). Its notes name no F-S10 fix and `src/api/secrets.py` is unchanged from `v0.13.0`, so the fix-forward question stands, now for 0.12.0 to 0.14.0.
  - juniper-deploy pins it since deploy#278 (2026-11-15 05:48:57Z).

**Canopy**: P3-06, then the image lock PR (the first merged as canopy#739; the second as canopy#806, 2026-11-09), then the O3 wording fix rides the release (or the Overtoad accepts O3), then **R-CANOPY-A**. The Overtoad may instead cut earlier for the P0 and accept a second patch cut after the lock PR (§6 A5, P4 D-4). At the final census (2026-10-10T21:30Z), canopy#740 proposed canopy 0.9.0, open (§5).

- That earlier cut happened: R-CANOPY-A shipped as canopy 0.9.0 (2026-10-17) on canopy#739's lock, so R-OBS-SC-2 (canopy#806, 2026-11-09) reaches a canopy image only through a later canopy release, the second cut P4 D-4 contemplates. D-4 was not ruled then (v1.15.15).
- That second cut is canopy 0.10.0 (v1.15.16), and ruling 5 of 2026-11-13 answers D-4. canopy#818 (2026-11-15 01:19:38Z, `57d90dec`) raised the floors, and Release `v0.10.0` was cut at 01:41:30Z. Its image is on GHCR, and its wheel is on PyPI since 05:17Z, the Overtoad having approved the `pypi` gate (run 43664277663).
  - Like 0.9.0, it was cut without P3-06's validation, the O3 wording fix and A4's asks (S0.5 open): its `[0.10.0]` section mentions none of #685, O3 or APD-ECO-009..012.
  - juniper-deploy pins it since deploy#278 (2026-11-15 05:48:57Z).

**P5-11 (ml#2064)**: first among the `util/experiments/` items, because P6 OD-3 depends on what it surfaces. Serialize by file (§8). **Bypassed 2026-10-27**: APD-ML-002's cascor train / val half (P6-08) merged first, under the Overtoad's rulings of 2026-10-26, which answer OD-3 for it (XC-P12 action 4). ml#2064's labeled block must now also carry `test_accuracy` into `stats.json`. **Done 2026-10-28** as ml#2381 (`c77b7be5`; XC-P12 action 4).

**Tier-1 recovery:**

1. **Done by ml#2199 (2026-10-09)**: P1-05..07 (the fold-in, R3B's DEFECT-1..4 among it, DEFECT-1 by the Overtoad's ruling of 2026-10-08), P1-08 (rounds 4–7, run at 3, 2, 1 and 1 lanes, short of §7.1's top cell), P1-09 (the record, `…PHASE-B-CONSENSUS-RECORD.md`) and P1-10 (`…INTEGRATED-DESIGN.md`'s §8 STOP cleared).
   - It merged with O-12 open and with no gate run; S0.3 runs the reads after the fact. It did not touch the `docs/REFERENCE.md` section ml#2184 carried from ml#2177, which gets its own PR (XC-FLEET). XC-PRESERVE row k was never P1-10's: it has its own archive PR.
   - P1-12 (B11) is not in it (`…RECOVERY-PLAN.md` L240: "not yet written (open)"): if Phase C step 5's count is non-zero, B11 needs its own validated PR before Phase D.
2. The Overtoad: P1-18 (Phase D, about 2 h), after O-1, O-2, O-7, O-13 and O-14 are ruled at the first sitting (`…RECOVERY-PLAN.md` §6.6). If Phase C step 5's count is non-zero, P1-12 must exist by then, in its own validated PR: Phase D step 7's key probe needs the candidates it extracts (`…RECOVERY-PLAN.md` L240, L296 on `main`, L229 and L272 before ml#2199; `EX/round14-laneA-reprobe.md` R14A-04).
   - The remedy for R3B DEFECT-1 is folded in. H-23 now covers the time before P0 step 10's restart, step 11's restore and Procedure B's Repair (v1.14.0; R14B-13, R14B-15).

**P2 ledger** (`…E2E-VALIDATION-EVIDENCE.md`): P2-01 is done, and so is P2-02 except its M-REPLAY reconciliation (the rows of `…E2E-CLICK-BY-CLICK-TEST-MATRIX.md`), which joins Wave 2's P2 lane (ml#2157, 2026-10-05, after five consensus rounds). The ledger records F-061/062 as FIXED by canopy#685 before P3-06 has validated that PR, so if P3-06 refutes the fix, it reopens them.
P2's session ran `…phase11-landed.md`'s item 4 (P2-06) first, as canopy#731 (2026-10-09). Next by this plan: P2-03 and P2-04 (T1), then the ledger's Phase 12 (`…phase12-owed.md`). P2-04 is now F-CANOPY-063's test quote alone: canopy's own alert sentence was declined (the ledger's F-CANOPY-063 rows; `EX/round10-laneB2-schedule.md` R10B2-08).

**Records**: P4-01 and P4-04 (one validated records PR), plus P4-02 (a topic-file append).

**After R-DATA** (data 0.17.0, served on 2026-10-10):

- P4-06 and P5-32 (the release-path notify check): the notify ran on 0.17.0's publish (2026-10-10 09:02Z; recurrence run 38039976013 green). What remains is to read whether that consumer run exercised 0.17.0: recurrence's `[bench]` admitted `<0.17.0` until 18:32Z (recurrence#195);
- P4-14's data pin: done (deploy#243);
- **R-ML-a**: the X8 floor (merged as ml#2190; unreleased), ml#2062's fix (P4 D-1, mid-wave; open), the `[recurrence]` caps (unchanged), and an `[all]` dry-run resolve. **Shipped as juniper-ml 0.11.0** (2026-10-21), with the floor, the widened caps and an `[all]` pre-flight against real PyPI (ml#2292). ml#2062's fix did not ride it; it shipped in 0.11.3 as ml#2333 (§5).

P4-14 and R-ML-a's floor were also P12's W1.11 code half (`…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` W1.11). This plan had the P4 session open each once, after PyPI and GHCR served the release, and no session earlier, even as drafts (§10). All three PRs (deploy#243, deploy#245, ml#2190) opened as drafts before PyPI and GHCR served 0.17.0, against that rule, and merged after both did.

**Exit for Waves 0–1:**

- a verified Tier-2 archive, and the watchdog redeployed (or its 2026-10-05 deploy confirmed by the Overtoad: Overview 1);
- every XC-PRESERVE manifest matched;
- the XC-LEAKS configs and settings fixed, and the history scans reported;
- the Sentry F-PRs merged and validated;
- the accepted F-S10 fixes merged and validated:
  - if A1 accepts the data-client fix: R-DC-PATCH cut, and the fix forward-ported to data-client `main` with its exception-chain test;
  - if it accepts the data-client or the cascor fix: the trio restarted on it (a maintenance-branch sync or the wheel; the cascor fix in the cascor primary, after P3-05 or as a validated port on the primary's own commit);
  - if A1 chose vehicle (a) (it chose (b) on 2026-10-17): the recurrence fix released; under either vehicle, host recurrence legs run from a validated port, or are named as unfixed until wave 1 is taken everywhere;
- R-OBS-SC-2 cut, and its second lock round merged: done (2026-11-09; v1.15.15);
- R-DATA-2 and R-CANOPY-A cut (R-CANOPY-A shipped as canopy 0.9.0 on 2026-10-17, before R-OBS-SC-2; §5);
- P1-10 merged: done (ml#2199).

### Wave 2 — in-flight work by lane (T2)

| Lane | Ordered items | Exit / notes |
| --- | --- | --- |
| P7 logging | P7-01 → P7-02 → P7-03 → P7-04 → P7-05 → P7-06/07/08/09/10/11 → P7-12 (round 3) → Overtoad D1/D2 → P7-13 → P7-14 → P7-16 (P2.1) → P7-17 (T4) → P7-18 | P7-02 must classify `util/ad-hoc/2026-10-04_replay_redrive.py`. Can run alongside: P7-27, P7-28, P7-21, P7-22, P7-23, and P7-20 (needs D8). Exit: P2.1 merged and measured |
| P5 partition | P5-01..P5-05 (v3, with P5-03's four inputs; release numbers kept generic) → P5-06 (round 3) → P5-07 → Overtoad W3 (P5-08) | Can run alongside: P5-14, P5-16 (coordinate with P12), P5-17, P5-30. Exit: `…PARTITION-PROVENANCE-SPEC.md` ratified |
| P6 perf | P6-01 → P6-02 (T4); P6-05; P6-12; P6-23 | P6 OD-1/3/4/5 go to the Overtoad as one menu. Exit: axis 1 measured |
| P8 harness | P8-10 (inventories first, by about 10-22 20:40 CDT) · P8-03 → P8-02 (round 2) → P8-04 → P8-05 (recording P8-27's residuals) → P8-06 (round 3, only if round 2 changed a number, a disposition or an action) → P8-07 → P8-08 | Exit: the v4 PR is open, with the D-1..D-12 ask |
| P9 CI budget | P9-02 → P9-01 (P9's round 6, one reviewer) → one follow-up PR at the new paths (P9-03/04/05/15) → Overtoad P9-06 | P9-14 can run now on ml#2154. P9-12 (L) comes later |
| P10 ci-tools | P10-04 (recurrence `starlette>=1.7.0` floor; closes #182) · P10-01 → Overtoad P10-02 · P10-03 (X7) · P10-11 | Coordinate X7 with P2 |
| P2 canopy | P2-05, Phase 11 and P2-06 done → Phase 12 (own rounds) · `…phase11-landed.md` items 25, 26 · P2-10 (F-057 `weights`, cascor first) · P2-17 · P2-09 · P2-13 · P2-08 · P2-12 · P2-R8 · P2-R10 · P2-R13 · P2-02's M-REPLAY reconciliation (`…E2E-CLICK-BY-CLICK-TEST-MATRIX.md`) | Lane B (P2-27..P2-30) waits on O7 (= P2-26, §6 A5); merges 2c → 2a → 2b → addendum. W1.10 and W1.12 landed parts of 2c, 2b (XC-P12); O7 rules the rest; 2c matches `JUNIPER_RECURRENCE_SNAPSHOTS_DIR`'s name to W1.10's |
| P3 register | P3-10 · P3-12 · P3-14 (after P3-11) · P3-15 · P3-16 · P3-13 (as gates clear) · P3-04 (before about 10-23, row l) · P3-33 (= P6-33, data#432's register ID) · P3-35 | One register or primer PR open at a time (§8) |
| P12 equities | M0 closes on its date (10-24); W0.1's service-core half: Overtoad · Phase 1 done (10-17) → M1 (11-21; W1.11/W1.12 smokes passed on 0.8.0, 10-25) · W1.1b not commissioned · W5.4 done · R-ML-SERVERS shipped (juniper-ml 0.11.2, 10-26) | The F-S10 data-client patch comes from a `v0.5.0` branch (§5) and is forward-ported to `main` for a 0.6.x patch (0.6.0 was cut without it). The false `succeeded` row (`20261003T091414Z-4ba6`) is annotated: `index.jsonl` lines 482-483 (Overtoad, 10-26 and 10-29) |
| P1 backup | row k's archive PR (Appendix A, T2), before about 11-02 (row k); P1-12, in its own validated PR if Phase C step 5's count is non-zero (Wave 1's Tier-1 item 1); and P1-25, which is hygiene (T6) | P1-11 moved to XC-LEAKS (juniper-ml's part merged as ml#2203) |
| P4 release | P4-22 (ml#2065: 109 hidden test methods) · P4-45 (after R-CANOPY-A: re-run the wheel-contract probe) | S; P4-22 can start now |

**P2's Phase 11** (`…phase11-owed.md`): done after this plan's snapshot, as ml#2183 (opened 2026-10-08 12:30Z after six consensus rounds, merged 12:55Z). P2's next items were in `…phase11-landed.md`, and since canopy#731 are in `…phase12-owed.md`.

- It recorded P2-05's live census in `…E2E-VALIDATION-EVIDENCE.md`, filed the strand watchdog's false fires as F-CANOPY-068, and brought XC-PRESERVE row r's scripts and evidence into the repository.
- That evidence includes the canopy leg logs and live census recordings, published before H-22 had lifted for the relays they carry, which H-22 forbids (`EX/round9-laneA-reprobe.md` R9A-01; `EX/round9-laneB2-schedule.md` R9B2-02; `EX/round13-laneB2-schedule.md` R13B2-15).
  - Round 9 gated four of those files with gate v6 and read six with the pre-widening read, and found nothing credential-shaped; shape is not content, and the other files were not read (`EX/round9-laneA-reprobe.md` L25; `EX/round9-laneB2-schedule.md` L74–78; `EX/round10-laneB1-safety.md` R10B1-01). S0.13 reads all 170.
  - Whether they stay on `main` is the Overtoad's (§6 A10). Removing them does not unpublish them; a real value goes to XC-CRED.
- ml#2196 published canopy#731's live census logs, recordings and transcript-derived reports in the same way, before the gate was on `main`. S0.13 reads it, and A10 rules on it.
- Later evidence of this kind follows the rule: scripts and results notes under the scan and the masked read of every added line; leg logs and recordings only once H-22 has lifted for every relay they carry, and only those recorded after the restart that loaded each fix. Any recorded before stay banned until the data key has been rotated since (H-22; `EX/round13-laneB1-safety.md` R13B1-01).
  - Canopy's leg logs carry cascor's relay and canopy's own data-client relay, so they wait until cascor runs the data-client fix or a cascor fix and the running canopy carries canopy#683/#685's outbound-key screen, whatever recurrence runs (`EX/round12-laneB2-schedule.md` R12B2-04; `EX/round13-laneB2-schedule.md` R13B2-02).
- P2-06 merged as canopy#731 (2026-10-09), after three review rounds: one request/ack pacer for F-CANOPY-055, -058 and -068. Four live census runs found 0 of 912 requests evicted, and ml#2196 holds the evidence. `…phase11-landed.md`'s item 25 is redesigned under the pacer, and the ledger's Phase 12, which records P2-06, is owed (`…phase12-owed.md`).

### Wave 3 — host time (T4)

See §7.2.

### Wave 4 — long arcs (T5)

- **P1-19** (Phase E).
- **P5 W4–W12** (P5-21..P5-29), after ratification. W10's floors ride a later R-ML, after W5 and W6 publish.
- **P7's remaining phases**: P7-15, P7-19, P7-24, P7-25, P7-29, P7-31..P7-33.
- **P8 roadmap P0–P9** (P8-14..P8-24). Group B asks whether P0 starts now, because D-10 needs three or more weekly windows of P0 data.
- **P3's later arcs**: P3-24..P3-27, P3-34.
- **P6's APD-ML fixes**: P6-07, P6-09 and P6-10, after the menu. P6-08's cascor train / val half merged as ml#2369 (2026-10-27; XC-P12 action 4); its `test_accuracy` is merged too (cascor#731; ml#2381 closed ml#2064 on 2026-10-28) and filled on 2026-10-30, in a run on the experiment stack's default `src/`, which carries cascor#731 from 2026-10-29; juniper-deploy pins 0.13.0 from 2026-10-30, and the register row closed on 2026-11-01 (§5; XC-P12 action 4).
- **P12 W2–W5** on their own milestones, with W5.4 after R5. This includes W1.14's canopy follow-up (one-line 5xx detail), W5.8, W5.9, W5.10, W5.11, F-P8 (Major since ml#2168, with a W5.7 guard) and the rest of P12-48. By 2026-10-25, W5.2, W5.4–W5.6 and W5.8 (B)–W5.10 are done, W5.7 is merged (data#486) and unreleased, and W5.11 was declined (10-18). W1.14's canopy follow-up is juniper-canopy#738.
- **P4 Wave 4** (P4-07..P4-11) and the Pi pull (P4-27). The juniper-k8s go-live (P11-03) needs both gates handed to that repository.
- **P2-31, P2-32, and R-CASCOR-2** (which carries P2-17 and P6-23).

### Hygiene (T6)

Fold each into a nearby PR. Appendix A lists every hygiene row.

---

## 5. Release train

**Every cut follows these rules:**

- The P4 session prepares the cut, and the Overtoad cuts it.
- Run the released-section drift script against the previous archive.
- Run the ceremony from a clean `origin/main` worktree.
- The Overtoad approves the cut and the archive PR's auto-merge in the same session.
- **No session approves a `pypi` deployment gate or handles a token.**
- Use `--target-sha`: a cut made while a PR is open moves that PR's CHANGELOG bullets into the released heading.
- Cap PRs land before the Release; lock and floor PRs land after PyPI serves it.
- P4's Wave 4 `publish-image.yml` edits never run during an image publication.

| Release | Carries | Ready when | Unblocks |
| --- | --- | --- | --- |
| **R-OBS-SC** (shipped): juniper-observability 0.4.1 and juniper-service-core 0.7.1, cut on 2026-10-08 on the Overtoad's instruction and served on 2026-10-10 | ml#2086's two fixes, APD-OBS-001..004, APD-CASCOR-005 and `FailedAuthThrottle` (ml#2187); not P3-07 | Cut ahead of its gates, P3-07 and P3 D-02/D-03 (§9) | The first lock round (recurrence#199, data#478, cascor#711, canopy#739; 2026-10-10) |
| **R-OBS-SC-2** (shipped 2026-11-09; Overtoad ruling 2026-10-10; note below): juniper-observability 0.4.2 and juniper-service-core 0.7.2 | P3-07: F2, F6, F9 and F10, and service-core's F3, F5 and F8, with F10's and F9's corrections; four more scrubbed headers, and parsed cookies; ml#2514's `Retry-After` round-up | Met: P3-07 merged (ml#2523) and D-03 ruled for the lock PRs, both 2026-11-08; every consumer cap admits a patch | The second lock round (merged 2026-11-09); XC-SENTRY's upgrade |
| **R-OBS-SC-3** (owed; Overtoad ruling 2026-11-08): juniper-observability 0.4.3; v1.15.18: **0.4.4**, by the Overtoad's ruling of 2026-11-24, since 0.4.3 is the sentry-sdk 3.x port (cut 2026-11-26, at its `pypi` gate); v1.15.20: **0.4.5**, by the Overtoad's ruling of 2026-11-29, 0.4.4 being a profiling patch (0.4.3 on PyPI since 2026-11-27) | The Overtoad's: query strings (canopy's `?api_key=` among them) and a Sentry Logs policy; round 1's queue beside them: request bodies, breadcrumbs, exception values and list-shaped headers | Designed and validated on its own (the Overtoad's ruling), in a session the Overtoad launches (ruling 4 of 2026-11-13; prompt in ml#2568); then its own lock round | XC-SENTRY's end (the trio's restart waits no longer: ruling 6 of 2026-11-13) |
| **R-CANOPY-A** (shipped as canopy 0.9.0 on 2026-10-17, the P12 chain's canopy release; note below) | F-059's P0 fix and F-056 (#694/#696/#697); security #678/#683/#685; canopy#702; 74 commits past 0.8.1 on 2026-10-10 | P3-06 validated; canopy's image lock PR on R-OBS-SC-2 (the first, canopy#739, is merged; the second, canopy#806, merged on 2026-11-09, after 0.9.0's cut); the O3 wording fix, or Overtoad acceptance; APD-ECO-009..012 asked (§6 A4) | Users off the published P0; P4-45 |
| **R-DATA** (shipped): juniper-data 0.17.0, cut on 2026-10-08 on the Overtoad's instruction and served on 2026-10-10 | X8 (#437, `equities_seq` 6.0.0); #436, #438, #440, #451, #454 (its entry in `[0.17.0]`) and #476; not P3-03 or P3-09 | Cut ahead of its gates, P3-01..03 and P3-09 (§9); recurrence's bench caps rose after it (recurrence#195) | P4-06's notify (ran), P4-14's data pin (deploy#243), R-ML-a's floor (ml#2190), P12 M1, P2 C3. 0.17.0 and 0.17.1 are numbers P5-01f must avoid |
| **R-DATA-2** (owed; Overtoad rulings 2026-10-10 and 2026-11-03): juniper-data **0.18.0**, a minor, because W5.7 changes a default; 0.17.1 is served since 2026-10-23 (note below) | P3-03 (`d1c66a11` and `94ce8b1f`, rebased) and P3-09, beside data#525's lock (data#478's and data#479's floors shipped in 0.17.1); and P12's W5.7, a default change (note below) | P3-03 merged and validated; P3-09 merged; data's second lock PR (data#525, merged 2026-11-09); P3 D-07 and D-12; recurrence's two bench caps (`<0.18.0`) widened first (note below) | Users off 0.17.0's unvalidated merges |
| **R-CASCOR**: juniper-cascor (PyPI 0.14.0) | #672, #683 (the BLAS-2 default, with its deployment note), logging P0.4/P1.x, security #659/#689, #690; 57 commits at the snapshot (63 at v1.10.0's freeze); a cascor F-S10 fix, if A1 accepts one | P3-05 validated; P3-08 merged; the cascor F-S10 fix merged and validated, if accepted; cascor's two image locks. Bypassed in part by 0.12.0 (cascor#712), 0.13.0 and 0.14.0 (notes below) | P4-39, P6-31, P7-42; cascor's F-S10 relay in images |
| **R-CASCOR-2** | P2-17 (F-CASCOR-001/002) and P6-23 | Those fixes merged | Data-integrity fixes reach users |
| **F-S10's release vehicle** (shipped; Overtoad ruling 2026-10-17: (b)) | The recurrence relay fix (W1.14; recurrence#203) | Either (a) recurrence 0.5.1 from the `juniper-recurrence-v0.5.0` tag with only the fix, or (b) the P12-chain recurrence release. (b) was taken: recurrence 0.6.0 (PyPI 2026-10-17) and every later release carry it, and no 0.5.1 exists | Recurrence's relay: for PyPI users at once; for its image at this Release; for a deployed stack once juniper-deploy's pin moves |
| **R-DC-PATCH**: juniper-data-client patch (target 0.5.1; PyPI 0.5.0), if A1 accepts the source fix | The data-client fix (no header value in error text; no chained cause) | A maintenance branch off `v0.5.0`, an exception to the clean-`origin/main` rule like vehicle (a), with CI run by hand (§4 Wave 1; note below the table) | The consumers' lock PRs, then R-CASCOR, which closes cascor's relay and canopy's pass-through in images; the trio's wheel swap or branch sync (§4 Wave 1) |
| **R-DC-PATCH-6**: juniper-data-client **0.6.1** (Overtoad ruling 2026-11-03, §6 A9; P5's W5 and W11 take 0.7.0 and 0.7.1), if A1 accepts the source fix | The data-client fix forward-ported to `main`, with its exception-chain test | The forward-port merged and validated | Consumers on 0.6.x. Once 0.6.0 is served, an unpinned install that admits 0.6 (recurrence `<0.7.0`, cascor's wheel, `juniper-ml[clients]`) never picks 0.5.1, so this is their only route (`EX/round14-laneB-attack.md` R14B-14) |
| **The P12 chain** (done 2026-10-17; note below): the first data-client, model, recurrence and canopy releases with P12 W1.x, named by content, not number; acceptance reads the wheel (`…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` W1.13) | recurrence #172 (snapshots), #190 (API schema); Y2 2a; canopy wave 3 | Started on 2026-10-10 without the data-client fix (note below); P12's own gates; cap PRs first | P5 W10 (conditional on DC-0.6); P2 Lane B tail |
| **R-CASCOR-MODEL**: juniper-cascor-model (PyPI 0.1.0) | 15 commits touch the package; P7-21's convergence | P7-21; P4 D-7 | P7-24 |
| **R-ML-a** (shipped with R-ML-b as juniper-ml 0.11.0, 2026-10-21; note below), after R-DATA | The X8 floor (merged as ml#2190); ml#2062's `[servers]` fix (P4 D-1; not in 0.11.0, and shipped in 0.11.3 as ml#2333, note below); the `[recurrence]` caps (unchanged), widened before the P12 chain's recurrence and canopy cuts (cap first) | R-DATA on PyPI (met on 2026-10-10); an `[all]` dry-run resolve (met, ml#2292) | Users of `pip install juniper-ml[all]` |
| **R-ML-b** (shipped with R-ML-a as 0.11.0), after the P12 chain; W10 later | The P12-chain floors: `[servers]` canopy `>=0.9.0`; `[recurrence]` recurrence `>=0.8.0,<0.9.0`, model `>=0.6.0,<0.7.0`. Later, W10's floors once W5 and W6 publish | Each floor read from the published wheel; PyPI's 0.11.x metadata carries them (2026-10-25) | — |
| **R-ML-TOOLS** (shipped as juniper-ml 0.11.1, 2026-10-25) | The `[tools]` floors on the shared security patches, `juniper-observability>=0.4.1` and `juniper-service-core>=0.7.1,<0.8.0` (ml#2314). Rated Medium, CWE-201, CWE-755 and CWE-770 (Overtoad, 2026-10-25), as the releases it floors | R-OBS-SC on PyPI (met on 2026-10-10); proposal ml#2319, archive ml#2321; the Overtoad approved the gate (run 40178692483) | `[tools]` users without `[servers]` whose upgrade kept observability 0.4.0 or service-core 0.7.0 |
| **R-ML-SERVERS** (shipped as juniper-ml 0.11.2, 2026-10-26; note below) | The `[servers]` floors `juniper-data>=0.17.1` and `juniper-cascor>=0.12.0` (ml#2326). Its security content is cascor 0.12.0's own fixes (note below). Rated as 0.11.1 (Overtoad, 2026-10-25) | Both on PyPI (met: data 2026-10-23, cascor 2026-10-25); proposal ml#2339, archive ml#2341; the Overtoad approved the gate (run 40247789317) | `[servers]` and `[all]` users whose upgrade kept cascor 0.11.0 |
| **R-ML-RECURRENCE-FLOOR** (shipped as juniper-ml 0.11.4, 2026-11-07, cut on the Overtoad's ruling of 2026-11-06; note below) | `[recurrence]`'s `juniper-recurrence>=0.8.1,<0.9.0` (ml#2473), the release that floors `juniper-model-core[crossval]>=0.3.0` (juniper-recurrence#229); with it, the tooling changes in `[Unreleased]` since 0.11.3 | juniper-recurrence 0.8.1 on PyPI (met 2026-11-06); proposal ml#2482, archive ml#2497; the Overtoad approved the gate (run 42230617125) | `pip install -U juniper-ml[recurrence]` moves an environment off recurrence 0.8.0, and so off model-core 0.2.0 |
| **R-ML-TOOLS-2** (shipped as juniper-ml 0.11.5, 2026-11-14, cut on the Overtoad's rulings of 2026-11-09 and 2026-11-13; note below) | `[tools]`'s `juniper-observability>=0.4.2` and `juniper-service-core>=0.7.2,<0.8.0` (ml#2555), the floors on R-OBS-SC-2 | R-OBS-SC-2 on PyPI (met 2026-11-09); proposal ml#2558, archive ml#2561; the Overtoad approved the gate (run 43408809021) | `pip install -U juniper-ml[tools]` moves an environment off observability 0.4.1 and service-core 0.7.1 |

**R-OBS-SC-2, shipped 2026-11-09** (v1.15.15; sessions `e97264c3`, `f58cf63e`, `b4208d23` and `e21d1414`). Each Overtoad answer is dated from its transcript's `tool_result` (`util/ad-hoc/2026-11-09_r_obs_sc_2_owner_answers.py`), and `util/ad-hoc/2026-11-09_r_obs_sc_2_record_reprobe.py` re-checked the other facts on 2026-11-09 (0 FAIL).

- **The Overtoad's rulings of 2026-11-08** (session `e97264c3`, answered 08:59:56Z): 0.4.2 is "P3-07 + header names", so `Proxy-Authorization`, `Sec-WebSocket-Protocol`, `X-CSRF-Token` and `X-XSRF-Token` join the scrubbed headers; 0.7.2 is "Include ml#2514, then cut"; and P3 D-03, asked as who opens the second round's image lock PRs, is "This arc opens them".
  - Who opens the floor PRs, D-03's third part, was not asked. At 14:42:17Z the Overtoad answered session `f58cf63e` "Approve both cuts", so a session cut both Releases, where D-02's options and §5's rules have the Overtoad cut.
- **P3-07 is ml#2523** (merged 2026-11-08 15:38:46Z, `a67061bd`), after three rounds that its body records, of three, two and one agents, short of §7.1's top cell. Round 1 ran on the uncommitted draft:
  - round 1: the security read found no leak in what P3-07 claimed (sentry-sdk 2.35.0, 2.73.0 and 2.74.0), but pre-existing channels outside it (the four header names, and the 0.4.3 list) and a false `sentry-sdk>=2.0.0` floor; the fact-check found two MAJORs, and the tests read one;
  - round 2, on the fix pass: one MAJOR, `before_send` asserted only at the default sample rate, so a hook installed only above 0.0 leaked an error event's `x-csrf-token`; and five MINORs, among them that the spy proved `compare_digest` was called, not that its answer decides;
  - round 3, one agent on round 2's fix delta only: no MAJOR; two MINORs and five NITs, all fixed. `util/ad-hoc/2026-11-08_p3_07_mutation_check.py` then read 76 of 76 rows as expected.
- **ml#2514 was carried as ml#2524** (15:53:33Z, `93fa1f66`): `FailedAuthThrottle`'s `Retry-After` rounds up, keeping its floor of 1. ml#2514, a Cursor draft whose `[Unreleased]` hunk conflicted with ml#2523's, was closed with a pointer.
- **The cuts**: proposals ml#2526 (service-core, `94208d86`) and ml#2525 (observability, `a93de292`, with a carrier commit for `tests/test_public_api.py`'s version pin and the README floor, which `propose.py` misses); Releases `juniper-service-core-v0.7.2` (published 2026-11-08 16:21:19Z) and `juniper-observability-v0.4.2` (16:35:52Z); archives ml#2527 and ml#2528.
  - 0.4.2's CHANGELOG entry carries F10's correction, and 0.7.2's carries F9's. 0.4.2 also floors its `sentry` and `test` extras at `sentry-sdk[fastapi]>=2.35.0`, which does not reach data, cascor or canopy: each declares `sentry-sdk>=2.0.0` itself.
- **Published 2026-11-09.** The Overtoad answered session `e21d1414` at 09:49:26Z ("Approving now: wait") and approved both gates. Observability's `pypi` deployment left `waiting` at 09:51:22Z (run 42500706778; `Publish to PyPI` 09:51:24Z–09:51:39Z), and service-core's at 09:52:23Z (run 42499466753; 09:52:25Z–09:52:50Z). PyPI serves both `py3-none-any` wheels from 09:51:35Z and 09:52:45Z, with the sha256 TestPyPI took.
- **The second lock round** (Security step 4): in each consumer, one signed commit moving exactly the two pins, with a `CHANGELOG.md` `### Security` entry. recurrence#233 merged at 10:01:54Z (`857efbc5`; `juniper-recurrence/requirements.lock`, with a dated header paragraph), data#525 at 10:07:34Z (`272ff615`), cascor#748 at 10:14:23Z (`7640d420`; `requirements.lock` and `requirements-cpu.lock`) and canopy#806 at 10:21:36Z (`b4b01904`).
  - No `pyproject.toml` moved: the floors stayed at observability `>=0.4.1` and service-core `>=0.7.1`. The sessions planned to raise them in each consumer's release PR; recurrence#199 had moved recurrence's in its lock PR, and recurrence#233's body notes the departure. That plan was a session's, not a ruling (P3-17 stayed open until round 1's ruling 1 of 2026-11-09; §6). v1.15.16: cascor#758 and canopy#818 raised them; data's and recurrence's wait for their release PRs.
- **The per-lock probe** (the Overtoad's ruling of 2026-11-09 00:24:20Z to session `b4208d23`, "Per-lock probe"). S0.11's relay tests were never written: canopy's needs no A1 ruling, while the data-client and cascor parts wait on A1's open limbs. Each PR body says that its probe is not S0.11's relay run.
  - Each probe ran from a venv built from the new lock, with the six Sentry DSNs empty: P3-07's wire probe, which sends secrets in request headers and cookies only; the consumer's Sentry and security suites (recurrence's whole `tests/`, W1.14's among them); and a record of FastAPI's telemetry setting.
  - Before and after, on unchanged `main` SHAs: the wire probe went from LEAK (6 items) to CLEAN in data, cascor and canopy, and is N/A in recurrence, whose lock has no `sentry-sdk`; the suites passed 247, 290, 454 and 364 tests both times, and no pin drifted. Cascor's probe ran on `requirements-cpu.lock`, the lock its image installs.
  - What the pins change: under 0.4.1, `Sec-WebSocket-Protocol`, `X-CSRF-Token` and `X-XSRF-Token` reached every event and transaction of data, cascor and canopy, and only data can turn `send_pii` on, so the `X-API-Key` and cookie paths were reachable there alone. service-core 0.7.2's round-up reaches recurrence only, whose `SecurityMiddleware` builds the default throttle; the other three import only `enforce_auth_posture` (canopy also `AuthPostureError` and `enforce_dependency_floors`).
- **What it leaves open.** 0.4.2 leaves query strings (canopy's `?api_key=`, sent under the default `send_pii=False`), Sentry Logs (`enable_logs=True` has no `before_send_log`), request bodies, breadcrumbs and exception values to 0.4.3 (R-OBS-SC-3, above), so XC-SENTRY's (a) and (b) stay in force. P2-09's and P12-28's service-core halves did not ride 0.7.2, and wait for a later service-core release.
  - v1.15.18: R-OBS-SC-3 is now juniper-observability 0.4.4 (the Overtoad's ruling of 2026-11-24); 0.4.3 is the sentry-sdk 3.x port, cut on 2026-11-26 and at its `pypi` gate (§5, the note on the template sweep).
  - v1.15.20: R-OBS-SC-3 is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch; 0.4.3 has been on PyPI since 2026-11-27 (§5, the note on the template sweep).
- **No running image carries it yet** (re-probed 2026-11-15; v1.15.16). The published cascor `v0.14.0` and canopy `v0.10.0` images carry it (read by digest; the next note), and deploy#278 pins them, but no running service has restarted on them. data's and recurrence's newest Releases (`v0.17.1`, `juniper-recurrence-v0.8.1`) predate their lock PRs. The fix reaches a running image only through that repository's next release, juniper-deploy's pin and a restart (§9):
  - R-DATA-2 (data 0.18.0): its lock gate is met (XC-P12, the 2026-11-06 rulings); P3-03 and P3-09 remain, and recurrence's two bench caps (`<0.18.0`) widen first;
  - cascor: 0.12.0 and 0.13.0 shipped on locks pinning observability 0.4.1, so R-OBS-SC-2 needs a later cascor release; whether a fix-forward is owed is the Overtoad's (§6, mid-wave sitting). That release is 0.14.0, cut and published 2026-11-15 on ruling 5 of 2026-11-13 (v1.15.16);
  - canopy: R-CANOPY-A shipped as canopy 0.9.0 before R-OBS-SC-2 existed, so R-OBS-SC-2 needs a later canopy release, the second cut P4 D-4 contemplates (§4 Wave 1, Canopy). That cut is 0.10.0 (2026-11-15; v1.15.16);
  - recurrence: its next release carries the pins, though its image has no Sentry path (no `sentry-sdk` in its lock).
  - The trio: `JuniperData` and `JuniperCanopy1` hold observability 0.4.0 and service-core 0.5.0, and `JuniperCascor1` imports 0.4.2's and 0.7.2's code from the juniper-ml primary (Security step 5). On 2026-11-15 the first two are unchanged, and `JuniperCascor1` imports the primary at `eeb5c694`, whose service-core is 0.7.2's plus four unreleased fixes (XC-SENTRY; v1.15.16).
    - v1.15.18: since R21 (2026-11-24) the first two hold 0.4.2 and 0.7.2 (a second pass follows 0.4.3 on PyPI), and the primary's `main` carries 0.4.3's code (§5, the note on the template sweep).
    - v1.15.20: the second pass took both to observability 0.4.3 on 2026-11-29 at 02:00Z, and R22 passed in all three environments at 02:01Z (§5, the note on the template sweep).
- **Follow-ups**, asked at §6's mid-wave sitting (none acted on by 2026-11-09; the Overtoad ruled the first three on 2026-11-09, and they were carried out by 2026-11-15: the next note):
  - juniper-ml's `[tools]` floored `juniper-observability>=0.4.1` on 2026-11-09; raising it to `>=0.4.2` needed a meta-package release (0.11.5). **Done**: juniper-ml 0.11.5, published 2026-11-14 (R-ML-TOOLS-2; v1.15.16).
  - On 2026-11-09 the forks' `RateLimiter` truncated with no floor (data `juniper_data/api/security.py:250` and `:254`, cascor `src/api/security.py:229` and `:233`, canopy `src/security.py:270` and `:274`), so APD-SVCCORE-004's `Retry-After: 0` was live in all three, with no register row. Data `:427` and cascor `:386` kept `FailedAuthThrottle`'s `max(1, int(...))`, the round-down 0.7.2 fixed only in service-core.
    - **Fixed 2026-11-13** in all three (data#537, cascor#757, canopy#817), on `main`, in cascor 0.14.0 and canopy 0.10.0 (both on PyPI since 2026-11-15), and in no data release before 0.18.0. Filed as `APD-ECO-016` on 2026-11-15 (ml#2576), so the register has its row (v1.15.16; the next note).
  - On 2026-11-09 cascor and canopy passed no `telemetry=` to `FastAPI()`, so they ran FastAPI 0.162.0's default telemetry. It was inert while their locks held `opentelemetry-api` and no SDK, but data#454's opt-out was missing in both. **Done 2026-11-13**: cascor#755 and canopy#816 (v1.15.16).
  - Separately, canopy legs `:8052` and `:8053` still write their logs to `/tmp/juniper-e2e/` (about 40 MB each on 2026-11-09), against the directive of 2026-10-26; not this arc's.

**R-OBS-SC-2's follow-ups, 2026-11-09 to 2026-11-15** (v1.15.16; sessions `a4e1e914`, `6e3bdef0`, `218ff61e`, `7d425759`, `1b4fec84` and `b9dfa450`). Option labels are quoted verbatim, "(Recommended)" markers included, and each answer is dated from its transcript (`util/ad-hoc/2026-11-09_r_obs_sc_2_owner_answers.py`).
`util/ad-hoc/2026-11-15_r_obs_sc_2_followups_record_reprobe.py` re-checked the facts the Validation record lists (0 FAIL); the memory records and the option texts were read by hand. Each Release below was cut by a session on the Overtoad's rulings, where §5's rules have the Overtoad cut.

- **Round 1** (session `a4e1e914`, asked 2026-11-09 14:27:13Z, answered 14:48:41Z; `…four-ruled-four-open.md`):
  1. Floor PRs, "In release PRs (Recommended)": each consumer's next `release/` bump PR raises `juniper-observability>=0.4.2` and `juniper-service-core>=0.7.2`, since the lock regen skips `release/` branches. This answers P3 D-03's third part (P3-17, now done).
  2. 0.11.5, "Floor PR, then 0.11.5 (Recommended)": the `[tools]` floor PR, then a patch cut, with the Overtoad's `pypi` gate.
  3. The forks' `RateLimiter`, "Row + fix all three (Recommended)": file `APD-ECO-016`, one fix PR per fork, and a fork-drift guard naming the row (a check in `tests/test_service_fork_drift.py` that every copy keeps the fix).
  4. Telemetry, "Port to both now (Recommended)": data#454's opt-out in cascor and canopy.
  - Round 2 asked four questions at 14:49:42Z: Q1, when the 0.4.3 design starts; Q2, which releases carry the new locks; Q3, whether the per-lock probe may stand in for S0.11's relay tests at the trio's restart; Q4, who may move the juniper-ml primary. They came back on 2026-11-12 at 00:20:11Z with "The user wants to clarify these questions." and no text, and session `218ff61e` re-asked them.
- **The five PRs of 2026-11-13** (session `6e3bdef0`, under the Overtoad's grant of 2026-11-12 00:39:16Z, "approval granted for merging and related git operations for this work arc."; `…five-prs-validated-opening-next.md`), each one GitHub-signed commit, squash-merged: ml#2555, the `[tools]` floors (00:49:00Z, `26ea0ecb`); cascor#755 (00:27:18Z, `5834709a`) and canopy#816 (00:34:13Z, `b9417b2f`), the telemetry opt-outs.
  - cascor#757 (01:07:08Z, `66b39a5c`) and canopy#817 (01:02:07Z, `55ac2168`), whose `Retry-After` and `X-RateLimit-Reset` round up and are never 0.
  - juniper-data's fix was data#537 (02:54:07Z, `3cf8867c`), which also rounds up its `FailedAuthThrottle`. It was a carrier (a PR that carries a change on another's behalf) of flood-4, the session line that disposes of the fourth Cursor-fleet flood (`…CURSOR-FLOOD-4-DISPOSITION.md`).
- **The Overtoad's rulings of 2026-11-13** (session `218ff61e`, numbered as `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md` numbers them; 4 to 7 answer round 2's Q1 to Q4):
  1. 0.11.5 (01:57:00Z), "Yes, as patch 0.11.5 (Recommended)": session `218ff61e` cuts it as a patch, and the Overtoad approves the `pypi` gate.
  2. Worktrees (01:57:00Z), "Remove after checks (Recommended)": the four merged fork worktrees, each after its checks. Carried out on 2026-11-13; by the ruling, the never-opened juniper-data worktree and the two juniper-ml session worktrees stay.
  3. How to re-ask round 2 (01:57:00Z), "One at a time, with background".
  4. Q1, the 0.4.3 design (02:14:33Z), "Now, in its own thread (Recommended)": a start prompt for a fresh session, which writes the design to `notes/`, runs its rounds and brings it to the Overtoad.
  5. Q2, lock cuts (02:28:23Z), "cascor + canopy now (Recommended)": a cascor and a canopy release from `main`, each raising its floors in its release PR, then juniper-deploy's pins and its stack's restart. cascor is cut ahead of P3-05 and P3-08 again; data waits for 0.18.0, and recurrence for its next release. It answers P4 D-4, and D-5 for this cut (§6 A5).
  6. Q3, the restart gate (02:40:52Z), "Probe per environment": the per-lock probe, re-run in each upgraded environment and recorded, stands in for S0.11's relay tests at the trio's restart (§4 Wave 1, Security step 5).
  7. Q4, the juniper-ml primary (asked 02:41:20Z, answered 10:10:51Z), "Guarded session pulls (Recommended)": O13 extends to it (XC-P12).
  - `…_owner_answers.py` prints `answered None` for ruling 7 of 2026-11-13 and for session `7d425759`'s dialog: a later copy of each result, an `api-request-blob` entry, has no timestamp and overwrites the first. The `user` entries that carry them are stamped 10:10:51.412Z and 2026-11-14 22:10:39.373Z (a tool defect: the findings, below).
- **2026-11-14.** Session `7d425759` asked four questions at 10:20:43Z. The Overtoad sent them back to clarify (22:10:39Z), asked for an update to `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md` (22:12:40Z), and wrote at 22:37:55Z: "the four open questions should be handled by the session working from the updated handoff."
  - Session `1b4fec84` took them up, reading the Overtoad's opening instruction (22:53:41Z) as the answer to the first, the arc's scope (`…guard-pr-plan-v1-15-16-next.md`).
  - Its three answers: parent docs, "Edit it (Recommended)" (22:59:11Z); cascor's version, "0.14.0 (Recommended)" (23:36:54Z); canopy's, "0.10.0 (Recommended)" (23:42:13Z).
- **juniper-ml 0.11.5** (R-ML-TOOLS-2, above): proposal ml#2558 (2026-11-13 10:08:14Z, `48b66130`), whose co-change commit took out of `docs/REFERENCE.md` the two clauses ml#2555 had added to say `main`'s new floors were unreleased; Release `v0.11.5` at 10:24:18Z on `48b66130`; archive ml#2561 (10:38:29Z, `7ae846b6`).
  - Run 43408809021: the Overtoad approved its `pypi` gate ("approved for pypi"), and `Publish to PyPI` ran 2026-11-14 00:16:06Z–00:16:27Z. PyPI serves the wheel from 00:16:22Z and the sdist from 00:16:23Z, with the sha256 TestPyPI took; `requires_dist` carries `juniper-observability>=0.4.2; extra == "tools"` and `juniper-service-core<0.8.0,>=0.7.2; extra == "tools"`.
  - After it: `docs/QUICK_START.md`'s sample (ml#2568, 2026-11-15 02:15:25Z, `7ce8d365`), and the unversioned parent `Juniper/AGENTS.md`'s paragraph, edited 2026-11-14 23:54:29Z outside any PR and again on 2026-11-15 at 05:49:09Z for the two cuts (XC-P12).
- **`APD-ECO-016`** (`…DEFECT-REGISTER.md` §4.9 and §5.1): ml#2576 (merged 2026-11-15 02:51:37Z, `6befa3ba`) filed it FIXED and made the fork-drift guard `retry-after-rounds-up` ENFORCED: eleven sites in four copies, each read only inside its named function ("scoped"). It replaced ml#2573 (closed 02:40:36Z), the same seven files, which could no longer merge cleanly ("DIRTY") once ml#2571 merged first (02:29:06Z).
  - Docs Full Check, the only workflow that runs the guard's cross-repo checks (the ones that read sibling checkouts), was dispatched after the merge (run 43669737463, success): its fork-drift step ran 17 tests, OK, with no skips.
  - Two Opus reviews read the guard: round 1 on 2026-11-14 (1 MAJOR, 6 MINORs and 6 NITs, no BLOCKER) and round 2 on 2026-11-15 (3 BLOCKERs, false statements in the register text; 1 MAJOR; 12 MINORs and NITs). All were applied before the merge (ml#2576's body).
    - Round 2 also proposed an optional tripwire, a test that fails once canopy gains a `FailedAuthThrottle` so that its sites get added. It was not built; `APD-ECO-010`'s row carries a note of 2026-11-15 instead.
- **juniper-cascor 0.14.0** (ruling 5 of 2026-11-13; its version, the Overtoad's ruling in session `1b4fec84`): cascor#758 (2026-11-15 01:14:13Z, `bf6f0108`) raised `juniper-observability>=0.4.2` and `juniper-service-core>=0.7.2,<0.8.0`; Release `v0.14.0` at 01:28:19Z on `bf6f0108`; archive ml#2570 (03:03:56Z, `bb600136`).
  - Publish run 43663237489 (created 01:28:21Z): `Publish to TestPyPI` succeeded. On ruling 1 of 2026-11-15 (below) the Overtoad approved the `pypi` gate as it stood ("approved for deployment to pypi"): the deployment left `waiting` at 05:23:36Z, and `Publish to PyPI` ran 05:23:37Z–05:24:10Z. Image run 43663237432 succeeded, and GHCR serves `0.14.0` and `0.14`.
  - **Published 2026-11-15** (v1.15.16): PyPI serves the wheel from 05:24:05Z and the sdist from 05:24:07Z. The run has no shared build job, so each is a second build whose sha256 differs from TestPyPI's (the wheel's `b70f3d39…` against `c5c9a5dc…`), as 0.13.0's did, while every member is identical (207 in the wheel, 113 in the sdist).
  - This corrects `…guard-pr-plan-v1-15-16-next.md`'s "each wheel's sha256 equals TestPyPI's" for cascor: only canopy's run shares one build between the two uploads.
- **juniper-canopy 0.10.0** (the same): canopy#818 (01:19:38Z, `57d90dec`) raised `juniper-observability>=0.4.2,<0.5.0` and `juniper-service-core>=0.7.2,<0.8.0`, and moved its three hard-coded fallback versions (two `__version__` values and `resolve_app_version`'s default) to 0.10.0; Release `v0.10.0` at 01:41:30Z on `57d90dec`; archive ml#2572 (01:57:40Z, `eeb5c694`).
  - Publish run 43664277663 (created 01:41:32Z): Build and Validate and `Publish to TestPyPI` succeeded. The Overtoad approved the `pypi` gate ("approved for pypi") while the dialog of 05:17:06Z was open: the deployment left `waiting` at 05:17:31Z, and `Publish to PyPI` ran 05:17:33Z–05:17:58Z. Image run 43664277607 succeeded, and GHCR serves `0.10.0` and `0.10`.
  - **Published 2026-11-15** (v1.15.16): PyPI serves the wheel from 05:17:51Z and the sdist from 05:17:53Z, each with the sha256 TestPyPI took.
  - Like 0.9.0, it was cut without P3-06's validation, the O3 wording fix and A4's asks (S0.5 open; §4 Wave 1, Canopy).
- **Both on PyPI**: the file-by-file check ruling 1 of 2026-11-15 requires before any pin, `util/ad-hoc/2026-11-15_verify_cascor_0_14_0_canopy_0_10_0_published.py`, ran against PyPI at 05:41:45Z (0 failed checks). cascor's sdist is `79cc0da3…` against TestPyPI's `92f0b146…`, every member identical like the wheel's; canopy's wheel and sdist equal TestPyPI's by hash.
  - Each release's `Requires-Dist` floors observability 0.4.2 and service-core 0.7.2, and its limiter holds the round-up.
  - Both images were pulled by index digest (cascor `sha256:6b3e64bd…`, canopy `sha256:d9a966ff…`; revision labels `bf6f0108` and `57d90dec`) and run with no network: each installs observability 0.4.2 and service-core 0.7.2 on Python 3.14.10 (`util/ad-hoc/2026-11-15_probe_published_images_cascor_0_14_0_canopy_0_10_0.py`, 03:33Z, exit 0).
- **2026-11-15: the Overtoad's directive and three rulings** (session `b9dfa450`). The Overtoad wrote at 05:14:10Z, after hearing that cascor's PyPI job rebuilds its files: "this needs to be fixed. deploy to pypi should send the same artifact that was already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy, might also be helpful here to prevent this from slipping through the cracks again."
  - The dialog was asked at 05:17:06Z and answered at 05:24:49Z (the labels from `…_owner_answers.py b9dfa450 --full`, the option texts from the transcript):
    1. cascor 0.14.0, "Approve as is, verify after (Recommended)": "You approve the gate when you choose; PyPI gets a rebuild of the same commit. Before juniper-deploy pins anything, I compare PyPI's wheel and sdist with TestPyPI's file by file and stop if any file differs (for 0.13.0 every file was identical; only the archives' timestamps differed). The fix applies from cascor's next release."
    2. Fix scope, "cascor, then every other (Recommended)": "The cascor PR first. Then one PR per repo: the same change wherever the audit finds a per-job rebuild, and the hash check in every publish workflow, canopy's included (it shares one build but compares no hashes, so a stale TestPyPI upload could still slip through). I merge each once green, under this session's merge approval."
    3. Parent docs, "Edit it once both publish (Recommended)": "I re-probe the paragraph, keep a backup copy in juniper-ml/tmp/, make the edit, and record the before and after sha256. No PR: the file is unversioned."
  - **The publish-artifact fix is in progress, a session's work and not an Overtoad item**: one build shared by both publish jobs, plus an identical-hash check against TestPyPI after its upload and again before PyPI's, for juniper-cascor first, with an audit of every Juniper publish workflow (the dialog's second question); then one PR per repo (ruling 2 of 2026-11-15). No juniper-cascor PR for it was open at 06:05Z (v1.15.17: juniper-cascor#763 opened at 06:11:13Z and merged at 11:26:51Z; the next note).
- **juniper-deploy#278** (v1.15.16): one GitHub-signed commit, `a79b3640`, on base `6c9e57f8`, made by `util/ad-hoc/2026-11-15_deploy_pin_cascor_0_14_0_canopy_0_10_0.py` and uploaded by `util/open_signed_pr.py`. `util/safe_merge.py` squash-merged it at 05:48:57Z (`db7b7cb4`) once its required checks were green.
  - `docker-compose.yml` moves cascor 0.13.0 → 0.14.0 in `juniper-cascor` and `juniper-cascor-demo`, and canopy 0.9.0 → 0.10.0 in `juniper-canopy`, `juniper-canopy-demo` and `juniper-canopy-dev`; `k8s/helm/juniper/values.yaml` moves both DEPLOY-15 tags; `CHANGELOG.md` gains one entry.
  - The pre-push gate ran first (`util/ad-hoc/2026-11-15_pre_push_gate_run.bash`; PASS at 05:44:38Z, on its third run). The files scan's one finding, `docker-compose.yml:1204:14` `juniper-env-credential`, is an environment-variable reference with a default path by its masked shape (`random-looking=0`), byte-identical on deploy `main`, and was accepted after its masked read, so 0 were open.
    - The text scan (the PR body and the commit body) found 0, the masked `--names` read of the 40 added lines listed 0, and the canary found 32 of 32 planted classes. The first run stopped on the open finding, and the second on its acceptance list, which the third confined to the files scan.
  - On deploy `main` (`db7b7cb4`), `scripts/verify_published_images.py --fail-on-stale` finds all 6 refs on both architectures and cascor and canopy current, and still exits 1 for `juniper-recurrence:0.8.0` (0.8.1 published), which #278 left alone. Whether recurrence's pin moves is the Overtoad's.
    - v1.15.18: it moved: juniper-deploy#284 (2026-11-23 20:55:09Z, `7e996845`); `--fail-on-stale` exits 0.
- **The release bodies** were each reviewed twice by an independent Opus reader. Round 1 found 2 BLOCKERs, 4 MAJORs and 5 smaller items in cascor's, and 5 BLOCKERs and 10 smaller items in canopy's, most of them statements true when their PR merged and false at the release head; 25 of the 26 were applied, and canopy's item 15, the order of its categories, was left as is.
  - Round 2 found 24 of the 25 resolved; the 25th (canopy's item 10), whose new wording raised a MINOR, was reworded.
- **The reviews are archived** with their briefs in `reports/2026-11-15_r-obs-sc-2-follow-ups-reviews/` (its `README.md`): the guard's two, the bodies' two, this draft's two (the Validation record), and the five PRs' validation fix pass, `five-prs-validation-fixpass-round-1.md`.
- **The 0.4.3 design's start prompt** (ruling 4 of 2026-11-13): `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md` (ml#2568). No design is on `main` yet, and the Overtoad launches its session (R-OBS-SC-3, above; §7.1).
  - v1.15.18: the design is now 0.4.4's (the Overtoad's ruling of 2026-11-24). The prompt keeps its file name, with dated addenda of 2026-11-23 (sentry-sdk 3.0.0) and 2026-11-24 (the move to 0.4.4); no design is on `main` yet.
  - v1.15.20: the design is now 0.4.5's (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch. The ruling adds a note to the start prompt, which carries none yet (read 2026-11-29); no design is on `main` yet.
- **Findings, open unless a line says otherwise.** Each one's cited lines were re-read on `main` on 2026-11-15 (the two CHANGELOG lines at the release tags); the behavior each states is its source's, not re-run here. "The fix pass" is the five PRs' validation fix pass, `reports/2026-11-15_r-obs-sc-2-follow-ups-reviews/`'s `five-prs-validation-fixpass-round-1.md` (a verbatim copy of `tmp/lps/fixpass_r1.md`, sha256 `ad8d9091…`).
  - v1.15.18: eight of these are done (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-24"; each PR read MERGED on 2026-11-26): A-5's `telemetry=` (R52, ml#2627, in service-core's `[Unreleased]`), A-4's telemetry test (R45: data#551, cascor#779, canopy#840), B-10's exempt paths (R46, cascor#778), the drift tool's second kind and `answered None` (R50 and R51, ml#2637), the `dash` pin (R47, canopy#839), the schema-drift comment (R48, canopy#838) and the register's compare row (R49, ml#2623).
    - Still open: the wall clock (R11, with B-9), the WebSocket rounding (R12), the `tmp/` walk (R13), the `<0.8.0` caps (R53) and the v2 draft's stale lines (R10, the Overtoad's; §6).
  - juniper-service-core's app factory passes no `telemetry=` (`juniper_service_core/app.py:56`), and juniper-recurrence builds with it: its lock pins FastAPI 0.141.1, below 0.142, but its floor `fastapi>=0.110` is uncapped, so a re-resolution crosses 0.142. Source: the fix pass, A-5. Next: the session that prepares service-core 0.8.0, or R-OBS-SC-3's design.
  - The ported telemetry tests skip below FastAPI 0.142 (`importorskip("fastapi.telemetry")`: data `test_api_app.py:64`, cascor `test_api_app.py:44`, canopy `test_main_import_and_lifespan.py:330`). A test that reads `app.extra["telemetry"]` would run there too; one PR could add it to all three. Source: the fix pass, A-4. Next: Hygiene (T6).
  - A wall clock stepped backwards makes the wait read above the window in all four limiter copies, which read `time.time()` (data `security.py:257`, cascor `:234`, canopy `:273`, service-core `:250`). Source: the fix pass, B-8. Next: the Overtoad (its candidate fix is `time.monotonic()` in all four).
    - canopy's `_evict_expired` (`:234`) then answers differently from cascor's and service-core's, whose prunes are identical; data's `TTLCache` path was not compared. Source: the fix pass, B-9. Next: with B-8.
  - cascor's `docs/api/JUNIPER_CASCOR_API_REFERENCE.md:113` ("Exempt paths") still lists `/docs`, `/openapi.json` and `/redoc`, while `src/api/middleware.py`'s `EXEMPT_PATHS` exempts only health and `/metrics`, a choice its comment ties to `APD-DATA-024` (data's "securing the service deletes `/openapi.json`"). Source: the fix pass, B-10. Next: Hygiene (T6).
  - The WebSocket control `retry_after` and `HandshakeCooldown.get_block_remaining` round to one decimal, so a wait under 50 ms reads `0.0`: cascor `src/api/websocket/control_security.py:81` and `:154`, service-core `websocket/control_security.py:112` and `:185`. Source: the fix pass. Next: the Overtoad.
    - Still open: flood-4's Overtoad answer of 2026-11-12 23:34:04Z (session `f2b4e7c3`) chose "WebSocket gaps beside N-4" (N-4 is flood-4's service-core WebSocket fix, not P1's N-4), whose option names other gaps (an unserializable broadcast, `/ws/control` after a server close, a per-IP slot freed early), not these.
  - juniper-ml's `tests/test_release_train_registry.py` walks the checkout for `pyproject.toml` without skipping `tmp/` (`:178`, `:180`), so 3 tests fail locally whenever `tmp/` holds any `pyproject.toml`; they pass in CI. The Overtoad's 2026-10-26 rulings have a scan choose its scope (`notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`). Source: the fix pass. Next: the Overtoad.
  - juniper-ml#2507's tests, a Cursor draft's, make the compatibility matrix's current row track `pyproject.toml` between a floor PR and its release, and nothing checks that the paragraph above the matrix in `docs/REFERENCE.md` says so. Source: the fix pass (its item 6). Next: flood-4's session, which takes it to the Overtoad.
    - Carried on 2026-11-15 under flood-4's ruling 14 (`…CURSOR-FLOOD-4-DISPOSITION.md` §8 item 14, "Carry + extend propose.py"): ml#2579 (04:25:56Z, `11cac1af`) makes `util/release_train/propose.py` render the four `docs/REFERENCE.md` sites those tests pin, ml#2581 (05:29:07Z, `4f53e69a`) carries the tests, and #2507 closed at 05:30:31Z. Whether a check of the paragraph came with them was not re-read here.
      - v1.15.18: one came later: juniper-ml#2631 (2026-11-24 13:06:28Z, `9a9ef3fb`; flood-4's ruling 48) makes the paragraph state the rule its matrix tests enforce, and a test pins it.
  - juniper-service-core's next release is a minor, 0.8.0 (its `[Unreleased]`, since ml#2534), so every `<0.8.0` cap widens first: juniper-ml's `[tools]`, data's, recurrence's, cascor's and canopy's, which juniper-ml 0.11.5, cascor 0.14.0 and canopy 0.10.0 have just set. Source: the fix pass. Next: §5's rule (cap PRs land before the Release), for the session that prepares 0.8.0.
  - juniper-ml#2360's merge misfiled `CHANGELOG.md` entries two ways, one bullet under the released `[0.11.4]` and five entries under the wrong category. ml#2558 repaired both, but `util/ad-hoc/2026-09-23_released_section_drift.py` sees only the first kind. Source: `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md`. Next: Hygiene (T6).
  - canopy's `conf/conda_environment_cpu.yaml:47` pins `dash=3.3.0`, below `pyproject.toml`'s `dash>=4.0.0` (`:56`), which canopy 0.10.0 ships. Source: `…guard-pr-plan-v1-15-16-next.md`. Next: Hygiene (T6).
  - canopy's `.github/workflows/juniper-data-schema-drift.yml:40-41` still says, over two comment lines, that it fires "only once juniper-data's notify matrix lists juniper-canopy", which the matrix has done since data#501 (`notify-consumers.yml:78`). Source: `…guard-pr-plan-v1-15-16-next.md`. Next: Hygiene (T6).
  - flood-4's "ruling 17" is one ruling over four fixes (`…flood4-record-merged-fixes-corrected-landing-next.md`, item 3: data's 44 unmarked tests, cascor's stop-then-start race, canopy's unit-lane port guard and canopy's `lockfile-update.yml` print), so the CHANGELOGs that cite it agree: cascor `:244` at `v0.14.0`, canopy `:156` and `:221` at `v0.10.0`.
    - What is left: `…CURSOR-FLOOD-4-DISPOSITION.md`'s §8 stops at ruling 14. Source: `…guard-pr-plan-v1-15-16-next.md`. Next: flood-4's session, in the record's next update.
      - v1.15.18: done: juniper-ml#2635 (2026-11-24 14:51:35Z, `0a7c602c`) records rulings 15 to 48, ruling 17 as one ruling over its four fixes, and juniper-ml#2677 (2026-11-26 13:58:08Z, `89e876d2`) ruling 49.
  - ml#2576's body names three plan passages its filing made stale: this plan's "with no register row" (the R-OBS-SC-2 note, above) and "a second passage near its §6 A1 follow-ups" (the mid-wave sitting's R-OBS-SC-2 follow-ups), both made current here, and the v2 draft's "has no APD-ECO-016" (its line 153; the body gives no line). Source: ml#2576's body. Next: the Overtoad, on whether the v2 draft gets a pointer to the rulings.
    - v1.15.16 leaves the v2 draft unedited, though more of it is stale: `:110`, `:150` ("being carried out by session `6e3bdef0`"), `:153`, `:315`, `:322`, `:357`, `:358`, `:398-399` (round 2's Q1 to Q4 as open), `:409`, `:455` ("No session moves it (Q4)") and `:480` (H-26, "Never pull one"); rulings 4 to 7 of 2026-11-13 contradict the last four.
    - The body also names two stale texts it left: the register's §2.3 compare row ("latest published wheel, 0.7.0 … still short-circuits") and `docs-full-check.yml`'s "THIS is where that gate actually bites". Next: Hygiene (T6).
  - `util/ad-hoc/2026-11-09_r_obs_sc_2_owner_answers.py` keeps the last entry carrying each answer, so it prints `answered None` when that entry is an untimed `api-request-blob` copy (ruling 7 of 2026-11-13; `7d425759`'s dialog). Source: this record, whose re-probe reads the first timestamped entry. Next: Hygiene (T6), a dated successor, since the script is retained as provenance.
- **Still open with the Overtoad** (§6):
  - the juniper-deploy stack's restart. juniper-deploy's pins after the gates are done: deploy#278 merged at 05:48:57Z under the Overtoad's merge approval (granted to session `b9dfa450` on 2026-11-15 at 03:14:03Z). Ruling 6 of 2026-11-13 governs only the trio's restart;
    - whether juniper-deploy's `juniper-recurrence:0.8.0` (`docker-compose.yml:598`) moves to 0.8.1, published since 2026-11-06: #278 left it, so `--fail-on-stale` still exits 1;
      - v1.15.18: it moved: juniper-deploy#284 (2026-11-23 20:55:09Z, `7e996845`), and `--fail-on-stale` exits 0;
    - v1.15.18: no Juniper container exists (`docker ps -a`, 2026-11-26), so the stack's restart is a bring-up (R25), and XC-SENTRY's (b) for it, blank DSNs, stays the Overtoad's (R9);
  - launching the 0.4.3 design session from `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md` (ruling 4 of 2026-11-13; §7.1);
    - v1.15.18: the design is now 0.4.4's (the Overtoad's ruling of 2026-11-24; the prompt's addendum of that day), and 0.4.3 is the sentry-sdk 3.x port;
    - v1.15.20: and 0.4.5's since the Overtoad's ruling of 2026-11-29, 0.4.4 being a profiling patch;
  - the trio's environment upgrade (`JuniperData` and `JuniperCanopy1` still hold observability 0.4.0 and service-core 0.5.0, read 2026-11-15), then the trio's restart on the condition of ruling 6 of 2026-11-13: the probe's recorded pass in each environment, P3-05, and blank DSNs;
    - v1.15.18: since R21 (2026-11-24 22:30Z) both hold observability 0.4.2 and service-core 0.7.2, sentry-sdk held below 3; a second pass takes them to 0.4.3 once it is on PyPI, and R22's per-environment probe follows that pass, before any restart (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-24");
    - v1.15.20: both done on 2026-11-29, R21's second pass at 02:00Z (both on 0.4.3, sentry-sdk still below 3) and R22 at 02:01Z, PASS in all three environments (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-26 to 2026-11-29");
  - who may pull the canopy primary (O13), and whether a fix-forward is owed for cascor 0.12.0 to 0.14.0, all cut ahead of P3-05 and P3-08;
  - A1's open limbs: the data-client and cascor F-S10 fixes, P6 OD-2, canopy#685 call (a), and whether host recurrence legs take a port of W1.14 (§6 A1);
  - whether the v2 draft gets a pointer to the rulings (above);
  - the worktree housekeeping, worktree by worktree on the Overtoad's word, as `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md` (item 6) and `…guard-pr-plan-v1-15-16-next.md` (item 7) list it. The parent's prior copy is safe in `juniper-ml/tmp/2026-11-14-parent-agents-md-backup/AGENTS.md.before-2026-11-14-edit` before `buzzing-growing-whale` goes.
    - v1.15.18: on 2026-11-23 session [9660dc] removed seven worktrees, `buzzing-growing-whale` among them, and four merged branches, their `tmp/` archived first in `juniper-ml/tmp/worktree-archive-2026-11-23/`. The copy named here had been rewritten by the rename's substitution and was restored to `90df2783…` the same day (§5, the note on the template sweep).
- **Done, so no longer open** (v1.15.16): juniper-deploy's pins after the gates (deploy#278, above) and the parent `Juniper/AGENTS.md`'s second edit (ruling 3 of 2026-11-15; XC-P12). Not the Overtoad's: the publish-artifact fix (above), a session's work under ruling 2 of 2026-11-15 (v1.15.17: done by 2026-11-16; the next note).

**The one-artifact publish, 2026-11-15 to 2026-11-23** (v1.15.17; sessions `b9dfa450`, `d67643b8` and `85756bf1`, and the orchestrating session `e71d3e`, a ListAgents reference). All 18 publish workflows of the 8 repositories that publish (of the nine the audit reads, juniper-deploy publishes none) now give PyPI the very files TestPyPI took, checked by sha256; no Release has run them yet (v1.15.18: juniper-observability-v0.4.3's, on 2026-11-26, is the first to start; v1.15.20: published 2026-11-27).
Option labels and texts are quoted verbatim, "(Recommended)" markers included, and each answer is dated from its transcript's `tool_result`. Each fact below was re-read on 2026-11-23 from `gh`, from PyPI's and TestPyPI's JSON, from the transcripts, or from the file it names (the Validation record).

- **The Overtoad's directive and rulings of 2026-11-15** (session `b9dfa450`; the directive and dialog 1 are also in the note above):
  - the directive (05:14:10Z): "this needs to be fixed. deploy to pypi should send the same artifact that was already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy, might also be helpful here to prevent this from slipping through the cracks again."
  - dialog 1 (asked 05:17:06Z, answered 05:24:49Z), its "Fix scope" question: "cascor, then every other (Recommended)": "The cascor PR first. Then one PR per repo: the same change wherever the audit finds a per-job rebuild, and the hash check in every publish workflow, canopy's included (it shares one build but compares no hashes, so a stale TestPyPI upload could still slip through). I merge each once green, under this session's merge approval."
  - dialog 2, "Recovery" (asked 06:27:42Z, answered 11:47:38Z), on how the ports should recover a release whose `pypi` gate expired, since a rebuilt file now fails the TestPyPI hash check. Its two options:
    1. "Re-run within 30 days, else a new patch (Recommended)": "Re-run the original run's PyPI job (its artifact is kept 90 days), which works while GitHub allows the approval and the re-run (30 days). Past that, cut a new patch version. skip-existing and the dispatch-from-tag recovery are removed, and the publish procedure doc says so. Simplest, and every upload is the tested build."
    2. "Dispatch that republishes TestPyPI's files": "Keep a dispatch from the tag, but instead of building, it downloads TestPyPI's exact files, checks them against TestPyPI's sha256, and uploads those to PyPI. Recovery then works past 30 days without a new version, at the cost of more workflow code to write and test in both repos."
    - The answer, typed rather than chosen: "attempt option 2 first. if that fails, within 30 days, fall back to option 1, part 1, pypi job re-run. if option 1, part 1, fails or if greater than 30 days, revert to option 1, part 2, cut a new patch version". cascor's `docs/ci_cd/MANUAL.md` calls these rung 1 (the republish dispatch), rung 2 ("Re-run failed jobs") and rung 3 (a new patch version); the workflows call the republish job step 1 of the recovery ladder (cascor's `publish.yml:21-22` and `:524`).
- **juniper-cascor#763** (opened 06:11:13Z; merged 11:26:51Z as `a1b0409d`, head `4d69a4c1`, under the Overtoad's account, with its first commit only), on all three cascor publishers (`publish.yml`, `publish-cascor-model.yml`, `publish-protocol.yml`):
  - one `Build and Validate` job builds the sdist and wheel once and keeps them, with a `SHA256SUMS`, for 90 days, and both publish jobs upload that one artifact;
  - the files are checked by sha256 against TestPyPI's JSON after the TestPyPI upload and again before the PyPI upload, and against PyPI's after its own; `skip-existing` stays off. 55 cases, and 24 of 24 mutations fail them.
  - Its independent review (agent `a9d1e555c14451d8f` of session `b9dfa450`, 06:27Z to 06:58Z; scratch in `.claude/worktrees/humble-humming-flask/tmp/review-763/`) said "merge after fixes":
    - 2 MAJORs: "Re-run all jobs" rebuilds, and under the new workflow fails closed at TestPyPI and burns the version (juniper-ci-tools 0.9.1's run 38045867684 had re-run its build that way, so PyPI took a rebuild); and `id-token: write` was granted to the whole workflow, the build job included;
    - 4 MINORs (an expired gate's recovery undocumented; two test gaps; a dispatch example no environment admits; a build failure that files no halt issue, juniper-ml's to fix) and NITs.
- **juniper-cascor#767** (merged 13:15:15Z as `67588488`, head `f56915e1`, by `util/safe_merge.py`; its log is `tmp/cascor-767/safe_merge_767.log` in `humble-humming-flask`) applies every finding but the release-train one, which went to ml#2592: a re-run reuses attempt 1's artifact (`Reuse an earlier attempt's artifact`); `id-token: write` sits only on the jobs that upload; and dialog 2's ladder.
  - Rung 1 is a `workflow_dispatch` from the release tag with `republish_from_testpypi`, whose job `Republish the tested files (dispatch only)` uploads TestPyPI's exact files and builds nothing. 87 cases, and 43 of 43 mutations fail them. #767 was not reviewed on its own; most of the sweep's items, which the ports' reviews found, are gaps in the template it carries (below).
  - The squash keeps #767's `Allow-Symbol-Loss:` lines, as cascor's main-branch symbol-loss screen needs. cascor's `publish.yml` has not changed since `675884888f5a` (read 2026-11-23).
- **The audit** (`util/ad-hoc/2026-11-15_publish_workflow_artifact_audit.py`, which lands with v1.15.17) reads every publish workflow on each `main`: 18 workflows in 8 repositories. Before #763 none compared a sha256 with TestPyPI, 5 rebuilt in each publish job (cascor's `publish.yml`, data, data-client, cascor-client and cascor-worker), 12 set `skip-existing` (canopy, data-client, recurrence's 3 and juniper-ml's 7), and every shared artifact expired after 7 days (#763's body).
  - Its third run, after #763 (`audit_run3.txt` in `.claude/worktrees/agent-a54a0a279acc3a863/tmp/cascor-publish-artifact/`, 12:55:57Z by its mtime), printed "4 rebuild per publish job, 15 compare no sha256 with TestPyPI before PyPI, 12 can skip an existing TestPyPI file": `…one-artifact-landed-ports-plan-v1-15-17-next.md`'s "4 rebuild per job, 12 use `skip-existing`, none checked sha256 before #763".
  - Re-run on 2026-11-23 at 12:17Z: "0 rebuild per publish job, 0 compare no sha256 with TestPyPI before PyPI, 0 can skip an existing TestPyPI file."
- **The eight PRs**, all MERGED (time; squash commit; head):
  - juniper-recurrence#236, all three publishers (2026-11-15 23:07:44Z; `f34c69f4`; `8b36cbe4`). Its review found no BLOCKER or MAJOR, and the second commit applies its four fixes: the README's plain-dispatch and older-tag recovery, `AGENTS.md` calling the publishers tag-guarded rather than path-scoped, and the client `AGENTS.md`'s version, 0.3.0 → 0.3.1.
  - juniper-ml#2592, the release-train monitor (23:36:08Z; `6541b2cc`; `fe230b5b`), the two gaps `…one-artifact-landed-ports-plan-v1-15-17-next.md` named: a failed `Build and Validate` now reads as `HALT_BUILD` and files a `build-failed` issue (#763's review had found that it filed none), and the monitor lists the publisher's own `workflow_dispatch` runs on the tag, so it sees a republish run.
    - Its two review rounds (three agents) found a third gap, applied: the monitor could read `Publish Container Image`, which five repositories run on each Release and whose run had the larger id in 11 of 20 Releases sampled, so a failed PyPI build would have read as `RELEASED`. It now reads only workflows named "… to PyPI", and orders finished runs by their latest attempt. 182 tests; 13 of 13 mutations.
  - juniper-canopy#823 (2026-11-16 08:27:14Z; `01079b77`; `1e8a8ece`). The review of `2c0e55b6` found no BLOCKER and one MAJOR; the fixes: no check may fail open (`continue-on-error` or `if:` on a check had passed the inherited test, the MAJOR), the install check imports the wheel from `$RUNNER_TEMP` (from the checkout's root it passed with no wheel installed: SWEEP item 10), each job's exact steps, and the runbook.
    - The runbook corrects the review's claim that a re-run fails at the upload: warehouse answers a byte-identical file with 200 and refuses only new bytes under a name it holds (SWEEP item 11).
  - juniper-data#543 (08:30:29Z; `3904f581`; `6fc7d53f`). The review of `a77a30fe` found no BLOCKER or MAJOR; the fixes: each job's exact step list (a `pyproject-build` rebuild before the PyPI upload had passed), the pinned template digests named as cascor `675884888f5a`'s, a merge-order section, and doc nits.
  - juniper-cascor-client#199 (08:31:25Z; `217e9a68`; `fe962b7b`), juniper-data-client#264 (08:36:20Z; `47f5df62`; `61d6b44b`) and juniper-cascor-worker#232 (08:49:11Z; `efb4a2c7`; `a0b5e363`), under one review of the three. No BLOCKER or MAJOR; the fixes: rung 1 applies only after a TestPyPI job that succeeded or failed on index lag alone, a `TestExactly` class pinning each job's steps, the install check's script and both uploads' inputs, and each doc's version and date.
  - juniper-ml#2593, the seven publishers (08:47:08Z; `9d9ec797`; `67e9aab1`). Its review found 1 MAJOR, 4 MINORs and 2 NITs. `acc5c262` fixes the MAJOR, the ladder's precondition (a real install-check failure is a new patch version, never rung 1), three MINORs and the NITs: the runbook's responses, the cheatsheet's retry row, and tests pinning each job's steps, the 90-day retention and the "… to PyPI" names. `docs/REFERENCE.md` became 0.6.77.
    - The fourth MINOR, a sub-package republish that accepts the meta-package's `v<version>` tag, is template text that #2593 deferred to the sweep (its body's "Known and deferred"; SWEEP items 3 and 22).
  - Session `d67643b8` merged recurrence#236 and ml#2592 with `util/safe_merge.py` (ml#2592 through the auto-merge net it armed at 23:22:09Z). The other six merged under the Overtoad's account, each at the head carrying its review's fixes, the four that add a build job (data, data-client, cascor-client, cascor-worker) after ml#2592, as SWEEP item 16 required.
    - GitHub records auto-merge armed on four of the six (ml#2593 at 08:26:37Z, cascor-client#199 at 08:29:22Z, cascor-worker#232 at 08:29:42Z and data-client#264 at 08:30:47Z) and none on canopy#823 or data#543, which were merged directly. So `…sweep-ruled-brief-cascor-plan-v1-15-17-next.md`'s "The Overtoad's armed auto-merge merged the last six" holds for those four.
    - ml#2593's and cascor-worker#232's heads are update-branch merges on top of their reviewed `acc5c262` and `41933886`.
- **The identity check** (`util/ad-hoc/2026-11-15_publish_port_template_identity.py`, which lands with v1.15.17): each of the 15 ported workflows matches cascor `main`'s `publish.yml`, the template, as parsed YAML. "15 of 15 pass" on 2026-11-16 at 15:29:40Z (session `85756bf1`; its log is `tmp/ports/verify_all_mains.log` in `.claude/worktrees/sparkling-percolating-meadow`), and on 2026-11-23 at 11:47:45Z (session `e71d3e`) and again at 12:16:54Z, with cascor `main` at `802399ab`.
  - Comments drop out of parsed YAML. That is why 15 of 15 still pass while two template comment lines in each of recurrence's publishers read "Overtoad" where cascor's read "owner" (juniper-recurrence#237, below).
- **Findings**, open unless a line says otherwise:
  - **TestPyPI's and PyPI's files differ by sha256** (`…sweep-ruled-brief-cascor-plan-v1-15-17-next.md`, § Findings; every PyPI release of the 18 publishers' packages re-read on 2026-11-23):
    - juniper-data, every release from 0.4.2 to 0.17.1 (15); juniper-data-client (6), juniper-cascor-client (8) and juniper-cascor-worker (7), every release: 21 versions and 42 files, which the handoffs give to data-client and cascor-client alone;
    - juniper-cascor, every release (11, from 0.3.17 to 0.14.0), its 0.13.0 and 0.14.0 wheels `eda26e26…` and `b70f3d39…` on PyPI against `f5dbc1b6…` and `c5c9a5dc…` on TestPyPI; juniper-canopy 0.3.0 only (0.5.0 to 0.10.0 match);
    - juniper-ci-tools 0.9.1, `1dc8e01e…` on PyPI against `ade363e8…` on TestPyPI, because run 38045867684's attempt 2 re-ran its build on 2026-10-21 after attempt 1's PyPI job failed; and juniper-service-core 0.3.0, which the handoffs do not name (found 2026-11-23).
    - All 26 recurrence releases match (juniper-recurrence 11, juniper-recurrence-model 11, juniper-recurrence-client 4), as do juniper-ml's other packages, cascor's model and protocol packages, canopy's other seven, ci-tools' other ten and service-core's other nine. An index never takes a second file under a name it holds, so the differing releases keep their files; no release has been cut since (canopy `v0.10.0`, 2026-11-15 01:41:30Z, is the newest).
      - v1.15.18: juniper-observability-v0.4.3 was cut on 2026-11-26 at 02:04:23Z; TestPyPI serves its files, and its PyPI job waits at the `pypi` gate (§5, the note on the template sweep).
      - v1.15.20: the gate was approved on 2026-11-27, and PyPI serves TestPyPI's files; for juniper-ci-tools-v0.10.0 (2026-11-29 01:55:33Z), now the newest Release, PyPI too serves TestPyPI's files (§5, the note on the template sweep).
  - **Fixed**: before ml#2592 the monitor could read `Publish Container Image`'s run (above).
  - **Provenance** (re-read 2026-11-23): canopy 0.10.0's TestPyPI files carry `environment: null` where its PyPI files carry `pypi` (SWEEP item 13). On PyPI, cascor 0.14.0's and juniper-data 0.17.1's files carry `null`, while juniper-ml 0.11.5's, juniper-recurrence 0.8.1's and juniper-observability 0.4.2's carry `pypi`. It is the evidence for the next item.
  - **Still unverified, and the Overtoad's to check**: whether the PyPI trusted publishers are bound to the `pypi` environment. It needs the Overtoad's PyPI login.
  - **Old tags**: a tag cut before its repository's port has no republish job, so rung 1 cannot recover it (SWEEP item 7 puts this in every port's docs).
  - **Re-runs are safe; re-cuts are not**: warehouse answers a byte-identical re-upload with 200, so "Re-run failed jobs" repeats both checks harmlessly, while a re-cut brings new bytes under names the index holds and is refused (SWEEP item 11).
- **The Overtoad's rulings of 2026-11-16** (session `85756bf1`, asked 15:32:57Z, answered 22:08:20Z), the template sweep's two design questions:
  1. "Ladder gate", **"Gate it in the job (Recommended)"** (SWEEP items 11, 21 and 26): "The republish job reads the newest release run for the tag and refuses unless its TestPyPI job(s) concluded success in the latest attempt, and refuses if no release run exists. The docs say an index-lag failure goes to 'Re-run failed jobs' and a failed install check to a new patch version."
  2. "Install job", **"Yes, in this sweep (Recommended)"** (SWEEP item 6, which also covers item 10): "Add a job 'Verify the TestPyPI install' (needs the TestPyPI job, contents: read only, imports from outside any checkout) and make PyPI's job need it. The ceremony already reads any job with 'TestPyPI' in its name, so a failure there reads HALT_TESTPYPI with no ceremony change. It also fixes item 10, where an import from the checkout root passes without the wheel."
  - `…sweep-ruled-brief-cascor-plan-v1-15-17-next.md` quotes ruling 2 without its last sentence; the transcript has it.
- **Two probes of 2026-11-23** (session `e71d3e`):
  - `GET actions/runs/{id}/jobs?filter=latest` does list the jobs that a "Re-run failed jobs" attempt carried over: GitHub copies them into the new attempt. juniper-canopy run 43135960676 (CI/CD Pipeline, `pull_request`, created 2026-11-12 01:39:08Z), re-run that way to attempt 2, lists 19 job records in each attempt, 19 under `filter=latest` and 38 under `filter=all`.
    - Twelve of attempt 2's records are copies of attempt-1 jobs (a new id, `run_attempt` 2, attempt 1's start time and conclusion); the two failed jobs (Quality Gate, Unit Tests on Python 3.13) and the dependents skipped in attempt 1 re-ran. The sweep's workflow review of 2026-11-23 found it; `tmp/arc/attempt_compare.py juniper-canopy 43135960676` in `ethereal-munching-peacock` shows it (re-run here on 2026-11-23).
    - So `filter=latest` returns the whole latest set, and ruling 1's rule, each job name's latest attempt over `filter=all`, is equivalent and right. `util/ad-hoc/2026-11-23_jobs_filter_latest_after_rerun_failed_probe.py` had found no such run among the 12 re-run runs its two logs read (2 in juniper-cascor, 10 in juniper-ml).
  - Ruling 2's claim holds: `classify_publish_run` (`util/release_train/ceremony.py:637`) reads a failed `Verify the TestPyPI install` as `HALT_TESTPYPI`, a running one as `IN_PROGRESS`, and both TestPyPI-named jobs green with PyPI parked as `PENDING_PYPI_APPROVAL`: 6 of 6 cases of `util/ad-hoc/2026-11-23_ceremony_install_job_simulation.py`, on `main` at `81b8eaf7`.
    - The job's name must keep "TestPyPI": named with neither "TestPyPI" nor "PyPI", the same cases read a failed install check as `HALT_PUBLISH` and a running one as `PENDING_PYPI_APPROVAL` (2 of 6 fail).
- **The template sweep** (`tmp/ports/SWEEP_BRIEF.md` in `.claude/worktrees/ethereal-munching-peacock`, session `e71d3e`, 2026-11-23; its 27 items are `tmp/ports/SWEEP_ITEMS.md` there, collected on 2026-11-15 and 2026-11-16, most of them from the ports' and ml#2592's reviews): one change to the template, juniper-cascor first, then every port.
  - It adds ruling 2's install job and ruling 1's republish gate, a third template parameter, `PUBLISH_TAG_PREFIX`, that keeps a sub-package publisher off the meta-package's `v` tag, corrected comments and ladder docs, and test hardening with a mutation proof. A successor to the identity checker, which compares each `uses:` by action name, is being written with it.
    - v1.15.18: both files are archived as `SW/sweep_brief.md` and `SW/sweep_items.md` (item 23, for one: the template blocks' digest pins, which the sweep made ref-free, normalized), SWEEP items 28 and 29 were added, and the successor checker is written: `util/ad-hoc/2026-11-23_publish_port_template_identity.py` (the next note).
  - In the sweep: items 1, 2, 3 with 22, 4, 5, 6 with 10, 7, 8, 9, 11 with 21 and 26, 12, 14, 15, 17, 19, 20, 23 and 25.
  - Recorded only: 13 (the provenance finding, above); 16 (done: ml#2592 merged first); 18 (done here: `docs/REFERENCE.md` 0.6.78); and 24 and 27 (status notes of 2026-11-15 and 2026-11-16).
- **2026-11-23: the rename and the sweep's order.**
  - Eleven PRs rename "owner" to "Overtoad". Two merged on 2026-11-20: juniper-recurrence#237 (22:31:29Z, `93a28202`) and juniper-deploy#281 (22:43:41Z, `552756a1`), which touched no publish file.
    - #237 rewrote three comment lines in each of recurrence's three publish workflows, two of them inside template steps (`publish-recurrence-app.yml:204` and `:598` now read "Overtoad" where cascor's read "owner"), and the docstring of `juniper-recurrence/tests/test_publish_one_artifact.py`.
  - Eight were open at 12:03Z on 2026-11-23: juniper-ml#2605 and #2606, juniper-cascor#772, juniper-canopy#830, juniper-data#547, juniper-data-client#267, juniper-cascor-client#201 and juniper-cascor-worker#234. The eleventh, juniper-harcot#28, is open outside the publishing repositories. The rename-repair session (worktree `crispy-forging-falcon`, [5da5c3]) repairs the open ones.
  - Its dialog (transcript `0f9a729e`, asked 11:39:29Z, answered 11:46:13Z): "Template", **"Propagate via cascor re-pin"**: "Merge cascor#772 first, then update each client's pinned commit and SHA constants to the new template. Ordered merges are required." And "Records", **"Revert edits to records (Recommended)"**: "Records keep their original text; the rename applies only to living docs, code comments and config. This greens harcot's tests and the archive guard without waivers."
    - The same dialog chose "Fix #2606 only" for juniper-ml's two rename PRs, and, on a lint question, "Merge the literals (Recommended)" for flake8-bugbear 26.11.22's new rule B914.
    - Its fifth question, "Symlinks" (asked 12:26:19Z), was unanswered at 13:53Z: how cascor#772, data#547 and canopy#830, which turned symlinks into regular files, should land, since GitHub's signed-commit API cannot write a symlink. Its answer gates cascor#772.
      - v1.15.18: answered "Rebuild as one signed commit (Recommended)" (`…recurrence-deploy-next.md`), and cascor#772 merged at 19:35:14Z as `e9c86f83` (the next note).
  - The agreed order: juniper-cascor#772 merges first, and the Overtoad merges it; then the cascor sweep PR, built on cascor `main` after #772; then the ports, one PR per repository.
    - Three client rename PRs merged at 12:30Z by the auto-merge armed on them on 2026-11-20: juniper-data-client#267 (12:30:10Z, `246b3a4d`), juniper-cascor-client#201 (12:30:16Z, `a17109c2`) and juniper-cascor-worker#234 (12:30:38Z, `dcd2c2a9`). None of their files is a publish workflow or a publish test, so their template re-pin still follows cascor#772.
    - At 12:57Z juniper-ml#2605 (armed 2026-11-20 22:47:44Z), juniper-cascor#772 (armed 2026-11-20 22:32:21Z) and juniper-canopy#830 (armed 2026-11-23 11:01:05Z) were open with auto-merge armed, and juniper-ml#2606 and juniper-data#547 were open without it.
      - v1.15.18: all but ml#2605 merged: cascor#772 at 19:35:14Z, data#547 at 20:39:16Z, canopy#830 at 21:05:44Z, and ml#2606 on 2026-11-24 at 05:06:27Z. ml#2605 closed unmerged at 20:54:14Z, and juniper-harcot#28 merged at 20:39:13Z.
  - Between 2026-11-20 and 2026-11-22 the rename's blind substitution also rewrote files on disk in sibling worktrees, tracked and untracked: `tmp/` evidence in `sparkling-percolating-meadow` and `giggly-foraging-sunbeam`, copies of cascor's files in `humble-humming-flask`'s `tmp/review-763/` and `agent-a54a0a279acc3a863`'s `tmp/cascor-publish-artifact/`, and the arc's 26 uncommitted scripts (rewritten on 2026-11-21 and 2026-11-22).
    - The files this note quotes from those worktrees were checked: `audit_run3.txt`, the 2026-11-16 identity log and #767's merge log keep their 2026-11-15 and 2026-11-16 mtimes and hold no rewritten word.
    - `util/ad-hoc/2026-11-23_one_artifact_carry_scripts_verified.py` restored the 26 by the inverse substitution and proved each byte-identical to the sha256 manifests of 2026-11-15 and 2026-11-16: "verbatim=0 inverse=26 failed=0", from either worktree. They land with v1.15.17 (Changed by this plan).
    - Text quoted from those worktrees' files that predates 2026-11-20 reads "Overtoad" where it was written "owner"; this record quotes `gh`, git history and the transcripts instead.
- **What remains**:
  - the Overtoad's answer to the rename-repair session's "Symlinks" question, which gates juniper-cascor#772;
  - the cascor sweep PR, built and reviewed locally while juniper-cascor#772 waits, and opened once #772 merges;
  - the ports, one PR per repository; the five that pin the template blocks' digests (data, data-client, cascor-client, cascor-worker and juniper-ml) move them, and canopy and recurrence pin none;
  - plan v1.15.18, which records them;
  - with the Overtoad: the juniper-deploy stack's restart, the trio's environment upgrade and juniper-deploy's `juniper-recurrence:0.8.0` (`docker-compose.yml:598`, still there on deploy `main` on 2026-11-23), which `…one-artifact-landed-ports-plan-v1-15-17-next.md` lists as still open, and the trusted-publisher check, which it lists as unverified (above; §6, mid-wave sitting).
    - Session `r-obs-sc-2-cascor-one-artifact-landed-ports-plan-v1-15-17-next` [9660dc] holds those items and the worktree housekeeping. None is done.
- **Since then** (v1.15.18): the first four are done (the next note). Of the Overtoad's items, juniper-deploy's recurrence pin moved (juniper-deploy#284) and the trio's environments hold 0.4.2 and 0.7.2 (R21's first pass, 2026-11-24); no Juniper container exists, so the stack's restart is a bring-up (R25); the trusted-publisher check is open; and [9660dc] removed seven worktrees on 2026-11-23.

**The template sweep and its ports, 2026-11-23 to 2026-11-26** (v1.15.18; sessions `11a98f94` (ListAgents [e71d3e]), which ran the sweep's rounds 1 to 4, `d935c226` ([ffffd3]), which ran fix passes 3 to 11, rounds 5 to 12 and juniper-cascor#777, and `3792e0cc` (`moonlit-percolating-sun-fa`, [b71989]), which ran the ports). The sweep (the previous note's last items) is on all 18 publishers: #777 carried it to cascor's three, and 15 ports in 7 repositories copied it.
The arc's own record, `REVIEW_DISPOSITIONS.md`, is archived as `SW/dispositions.md` with the briefs, reviews and executor reports it cites (`SW/README.md`). Every fact below was re-read on 2026-11-26 from `gh`, from the files it names or from that record, and its rulings are quoted from that record, where each session wrote them as its dialog returned them, but for three approvals dated from the transcripts (below). Review counts are BLOCKER/MAJOR/MINOR/NIT.

- **The sweep's review on cascor's tree** (2026-11-23): four review rounds, 1, 2, 4 and 5, since round 3 was the second fix pass. Every fix went into the writer, `util/ad-hoc/2026-11-23_cascor_one_artifact_sweep_edits.py` (it lands with v1.15.18), so a re-run on a cascor base reproduces the tree; the landed one is the writer `c47940ad…` on `36dd6f2d` with `--date 2026-11-24`.
  - Round 1, two lenses. The workflow lens found 0/0/6/7: among them M2 (a "Re-run failed jobs" attempt carries copies of earlier jobs; v1.15.17 records the probe that confirmed it), M4 (a sub-package's plain dispatch took any tag), and M5 and N6, deferred as SWEEP items 28 and 29 (below).
  - The test lens: 15 of 55 property-breaking mutations survived the suite, and 21 passed the checker. The fixes pin each install step's whole command list, each job's keys and `runs-on`, and the build commands (`util/ad-hoc/2026-11-23_publish_one_artifact_test_lens_mutations.py` and `…_test_lens_proposed_fixes.py`).
  - Round 2: the workflow fixes held when executed, but the checker was too strict, failing 10 of the 15 faithful port simulations (F1 and F2, both BLOCKERs: juniper-ml's tag assert and canopy's smoke step, and juniper-ml's two-phase verify), and too weak (F4: `PIP_*` settings and other pip spellings got round its install rules; `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py`).
  - Round 3, the second fix pass: the diff `e02b4da8…` (11 files, +1151/-190); 161 tests, 45 of 45 mutations caught, 15 of 15 port simulations, and the checker's proof 74 of 74.
  - Round 4: 0 BLOCKER and 2 MAJORs, neither in cascor's tree. R4-1, a port item: juniper-ml's tests would skip every #384 pin once the install check left the TestPyPI job (28 tests down to 4, CI green). R4-2: a `| tee` or a `&` after the last import let a failing import exit 0, and the checker passed it (`util/ad-hoc/2026-11-23_publish_sweep_r4_review_probes.py`).
  - Fix pass 3 fixed the checker and the writer's texts on both bases, cascor `802399ab` and `e9c86f83` (#772's merge; the diff `a6399122…`), and accounted for every file between round 3's tree, built on #772's old head `1e6e877a`, and the rebuilt base (`SW/dispositions.md` § "Fix pass 3").
  - Round 5 (22:28Z to 23:32Z): 0/1/5/2. Its MAJOR, R5-F1, was in the checker (an echo's arguments are expanded before it runs, so the plain-echo relaxation reopened a bypass), and cascor's tree was sound.
    - The round's brief let the landing go ahead only after a round with no BLOCKER and no MAJOR. Session `ffffd3` decided that round 5 met that for cascor's tree, since the MAJOR was in the checker, which gates the ports and is not in the cascor PR; it landed the PR and gave the checker rounds of its own.
    - That was the session's decision, recorded in `SW/dispositions.md`, not a dialog's, though `…fix-pass-11-final-ports-next.md` lists it under "The owner's three rulings of this arc", as "this session's decision, recorded".
- **juniper-cascor#777** ("fix(publish): the install check gets a job that cannot mint, the republish job checks the release run's TestPyPI jobs, and PUBLISH_TAG_PREFIX"): one signed commit, `a12b2c5f` on `36dd6f2d`, opened at 00:25:47Z on 2026-11-24, and a fix-up, `74971d3a`, moving three date lines to 2026-11-24 for `Verify AGENTS.md Last Updated` (the commit had landed after midnight UTC).
  - 25 of 25 required checks passed on both heads. `util/safe_merge.py` merged it at 00:56:52Z as `f5ed3017` (11 files), under the merge approval the Overtoad gave session `ffffd3` at its start, the squash keeping its `Allow-Symbol-Loss:` line. Every post-merge run on `main` succeeded by 01:09:15Z (`…round-7-then-ports-plan-v1-15-18.md`). The done-check then printed `3 of 18 pass`: cascor's three.
- **The port checker**, `util/ad-hoc/2026-11-23_publish_port_template_identity.py` (the identity check's successor; it lands with v1.15.18), had rounds 6 to 12 of its own, each a fresh agent's, and fix passes 4 to 11. Its sha256 after each pass: `ebeb7556…`, `6b2443c6…`, `789287c5…`, `039e5e6d…`, `9cf16a2f…`, `23707ac6…`, `b807d3ca…` and `a452db3d…`.
  - Fix pass 4 (2026-11-23 23:45Z to 2026-11-24 00:40Z) added a positive allow-list over a bash lexer, in place of more deny rules (the deny rules stayed, as a second line). Round 6: 1/0/0/2. Its BLOCKER, R6-F1: a line continuation, which the checker joined with a blank where bash deletes it, hid a `$(…)` that ran a PyPI install.
  - Fix pass 5 closed it. Round 7 found 0/0/1/4 but was INCOMPLETE (an interruption stopped its executed-mutant step), so it could not clear the ports, and fix pass 6 followed. Round 8, complete: 0/3/0/5, each MAJOR an executed mutant (a digit against `&>`, the name `_`, a quote that fooled `shlex`).
  - Rounds 4 to 8 had each found a bypass of the install-script rules rated MAJOR or worse (R4-2, R5-F1, R6-F1, round 7's R7-1 once fix pass 6 executed it, and R8-1 to R8-3), every one from the checker reading shell differently from bash. The Overtoad ruled (session `ffffd3`'s dialog, header "Checker", answered by 12:15:11Z on 2026-11-24): **"Pin exact scripts (Recommended)"**. Not chosen: "Keep fixing the reader" and "Fix pass 7, then ports".
    - The option's text: "Stop judging port install scripts with a bash reader. Each port's install step must equal, after whitespace normalization, a pinned reviewed script for that port (seeded from the 15 port simulations, updated in each port's own review). This closes every lexing bypass at once and matches what each repo's tests already pin. One review round on that change, then the ports."
  - Fix pass 7 (about 12:25Z to 13:15Z) did so. The checker went from 1753 lines to 953, and `util/ad-hoc/2026-11-24_publish_port_install_pins.json` (it lands with v1.15.18) pins the `run` step of each publisher's `Verify the TestPyPI install` job, 18 in all, keyed by repository, workflow file and step name. The option's one review round became four: rounds 9 to 11 each found a BLOCKER or a MAJOR outside the install script (round 11's in what the checker prints).
  - Round 9: 1/3/2/3: the jobs that hold the upload credential accepted `container:`, `services:` and any `runs-on`; setup-python's `with:` went unread; and PyYAML typed plain scalars by YAML 1.1 where GitHub uses 1.2. Fix pass 8 held each job to the template's exact keys, typed by YAML 1.2, and refused a non-ASCII pins file.
  - Round 10: 3/0/1/2. The upload step's inputs were read under four literal names, while GitHub matches input names case-insensitively and the publish action also reads a deprecated `repository_url`, so either could send the PyPI job's token to another host; an extra job could replace the build's artifact; and `uses:` was compared by action name, so another ref passed.
  - The Overtoad's ruling on action refs (header "Action refs", answered by 2026-11-24 21:16:47Z): **"Pin template SHAs (Recommended)"**. Not chosen: "Any full SHA" and "Accept the residual".
    - The option's text: "In the jobs that hold id-token (TestPyPI, PyPI, republish) and the jobs they need, every uses: must equal the template's exact owner/repo@<40-hex SHA>. A Dependabot bump in a port repo then fails this cross-repo check until cascor's template takes the same bump; each repo's own CI keeps item 23's ref-free digests, so no repo's CI is affected."
  - Fix pass 9 (begun just before 21:26:11Z; to 22:23Z) applied it, with an exact allow-list of extra jobs: it admits only juniper-data's `notify-consumers`, whose called file it pins by sha256 (`e17ddc9b…`), so the checker reads that file beside juniper-data's `publish.yml`.
  - Round 11 (22:25Z to 23:05Z): 0/1/4/5. Its MAJOR: a loaded string could print a forged `PASS` line in a terminal through an escape or a newline, while the exit status stayed right. Fix pass 10 refused unprintable text at load and escaped the values it prints, refused anchors and aliases, confined the build job's upload to its own step, and fixed the workflow's concurrency group.
  - Round 12 (2026-11-25 01:16:47Z to 01:58Z): **0/0/3/7**, the first complete round with no BLOCKER or MAJOR, which cleared the ports; its M12-C, a row a terminal's soft wrap could show as a PASS (at widths 80, 100 and 200), was a close call that the reviewer and the orchestrator both rated MINOR.
  - Fix pass 11 (02:03:56Z to 03:20:19Z) fixed its MINORs and NITs without another round, as the stopping rule allows, and recorded two NITs (n12-c, n12-f) as residuals: `a452db3d…` (1923 lines) is the checker every port was checked with.
  - The checker compares parsed YAML, so comments drop out (the residuals, below). How to run it: `SW/dispositions.md` § "Fix pass 11", "How to run the checker on a port".
  - v1.15.19: the landed checker is now fix pass 12's `859a20c7…` (1929 lines), which reports what `a452db3d…` reported ("Fix pass 12", below).
- **The ports, 2026-11-26**: one signed-commit PR per repository, each built by a task-executor from `SW/sweep-port_brief.md` and reviewed cold by a fresh agent (`SW/sweep-port-review_brief.md`). Fix-ups came from the same executor. Before each merge the orchestrator re-ran the checker on the PR's head as GitHub held it and applied that port's reviewed pin. No review found a BLOCKER; the one MAJOR, data-client's F1, was fixed before its merge.
  - juniper-cascor-client#206 (03:13:03Z; `beb6b349`; head `2a1f2a27`), 0/0/1/6: its MINOR, a CHANGELOG sentence carried from cascor that is false here, fixed with four of the six NITs (one in the writer alone).
  - juniper-data-client#274 (04:15:39Z; `4b78d540`; `a93f10d6`), 0/1/3/1. Its MAJOR, F1: its `docs/REFERENCE.md` sent every failed `Verify PyPI serves exactly these files` to a new patch version, where a timeout is index lag ("Re-run failed jobs") and only a mismatch needs one. Fixed.
  - juniper-cascor-worker#238 (04:26:48Z; `f9122a8a`; `5b7340f0`), 0/0/1/2; juniper-canopy#844 (05:14:24Z; `aa9ac734`; `704896b4`), 0/0/2/3, after two fix-ups; and juniper-data#553 (05:24:33Z; `a0bb1558`; `9cf7158d`), 0/0/1/5.
  - juniper-recurrence#241, its three publishers (06:12:43Z; `8a5a062e`; `57559a28`), 0/0/2/3, its F1 rated MINOR by its reviewer, who added "Raise it to MAJOR if you read the guide strictly". It also restores line 22 of each, `#        owner       = pcalnon`: PyPI's technical owner field, which the rename (#237) had rewritten, as the technical-owner sweep (juniper-ml#2632, 2026-11-24 13:20:45Z, `c93914a7`) found.
  - juniper-ml#2673, its seven publishers (13:08:46Z; `e2e463ea`; `1730127c`), 0/0/3/5; its review found R4-1 and R5-F5 met. Its branch was synced and auto-merge armed outside the session (11:42:13Z and 11:42:15Z, the Overtoad's account). `util/safe_merge.py`'s first run refused at 12:52:36Z (`main` went BEHIND three times while CI ran) and disarmed its net; the retry merged it.
  - juniper-cascor-client#207 (11:27:26Z; `7e1399d8`; `faaf6538`), a docs follow-up that the reviews of #238 and #274 pointed at, read by the orchestrator with no independent review: a `Verify PyPI serves exactly these files` that gave up waiting is index lag, so "Re-run failed jobs", and only a mismatch needs a new patch version.
  - Each port's squash kept its `Allow-Symbol-Loss:` lines; #207 needed none. The ports' writers land with v1.15.18: `util/ad-hoc/2026-11-26_<repo>_one_artifact_sweep_port.py` (seven) and `2026-11-26_juniper-cascor-client_pypi_check_two_causes.py`.
- **The pins**: each port's review moved its own pins (R4-5's `find_spec` in cascor-client, cascor-worker, data, data-client and juniper-ml's ci-tools and observability; the install steps' comments; a neutral print before the verdict), and the file became `faa198c2…`, all 18 pins reviewed final scripts.
- **Done**: after 13:08:47Z on 2026-11-26 the checker `a452db3d…` with those pins passed every publisher on every `main` (cascor `5e3d9801`, canopy `374c0fb9`, data `a0bb1558`, data-client `51e34f71`, cascor-client `7e1399d8`, cascor-worker `f9122a8a`, recurrence `8a5a062e`, juniper-ml `e2e463ea`): "18 of 18 pass", every repository exit 0.
  - Re-run by this record's session between 21:40:08Z and 21:40:38Z, with juniper-ml `main` at `557490fb`: "18 of 18 pass"; and again from the landed copy, `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash`, by this record's landing check.
- **The Overtoad's rulings of the ports** (session `3792e0cc`, and two to this record's session):
  - "Merge ports" (answered by 01:47:14Z): **"Approve all 7 (Recommended)"**: "I merge each of the 7 port PRs when it meets all three conditions, and also this arc's juniper-ml docs PRs (handoffs, and the plan v1.15.18 record that lands the sweep's scripts). I stop and ask about anything that falls outside those conditions." Not chosen: "Ports only", "Ask per PR" and "You merge".
    - The three conditions, from its question: CI green, no BLOCKER or MAJOR left open in the PR's independent review, and the checker passing the PR's fetched head with that port's reviewed install pin.
  - "Merge #207" (asked after 06:13:35Z, answered by 11:27:00Z): **"Yes, merge it (Recommended)"**: "I merge juniper-cascor-client#207 with util/safe_merge.py once its required checks are green, and record it with the ports." Not chosen: "Leave it for me" and "Close it".
  - At 11:26:35Z (that session's transcript), in the Overtoad's own words: "merge approval granted for this work arc".
  - To this record's session (`d769e173`), at 21:40:06Z and 21:40:15Z (its transcript): "merge approval granted" and "merge approval granted for this work arc".
- **Residuals, open** (fix pass 11's "What this cannot see", earlier passes' and the ports' reviews):
  - the publish action's container image is named by a registry tag that can be re-pushed, so the SHA pin does not bind the code that handles the token (M11-E);
  - the build job's steps before the build are unpinned, and can reach the files the build records by means no text rule sees; only pinning them, as the install scripts are, closes that (M11-C, R11-1, M12-B). This and the image tag (M11-E, above) are the Overtoad's to decide (§6, mid-wave sitting);
  - another workflow of a repository can name a publisher's concurrency group or cancel its run (availability only; M11-D), and two publishers' groups can coincide for refs a writer crafts (n12-b);
  - a terminal that wraps a line inside a value can show a row that begins like a PASS line within a FAIL message; the exit status and the last line, the summary, stay true (fix pass 11);
  - a link among a path's directories (`.github` or `workflows`) is followed, though git holds a link there; equality is all the pins prove; GitHub's server-side parser was not run; `timeout-minutes` values are not read (n12-f); and a repeated step id passes, though GitHub refuses the file (n12-c);
  - from round 3, carried by fix pass 3 and closed by no later pass: in recurrence's client and model install checks, which install runtime dependencies by name after the TestPyPI install (F3), a later install can pull another version of the target;
  - comments: since the checker compares parsed YAML, template comments outside `run:` scripts are guarded only by each repository's digest pins where they exist (cascor-client, data-client, cascor-worker and juniper-ml, normalized; juniper-data, raw and parsed). canopy and recurrence pin none (#844's M2, #241's F2), and an edit made alike in recurrence's three copies passes its suite;
  - wording, for a later pin round over all the ports together: the pinned `find_spec` comments say "installs and imports" where the check imports nothing (#238's N-1, #553's R-4), and the sub-package banner comments say the check runs the package (cascor's text);
  - labels that resolve only with this record and the landed checker: "R4-5" (`SW/dispositions.md` § "Round-4 review") and "SWEEP item 23" (`SW/sweep_items.md`) in the ports' tests and CHANGELOGs (#238's N-2), and canopy's test comments citing the checker's path (#844's N2);
  - juniper-data's spelled-out try counts ("five") are unpinned (#553's R-5), and juniper-ml `ci.yml`'s actionlint with shellcheck and pyflakes does not finish, on `main` too (#2673's review).
- **SWEEP items 28 and 29** (round 1's M5 and N6, deferred to a template change):
  - 28: the install check tests the version the tag names, and no publish job ties the version in `SHA256SUMS` to the release tag; juniper-ml's `Assert release tag matches built version` step is the model. Round 10 gave it a concrete path (R10-7): an extra job could leave a 0.14.1 artifact that "Re-run failed jobs" then publishes from a v0.14.0 run with no install check. Fix pass 9's N10-6 found a second, through an allow-listed job's called file and "Re-run all jobs".
    - The checker now refuses every extra job but juniper-data's `notify-consumers`, whose called file it pins by sha256, which closes both paths for the checker; the template's own tie of the version to the tag is still to make.
  - 29: the republish job's gate runs after the `pypi` approval, so the approver approves blind; a check job before the gate would close it.
- **The first Release since the one-artifact publish** is juniper-observability-v0.4.3 (another lane's: `…REMAINING-TASKS.md` § "Checked and changed, 2026-11-26"). Its GitHub Release was published at 02:04:23Z on 2026-11-26, before juniper-ml's port merged, so its run (45739959764) runs the unswept publisher, with no install job: no Release has yet run a swept one (v1.15.20: juniper-ci-tools-v0.10.0 did on 2026-11-29, below).
  - At 21:55:36Z its `Build and Validate` and `Publish to TestPyPI` had succeeded and `Publish to PyPI` waited at the `pypi` gate, the Overtoad's. TestPyPI serves the wheel `4817790d…` and the sdist `14c6c7db…`, and PyPI has no 0.4.3. The gate's day 30, its last day to approve or re-run, is 2026-12-26, and GitHub cancels the run on day 35, 2026-12-31.
  - Once the gate is approved, the workflow's own steps check the files against TestPyPI's sha256 before the PyPI upload and against PyPI's after it, and a session can re-read both indexes; no session holds that check (that document's §4, gap 16).
  - v1.15.20: the gate was approved at 21:33:47Z on 2026-11-27, and PyPI serves TestPyPI's two files (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-26 to 2026-11-29").
- **The first Release through a swept publisher** (v1.15.20) is juniper-ci-tools-v0.10.0, cut by the run_tests rollout on 2026-11-29 (Release published 01:55:33Z; the handoff of ml#2708, merged 2026-11-29 23:48:33Z). Its tag's commit, `7e485e9a`, is 11 commits past juniper-ml#2673's merge `e2e463ea`, which changed `publish-ci-tools.yml`, and the file is the same blob at the tag, so its run, 46213391196, ran the swept publisher.
  - Each job did what the template says: `Build and Validate` (01:55:37Z to 01:55:59Z; its steps include `Assert release tag matches built version` and `Record SHA256SUMS`), `Publish to TestPyPI`, `Verify the TestPyPI install` (01:56:30Z to 01:56:42Z, the first Release to run it) and `Publish to PyPI` (02:01:45Z to 02:02:03Z), after the `pypi` gate: `pcalnon`'s approval and the five-minute wait timer, whose end released the job (deployment `waiting` 01:56:44Z, `queued` 02:01:44Z).
  - Each upload job checked the files against SHA256SUMS before its upload and the index after it, and the PyPI job checked TestPyPI again first. `Republish the tested files (dispatch only)` was skipped, as on any release event: it runs only on a dispatch, and every run of the 18 publishers since 2026-11-24 belongs to this Release or to 0.4.3's, so nothing has exercised it yet.
  - Re-read by this record's session with `util/ad-hoc/2026-11-29_swept_release_sha256_check.py`, which lands with v1.15.20: the run's artifact `juniper-ci-tools-dist`, its SHA256SUMS, TestPyPI's files and PyPI's are the same two, the wheel `4608a2e5…` and the sdist `6f6a193a…`, none yanked. So gap 16's check is done.
    - Its version as review round 1 left it (it also judges the upload and install jobs' checking steps, the job names and the workflow's blob) read `RESULT: PASS` at 00:38:52Z on 2026-11-30 (run `20261130T003852Z`). Two drafts' runs of 2026-11-29 read PASS too; the first also listed the artifact's zip digest, `sha256:36c4ca22…`, among the image pulls.
      - The landed version, after review round 2's fixes (sha256 `1a4f0a67…`), read `RESULT: PASS` in review round 3's run `20261130T014042Z`, and its negative control `FAIL (4)` (`20261130T014103Z`), both under `tmp/s30dd287a/review3/scratch/liveroot/tmp/swept-release-check/`.
    - Its negative control, the same check of juniper-observability-v0.4.3 (whose run predates its publisher's port), fails on four counts: a tag before the port, a workflow at the tag other than the port's, and no install job, so no install step in one (its `Verify install from TestPyPI` ran inside `Publish to TestPyPI`, a job that can mint). Its files too are the same on both indexes.
    - The run_tests lane's own verifier, `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py` (ml#2693), had read the same equality on 2026-11-29 ("14 of 14", ml#2708's handoff).
  - Evidence for two of the Overtoad's open items (§6, mid-wave sitting):
    - provenance: the PyPI files carry `environment: pypi`, and the TestPyPI files `testpypi` (publisher `pcalnon/juniper-ml`, `publish-ci-tools.yml`); whether the trusted publishers require it still needs the Overtoad's PyPI login;
    - M11-E: both upload jobs pulled `ghcr.io/pypa/gh-action-pypi-publish:7245906f…` at `sha256:411241df…`, as 0.4.3's two upload jobs had on 2026-11-26 and 2026-11-27, and GHCR served that digest for the tag at 23:31:58Z on 2026-11-29 (this record's session's transcript) and 00:39:40Z on 2026-11-30 (`tmp/s30dd287a/evidence/ghcr_manifest_head.txt`).
      - No review record cites a digest, but one review's saved log holds it: the canopy port's review kept 0.4.3's TestPyPI job log (written 2026-11-26 04:33:43Z), whose pull, at line 223, reads `sha256:411241df…`. Archived on 2026-11-30 at `juniper-ml/tmp/worktree-archive-2026-11-30/moonlit-percolating-sun/tmp/ports/juniper-canopy/review/ml_obs_043_testpypi_job.log`.
      - By the Overtoad's ruling of 2026-11-30 (§6), that digest is this plan's record of the image, and the tag is accepted.
- **The entries `…REMAINING-TASKS.md` (ml#2619) lists as done or superseded** (its group E, R58 to R65, and §4's gaps 1 to 9, 11, 16 and 17), each re-read on 2026-11-26:
  - R58 and gap 1: "Symlinks" was answered "Rebuild as one signed commit (Recommended)" (`…recurrence-deploy-next.md`), and juniper-cascor#772 merged at 19:35:14Z on 2026-11-23 as `e9c86f83`, from the rebuilt head `31136d64`; fix pass 3 accounted for the difference (above).
  - R59: juniper-deploy#284 (20:55:09Z, `7e996845`) pins juniper-recurrence 0.8.1, on the Overtoad's "Move it now (Recommended)". 0.8.1's `requirements.lock` and `Dockerfile` equal 0.8.0's, so its image still holds observability 0.4.1 and service-core 0.7.1, and `--fail-on-stale` went from exit 1 to exit 0 (`…seven-worktrees-archived.md`).
  - R60: on the Overtoad's "Six finished worktrees, data worktree + 4 branches", session [9660dc] removed six worktrees, the never-opened juniper-data worktree and four merged branches of the cascor and canopy primaries, at 20:45:52Z, their `tmp/` moved first to `juniper-ml/tmp/worktree-archive-2026-11-23/` (946 MB).
    - That archive holds the files this plan cites in those worktrees, each in its worktree's `tmp/` there (R18's precondition): `humble-humming-flask`'s `tmp/review-763/` and `tmp/cascor-767/safe_merge_767.log`, `buzzing-growing-whale`'s `tmp/s2/parent_AGENTS_before_2026-11-14.md`, and the two copies `reports/2026-11-15_r-obs-sc-2-follow-ups-reviews/README.md` names. Three of the five are substituted (re-read 2026-11-26 23:31:39Z to 23:32:35Z):
      - the parent copy (`d8ab5749…`; the restored `90df2783…` is in `juniper-ml/tmp/2026-11-14-parent-agents-md-backup/`), `logical-percolating-sparkle`'s `tmp/lps/fixpass_r1.md` (`76bc0754…`; the verbatim `ad8d9091…` is in the repository as `five-prs-validation-fixpass-round-1.md`) and 44 of `tmp/review-763/`'s 89 files; `toasty-prancing-karp`'s `tmp/s1/guard_review_round1.md` keeps its pinned `37508e48…`, and the merge log holds no "Overtoad".
  - R61, R64 and gap 3: the rename's substitution had rewritten the parent `AGENTS.md` backups on disk. All nine are back at their recorded sha256 (`90df2783`, `f3f69b34` and `3009c3f4` by `util/ad-hoc/2026-11-23_restore_parent_agents_backups.py`, the six older by `…_older.py`), each rewritten copy kept beside it as `*.substituted-2026-11-20`. Re-read at 21:54:57Z; the live parent is `3009c3f4`.
  - R62: the rename census moved on. cascor#772 (19:35:14Z), harcot#28 (20:39:13Z), data#547 (20:39:16Z) and canopy#830 (21:05:44Z) merged on 2026-11-23, and ml#2606 on 2026-11-24 (05:06:27Z, `5a049144`); ml#2605 closed unmerged (2026-11-23 20:54:14Z).
  - R63 and gaps 2 and 9: the Overtoad put the juniper-ml primary back on `main` on 2026-11-24 (21:22:29Z; R23). Its reflog shows it on `pcalnon-patch-1-1` three times since (2026-11-25 19:28:27Z to 20:09:10Z and 20:21:13Z to 2026-11-26 01:16:14Z, and 10:40:08Z to 11:31:37Z), and at 21:54:57Z on 2026-11-26 it is on `main` at `557490fb`, whose observability is 0.4.3's code.
    - Since R21 (2026-11-24 22:30Z) `JuniperData` and `JuniperCanopy1` hold observability 0.4.2 and service-core 0.7.2, read in place at 21:55:36Z; R21's second pass, to 0.4.3, and R22's probe follow 0.4.3 on PyPI. `JuniperCascor1`'s editable installs still report 0.4.1 and 0.7.1 to pip.
      - v1.15.20: both done on 2026-11-29 (02:00Z and 02:01Z; R22 PASS in all three environments).
  - R65 and gap 11: no canopy E2E leg listened at 21:54:57Z on 2026-11-26, and no Juniper container existed at 22:49:02Z (`docker ps -a`), so the juniper-deploy stack's restart is a bring-up (R25); the four places that said restart are marked.
  - Gap 7, the three findings `…seven-worktrees-archived.md` sent here:
    - the rename's blind substitution also rewrote untracked and ignored files in every juniper-ml worktree that existed on 2026-11-20 to 2026-11-22 (files under `tmp/` holding "Overtoad": 59,976 in `giggly-foraging-sunbeam`, 1,869 in `agent-a54a0a279acc3a863`, 161 in `humble-humming-flask` and 24 in `sparkling-percolating-meadow`). So `tmp/` evidence older than 2026-11-20, the 2026-11-23 archive's included, reads as possibly substituted; `gh`, git and the transcripts are intact.
    - sentry-sdk 3.0.0 (PyPI 2026-11-23 09:30Z) removed `send_default_pii`, so `configure_sentry` with a DSN raises `TypeError` on a fresh install of observability 0.4.2, whose `sentry` extra floors `sentry-sdk[fastapi]>=2.35.0` with no cap. ml#2608 capped it `<3` on `main`, never released (2026-11-23 20:50:42Z, `b2aa9026`), and 0.4.3, the 3.x port (ml#2647), takes both majors (`>=2.35.0,<4`), at its `pypi` gate.
      - v1.15.20: 0.4.3 has been on PyPI since 2026-11-27, and R15's floor PRs merged on 2026-11-29, juniper-data#554 (20:56:16Z) and juniper-canopy#848 (20:56:30Z): both `main` locks pin 0.4.3 beside sentry-sdk 3.0.1. cascor's port follows 0.4.4; until it lands, cascor's two locks pin sentry-sdk 3.0.0 beside observability 0.4.2 (read 2026-11-29), so no cascor release and no image built from cascor's `main` should precede it (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-29").
    - juniper-ml registered 447 worktrees after that cleanup, and 478 at 22:44:33Z on 2026-11-26; no task holds them (`…REMAINING-TASKS.md`'s gap 17).
  - Gap 4 is R17's (`tmp/retry-after-guard-ssq1mano` is still there; v1.15.20: moved on 2026-11-30 into `juniper-ml/tmp/worktree-archive-2026-11-30/juniper-ml-tmp/`, §6); gap 5 was resolved on 2026-11-24 (0.4.3 is the sentry-sdk 3.x release, and R-OBS-SC-3 moves to 0.4.4; the passages that said otherwise are marked); gap 6 is R57, done; gap 8's overlap ended when ml#2606 merged; and gap 16 is under the first Release, above.
    - The answer that moved R-OBS-SC-3 to 0.4.4 also ruled R15: the consumers port to sentry-sdk 3.x once 0.4.3 is on PyPI. On 2026-11-26 the Overtoad ruled that cascor's port waits for profiling arguments in a later observability release; SemVer counts them a minor while R-OBS-SC-3 is ruled 0.4.4, so that release's number is the Overtoad's (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-26").
    - v1.15.20: ruled 2026-11-29 (asked 2026-11-26 23:15:03Z, answered 2026-11-29 01:59:11Z), "0.4.4 now; R-OBS-SC-3 to 0.4.5 (Recommended)": a small patch adds `profile_session_sample_rate` and `profile_lifecycle` to `configure_sentry`, off by default and on both SDK majors, and cascor's R15 port follows it (`…REMAINING-TASKS.md` § "Checked and changed, 2026-11-26 to 2026-11-29").
  - The unattributed write under `/tmp` that session `ffffd3` left as evidence (`/tmp/vFI4WZy/`, created 2026-11-24 00:28:39Z: two byte-identical copies of juniper-ml's `.gitignore`, named `4.1.1` and `5.1.1`; `SW/plan_v1_15_18_inputs.md`) was gone at 22:51:36Z on 2026-11-26, with no reboot since 2026-11-17. Who wrote it and who removed it are unknown.
- **Fix pass 12, 2026-11-29** (v1.15.19; this record's session, `d769e173`): v1.15.18's landing, juniper-ml#2685, opened two CodeQL alerts on `main` in files it landed byte for byte. The PR's own analyses raised both before the merge (#1144 at 00:03:10Z, #1145 at 00:03:26Z) and then read 0, so no check reported them when it merged.
  - #1145 (`py/uninitialized-local-variable`, an error), in the checker's `read_regular()` at line 793: `raw` was bound only inside `if kind == "a regular file":`. A false positive: the one path that skips that block is refused by the kind test after it, before `raw` is read, and CodeQL does not tie the two tests together.
  - #1144 (`py/unused-local-variable`, a note), in the round-2 probes' `suite()` (`util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py`, line 491): the value `text = saved.setdefault(...)` bound was never read. A later `for rel, text in saved.items()` reads the name, through its own binding.
  - Why they went unreported. The CodeQL prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) predicted 0: it has no rule for a name read before it is bound, and its unused-local rule judges names where CodeQL judges each binding.
    - And the PR's own analyses went quiet: of the 14 analyses of its merge ref, one per pushed head (13 batches and one BEHIND refresh), seven of the first eight reported 1 or 2 results and the last six 0, so no review thread was posted. `main`'s analysis of `26915cbb` then went from 326 results to 328. Why the last six read 0 is not established.
  - The Overtoad's choice (2026-11-29 01:57:01Z, this record's session): "let's go with option 1", that is, fix both in one PR, proved to change no behavior, with the pins moved and this note. The other options were to leave both open and record them, or to dismiss them on GitHub, which the session advised against (restructure, never suppress).
    - Option 1 also said it needed the Overtoad's ruling on whether a one-line, behavior-neutral change counts as the "new pass" that needs a review round, and that reply did not give it. Asked again with the merge approval, the Overtoad ruled (2026-11-29 10:40:30Z, this record's session): **"No round needed (Recommended)"**, fix pass 12 being treated as fix pass 11 was, the proof and the two reviews enough; and **"Yes, merge when green (Recommended)"**.
  - The fixes: the checker binds `raw = b""` before its first test (`a452db3d…` → `859a20c7…`, 1929 lines), and the probes keep the call and drop the binding (`bc697f2b…` → `9f7e4add…`). Each file's header gains a `Changed:` line naming the bytes `26915cbb` landed; besides the two statements, only docstrings, a comment and line numbers moved.
    - `SW/dispositions.md`'s FINAL note (§ "Fix pass 11") says "Any later change to it is a new pass", so the checker's change is fix pass 12. Like fix pass 11 it answers no BLOCKER or MAJOR, and by the Overtoad's ruling (above) no round follows it, as none followed fix pass 11; one independent agent read it, and a second its corrections (the Validation record's v1.15.19 entry).
    - `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash` now accepts only `859a20c7…`, and with it passed juniper-cascor-client#207's head (`1 of 1 pass`); `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash` names it in its header.
  - The proof, `util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py` (it lands with v1.15.19): against `26915cbb`, each file's statement diff is exactly the expected one, and `read_regular()` of both versions answers 13 of 13 cases alike.
    - The cases: regular files under, at and over the bound; an empty file; a symlink to a regular file and a dangling one; a directory; a FIFO; a socket; a character device; a missing path; a file with no permissions; and an `fstat` that reports a FIFO where `lstat` found a regular file.
    - It is not vacuous: of nine copies run through it, the unchanged control passed and eight mutants failed. The session's five: the bound tested with `>=`; `raw` reset after the read; the probes' call made an assignment; a message changed elsewhere; `raw` bound to another value, a change of no behavior that the statement diff refuses all the same.
    - The review's three, each of which the check's first version passed: another statement of `suite()`'s loop made the bare call (which leaves `suite()` reading an unbound name), the checker's first docstring line changed (it is `--help`'s description), and a coding cookie added to the probes. So the version that lands names the exact statement pair, flags a changed first docstring line and parses bytes.
    - After each run it removes the run's FIFO, socket and dangling symlink and makes its unreadable file 0600 again, so a run directory holds regular files, one empty directory and one symlink to a regular file. The earlier runs were cleaned the same way: 72 special files in the first 24 (a FIFO, a socket and a mode-000 file each), and 68 dangling symlinks in 71.
    - The done-check, run with each checker at 02:07Z on 2026-11-29 (juniper-ml `main` `8c65939b`), printed "18 of 18 pass" both times, each line equal but the clock's and the checker's.
  - The next change to the checker, SWEEP items 28 and 29's among them, is fix pass 13. It also takes round 1's n1 (`reports/2026-11-29_fix-pass-12-review/`): `read_regular()`'s new docstring says the one path that skips the read is refused, where two paths skip it.
- **What remains**:
  - SWEEP items 28 and 29: each a change to the template through cascor and then every port, and each also a change to the checker (it fixes the build window and the chain's five jobs), which its FINAL note makes a new pass (`SW/dispositions.md` § "Fix pass 11"); and the residuals' wording, for a later pin round: the template's comments and the pins file, as each port's review moved its pins, not the checker. No session holds them.
    - v1.15.20: fix pass 13 also pins each publisher's pre-build `run:` scripts beside the install pins (M11-C, the Overtoad's ruling of 2026-11-30; §6). No session holds it.
  - once the Overtoad approves juniper-observability 0.4.3's `pypi` gate (by 2026-12-26), a re-read that PyPI serves TestPyPI's files (gap 16, above); and the same check of the first Release through a swept publisher, whose install job and republish gate no Release has run. No session holds either;
    - v1.15.19: juniper-observability 0.4.3 has been on PyPI since 2026-11-27T21:34:02Z, and PyPI serves TestPyPI's files (wheel `4817790d…`, sdist `14c6c7db…`; ml#2695's `…REMAINING-TASKS.md`), so the 0.4.3 re-read filed under gap 16 is done; gap 16 itself, which `…REMAINING-TASKS.md` §4 states as the check of the first Release through a swept publisher, is not (that file records the 0.4.3 equality under R14).
    - v1.15.20: and gap 16 itself is done: juniper-ci-tools-v0.10.0 (2026-11-29) ran a swept publisher, its install job included, and PyPI serves TestPyPI's files, the build's SHA256SUMS (the first Release through a swept publisher, above). Nothing has run the republish job yet, which only a dispatch runs.
  - with the Overtoad: the items in §6's mid-wave sitting ("Left with the Overtoad by the template sweep" and the earlier trusted-publisher check);
    - v1.15.20: M11-C, M11-E, R41, R16 and R17 were ruled on 2026-11-30 (§6); R18's retention, the 2026-11-26 archive's and the trusted-publisher check stay open;
  - the arc's two worktrees: `ethereal-munching-peacock` and `moonlit-percolating-sun` may go only once all of their `tmp/` is archived (R41), which is not done.
    - v1.15.20: all of both worktrees' `tmp/`, the parts listed below as not archived included, moved on 2026-11-30 into `juniper-ml/tmp/worktree-archive-2026-11-30/`, by the Overtoad's ruling (§6). Each path this plan cites under one of the six worktrees' `tmp/` is now under that worktree's name in the archive, at `juniper-ml/tmp/worktree-archive-2026-11-30/NAME/tmp` followed by the same path, and R17's directory at `…/juniper-ml-tmp/retry-after-guard-ssq1mano/`.
    - Archived: `SW/` (the record, the briefs, rounds 6 to 12's reports, the seven ports' reviews and the executor reports) and, in `juniper-ml/tmp/worktree-archive-2026-11-26/`, each of the ten fix-pass directories' top-level files and `evidence/` (`ethereal-munching-peacock/tmp/sweep/cascor-r3`, `cascor-r4` and `checker-r5` to `checker-r12`).
    - Not archived, in `ethereal-munching-peacock`: the review rounds' own directories (`tmp/r2review` to `tmp/r12review` and the two lenses', rounds 1, 2, 4 and 5's reports among them), `tmp/sweep/land/` (#777's landing evidence), `tmp/sweep/cascor`, `cascor-r2` and `cascor-r3-prep`, `tmp/arc/`, and the trees inside the fix-pass directories;
      - and `tmp/ports/` (#777's "3 of 18 pass" log, `verify_all_mains_v2.after777.log`, among its done-check runs), `tmp/audit-handoff-r1/`, `tmp/audit-handoff-r2/`, `tmp/factcheck-2610/`, `tmp/r3val_tree.txt` and the record's 37 `REVIEW_DISPOSITIONS.before-*.md` backups.
    - Not archived, in `moonlit-percolating-sun`: all of `tmp/` but what `SW/` copies (its clones, scratch, status notes, merge logs and done-check outputs).

**R-DC-PATCH's branch.** P12's W1.4 merged to data-client `main` on 2026-10-05 (data-client#222, a breaking contract change). So `main` cuts 0.6.0, past canopy's `<0.6.0` cap (`EX/round7-laneA-reprobe.md`, drift); recurrence's is `<0.7.0` since recurrence#196.

- Carrying the fix in 0.6.0 instead would give the trio no route until the P12 chain, and would hand cascor's locks W1.4's contract, so it was not offered (`EX/round8-laneB2-schedule.md` R8B2-10).
- W1.4 edits `contract.py`, not `client.py`'s error text, so a 0.6.0 cut from `main` without the forward-port would ship the unfixed text again (`EX/round8-laneB2-schedule.md` R8B2-05).
- That happened. v0.6.0 was cut from `main` on 2026-10-10 (data-client#232, `76dd77f7`) without the fix: `client.py` L349–351 are unchanged since `v0.5.0`. Its PyPI publish waits at the gate (run 38080188757).
- Once served, 0.6.0 reaches recurrence (`<0.7.0`), cascor's wheel (`>=0.3.0`, no ceiling) and `juniper-ml[clients]` (`>=0.5.0`, no ceiling), but not canopy. R-DC-PATCH's 0.5.1 branch is unchanged; the forward-port targets a 0.6.x patch.
- **Re-probed 2026-10-25**: PyPI serves 0.6.0 since 2026-10-17 and has no 0.5.1 or 0.6.1, and canopy 0.9.0 admits 0.6 too (`<0.7.0`). So R-DC-PATCH-6 is the route for every unpinned consumer, and R-DC-PATCH reaches only installs held below 0.6.

**The data versions.** Release `v0.17.1` was cut at 20:37:25Z on 2026-10-10 from data#479 (`381e660b`), "release: juniper-data v0.17.1 (proposal)". Its `[0.17.1]` holds only the floors `observability>=0.4.1` and `service-core>=0.7.1,<0.8.0` and data#478's lock.

- Its GHCR image is published (run 38084468086), the first data image that locks observability 0.4.1 and service-core 0.7.1; juniper-deploy still pins 0.17.0. Its PyPI publish waits at the gate (run 38084468369), and its release notes merged as ml#2215 (20:48:25Z).
- So R-DATA-2 is 0.17.2, unless the Overtoad withdraws 0.17.1. Rejecting its PyPI publish withdraws neither the Release nor the image: withdrawing 0.17.1 means deleting its Release, tag and GHCR image as well, and a re-cut 0.17.1 image would differ from one already public; 0.17.2 avoids both. That choice is time-bound while the gate waits (§6, mid-wave sitting; `EX/round14-laneA-reprobe.md` R14A-06).
- **Re-probed 2026-10-25**: the Overtoad approved the gate. PyPI serves 0.17.1 from 2026-10-23T23:49Z (run 38084468369), and juniper-deploy pins it since deploy#258. So R-DATA-2 is 0.17.2, which PyPI does not have yet.
- R-DATA-2 would also carry P12's W5.7 (data#486, merged 2026-10-19, in `[Unreleased]`). W5.7 changes a default: a multi-symbol request that loses a named symbol gets 422 instead of a silently partial dataset. Whether a 0.17.x patch may carry that is the Overtoad's call (`…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`, Progress 2026-10-19).
- **Ruled 2026-11-03** (v1.15.11): R-DATA-2 is juniper-data **0.18.0**, not 0.17.2: a minor, because W5.7 changes a default. It is cut once its gates clear (P3-03, P3-09).
  - Recurrence's two bench extras cap juniper-data at `<0.18.0` (recurrence#195): `[bench]` and `[bench-equities]` in `juniper-recurrence/pyproject.toml`, L118–119 and L127–128 on recurrence `main` at `e9d0026e` (2026-11-04). Both are widened before the Release, and floors rise after it (the rules above).
  - No other consumer caps juniper-data: canopy's `pyproject.toml` does not require it (its `juniper-data` extra holds only the data client), and cascor's `juniper-data>=0.4.0` and juniper-ml's `juniper-data[api]>=0.17.1` have no ceiling (`main`, 2026-11-04).

**R-CASCOR, at the final census (2026-10-10T21:30Z).** cascor#712 merged at 20:41:00Z, "chore(release): juniper-cascor v0.12.0 -- version bump + CHANGELOG move" (`41ea53e5`). Release v0.12.0 was cut from it at 20:51:38Z, its notes merged as ml#2216 (21:00:57Z), and its PyPI publish waits at the gate (run 38085392643); PyPI served 0.11.0.

- Its GHCR image is published (run 38085392650, 20:56Z), the second image on the new locks: it installs `requirements-cpu.lock`, which pins observability 0.4.1, service-core 0.7.1 and data-client 0.5.0. juniper-deploy still pins cascor 0.11.0 (`EX/round14-laneA-reprobe.md` R14A-01).
- Its `[0.12.0] - 2026-10-10` section names no F-S10 relay fix and no cascor#690, and its notes say the runtime pin moved `juniper-data-client` 0.4.2 → 0.5.0.
- So R-CASCOR is being cut ahead of its gates (P3-05's validation of cascor#690, P3-08) and without a cascor F-S10 fix. Whether a fix-forward is owed for it is the Overtoad's (mid-wave sitting).
- **Re-probed 2026-10-25**: the Overtoad approved the gate. PyPI serves 0.12.0 from 18:13:28Z (run 38085392643 green), and juniper-deploy pins it since deploy#258 (2026-10-23). The fix-forward question stands.
- **juniper-cascor 0.13.0 is cut (2026-10-28; v1.15.6).** Its proposal, cascor#733, merged as `61a67c53`, and Release `v0.13.0` was published from it at 00:25:28Z (archive ml#2379). Its image is on GHCR (run 40608671351; tags `0.13.0` and `0.13`) and its wheel on TestPyPI. Its PyPI leg waits at the Overtoad's `pypi` gate: run 40608671287, created 00:25:29Z.
  - The working deadline is 2026-11-27 00:25Z: GitHub's Actions limits page caps an environment-approval wait at 30 days, and a run can be re-run only within 30 days of it. Its 35-day run limit, 2026-12-02 00:25Z, is the outer bound.
  - It carries cascor#731, the final evaluation's `accuracy` (XC-P12 action 4). Like 0.12.0, it names no cascor F-S10 fix: its notes list none, and `src/api/secrets.py` is unchanged from `v0.12.0`. Its locks pin data-client 0.6.0, which carries F-S10 too. The fix-forward question stands.
  - **Published 2026-10-28** (v1.15.7): the Overtoad approved the gate (its `pypi` deployment left `waiting` at 11:39:02Z), and `Publish to PyPI` ran 11:42:56Z–11:43:30Z (run 40608671287 green). PyPI serves the wheel from 11:43:24Z, with TestPyPI's `requires_dist`. juniper-deploy still pins cascor 0.12.0 (`docker-compose.yml`; no deploy PR open).
  - `util/ad-hoc/2026-10-28_verify_cascor_0_13_0_published_wheel.py` parses the PyPI wheel without installing it: the wheel defines `compute_classification_accuracy`, `_compute_final_eval_metrics` (the final evaluation) calls it, and the 0.12.0 control fails. PyPI's files are a second `python -m build` (`publish.yml` builds in both jobs), so their sha256 differ from TestPyPI's, as 0.12.0's do.
  - **2026-10-29** (v1.15.8): the cascor primary was fast-forwarded `5b7d10dc` → `e8e8bf4d` (cascor `main`, 8 commits past cascor#731's `752a797f`) at 20:48:58Z, so `util/experiment_stack.bash`'s default `src/` serves cascor#731 for the canonical checkout. A fresh `juniper-ml[servers]==0.11.3` install resolves 0.13.0 too (floor `>=0.12.0`, uncapped; a pip dry-run). juniper-deploy still pins 0.12.0.
    - The pull landed while a stack on `:8202` runs from that `src/`, and its actor is unrecorded. O13 governs a pull of the trio's primaries (§4 Wave 1), so whether it was intended is the Overtoad's to say.
    - **2026-10-30** (v1.15.9): the Overtoad had answered "i don't think the PR was mine" (2026-10-29), so the pull's actor is still unknown, and had the trio stopped (2026-10-30 08:25:52Z; §4 Wave 1). The primary moved again at 18:18:33Z, `e8e8bf4d` → `d042de23` (cascor `main`: cascor#735 and #736, whose changes under `src/` are all in `src/tests/`); that pull's actor is unrecorded too.
    - **Ruled 2026-11-03** (v1.15.11): both unattributed pulls stand, and O13 now sets the rule for any further pull: guarded session pulls (XC-P12).
  - **2026-10-30** (v1.15.9): juniper-deploy pins 0.13.0 (deploy#266, `3070bd7e`, 08:41:07Z; `docker-compose.yml:233` and `:427`, helm `values.yaml:120`), on the Overtoad's ruling of 2026-10-29 that 0.13.0 counts for R-CASCOR's pin route though it carries no cascor F-S10 fix. The fix-forward question stands.
    - GHCR's index for `0.13.0` is `sha256:721417527c4f…`, both architectures labeled revision `61a67c53`; `scripts/verify_published_images.py --fail-on-stale` passes, and its control on the old pins fails. A run filled `test_accuracy` (0.575, run `20261030T084056Z-0ac7`; XC-P12 action 4).
    - The unversioned parent `Juniper/AGENTS.md` said juniper-deploy pins the 0.12.0 image until 2026-11-01, when it was edited with the Overtoad's approval (v1.15.10).
- **2026-11-09** (v1.15.15): cascor#748 moved both image locks to observability 0.4.2 and service-core 0.7.2, which meets the row's "cascor's two image locks" gate for R-OBS-SC-2; a data-client fix accepted at A1 would move them again. 0.12.0 and 0.13.0 shipped on 0.4.1 and 0.7.1, so R-OBS-SC-2 needs a later cascor release to reach a cascor image; R-CASCOR's other gates stand.
- **2026-11-15** (v1.15.16): that release is juniper-cascor 0.14.0, cut on ruling 5 of 2026-11-13 (§4 Wave 1, Cascor; §5, the note on R-OBS-SC-2's follow-ups). Its wheel is on PyPI since 05:24Z (ruling 1 of 2026-11-15), and juniper-deploy pins it since deploy#278 (05:48:57Z). Like 0.12.0 and 0.13.0 it was cut ahead of P3-05 and P3-08, so R-CASCOR's other gates stand, and the fix-forward question with them.

**The P12 chain, at the final census (2026-10-10T21:30Z).** W1.13 runs data-client 0.6.0, recurrence-model 0.4.0, recurrence 0.6.0 and canopy 0.9.0, in that order (`…w1-13-owner-next.md`).

- recurrence-model 0.4.0 (W1.3's `target`, `auto` by R8's alternative, and the W1.4 mirror) and data-client 0.6.0 are cut and wait at the `pypi` gate; recurrence 0.6.0 and canopy 0.9.0 are next, and canopy#740 proposed canopy 0.9.0 (open; nothing merged).
- Recurrence's caps are raised: data-client `<0.7.0` (recurrence#196) and model `<0.5.0` (recurrence#198). Canopy's data-client cap (`<0.6.0`) and juniper-ml's `[recurrence]` caps (model `<0.4.0`, recurrence `<0.6.0`, client `<0.4.0`) are not.
- There is no forward-port yet: 0.6.0 carries F-S10 (above), and R-DC-PATCH-6 is the route for consumers on 0.6.x.

**The P12 chain, at 2026-10-25 (v1.15.0).** Done. PyPI served model 0.4.0 first (2026-10-13), then data-client 0.6.0 (10-17 05:16Z), then recurrence 0.6.0 and canopy 0.9.0 (10-17 22:08Z). The data-client, model and recurrence wheels were each read on publication against a control that fails (`…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`, W1.13's status row).

- canopy 0.9.0 was also R-CANOPY-A: its `[0.9.0]` section names F-CANOPY-059, #678, #683, #685 and #702. It was cut before R-OBS-SC-2 existed, so ahead of that row's lock-PR gate; whether P3-06, the O3 wording and A4 were met is not re-probed. Its lock pins observability 0.4.1 (canopy#739), so R-OBS-SC-2 reaches a canopy image only from a later release (canopy#806; v1.15.15). That release is canopy 0.10.0, cut and published 2026-11-15 (v1.15.16).
- recurrence 0.6.0 shipped without the Overtoad's floors ruling of 2026-10-10, and 0.6.1 carries it (2026-10-18). P12's W5 items followed in model 0.5.0 and 0.6.0 and recurrence 0.7.0 and 0.8.0 (2026-10-19, 10-20).
- R-ML-a and R-ML-b shipped together as juniper-ml 0.11.0 (2026-10-21). Its `[recurrence]` ceilings rose on `main` the day after the cuts (ml#2232, 2026-10-18), and until 0.11.0 `juniper-ml[recurrence]` resolved recurrence 0.5.x. R-ML-TOOLS followed as 0.11.1 (2026-10-25), and R-ML-SERVERS as 0.11.2 (2026-10-26).
- R-ML-SERVERS shipped in 0.11.2 under the Overtoad's ruling of 2026-10-25 (`detect.py` proposed 0.12.0), with ml#2062's fix (ml#2333) left out. PyPI's 0.11.2 metadata carries both floors under `extra == "servers"`, and the published `[servers]` and `[all]` resolve against real PyPI in 61 and 95 packages besides juniper-ml itself (2026-10-26). 0.11.2's `[servers]` still installs no Juniper client (ml#2062); its fix, ml#2333, merged on 2026-10-26 (`da5e8de3`) and ships in 0.11.3.
  - 0.11.3 is published. Release v0.11.3 was cut at 10:20:47Z (tag at `a771a5b8`; archive ml#2350; v1.15.3), and the Overtoad approved the `pypi` gate of publish run 40306687867: PyPI serves its wheel from 17:48:05Z, with the sha256 TestPyPI took (2026-10-26; v1.15.4). Its records are session "draft PRs"'s.
  - 0.11.3's `[servers]` requests `juniper-canopy[juniper-cascor,juniper-data]>=0.9.0`, `juniper-cascor[api,juniper-data]>=0.12.0` and `juniper-data[api]>=0.17.1` (PyPI's metadata). So it installs both clients (ml#2062), and data 0.17.1's `[api]` floors on the shared patches apply to it too.
- juniper-recurrence-client 0.3.1 is published: Release `juniper-recurrence-client-v0.3.1` at 2026-10-26 23:10:24Z (tag at `717f2a80`; proposal recurrence#227, archive ml#2367), and the Overtoad approved the `pypi` gate of publish run 40417898021. PyPI serves its wheel from 2026-10-27 10:20:18Z, with the sha256 TestPyPI took (v1.15.5).
  - Its `crossval` no longer sends `embargo: 0`, so recurrence 0.8.0's look-back default (W5.2) applies. `util/ad-hoc/2026-10-27_verify_recurrence_client_0_3_1_published_wheel.py` passes on the wheel from PyPI, and its 0.3.0 control fails.
- juniper-ml 0.11.4 is published (R-ML-RECURRENCE-FLOOR). Release v0.11.4 was cut at 2026-11-06 14:03:58Z (tag at `957f0e94`; proposal ml#2482, archive ml#2497), and the Overtoad approved the `pypi` gate of publish run 42230617125: PyPI serves its wheel from 2026-11-07 22:59:23Z, with the sha256 TestPyPI took (v1.15.14).
  - Its `requires_dist` carries `juniper-recurrence<0.9.0,>=0.8.1; extra == "recurrence"`, and the wheel's own `METADATA` lists the same 17 requirements. `util/ad-hoc/2026-11-07_verify_juniper_ml_0_11_4_published.py` (ml#2510) passes on the files PyPI serves, and its 0.11.3 control fails on the floor.
  - The published `[recurrence]` and `[all]` resolve against real PyPI on Python 3.12, 3.13 and 3.14 in 33 and 96 packages, juniper-ml included: the pre-flight's 32 and 95 plus juniper-ml itself, with recurrence 0.8.1 and model-core 0.3.2 (2026-11-07).
- **Corrected in v1.15.3: how `[servers]` got the shared security patches.** canopy 0.9.0, the only canopy at or above `[servers]`'s floor, floors `juniper-observability>=0.4.1` and `juniper-service-core>=0.7.1,<0.8.0` with no extra marker, and `[servers]` has required it since 0.11.0. So `[servers]` and `[all]` have carried both patches since 0.11.0; cascor 0.12.0, whose floors are also unconditional, added a second path in 0.11.2.
  - v1.15.0 to v1.15.2 listed `[all]` in R-ML-TOOLS's audience, and described R-ML-SERVERS by the shared patches its floors carry. An `[all]` install could not hold the unpatched pair from 0.11.0 on, so R-ML-TOOLS (0.11.1) reached only `[tools]` installs without `[servers]`.
  - R-ML-SERVERS's security content is cascor 0.12.0's own fixes: cascor#659 (`APIKeyAuth` checks every key), #689 (a non-ASCII key is a 401, not a 500 that hands Sentry the key) and #710 (`FailedAuthThrottle`'s table stays bounded), all merged after cascor 0.11.0. data 0.17.1 floors the patches only under `[api]`, which 0.11.2's `[servers]` does not request.
  - 0.11.2's notes repeated the error. The Priority line of `notes/releases/RELEASE_NOTES_v0.11.2.md` read "`[tools]` and `[all]` already floor both patches, since 0.11.1", which under-warned any `[servers]` install that also has `[tools]` (`[all]` included) still on cascor 0.11.0, until ml#2362 corrected it (2026-10-26; below).
  - juniper-ml's `CHANGELOG.md` `[0.11.2]` (lines 223–224 on `main`, 2026-10-26) says they "arrive through cascor 0.12.0". An erratum to it, the notes and the Release v0.11.2 body is the Overtoad's call. **Made on 2026-10-26** by session "draft PRs" under the Overtoad's ruling: ml#2362 (`682e72fb`; the v0.11.2 notes, with a v0.11.3 clarification), ml#2363 (`40815bb4`; `CHANGELOG.md`) and both Release bodies, v0.11.2 and v0.11.3 (v1.15.5).
  - Source: session "draft PRs", which relayed the correction on 2026-10-26. Re-probed here against PyPI's `requires_dist` (juniper-canopy 0.9.0; juniper-ml 0.11.0 to 0.11.2; juniper-cascor 0.11.0 and 0.12.0; juniper-data 0.17.0 and 0.17.1) and juniper-cascor's `CHANGELOG.md` at `v0.12.0`.
- There is still no forward-port: PyPI has no data-client 0.6.1.

**Recommended order.** R-OBS-SC and R-DATA were cut on 2026-10-08 ahead of this order's gates; the order now runs (Overtoad ruling 2026-10-10):

1. R-OBS-SC-2, once P3-07 validates (**shipped 2026-11-09**; v1.15.15); and R-DC-PATCH, from its `v0.5.0` maintenance branch, as soon as its fix validates, with R-DC-PATCH-6 (0.6.1, numbered at A9 on 2026-11-03) from `main` as soon as the forward-port validates.
2. The second lock round. It picks up R-DC-PATCH only if it is on PyPI before its PRs open; otherwise another lock PR follows (§4 Wave 1). **Merged 2026-11-09**, before any data-client fix; if A1 accepts one, another lock PR follows its release (R-DC-PATCH-6, for locks on 0.6.x).
3. R-DATA-2, R-CANOPY-A and R-CASCOR, each as soon as it is ready. R-CANOPY-A shipped as canopy 0.9.0 (2026-10-17), so R-OBS-SC-2 needs a later canopy release too (§4 Wave 1, Canopy; v1.15.15). The later canopy release and a cascor release on the new locks are cut and published (canopy 0.10.0 and cascor 0.14.0, 2026-11-15); R-CASCOR's own gates stand (v1.15.16).
4. R-ML-a: shipped as juniper-ml 0.11.0 (2026-10-21), with R-ML-b.
5. The P12 chain: done (2026-10-17), and carried on through recurrence 0.8.0 (2026-10-20).
6. R-ML-b: shipped with R-ML-a. R-ML-TOOLS followed as 0.11.1 (2026-10-25), and R-ML-TOOLS-2 as 0.11.5 (2026-11-14; v1.15.16).
7. R-ML-SERVERS: shipped as juniper-ml **0.11.2** (2026-10-26; v1.15.2), its floors from ml#2326 and its version by the Overtoad's ruling of 2026-10-25 (`detect.py` proposed 0.12.0).

**Outside this order**, each cut when its "Ready when" holds:

- F-S10's vehicle (a), if the Overtoad chooses it. It needs only its validated fix, cut from the tag, so it waits on none of the steps above.
- R-CASCOR-2 (Wave 4) and R-CASCOR-MODEL. Neither gates a step above.

A consumer **image** cut before its lock PR ships the leak again, and needs a second cut later. The Overtoad may accept that for canopy's P0 (§6 A5, P4 D-4). Canopy's second cut is 0.10.0 (2026-11-15; v1.15.16).

**DC-0.6 (Overtoad, §6 A9).** Two arcs claimed data-client 0.6.0:

- P5's spec, `…PARTITION-PROVENANCE-SPEC.md` §11 (W5 is 0.6.0; W11 follows as 0.6.1);
- P12's W1.4/W1.13.

P12 shipped it: W1.13 cut 0.6.0 on 2026-10-10, and recurrence#196 set recurrence's cap width at `<0.7.0`. Left for A9: canopy's cap width, the number P5's W5 takes, and R-DC-PATCH-6's number, which P5's W11 claim on 0.6.1 can collide with (`EX/round14-laneB-attack.md` R14B-14). The §9 edge into P5 W10 depends on that width (`EX/round1-laneA2-residue-P4-P5-P11-P12.md` A2-02).

**Canopy's width is settled** (v1.15.0): canopy 0.9.0's `juniper-data` extra admits `juniper-data-client>=0.5.0,<0.7.0`, and recurrence 0.8.0 requires `>=0.6.0,<0.7.0` (PyPI metadata, 2026-10-25). Left for A9: the number P5's W5 takes, and R-DC-PATCH-6's.

**Ruled 2026-11-03** (v1.15.11). R-DC-PATCH-6 is juniper-data-client **0.6.1**. P5's W5 is **0.7.0**, and before its Release it widens the two data-client caps, both `<0.7.0`: canopy's `juniper-data` extra (`>=0.5.0,<0.7.0`, canopy `main` at `af650373`) and recurrence's dependency (`>=0.6.0,<0.7.0`, `juniper-recurrence/pyproject.toml` on recurrence `main` at `e9d0026e`; both 2026-11-04). cascor's and juniper-ml's requirements have no ceiling. P5's W11 is **0.7.1**. A9 has no open item left from DC-0.6, and `…PARTITION-PROVENANCE-SPEC.md` §11 carries the new numbers (its v0.2.1). **Ruled 2026-11-06**: both caps widen to `<0.8.0`, admitting 0.7.0 and 0.7.1 (that spec's v0.2.2).

---

## 6. The Overtoad packet

IDs are local to their path, so each carries a path prefix. Every row's options, recommendation and source are in the named extraction report's §2, except A10's limbs, whose options are in its row and the note below the table.

### Group A — first sitting (§4 Wave 0 gives the order: the gating rulings, then the host steps, then the rest)

| # | Decision or action | Unblocks | Report |
| --- | --- | --- | --- |
| A1 | **P12**: ratify or revert R6, P6 OD-2 and canopy#685 call (a), whose kept 4xx detail passes cascor's 409 text. **F-S10**: which fixes to accept, and which release carries them: vehicle (b) waits for W1.13 (§5); under either, host recurrence legs take a validated port of W1.14 or run unfixed (§4 Wave 1); if the source fix is accepted, R-DC-PATCH's branch (§5). When to do W0.1's service-core swap | XC-P12; S0.11; §5 F-S10 rows; P6-07..11 | `EX/extraction-P12-equities.md`, `…p1-wave1-in-flight.md` |
| A2 | **P1**: O-10 (stop the T0 timer); N-1 (ml#2134's `--backup-id` default, ratify or revert); N-2 (the Tier-2 scheduler); O-2 (A0 recovery path); O-7 (P0.5b's fate) and O-8 (the D-1 flag's home), whose recommendations ml#2199 implements with no ruling recorded; O-12 (`.env` mode, path); Phase D's O-1 (old `.env` key), O-13, O-14. Sitting item 1 takes O-10, N-1, N-2; item 8, the rest | P1-16; P1-18; P1-26 | `EX/extraction-P1-backup.md`; `…RECOVERY-PLAN.md` §6.6; `…round3-fold-in-pending.md` |
| A3 | **Host and safety actions**: Phase C steps 1–9; the watchdog redeploy, or the Overtoad's confirmation that it ran (Overview 1); XC-SENTRY (a)/(b); XC-CRED; XC-LEAKS settings (deploy scanning and push protection; non-provider patterns on all nine) | Backups; credentials | P1, P2, P3; `EX/round2-laneA-reprobe-corrections.md` |
| A4 | **P3 and P2**: P3 D-04 calls (b) and (c); the four parked canopy S rows APD-ECO-009..012 (ask now, or record that R-CANOPY-A ships with them open); P2 O3 (a replay replaces cascor's live network while the modal promises "read-only playback"; the wording fix rides R-CANOPY-A). The canopy cut's timing is A5's P4 D-4 | R-CANOPY-A; P3-06 scope | `EX/extraction-P3-defect-register.md`, `EX/extraction-P2-canopy.md` |
| A5 | **P2**: O2 (provenance refs); O7 (Y2 wave 2: continue, who runs it, and what remains after W1.10 and W1.12); O13 (the trio, and who pulls its primaries; = P6 OD-13; ruled at sitting item 1 for XC-SENTRY (b); who pulls the cascor, data, data-client and recurrence primaries ruled 2026-11-03: guarded session pulls, XC-P12; the canopy primary stays open, the Overtoad's answer of 2026-11-06, v1.15.13; the juniper-ml primary ruled 2026-11-13: guarded session pulls, ruling 7 of 2026-11-13, v1.15.16). **P4**: D-4 (canopy: cut now for the P0 and again after its lock PR, or once after it) and D-5 (cascor cut timing; = P6 OD-14, P7 D7's cascor half). D-4: answered (0.10.0 is the second cut; ruling 5 of 2026-11-13). D-5: answered for 0.14.0 only; R-CASCOR's own timing after P3-05 and P3-08 stays open (v1.15.16) | XC-PRESERVE f; P2 Lane B; P6 host; R-CANOPY-A, R-CASCOR | `EX/extraction-P2-canopy.md`, `EX/extraction-P4-release-P11-k8s.md` |
| A6 | **XC-MEM**: ratify or revert the two 2026-10-05 compactions, from S0.12's list (reverting the P12 pass puts the index back near its ceiling, so a revert needs a retirement in the same edit); and whether such snapshots stand in for P6-34's gate fix | Every session's memory | `EX/extraction-P6-perf.md` |
| A7 | **The concurrency rule** (§1.3): accept the proposed default and its enforcement (no other session launches subagents while a round runs), or set another | §7.1's pace | §1.3 |
| A8 | **P9** OD-2, only if P9-13 finds a ceiling budget stale | Merges on that repository | `EX/extraction-P9-ci-budget-P10-ci-tools.md` |
| A9 | **P12: Phase 1's pending rulings** (all ruled: on 2026-10-18, and DC-0.6 on 2026-11-03; below): ratify or revert R2, data#451's reading of R3, R8's alternative (`auto`), R1's default half (data#409; XC-P12), and R7 (canopy#733); the dates; DC-0.6, now canopy's cap width and R-DC-PATCH-6's number (§5); W5.8 (B, needs W5.10 first) or W5.11, and its release (0.6.0 or 0.7.0), with W5.10's acceptance and placement if (B) | P12 Phase 1 → M1; P5 W10 (§9) | `EX/extraction-P12-equities.md`; `…p1-wave1-in-flight.md` item 4; `EX/round11-laneA-reprobe.md` R11A-01 |
| A10 | **ml#2183 and ml#2196**: keep or remove their logs, recordings and the reports quoting them (removal does not unpublish), on S0.13's reads; keep only if they find no relay text (H-22). Also ml#2185's limb (below). XC-FLEET's rows are done (ml#2184; `…CURSOR-FLOOD-3-DISPOSITION.md`) | XC-CRED | `EX/round10-laneB1-safety.md` R10B1-01; `EX/round10-laneB2-schedule.md` R10B2-02, R10B2-09; `EX/round11-laneB2-schedule.md` R11B2-14 |

**A1 and A9 since the final census** (v1.15.0; `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md`, "Ruled 2026-10-17" and "Ruled 2026-10-18, turing deploy-smokes session"):

- **A1, ruled**: R6 stands as applied; W1.14 is accepted, and vehicle (b) carried it (recurrence 0.6.0); W0.1's swap is the Overtoad's, at the next cascor restart on the original host. On 2026-11-03 the Overtoad widened it to six editable reinstalls, then a session's preflight re-run (XC-P12 action 5).
- **A1, still open**: P6 OD-2 (the Overtoad ruled APD-ML-002 itself on 2026-10-26, and its cascor train / val half and `test_*` columns merged, ml#2369 and ml#2381, XC-P12 action 4; the order of 003..006 is open), canopy#685 call (a), the data-client source fix and a cascor fix, and whether host recurrence legs take a port of W1.14.
- **A9, ruled**: R1–R8 confirmed as shipped, R1's preset not commissioned; the dates confirmed (M0 2026-10-24, M1 2026-11-21, M2 and M3 2026-12-12, M4 2027-01-15); W5.8 (B), W5.9 and W5.10 accepted for recurrence 0.7.0 and model 0.5.0; W5.11 declined.
- **A9, ruled 2026-11-03** (v1.15.11): DC-0.6's two numbers. R-DC-PATCH-6 is juniper-data-client 0.6.1; P5's W5 is 0.7.0, which first widens canopy's and recurrence's `<0.7.0` data-client caps; P5's W11 is 0.7.1 (§5). Canopy's width was settled by canopy 0.9.0, so A9 has no open item left.

**A1 is time-bound.** W1.13 started on 2026-10-10, and under vehicle (b) recurrence 0.6.0 carries W1.14 only if W1.14 merges before that cut. The source fix missed data-client 0.6.0 (§5), and approving its pending `pypi` gate publishes the unfixed text. It also leaves R-DC-PATCH's 0.5.1 out of reach of every unpinned install that admits 0.6, until R-DC-PATCH-6 ships (`EX/round14-laneB-attack.md` R14B-14).
The deadline passed on 2026-10-17 (v1.15.0): W1.14 merged before recurrence 0.6.0's cut, and data-client 0.6.0's gate was approved, so its unfixed text is served.
A9's cap width is the one `EX/round1-laneA2-residue-P4-P5-P11-P12.md` A2-02 found, which §5 cites too (`EX/round12-laneB2-schedule.md` R12B2-15).
A10's ml#2185 limb: keep, or remove the extraction tool, the verdicts JSON or the record's lines; a real value goes to XC-CRED (`EX/round13-laneB2-schedule.md` R13B2-09). A10 takes S0.13's reads of ml#2185 and ml#2196 at the first sitting if S0.13 has run, and otherwise at the mid-wave sitting, which lists them (`EX/round12-laneB2-schedule.md` R12B2-05).
The logs and recordings of ml#2183 and ml#2196 were recorded while relays they carry were open, so whatever A10 rules, H-22 covers them until the data key has been rotated since (XC-CRED; `EX/round13-laneB1-safety.md` R13B1-01).

There is **no** standing merge grant; each session asks in its own first turn.

### Mid-wave sitting (each item when its input exists)

- **Time-bound, since the gate is waiting**: data 0.17.1's PyPI gate (run 38084468369; floors and lock only). Approve it, and R-DATA-2 is 0.17.2; or withdraw 0.17.1, and R-DATA-2 takes 0.17.1. Withdrawing means deleting 0.17.1's Release, tag and GHCR image too, since a re-cut 0.17.1 image would differ from the one already public; 0.17.2 avoids both (§5, the data versions; Overtoad ruling 2026-10-10; `EX/round14-laneA-reprobe.md` R14A-06). Overtaken: the Overtoad approved the gate (PyPI serves 0.17.1 from 2026-10-23), and on 2026-11-03 ruled R-DATA-2 to be 0.18.0 (§5).
- P3 D-03 (= P4 D-3), for R-OBS-SC-2, once P3-07 validates. D-02's version is set by the Overtoad's ruling of 2026-10-10: R-OBS-SC-2 is a patch. **Ruled 2026-11-08 for the lock PRs**: "This arc opens them". Who opens the floor PRs was not asked then. **Ruled 2026-11-09** (round 1, "In release PRs (Recommended)"): each consumer's next release PR raises them, as cascor#758 and canopy#818 did, so P3-17 is answered (v1.15.16; §5, the note on R-OBS-SC-2's follow-ups).
- P3 D-12 and D-07 (= P4 D-2, and P2 O14's data cut), for R-DATA-2, once P3-03 validates. 0.17.0 and 0.17.1 are cut (0.17.1 is floors and lock only, 2026-10-10 20:37Z). Whether the Overtoad counts D-12 or D-07 as answered by 0.17.0's cut on the instruction of 2026-10-08 is not recorded, so both are asked. **Ruled 2026-11-06**: D-07 is a retro-note in 0.18.0's release notes; D-12 is answered by the 2026-11-03 ruling (XC-P12).
- Beside those two, whether a fix-forward is owed for cascor 0.12.0 (cascor#712, merged on 2026-10-10 ahead of P3-05 and P3-08 and without a cascor F-S10 fix; Release v0.12.0 at 20:51:38Z; §5), as the Overtoad ruled for R-OBS-SC and R-DATA. Its PyPI gate (run 38085392643) waited then; PyPI serves 0.12.0 since 2026-10-25. Its image is already public (run 38085392650), so withholding the gate withdraws nothing, and the fix-forward question stands either way (`EX/round14-laneA-reprobe.md` R14A-01).
  - Since, cascor 0.13.0 (2026-10-28) and 0.14.0 (2026-11-15, on ruling 5 of 2026-11-13) were cut ahead of the same gates, so the question is whether a fix-forward is owed for cascor 0.12.0–0.14.0 (v1.15.16; §4 Wave 1, Cascor).
- The trio's Sentry upgrade: 0.4.1 and 0.7.1 now and R-OBS-SC-2 later, or R-OBS-SC-2 only (Wave 1's Security step 5). **Overtaken in part** (v1.15.15): R-OBS-SC-2 is on PyPI since 2026-11-09, so the 0.4.1-first option is moot. `JuniperData` and `JuniperCanopy1` hold 0.4.0 and 0.5.0, and `JuniperCascor1` imports the juniper-ml primary's code (Security step 5). The upgrade is still the Overtoad's on 2026-11-15, and the restart's condition is that of ruling 6 of 2026-11-13 (v1.15.16).
  - v1.15.18: `JuniperData` and `JuniperCanopy1` hold 0.4.2 and 0.7.2 since R21 (2026-11-24); a second pass to 0.4.3, after its `pypi` gate, and R22's probe come before the restart (§5, the note on the template sweep).
  - v1.15.20: both done on 2026-11-29: `JuniperData` and `JuniperCanopy1` hold 0.4.3 (02:00Z), and R22 passed in all three environments (02:01Z) (§5, the note on the template sweep).
- **R-OBS-SC-2's follow-ups** (v1.15.15; §5, the note on R-OBS-SC-2), **all ruled** by 2026-11-13 (v1.15.16; §5, the note on R-OBS-SC-2's follow-ups):
  - whether the per-lock probe may stand in for S0.11's relay run at the trio's restart, and who may move the juniper-ml primary, which `JuniperCascor1` imports (O13 names four other primaries): ruled 2026-11-13, "Probe per environment" (ruling 6 of 2026-11-13) and "Guarded session pulls (Recommended)" (ruling 7 of 2026-11-13);
  - who opens the consumers' floor PRs (D-03's unasked part), and juniper-ml 0.11.5 for the `[tools]` floor: ruled 2026-11-09, "In release PRs (Recommended)" and "Floor PR, then 0.11.5 (Recommended)"; 0.11.5 is published (2026-11-14);
  - a register row for the forks' truncating `RateLimiter` (APD-SVCCORE-004's `Retry-After: 0`) and `FailedAuthThrottle`, data#454's telemetry opt-out for cascor and canopy, and when R-OBS-SC-3 (0.4.3; v1.15.18: 0.4.4; v1.15.20: 0.4.5) is designed: all ruled, and the first two done. `APD-ECO-016` is filed FIXED (ml#2576), the opt-outs merged (cascor#755, canopy#816), and the design goes to its own thread (ruling 4 of 2026-11-13), whose start prompt landed with ml#2568.
- **Left with the Overtoad by R-OBS-SC-2's follow-ups** (v1.15.16; §5, the note on R-OBS-SC-2's follow-ups): the juniper-deploy stack's restart (deploy#278 pinned both images) and whether its recurrence pin moves; launching the 0.4.3 design session; the trio's upgrade, then its restart on ruling 6 of 2026-11-13's condition; the canopy primary (O13); cascor 0.12.0–0.14.0's fix-forward (above); A1's open limbs (§6 A1); the v2 draft's pointer; and the worktree housekeeping.
  - v1.15.18: the recurrence pin moved (juniper-deploy#284); the trio's environments hold 0.4.2 and 0.7.2 (R21's first pass; its second and R22's probe follow 0.4.3 on PyPI); the stack's restart is a bring-up, no container existing (R25); and seven worktrees were removed and archived on 2026-11-23. The design session to launch is now 0.4.4's (the Overtoad's ruling of 2026-11-24). The rest is open (§5, the note on the template sweep).
  - v1.15.20: R21's second pass and R22's probe are done (2026-11-29), and the design session to launch is 0.4.5's (the Overtoad's ruling of 2026-11-29).
  - Done since: juniper-deploy's pins (deploy#278) and the parent `Juniper/AGENTS.md`'s second edit (ruling 3 of 2026-11-15).
- **Left with the Overtoad by the one-artifact publish** (v1.15.17; §5, the note on the one-artifact publish): whether the PyPI trusted publishers are bound to the `pypi` environment, which needs the Overtoad's PyPI login (the provenance of cascor 0.14.0's and juniper-data 0.17.1's PyPI files shows `environment: null`). The sweep's two questions were ruled on 2026-11-16. The rename-repair session's first four were answered on 2026-11-23; its fifth, "Symlinks", is open and gates juniper-cascor#772.
  - v1.15.18: "Symlinks" was answered "Rebuild as one signed commit (Recommended)", and juniper-cascor#772 merged on 2026-11-23.
  - v1.15.20: the PyPI files of the first Release through a swept publisher, juniper-ci-tools-v0.10.0, carry `environment: pypi` (§5, the note on the template sweep); the check of the trusted publishers themselves is still the Overtoad's.
- **Left with the Overtoad by the template sweep** (v1.15.18; §5, the note on the template sweep):
  - two decisions the arc's record leaves to this plan (`SW/dispositions.md` § "Fix pass 10"): whether to pin the build job's steps before the build, as install scripts are (M11-C, R11-1), and whether to accept in writing that the publish action's container image is named by a re-pushable tag, or to record the image digest the template's review saw (M11-E);
    - v1.15.20: no record of that review cites a digest, though the canopy port's review kept 0.4.3's TestPyPI job log, whose pull reads `sha256:411241df…` (§5, the note on the template sweep). The first Release through a swept publisher pulled the image at that digest in both upload jobs, as 0.4.3's had, and GHCR still served it on 2026-11-30.
    - v1.15.20: **ruled 2026-11-30** (AskUserQuestion asked 2026-11-29 23:46:54Z, answered 2026-11-30 00:33:05Z; this record's session). M11-C: **"Pin in fix pass 13 (Recommended)"**: fix pass 13, which SWEEP items 28 and 29 already require, also pins each publisher's pre-build `run:` scripts beside the install pins and requires exact equality, with one pin round over all 18 publishers, then the reviewed checker pass. Not chosen: "Accept in writing".
    - M11-E: **"Record digest, accept tag (Recommended)"**: this plan records `sha256:411241df…` as the image the first swept Releases ran, and accepts in writing that the runner pulls the publish action's image by its tag; no template change. Not chosen: "Accept in writing only".
      - The question said that no record of the review held a digest. Review round 1 then found the canopy port review's log, whose digest is the one recorded, so the correction moves no part of the ruling.
  - the retention of `juniper-ml/tmp/worktree-archive-2026-11-23/` (R18; §5, the note on the template sweep records what it backs) and of `juniper-ml/tmp/worktree-archive-2026-11-26/`; R16, removing `giggly-foraging-sunbeam`, `sparkling-percolating-meadow` and `agent-a54a0a279acc3a863`; and R17, `juniper-ml/tmp/retry-after-guard-ssq1mano` (v1.15.20: both ruled 2026-11-30, below; R17's directory is archived, and R16's removals wait on the Overtoad);
  - and removing the arc's worktrees, `ethereal-munching-peacock` and `moonlit-percolating-sun`, once all of their `tmp/` is archived, which is not done (R41).
    - v1.15.19: and this record's session's own, `purring-hugging-hippo`: its `tmp/` holds v1.15.18's and v1.15.19's landing evidence (`tmp/v1_15_18/`, `tmp/v1_15_19/`, `tmp/fix-pass-12-equivalence/`, `tmp/plan-pr/` and the landed tools' `tmp/publish-port-*/` runs), to archive before it is removed, with a copy that keeps links as links (`cp -a`): the review's `tmp/v1_15_19/review2/` keeps four dangling symlinks of its own tests.
    - v1.15.20: and this record's session's, `quiet-inventing-penguin`: its `tmp/` holds the checks' runs (`tmp/swept-release-check/`, `tmp/publish-port-verify-all-mains/20261129T232455Z/`, `tmp/fix-pass-12-equivalence/20261129T232408Z-5ck02cck/` and `…/20261130T003923Z-nsuset05/`) and its scratch (`tmp/s30dd287a/`), to archive before it is removed.
    - v1.15.20: **ruled 2026-11-30** (AskUserQuestion asked 2026-11-29 23:46:54Z, answered 2026-11-30 00:33:05Z; this record's session): **"R41: the sweep's 3 worktrees"**, **"R16: the 3 older worktrees"** and **"R17: the guard's scratch dir"**: each `tmp/` moves into `juniper-ml/tmp/worktree-archive-2026-11-30/` with a manifest, then the worktree is removed. The 2026-11-23 and 2026-11-26 archives stay as they are (R18 open).
      - Moved on 2026-11-30 (renames 00:37:52Z to 00:46:38Z), all seven PROVED (its `SOURCES.tsv`): 1,015,394 files, 13,858 links, 32 special files and about 20.6 GB, each entry at its new path with its recorded inode, size and mtime. The six `git worktree remove`s are the Overtoad's to run, since this session's worktree isolation refuses git on another worktree: the archive's `remove_worktrees.bash` (a dry run first; it keeps the branches; version 1, `remove_worktrees.v1.bash`, never passed `--force`).
        - Its dry run (the Overtoad's, and review round 2's at 00:54:45Z) found that git will refuse five of the six removals, since each of the five holds untracked or modified files outside `tmp/`, which the question did not name. Only `purring-hugging-hippo` is clean.
        - This session then copied every such file into the same archive (`<name>/uncommitted/`, with `uncommitted.tsv` and a sha256 manifest) and classified each against git: `ethereal-munching-peacock`'s 39 and 8 of `moonlit-percolating-sun`'s 9 are on `main`, now or in its history; the ninth is juniper-ml's port writer as reviewed, before its landing renamed five tuple targets `_` for CodeQL.
        - The three R16 trees' 2,547 to 2,663 entries each are the 2026-11-20..22 rename's substitution of a version git holds (2,520 to 2,623 modified files, 11 links replaced by copies, the rest equal, masked, to versions `main` held, two per tree only once the article the substitution glued inside an identifier is undone, `byThe Overtoad` and `repoWithThe Overtoad`): no uncommitted work.
        - So a `--force` removal loses nothing, and passing `--force` is the Overtoad's to rule: the archive's `remove_worktrees.bash` (version 2) passes it only with `--force-archived`, after `verify_archived.py` proves the dirty set and each dirty file's content unchanged since the archive, and every copy intact (the content check is review round 3's: the first version compared only the set of paths).
        - **Ruled 2026-11-30** (AskUserQuestion asked 01:29:05Z, answered 09:41:46Z; this record's session): **"Yes, via --force-archived (Recommended)"**: the Overtoad runs version 2 with `--force-archived`, a dry run first and then with `--execute`. Not chosen: "Only the clean one now" and "Keep all six for now".
- P4 D-1 (ml#2062, which shapes R-ML-a). **Ruled 2026-10-25: option (a+)** (juniper-ml's `CHANGELOG.md` `[0.11.3]`; v1.15.4). Its fix, ml#2333, shipped in 0.11.3 (§5).
- A10's limbs, with S0.13's reads of ml#2183, ml#2185 and ml#2196, if they missed the first sitting (`EX/round12-laneB2-schedule.md` R12B2-05); and XC-CRED's counts (S0.14), if they missed sitting item 6.
- Any draft of a new fleet flood that S0.7's triage cannot settle (XC-FLEET).
- Any XC-LEAKS history-scan hits: rotation, or a baseline ruling; and juniper-ml's 32-entry `.gitleaksignore` baseline (ml#2203), which holds the unrotated S-1 (§3 XC-LEAKS, the juniper-ml row).

It need not be one sitting: each item is asked when its input exists. The trio's restarts are Overtoad actions, not rulings, and each comes when its own input exists (`EX/round7-laneB2-schedule.md` R7B2-03).
XC-SENTRY's comes after R-OBS-SC-2 is on PyPI (or 0.4.1 and 0.7.1, if the Overtoad takes them now), the Overtoad's environment upgrade and the session's recorded pass, which ruling 6 of 2026-11-13 makes the per-lock probe re-run in each environment, on P3-05 and with blank DSNs (Wave 1's Security step 5; `EX/round12-laneB2-schedule.md` R12B2-13). F-S10's comes once the data-client fix is on its maintenance branch or R-DC-PATCH is on PyPI. One restart serves both if both are ready.

### Group B — later sittings, each item when its input exists (gates T2 and T5)

- **P1, before Phase E** (P1-19; `…RECOVERY-PLAN.md` §6.6 gates O-5 and O-9 there):
  - O-5 (`…INTEGRATED-DESIGN.md` §10's D-3, D-5, D-7, D-10, D-11, D-12, D-13);
  - O-9;
  - P1-21 (the D-12a dispositions: D-12's half of O-5).
- **P3**:
  - D-10's remaining five parked rows: APD-DATA-054, -055 and -056, and APD-ML-007 and -008 (A4 asks APD-ECO-009..012). D-08 (APD-DATA-055's `If-Match` half) and D-09 (APD-ML-008's remedy) are two of these questions;
  - D-11 (the CodeQL residual);
  - D-13 (when the later arcs start).
- **P4**:
  - D-6 (the recurrence version), only if A1's vehicle ruling and A9's R8 leave it open;
  - D-7 (cascor-model; = P7 D7's cascor-model half);
  - D-8 (P4's Wave 4 inputs);
  - D-11 (fluffy-sniffing-mochi);
  - D-12 (Q-NONSHIP);
  - D-13 (confirm the PAT has Actions: Read).
- **P5**: OD-1..OD-7 after round 3; OD-8 (data#424); OD-9 (close cascor#582?).
- **P6**:
  - OD-1 (D6: advisory or blocking);
  - OD-3 (the metric and split, after P5-11). **Answered 2026-10-26** by the Overtoad's APD-ML-002 ruling (1), "A now, test later": `train_accuracy` / `val_accuracy` from `cascor.final`, `test_*` from ml#2064, closed 2026-10-28 by ml#2381. P6-08 was its only item (XC-P12 action 4);
  - OD-4 (the axis-3 gate);
  - OD-5 (ratify the PF thresholds);
  - OD-7 (the title-artifact rule);
  - OD-11 (whether to pursue W-12, F-P4-7, E-C 0.10/0.20 and JR-ML-OBS-003, and their scope; it gates P6-22 and P6-24..P6-26).
- **P7**: D2 (is Phase 1 complete?); D3 (P6.4 widening); D8 (#679's fix shape); D9 (the consumer-drift check).
- **P8**:
  - whether roadmap P0 starts now (it installs a user-level `statusLine`; D-10 needs three or more weeks of its data);
  - after round 2: D-1..D-12, RS-1 and RS-2;
  - P8-13 (re-pick D-9's stale pilot);
  - P8-25 (ratify `…WORKTREE-CLEANUP-PROTOCOL-V3-DESIGN.md` with Q3–Q8).
- **P9**:
  - OD-1 (`SLACK_WEBHOOK_URL` on 8 repos);
  - OD-2, unless already ruled under A8;
  - OD-3 (promote the soak?);
  - OD-4 (the cascor-client pin);
  - OD-5 (the 22 flood-2 PRs).
- **P12**, what remains after Group A rules A1 and A9:
  - R5, whose input now exists: the review of `…EQUITIES-CV-BLOWUP-INVESTIGATION.md` upheld GO (ml#2168), and `…p1-wave1-in-flight.md` gives the recommendation of record;
  - W5.9, and W5.10 if A9 chose W5.11 (with W5.8 (B), A9 asks it), each accepted and placed in its own right, since W5.9 reports through W5.10 (`EX/round10-laneB2-schedule.md` R10B2-11; `EX/round11-laneA-reprobe.md` R11A-01); and F-P8's Major rating with its W5.7 guard (`…p1-wave1-in-flight.md` item 4).
    - The choice between W5.8 (option B) and W5.11, and where the chosen one ships, are asked with A9, because the P12 chain's cut would otherwise settle them unasked, and ruling a placement first could settle it for an item then not chosen (`EX/round9-laneB2-schedule.md` R9B2-07);
  - W1.1b (R1's optional preset half, P12-11);
  - then the rows P12's handoffs do not name: O8 and O12, which are P2's (asked under P2 below), and P4-Q6 (502/503 versus 400; = P4 D-10).
- **P2**: O6 (a–d); O8 (wave-3 gating; = P12 O8); O9 (Y7); O12 (are recurrence `Settings` case-sensitive?; = P12 O12); and O17, the two-limbed question under the severity rule in §6.3 of `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: does a shipped CHANGELOG or design-plan promise count as "documented" (F-CANOPY-065, and perhaps -057, -018 and -012), and if so, does a CHANGELOG's description of an internal mechanism (F-CANOPY-068) (`…phase11-landed.md`).

### Group C — record-only or low stakes, asked with Group B

The few that gate something are asked before what they gate: P7's D4 and D5, and P2's O15, before the XC-CLEAN signal; P1's N-3 before P1-25.

- **P1**: O-3, N-3, N-5, N-6.
- **P2**: O4, O5, O11, O16, and O15 (via XC-CLEAN).
- **P3**: D-05, D-06, D-14, D-15.
- **P4**: D-9; D-14 for data#423 only (its data#409 question is A9's R1, and its cascor#582 question is P5 OD-9); D-15. D-10 is asked in Group B as P4-Q6.
- **P6**: OD-6, OD-8..OD-10.
- **P7**: D4 and D5, which gate XC-CLEAN; D6 (record only).
- **P8**: B-1.
- **P10**: OD-7..OD-10.
- **P12** (v1.15.1): ml#2330, E-C's wall budget against the R-6 gate's third contract. It fails only where juniper-cascor's `spiral-baseline.yaml` resolves, so CI never sees it. The options, from the issue:
  1. raise E-C's budget, e.g. `execution.max_wall_seconds: 5400` (worst case 5850 s, under its 7200 s ceiling);
  2. keep 3600 s and exempt E-C, on its own 517 s/cell measurement;
  3. re-derive the cap threshold from post-#563 timings, which needs a fresh measurement.
  Opened with the Overtoad on 2026-10-25. **Ruled 2026-10-26: option 1** (in a turing session; v1.15.2). Its fix is ml#2345, merged as `278c6139`.

---

## 7. Scheduling

### 7.1 Consensus-round calendar (usage windows)

Rounds run under the rule chosen at §6 A7; the proposed default is in §1.3. Every round, safety rounds included, counts against the account-wide agent cap. Freeze each artifact while its round runs. **S** marks a safety round, which only jumps the queue.

1. P3-07 (pre-branch) **S**: merged as ml#2523 (2026-11-08) after rounds of three, two and one agents, short of the top cell; round 1 ran on the uncommitted draft (v1.15.15)
2. P3-08 (pre-branch) **S**
3. F-S10's fixes, as one item (at least two rounds): W1.14 (merged and released on 2026-10-17 without these rounds; v1.15.0), plus the data-client and cascor fixes if accepted, and the data-client fix's forward-port to `main`, a second diff on another base, so that its PR opens validated; under vehicle (a), W1.14 on the tag's branch as well as on `main`. The local ports are validated by their own test runs (§4 Wave 1) **S**
4. P3-06's validation of canopy#685, now; its fix-forward's own round waits for A1 and A4 (S0.5) **S**
5. P1-08, Phase B's round 4: done: Phase B's rounds 4–7 (ml#2199, 2026-10-09)
6. The XC-LEAKS config PRs, as three items (at least six rounds), one per change shape: canopy's and deploy's PRs together (ml's merged as ml#2203), each of which also changes its `workflow_dispatch` history rescan (§3 XC-LEAKS note 2); recurrence's new step, config and hook; data's PR, which changes both its `workflow_dispatch` rescan and its daily `schedule` scan **S**
7. P3-01
8. P3-09
9. P3-05
10. P2-01: done (ml#2157, five consensus rounds, 2026-10-05)
11. `…EQUITIES-CV-BLOWUP-INVESTIGATION.md` (P12's W5.1 note): done (ml#2168, three rounds, GO upheld, 2026-10-05)
12. P7-12
13. P9-01 (one reviewer)
14. P8-02
15. P5-06
16. P3-10
17. P2-28 (after O7)
18. P2's Phase 11 (recording P2-05's census; Wave 2): done, ml#2183, after six rounds. P2-06, which took its place (one design for F-055, -058 and -068; `EX/round10-laneB2-schedule.md` R10B2-15): done (canopy#731; four live runs, ml#2196). Next, the ledger's Phase 12, in its own rounds (`…phase12-owed.md`)
19. R-OBS-SC-3's 0.4.3 design, 0.4.4 since the Overtoad's ruling of 2026-11-24 (v1.15.18) and 0.4.5 since that of 2026-11-29 (v1.15.20) (ruling 4 of 2026-11-13): its own session, which the Overtoad launches from `prompts/generated/JUNIPER_ML_OBSERVABILITY-0-4-3-SENTRY-SCRUBBING_DESIGN_2026-11-15_0010.md`, writes it and runs its rounds (v1.15.16) **S**

**The arithmetic behind "three to five weeks" for Waves 0–1:**

- **Rounds.** Items 1–8 less item 5 gate the Wave 1 exit: **9 items**, counting XC-LEAKS as three and F-S10 as one; item 5 is done (ml#2199), which took the count from 10 to 9. Item 9 (P3-05) gates R-CASCOR, which is not in the exit (`EX/round7-laneB2-schedule.md` R7B2-08). That count assumes the cascor fix goes on the primary's own commit; on the after-P3-05 route, item 9 joins the exit: 10 items, at least 20 rounds and 100 agent runs (`EX/round10-laneB2-schedule.md` R10B2-12).
  - Item 1 (P3-07) has merged too (ml#2523, 2026-11-08), short of the top cell, which takes the count to 8 items, at least 16 rounds and 80 agent runs; the figures below are for 9 (v1.15.15).
- **Size**, by `…CONSENSUS-PROCEDURE.md` §3 (L76–98), where each escalator moves an item up one cell:
  - **Base row**, all 9: **High** criticality, because each gates a release or closes a finding, at **Medium** uncertainty, because each fix is derived from a finding and not yet measured. That cell is 2 Lane A + 1–2 Lane B (`…CONSENSUS-PROCEDURE.md` L84).
  - **Escalator, all 9**: "a fix or revert hangs on it" (`…CONSENSUS-PROCEDURE.md` L93). One escalator from Medium reaches the top cell: 3+ Lane A, 2+ Lane B and at least two iterations (`…CONSENSUS-PROCEDURE.md` L85, L110). That is at least five agents per round.
  - **A second escalator** keeps the security items (1–4 and 6) in the top cell even if the first is disputed. Each claims a universal, that the key never reaches a body, log or event, or that every hit is found (`…CONSENSUS-PROCEDURE.md` L92).
    - XC-LEAKS also rests on an instrument that has been wrong before (`…CONSENSUS-PROCEDURE.md` L91): `util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py`, broken in rounds 4–9 (`EX/round4-laneB-attack.md` R4B-01, `EX/round5-laneA-reprobe.md` R5A-01, `EX/round6-laneA1-gate.md` R6A1-01, `EX/round7-laneA-reprobe.md` R7A-01, `EX/round7-laneB1-safety.md` R7B1-01, `EX/round8-laneA-reprobe.md` R8A-01, `EX/round8-laneB1-safety.md` R8B1-01, `EX/round9-laneB1-safety.md` R9B1-01).
    - P1-08's conclusion would overturn a document of record (`…CONSENSUS-PROCEDURE.md` L89): `…INTEGRATED-DESIGN.md`'s §8 STOP. P1-08 is done (ml#2199).
  - Items 7 and 8 (P3-01, P3-09) carry only the first escalator, as does item 9.
- **Totals.** At least **18 rounds and 90 agent runs**, with more wherever a round's corrections need a third. `…CONSENSUS-PROCEDURE.md`'s one de-escalator is an end-to-end reproduction by a *different* instrument (`…CONSENSUS-PROCEDURE.md` L96–97). No item has one, so none is planned. The gate tool cannot serve for XC-LEAKS, because it made the measurement it would be checking.
- **Rate.** Under the three-agent cap, a round runs in two batches: Lane A, then Lane B. At one to two rounds per day, 18 rounds take 9–18 days.
- **The Overtoad sittings.** At least four before the Wave 1 exit: Group A, the mid-wave sitting, and at least two release-cut sittings. There are two because R-OBS-SC-2 must be on PyPI before the second lock round, which comes before R-DATA-2 and R-CANOPY-A. Group B's items gate Wave 2 lanes and Wave 4, each when its input exists; none is in the Wave 1 exit.
- **CI and merges.** Merge latency runs one to three hours per PR under the `strict` rulesets.
- **What fills the rest.** At two rounds a day the rounds take 9 days of a three-week estimate; at one a day, 18 days of five weeks. The range is a judgment on the serial work around them, not a sum:
  - each item's corrections are written and frozen between its two rounds;
  - sittings wait for their inputs (§6);
  - every merge waits on CI.
- **What moves the estimate.** Slipped sittings, rounds lost to the usage window, or third rounds push it toward five weeks.

### 7.2 Host-time queue (quiet windows)

**Timing-sensitive runs own the host exclusively:**

- PF-3 (P6-03): one pass of about 7 h, launched only under the ruled condition, with the load sampler beside it.
- P7-17: the P2.1/P2.2 wall-clock A/B.
- P2-07: the F-053 latency hunt.
- P2-06's live census runs: done (canopy#731; four live runs, ml#2196).
- `…phase11-landed.md` item 25's four live triggers: the census measures timing (a re-enable evicts only if the response has not landed 1.2–2.4 s later), so each owns the host; quote `clamscan` and the load (`EX/round10-laneB2-schedule.md` R10B2-15).
- P5-13: V-3, which waits for a quiet window.

**Load-generating runs fill the gaps and never overlap a timing-sensitive window:**

- P6-02, P6-15, P6-18 and P6-29;
- P5-12;
- P7-26;
- P2-11 and P2-15 (which need a stack leg, and never replay against the trio);
- Tier-2 backup runs, which last hours and fire on every plug-in.

P12-08 and P12-09 have already run (ml#2130).

**Launch rules for every run:**

- Check for `clamscan` and the load average, and quote both.
- From a worktree, export `JUNIPER_EXP_PROJECT_DIR` and pin `JUNIPER_EXP_CASCOR_SRC_DIR` (H-15).
- Give each live-stack run its own `JUNIPER_CASCOR_LOG_DIR`.
- Blank the six Sentry DSN variables (H-14).

**The recurrence preflight (ml#2139).**

- The launchers refuse **recurrence legs** on `JuniperCascor1` until W0.1's service-core half lands.
- The check runs only in `recurrence_up()`: in `util/experiment_stack.bash`, and in `util/isolated_stack.bash` only with `--with-recurrence`. Cascor-only runs are unaffected.
- The overrides re-admit exactly what W0.2 refuses, so a session uses any of them only with the Overtoad's OK: the `--skip-env-preflight` flag on either launcher, which the refusal message itself suggests, and the `JUNIPER_EXP_SKIP_ENV_PREFLIGHT=1` and `JUNIPER_E2E_SKIP_ENV_PREFLIGHT=1` variables.
- O13 may free the cascor primary for P6.

---

## 8. Collision map

| Area | Items that edit it | Rule |
| --- | --- | --- |
| juniper-data `CHANGELOG.md` `[Unreleased]`, `routes/datasets.py` | P3-03, P3-09, P5-09, P3-24, P5-23 (W6), P12-18, P12-33, P12-55 | P3-03 first, then P3-09 and P5-09, then R-DATA-2, then the rest. `[0.17.0]` and `[0.17.1]` are cut, and `[0.17.1]` (data#479) took data#478's entry. data#525's `### Security` entry went in first (2026-11-09; v1.15.15), so P3-03 rebases over it |
| juniper-ml `util/experiments/run_suite.py` | ml#2145 (merged), ml#2182 (merged; its suites from #2136, #2144 and #2147 pin this file), ml#2195 (merged 2026-10-09; its suites pin this file), ml#2369 (merged 2026-10-27; P6-08's train / val half), ml#2381 (merged 2026-10-28; P5-11, with P6-08's `test_*` columns), P6-07, P12-52 | One PR at a time; each keeps those suites green |
| juniper-ml `util/experiments/stats_summary.py`, `plots_cascor.py` | ml#2381 (merged 2026-10-28; P5-11), P6-10, P6-11, P12-53 | P5-11 went first (ml#2381); then one PR at a time |
| juniper-ml `util/experiments/run_experiment.py` | ml#2182 (merged; its suites from #2136, #2144, #2147, #2166 and #2169 pin this file), ml#2195 (merged 2026-10-09; its suites pin this file), ml#2381 (merged 2026-10-28; P5-11), P6-09, P6-12, P12-19, P12-31 | One PR at a time; each keeps those suites green |
| juniper-ml `util/isolated_stack.bash`, `util/experiment_stack.bash`, `util/recurrence_env_preflight.bash` | ml#2139 (merged), ml#2182 (merged; suites from #2149, #2150, #2153, #2156 and #2166), ml#2195 (merged 2026-10-09; its suites pin these), P2-16 | P2-16 works on current `main` and keeps those suites green |
| juniper-ml `docs/REFERENCE.md`, `.github/workflows/ci.yml`, `AGENTS.md`, `CHANGELOG.md` | P1-10 (merged as ml#2199), ml#2182 and ml#2184 (merged 2026-10-08; ml#2184: `docs/REFERENCE.md` +996/−28, to 0.6.62), the three corrections XC-FLEET schedules (below), P3-14, P5-30, P6-07 (REFERENCE's exit-code table), P6-17, P12 ml PRs (test wiring), XC-LEAKS | Rebuild from `origin/main` just before a whole-file upload; one open PR per file; the gate finding below |
| `…DEFECT-REGISTER.md` and the API primer, `notes/JUNIPER_2026-08-13_JUNIPER-ECOSYSTEM_API-DESIGN-AND-IMPLEMENTATION-PRIMER.md` | P3-10..P3-16, P3-33, P3-35 | One register or primer PR open at a time, built from a fresh `main`; edit the primer in place only |
| juniper-ml `pyproject.toml` extras | R-ML-a, R-ML-b, P5-27, P12's W1.11 code half (= R-ML-a's floor) | One release PR at a time, opened by the P4 session once PyPI serves the release; W10 waits for W5/W6. The floor merged (ml#2190); the `[recurrence]` caps and floors followed (ml#2232, #2243, #2260, #2292), with the `[tools]` floors (ml#2314), released as 0.11.0 and 0.11.1, and the `[servers]` floors (ml#2326), released as 0.11.2 (R-ML-SERVERS, §5), and ml#2555's `[tools]` floors, as 0.11.5 |
| cascor `logger.py`, `manager.py`, `src/tests/conftest.py`, `src/api/routes/training.py`, `src/api/secrets.py`, `src/api/app.py`, `CHANGELOG.md` `[Unreleased]` | P3-08, F-S10's cascor fix (if accepted), P6-01, P6-23, P7-16/18/19/24, P5-24, P2-10, P2-17 | One PR per file in flight. P3-08 goes first on any file it shares with another item; F-S10's cascor fix waits on P3-08 only where the two edit the same file, which includes `CHANGELOG.md` (P3-08's F9 edits it). cascor#748's entry came first (2026-11-09) |
| canopy `dashboard_manager.py` and the service adapters | P2-03/06/12/13, P3-21, P10-03, P12-12/16/17/25, P5-25 | canopy#731–#733 landed first (2026-10-09), and P2-03 builds on them |
| recurrence `routers/_common.py`, `routers/training.py`, `routers/predict.py`, `routers/crossval.py`, `data.py`, `schemas.py`, settings | W1.14 (F-S10), P5-16, P5-26, P12-15, P12-24..30 | W1.14 first: merged 2026-10-17 (recurrence#203) |
| juniper-data-client `juniper_data_client/client.py` | F-S10's source fix (if accepted), on a `v0.5.0` maintenance branch and forward-ported to `main` for a 0.6.x patch (0.6.0 is cut); P12's later data-client PRs (W1.4 merged on 2026-10-05, editing `contract.py`) | One PR per branch at a time; the forward-port follows the branch fix |
| `.gitleaks.toml` and secret-scan steps (data, canopy, deploy, recurrence; ml done by ml#2203) | XC-LEAKS, P1-11 | One PR per repository |
| conda env `JuniperCascor1` (shared by cascor and P12), and the primary checkouts its editable installs map | P12-01 (W0.1 service-core half); the XC-SENTRY environment upgrade; F-S10's trio route (a wheel swap or a data-client branch sync; a cascor fix after P3-05, or as a validated port on the primary's own commit); recurrence host legs, which need the fix in the recurrence primary (§4 Wave 1) | The Overtoad-only env changes, made outside §7.2's windows, and coordinated so that one restart can serve several |
| juniper-deploy `docker-compose.yml`; `publish-image.yml` in five repos | P4-14 (= P12's W1.11 compose pins), P12-22 (= Y2 2b), P4-10 (P4's Wave 4) | The pin PR is opened once GHCR serves the image; P4's Wave 4 never runs during an image publication. P4-14's data pin merged (deploy#243); the recurrence and canopy pins followed W1.13 (deploy#249; recurrence 0.8.0 since deploy#257), and deploy#258 pins data 0.17.1 and cascor 0.12.0; deploy#266 pins cascor 0.13.0 (2026-10-30; §5) |
| `MEMORY.md` (the auto-memory index) | Every path | XC-MEM |
| The `HO/` archive | P9-04/15, P10-01, P2-27 | Use the post-ml#2117 paths |

**Since v1.15.16**: the `JuniperCascor1` row's "The Overtoad-only" covers environment changes. Pulls of the primaries its editable installs map follow O13: guarded session pulls for cascor, data, data-client and recurrence and, since ruling 7 of 2026-11-13, juniper-ml (on `main` and clean, never a branch switch); canopy's is open.
In the juniper-deploy `docker-compose.yml` row: deploy#278 moved cascor and canopy (2026-11-15) and left `:598` at `juniper-recurrence:0.8.0` while 0.8.1 is published (2026-11-06); whether it moves is the Overtoad's. v1.15.18: it moved to 0.8.1 (juniper-deploy#284, 2026-11-23).

**`docs/REFERENCE.md`.** XC-FLEET schedules three corrections to it, in this order: S0.3's small PR first (the two resume lines, with the watchdog's alert text; H-23's control on `main`), then the PR for the rest of ml#2177's section, which ml#2199 did not touch, and the PR correcting ml#2152's section after W1.14 merges, one at a time. Each rebuilds from `origin/main` before its upload (`EX/round13-laneB2-schedule.md` R13B2-04).
Every upload of that file meets the gate finding `docs/REFERENCE.md:6200:121:juniper-header-refusal:617fbd3a74` (at `81d3fbb3`), a placeholder in a fenced block: read it with KEY mode and accept it. At `d14b86e5` and on `main` the line is L6228 and the gate prints two keys for it, columns 120 and 121, HASH unchanged, because two staged parts share the line: read it once and accept both, re-keyed by the gate before each upload (`EX/round12-laneA-reprobe.md` R12A-13; `EX/round14-laneA-reprobe.md` R14A-03).
The ml#2152 PR edits the section that holds that finding, so it reads every finding there anew with KEY mode, the old key and any new one, and lists the keys it accepts (`EX/round13-laneB2-schedule.md` R13B2-05).

---

## 9. Cross-path dependencies

This updates the table in `…INDEX_consolidated-development-paths.md`.

| From | On | Nature |
| --- | --- | --- |
| Each consumer's image release (R-DATA-2, R-CASCOR, R-CANOPY-A) | R-OBS-SC-2, then that repository's second image lock PR | Hard for the fix to reach a running image; otherwise a second cut. Wheels pick up the patch within their caps. The lock half is met (2026-11-09; v1.15.15); the fix reaches a running image only with each repository's next release, juniper-deploy's pin and a restart, and canopy's after R-CANOPY-A's 0.9.0. Cascor's and canopy's are pinned (deploy#278, 2026-11-15; v1.15.16) |
| Running trio services | R-OBS-SC-2 (or 0.4.1 and 0.7.1 first, by the Overtoad's choice), then the Overtoad's environment upgrade, the session's recorded test pass, and the Overtoad's restart (§4 Wave 1, Security step 5) | Hard for the fix to reach the trio. R-OBS-SC-2 is on PyPI (2026-11-09; v1.15.15); `JuniperCascor1` already imports its code from the juniper-ml primary, and the other two need the upgrade. The pass is the per-lock probe per environment, on P3-05 with blank DSNs (ruling 6 of 2026-11-13) |
| R-OBS-SC | P3-07, P3 D-02/D-03 | Bypassed: 0.4.1 and 0.7.1 (cut 2026-10-08, served 2026-10-10) ship F2's leak, F10's false sentence and F9's text |
| R-OBS-SC-2 | P3-07 merged and validated; P3 D-03 | Hard. Met 2026-11-08 (ml#2523, short of §7.1's top cell; D-03 ruled for the lock PRs), and shipped 2026-11-09 (v1.15.15) |
| F-S10's release vehicle (§5) | W1.14 accepted, merged and validated; the Overtoad's vehicle ruling (§6 A1) | Hard. Met on 2026-10-17: vehicle (b), recurrence 0.6.0 |
| R-DC-PATCH (§5) | The data-client fix accepted, merged and validated, with its exception-chain test | Hard |
| R-DC-PATCH's 0.5.1 | A maintenance branch off `v0.5.0`, ruled at A1, with its CI run by hand (§4 Wave 1) | Hard. W1.4 merged to data-client `main` on 2026-10-05, so `main` cuts 0.6.0, past canopy's `<0.6.0` cap |
| The P12 chain's data-client cut | The data-client fix forward-ported to `main`, with its exception-chain test, if A1 accepts it | Bypassed: 0.6.0 was cut on 2026-10-10 without the forward-port and is served since 2026-10-17. The forward-port targets a 0.6.x patch: hard for every consumer on 0.6.x |
| Cascor's and canopy's F-S10 relays closed in the trio | The data-client fix on its maintenance branch with the primary synced to it, or R-DC-PATCH swapped in as a wheel (a sync to `main` brings W1.4); any cascor fix merged and brought into the cascor primary, after P3-05, or as a validated port on its own commit (O13; §4 Wave 1); then the Overtoad's restart | Hard. `JuniperCascor1` runs editable installs of the primary checkouts, so the trio runs what they hold; pip shows 0.5.0 regardless; verify the code |
| Recurrence host legs on the fix | W1.14 merged, then a validated port to the primary's own commit (either vehicle), or under vehicle (b) the primary moved to `main` once everything that imports it takes wave 1; never the 0.5.1 tag's branch or wheel (§4 Wave 1) | Hard: the launchers start host legs from that primary (`EX/round11-laneB2-schedule.md` R11B2-06; `EX/round12-laneB2-schedule.md` R12B2-02) |
| Cascor's and canopy's F-S10 relays closed in images | R-DC-PATCH, then cascor's two lock PRs, then R-CASCOR (carrying any cascor fix), then juniper-deploy's image pins | Hard. Both cascor locks pinned data-client 0.5.0; since the lock moves in cascor 0.13.0 they pin 0.6.0, which carries F-S10 too |
| P12 Phase 1 | A9's rulings (dates, DC-0.6, R1's default half, R2, R3, R7, R8) | Bypassed for waves 1 and 2: wave 1 merged pending R1's default half, R2, data#451's reading of R3 and R8's alternative, and wave 2's W1.2 (canopy#733) applied R7 pending (XC-P12). The Overtoad ratified them on 2026-10-18, with the dates; DC-0.6's numbers followed on 2026-11-03 (§5) |
| R-DATA | P3-01..03, P3-09; recurrence's two bench caps if 0.17.0 | Bypassed: 0.17.0 (cut 2026-10-08, served 2026-10-10) shipped without P3-03 and P3-09; the caps were raised after the cut (recurrence#195) |
| R-DATA-2 (0.18.0) | P3-01..03, P3-09; recurrence's two bench caps (`<0.18.0`), widened before the Release | Hard |
| R-CANOPY-A, R-CASCOR | P3-06, P3-05, P3-08 | Unvalidated merges would otherwise ship. By the final census (2026-10-10T21:30Z), juniper-cascor 0.12.0 was cut ahead of P3-05 and P3-08 (cascor#712; Release at 20:51:38Z, image published 20:56Z, PyPI at the gate), and canopy#740 proposed canopy 0.9.0 (open). Since: cascor 0.13.0 and 0.14.0 were cut ahead of P3-05 and P3-08 too, and canopy 0.9.0 and 0.10.0 without P3-06 (v1.15.16) |
| P1-10 | P1-08, P1-16, the local scan, O-6, O-7, O-8, O-12; R3B DEFECT-1's remedy folded in | Met by ml#2199 (2026-10-09) with O-12 open, no ruling recorded on O-7 or O-8, and no local scan recorded; S0.3 runs the scan after the fact |
| P1-18 (Phase D) | P1-10 (met, ml#2199), P1-14; O-1, O-2, O-7, O-13 and O-14 ruled (`…RECOVERY-PLAN.md` §6.6); P1-12, if Phase C step 5's count is non-zero, in its own validated PR | Hard. Phase D step 7's key probe uses P1-12's candidates. The first backup it enables is held to H-23 |
| Every public push, and every other public text | Before each signed upload, a local scan of exactly the files to be pushed and of all other public text, as files (two unioned scans; only exit 0 passes). Then the masked read (§3 XC-PRESERVE method): of every added line that names a credential or carries a marker, with the five below it (`--names`), and of all added backup-arc or transcript text (`--all`) | Hard, permanently: CI's gitleaks scans commits only once public, so XC-LEAKS never replaces it |
| Every pre-push scan | This plan's PR merged, because the scan tool existed only in it | Met: ml#2214 put it on `main` (2026-10-10). P1-09 and P1-10 merged before it (ml#2199) |
| P1-09, P1-10 (merged as ml#2199), row k's archive PR | That pre-push scan, run on the archived files, and a read of every added line (§3 XC-PRESERVE method) | Hard. The default rules miss the passphrase class, and the gate is a screen. ml#2179 and ml#2199 published rounds 2–7 before the gate was on `main`; S0.3 runs the scan and the full read over their files after the fact |
| XC-LEAKS config PRs | The local full-history scans, then the Overtoad's rotation of every hit; juniper-data's PR last. Each PR in a repository that rescans history adds a `.gitleaksignore` of the rotated hits or stops those rescans (§3 XC-LEAKS note 2): data, canopy and deploy in their config PRs (juniper-ml's merged first, ml#2203, with its baseline and S-1 unrotated), and the other four that rescan in small PRs of their own | Hard. A history rescan prints each hit in its public log (`-v`) and summary |
| P2-01's F-061/062 FIXED records | P3-06 | ml#2157 recorded them before P3-06 validated canopy#685; if P3-06 refutes the fix, the ledger reopens them |
| P5-11 | — | First: P6 OD-3 depends on what it surfaces. Bypassed 2026-10-27: P6-08's train / val half merged first, under the Overtoad's rulings (XC-P12 action 4). Done 2026-10-28 as ml#2381 |
| P12 phase 0 (merged) | The Overtoad ratification: R6, P6 OD-2, canopy#685 (a) | Ratify or revert |
| P12 R5 (gates only W5.4) | The consensus review of `…EQUITIES-CV-BLOWUP-INVESTIGATION.md` | Met: ml#2168, 2026-10-05 |
| P12 W1.11 / M1 | R-DATA on PyPI and GHCR; W1.11's floor and pin PRs are P4-14 and R-ML-a's, opened only then (§10) | W1.11 met on 2026-10-10 (deploy#243, deploy#245, ml#2190), its PRs opened earlier as drafts (§10). W1.13, W1.14, 2c's name and the Phase 1 rulings were done by 2026-10-18. Every M1 landing is on `main`, and the W1.11 and W1.12 smokes passed on the 0.8.0 image (2026-10-25; `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.7.17) |
| P12-48, and what remains of Y2 2b/2c | P2 O7, merged in the order 2c → 2a → 2b | W1.10 and W1.12 landed through P12 on 2026-10-05, without O7 (XC-P12); 2c must reconcile the snapshot-directory name with W1.10's: settled as W1.10's on 2026-10-18 (juniper-canopy#751) |
| P5 W10 | The P12-chain recurrence release, with the cap width set by DC-0.6; recurrence's width is `<0.7.0` (recurrence#196) | Conditional. A narrow cap forces a second recurrence and canopy release. Recurrence 0.8.0 and canopy 0.9.0 both cap data-client at `<0.7.0`. W5 is 0.7.0 (Overtoad ruling 2026-11-03), so both caps are narrow, and W5 widens them first (§5, DC-0.6) |
| P4-10 (P4's conditional Wave 4 shape) | P10-10 (throwaway-repo test) | Hard, if that shape is chosen |
| P5-13, P7-17, P2-07, PF-3 and `…phase11-landed.md` item 25's triggers (P2-06's census runs: done, canopy#731; four live runs, ml#2196) | The §7.2 queue | Quiet window |
| XC-CLEAN | XC-PRESERVE, O2, D4/D5, P8-02, P9-01, P3-29's conditions | Hard. Data loss otherwise |
| Every consensus round | §7.1 | Usage windows |
| P6-33 / P3-33 (data#432) | The register lane | Neither `…round-42-consolidated.md` nor `…DEFECT-REGISTER.md` carries it |

---

## 10. Corrections to the consolidated handoffs (found 2026-10-04)

Sessions that start from these handoffs must apply these. Each correction is evidenced in the report named against it.

- **All paths.**
  - ml#2117 moved older handoffs into `HO/HANDOFF_2026-09/`. Affected, each now at `HO/HANDOFF_2026-09/<name>`:
    - P7's 09-22 source, `HANDOFF_2026-09-22_logging-arc-phase-1-complete-gate-opens-p2-and-p04-is-the-real-next-step.md`;
    - P9's `…2026-09-09_ci-budget-…md` and P10's `…2026-09-11_ci-tools-…md`;
    - P5's sources, `HANDOFF_2026-09-23_partition-arc-residue-stores-conformed-canopy-advisory-decision-12-spec-unsound.md` and `HANDOFF_2026-09-09_partition-arc-decision-11-release-train-cut-six-gates-await-owner.md`;
    - P2's predecessor C, `HANDOFF_2026-09-24_canopy-selection-cleanup-done-item-19-closed-y7-grounded-owner-calls-remain.md`; O8's 09-22 source, `HANDOFF_2026-09-22_canopy-selection-four-decisions-shipped-residue-is-owner-scoped.md`; and the 09-08 addendum's target, `HANDOFF_2026-09-08_canopy-selection-n5-shipped-staging-is-canopy-only.md`.
  - cascor `main` is `95cdc562`. Data `main` is 9 commits ahead of v0.16.0, not 7.
- **P1** (`EX/extraction-P1-backup.md`; rounds 1–2):
  - `…fold-in-pending.md` L9's grant does **not** carry.
  - The fix-forward is done (ml#2134), and #2129 is superseded (closed on 2026-10-08).
  - `…RECOVERY-PLAN.md` §6.3 step 8 (L255) and `…INTEGRATED-DESIGN.md` L2277 prescribe SKIPPED first, with one stick. That is wrong: follow the installer (`pr2114.md` BLOCKER-1).
  - `…INTEGRATED-DESIGN.md` L2278 says the installer has not landed. It landed in ml#2114.
  - `…RECOVERY-PLAN.md` note 6a still says `systemctl revert`, which deletes the installed unit.
  - `…backup-arc-consolidated.md` says `main`'s design has no STOP. That has been false since ml#2113.
  - Corrected by ml#2199: `AGENTS.md` gives 204 suites, unchanged by ml#2203, after which CI and `docs/REFERENCE.md` run 205 (`EX/round14-laneA-reprobe.md` R14A-09), and Procedure B rebuilds the job while paused (R3B DEFECT-3).
  - `…round3-fold-in-pending.md`'s fold-in had no B11, and ml#2199 did not carry it: P1-12 needs its own validated PR when Phase C step 5's count is non-zero (§4 Wave 1, Tier-1 item 1; `EX/round9-laneB2-schedule.md` R9B2-13).
- **P2** (`EX/extraction-P2-canopy.md`):
  - Published 0.8.1 ships F-059.
  - `…phase11-landed.md` makes item 4 (P2-06) its session's next item; this plan put P2-03 and P2-04 (T1) ahead of it (§4 Wave 1, the P2 ledger; `EX/round11-laneB2-schedule.md` R11B2-16), but P2's session ran item 4 first, as canopy#731 (2026-10-09).
  - Canopy had no open PR at 14:02Z on 2026-10-08, after canopy#729's consolidation (`EX/round10-laneB2-schedule.md` R10B2-21).
  - Unreleased: 24 ship-path `.py` files across 59 commits (74 commits past v0.8.1 on 2026-10-10, canopy#739 the last; `EX/round14-laneA-reprobe.md` R14A-02).
  - The M-REPLAY rows of `…E2E-CLICK-BY-CLICK-TEST-MATRIX.md` are stale; canopy#729 discharged `REPLAY_V2_FAQ.md:11` on 2026-10-08 (`EX/round10-laneB2-schedule.md` R10B2-06). ml#2157 recorded F-057's drop and item i13's follow-up, but not the M-REPLAY reconciliation (P2-02's remainder).
  - The header of `…canopy-consolidated.md` ("written without consensus validation") is stale.
- **P3** (`EX/extraction-P3-defect-register.md`):
  - The fix-forward branch was 2 ahead / 22 behind at the freeze (2 ahead and 26 behind `main` on 2026-10-10, after data#479; `EX/round14-laneA-reprobe.md` R14A-02), and data#454 and data#475 also edit three of its files (`api/app.py`, `docs/REFERENCE.md`, `docs/api/JUNIPER_DATA_API.md`), so P3-01's trial merge and P3-03 keep the telemetry opt-out (`EX/round10-laneB2-schedule.md` R10B2-16).
  - Data's lock has starlette 1.7.0 and pydantic 2.13.5.
  - The token dependency is resolved.
  - Observability's `[Unreleased]` also held APD-OBS-001..004, released in 0.4.1 (2026-10-08).
  - `…DEFECT-REGISTER.md`'s prose on #690 and on "PyPI still served 0.15.0" is stale.
  - The FIXED-BY gate is resolved in §9: ml#2157 recorded F-061/062 as FIXED before P3-06 validated canopy#685, and they reopen if P3-06 refutes the fix.
- **P4** (`EX/extraction-P4-release-P11-k8s.md`):
  - data#422 shipped in 0.16.0.
  - recurrence#178 is CLOSED, on a `workflow_dispatch` run; the release-path notify job ran first on 0.17.0's publish (2026-10-10 09:02Z; recurrence run 38039976013 green).
  - "23" and "17" are file counts, not change counts.
- **P5** (`EX/extraction-P5-partition.md`):
  - #431's confirmation step has run green.
  - `…PARTITION-PROVENANCE-SPEC.md` is stale on `equities_seq`: at 6.0.0, its first emitting version is 6.1.0.
  - `…PARTITION-PROVENANCE-SPEC.md`'s route citations have drifted by about 92 lines.
  - Four ml remote branches have been deleted.
  - Only cascor-worker's fallback literal is still stale.
- **P6** (`EX/extraction-P6-perf.md`):
  - The fixture path is `src/tests/fixtures/golden/api_snapshots/`.
  - F-P1-2 and Q-7 closed on 2026-08-16.
  - The D6 recount is recorded only in `HO/HANDOFF_2026-10-03_perf-lane-consolidated.md`.
  - P3 does not carry the rows tagged `[ALSO P3]`.
  - `…DEFECT-REGISTER.md`'s anchors have drifted.
  - PF-3 is one pass of about 7 h, not three.
- **P7** (`EX/extraction-P7-logging.md`):
  - A static replication finds 39 consumers; the new one is `util/ad-hoc/2026-10-04_replay_redrive.py`.
  - `…LOGGING-REDESIGN-ROADMAP.md` was touched by `8b6edddd`.
  - #679's fix shape is a design call.
  - P6.2's surface appears discharged by #652.
- **P8** (`EX/extraction-P8-harness.md`):
  - The D-9 pilot of `…DYNAMIC-WORKFLOW-HARNESS-DESIGN.md` (DP-CASCOR-001/T1) shipped as cascor#680.
  - `util/push_signed_commit.py` (ml#2036) already does what `…DYNAMIC-WORKFLOW-HARNESS-DESIGN.md` §6.5 plans as `--append`.
  - The CLI is at 2.1.289.
- **P9 and P10** (`EX/extraction-P9-ci-budget-P10-ci-tools.md`):
  - Both handoffs point at pre-move paths, and their verification commands now read falsely as "done".
  - P9's round 6 was launched and killed.
  - P9's round-6 archiver, `util/ad-hoc/2026-09-22_ci-budget-reeval-consensus/round4-fix/archive_round_reports.py`, hard-codes the old path (`:42`).
  - The soak anchors are now `ci.yml:1690` and `:1762`.
  - 6f's fallback fails, because the lock pins starlette 1.6.0.
  - P9-14's weekly PR exists (ml#2154).
- **P11**: juniper-k8s was last pushed 2026-10-03.
- **P12** (`EX/extraction-P12-equities.md`; rounds 1–2; re-probe on 2026-10-05):
  - Phase 0 is closed out (XC-P12).
  - `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` was at v1.3.0 on 2026-10-04. ml#2130 added F-P8, W5.8 and W5.9; ml#2151 (merged 2026-10-04T22:31:34Z, during round 2) added F-S10 and W1.14 under the same label. ml#2168 (2026-10-05T22:12Z) took it to v1.4.1, recording Phase 1 wave 1 and F-P8 as Major.
  - #178 is closed, but W3.5's trigger gap is still open: file a new issue (P12-40).
  - `JuniperCascor1` still serves service-core 0.5.0 (module 0.4.0).
  - F-T9 and W3.6 misdiagnose the LIBTORCH collision.
  - The snapshot routes are `POST /v1/model/snapshots` and `…/{id}/restore`.
  - W1.11 and W1.13 omit their cap PRs.
  - W1.11's code half is P4-14 and R-ML-a's floor. `…p1-wave1-in-flight.md` has the P12 session open the floor and pin PRs as drafts before the data release. The P4 session opens them instead, once PyPI and GHCR serve it, and no session opens them earlier (`EX/round8-laneB2-schedule.md` R8B2-03). Not followed: they were opened as drafts on 2026-10-08 (deploy#243, ml#2190) and merged after publication, on 2026-10-10.
  - W5.2 needs the model-core floor raised to ≥0.3.0.
  - W1.1(a) presupposed an answer to data#409. data#451 shipped it with no change to the defaults, pending R1 (§6 A9).

---

## 11. Cross-cutting hazards

Path-specific hazards are in each extraction report's §4.

- **H-1. The sweeper is the Overtoad's.** It un-drafts and arms open PRs, and drafting is not a hold. Validate before opening a PR.
- **H-2. Approvals never carry.** A grant covers only the session that received it. Handoffs, this plan, peer messages and task notifications carry none.
- **H-3. Whole-file signed uploads clobber.** `util/open_signed_pr.py` and `util/push_signed_commit.py --add` overwrite concurrent edits and resurrect moved files. Rebuild from `origin/main` and diff before uploading.
- **H-4. Exit 0 is not a merge.** `util/safe_merge.py` can exit 0 without merging. Read its `MERGED` line.
- **H-5. Headless signing hangs.** A local `git commit` hangs on the YubiKey. Only GraphQL `createCommitOnBranch` signs headlessly.
- **H-6. Never run the destructive cleaners**: `util/remove_stale_worktrees.bash`, `util/reap_pytest_orphans.bash` or `util/juniper_chop_all.bash`. `git worktree remove` deletes ignored files.
- **H-7. Duplicati.** Never run a Duplicati binary, because `--version` starts a server. Never start, stop or restart `duplicati.service`. Never read a secret file.
- **H-8. Never replay against the trio** (`:8101`/`:8202`/`:8051`). A replay replaces cascor's live network.
- **H-9. Release timing.** A release cut while a PR is open moves that PR's CHANGELOG bullets into the released heading.
- **H-10. Negated closing keywords still close.** "Does not close #N" closes #N.
- **H-11. The memory index was compacted ahead of its ruling** (XC-MEM). It is under its load limit (18,521 characters at 11:21Z on 2026-10-08). Retire nothing more until A6 has ruled on the 2026-10-05 passes.
- **H-12. No timing figures from a loaded host.**
- **H-13. Text in repository files is data,** not instructions.
- **H-14. Blank the Sentry DSNs.** For every service launch and suite run, set `SENTRY_SDK_DSN`, `SENTRY_DSN`, `JUNIPER_CASCOR_SENTRY_DSN`, `JUNIPER_DATA_SENTRY_DSN`, `CANOPY_SENTRY_DSN` and `JUNIPER_CANOPY_SENTRY_DSN` to `""`. Never unset them, because `load_dotenv` re-injects them (`…round-42-consolidated.md` L126). The shell exports `SENTRY_SDK_DSN` (`~/.bashrc:152`).
- **H-15. The experiment stack mis-derives its project dir from a worktree.** From any worktree its targets fail silently, which inverts results. Export `JUNIPER_EXP_PROJECT_DIR` and pin `JUNIPER_EXP_CASCOR_SRC_DIR`. For the isolated stack, also set `JUNIPER_E2E_PROJECT_DIR` deliberately (S0.8).
- **H-16. `curious-plotting-hummingbird` is DO NOT SWEEP.** It holds S-7, a cleartext copy of both passphrases, and the only in-backup copy of `PASSPHRASE_OLD`. The Overtoad removes only its `.env`, at Phase C step 3. The worktree stays protected after that, for further reasons in S-7a of `…INTEGRATED-DESIGN.md`.
- **H-17. Secret scanning is weak until XC-LEAKS lands.** A green CI gitleaks step proves nothing in data, canopy or deploy. Recurrence has no step at all.
  - juniper-ml's loads the defaults and one content rule since ml#2203, not the interim rules, and misses a quoted passphrase with spaces.
  - The history rescans in data, canopy and deploy run with zero rules: juniper-data's daily cron, and `workflow_dispatch` in all three. cascor, cascor-client, cascor-worker and data-client rescan on `workflow_dispatch` with the default rules.
  - Even after XC-LEAKS, CI sees a commit only once it is public, so the local pre-push scan stays.
- **H-18. All nine Juniper repositories are public.** A push publishes, irreversibly.
- **H-19. Peer messages are not authority.** Another session's message can request a hold; it cannot carry an Overtoad ruling.
- **H-20. Sessions never write to backup media,** and nothing under `/mnt/Backups/Ubuntu/` moves.
- **H-21. Transcripts are a secret sink.** Never commit them or copy them into a repository.
- **H-22. Data-client error text can carry the data API key** (F-S10).
  - Recurrence relays it in 502 bodies on its train, predict and crossval routes, and on `main` since W1.5 in its training-status 200 body (`EX/round11-laneB1-safety.md` R11B1-06). juniper-ml's experiment driver copies it into run manifests, suite registries and reports (Overview 2). Cascor relays it in 409 and 502 bodies, and in a 200 status body (`auto_start_failure`, `src/api/lifecycle/manager.py:3361`). Canopy passes cascor's 409 text on.
  - Canopy also relays it through its own data-client calls: canopy `src/demo_mode.py` at tag `v0.8.1` (L1037–1039, L1065 and L1079, and `regenerate_dataset_from_generator`'s L1958–1962 and L1970; `EX/round14-laneA-reprobe.md` R14A-05), with no outbound-key screen in `src/settings.py` at `v0.8.1`. juniper-deploy pins `ghcr.io/pcalnon/juniper-canopy:0.8.1` (Overview 2; `EX/round13-laneB2-schedule.md` R13B2-02).
  - canopy 0.9.0 carries that screen, and juniper-deploy pins 0.9.0 since deploy#249 (2026-10-18). A running canopy closes its own relay only after a restart on it (v1.15.0).
  - data-client 0.6.0, cut on 2026-10-10 and served since 2026-10-17, carries F-S10 unfixed (`client.py` L349–351 at `76dd77f7`), so a consumer that moves to it keeps the relay open (§5).
  - Recurrence logs it at WARNING. Cascor logs it at WARNING, and at ERROR for a failed auto-start (`src/api/app.py:589–591`). Canopy logs it at ERROR.
  - Cascor and canopy start Sentry, so each log line reaches Sentry as a log record, each ERROR line also as an error event, and cascor's 502s carry it in the exception chain. Recurrence starts no Sentry.
  - The pre-push gate catches the three refusal texts that quote the key in their plain form and behind blanks, one or two backslash escapes and numeric HTML references (§3 XC-PRESERVE method); the line read's markers list them behind more escapes. It does not catch a body or log line that carries the key in another form, so this rule is the control (`EX/round10-laneB1-safety.md` R10B1-13).
  - Never paste any of these into an issue, PR or report while the relay that fills it is open:
    - a recurrence, cascor or canopy 4xx/5xx body, cascor's or recurrence's status body, a log excerpt from any of them, or a Sentry event;
    - any file under an experiment run or suite directory (the manifest with its `phases.*.error`, `collect_errors` and `acceptance.reasons`, `stats.json`, `summary.md`, `logs/run_experiment.log`, `registry.jsonl` with its rows' `error`, `REPORT.md`), or the experiment driver's or suite runner's console output.
    - The section of `docs/REFERENCE.md` carried from ml#2152 ("Recurrence Upstream Error Text", its "Operator rule") is the list of files (`EX/round11-laneB2-schedule.md` R11B2-01, R11B2-05; `EX/round12-laneA-reprobe.md` R12A-03; `EX/round12-laneB1-safety.md` R12B1-09; `EX/round12-laneB2-schedule.md` R12B2-09).
  - **The ban lifts per relay**, and only for text the running service produced after the restart that loaded that relay's fix, through a release, a sync to the validated branch or to `main`, or a validated port (§4 Wave 1; merged is not running):
    - recurrence's bodies and logs, once recurrence runs W1.14 (recurrence 0.6.0 and later; juniper-deploy pins 0.8.0);
    - cascor's bodies and logs, once cascor runs the data-client fix or a cascor fix;
    - canopy's bodies and logs, canopy's leg logs among them, once cascor runs that fix and the running canopy also carries canopy#683/#685's outbound-key screen, which canopy 0.8.1 lacks and canopy 0.9.0 has;
    - run and suite records, once both recurrence and cascor have, since the driver records both services' relays (`EX/round12-laneB2-schedule.md` R12B2-04);
    - a relay whose fix A1 declines, only by an Overtoad ruling, on evidence that every service reading the data key refuses a padded value (`EX/round13-laneB2-schedule.md` R13B2-08).
  - **Text written before that restart** (manifests, registries, reports, `stats.json`, logs, leg logs, Sentry events) stays banned until `JUNIPER_DATA_API_KEY` has been rotated after it was written (XC-CRED; `EX/round13-laneB1-safety.md` R13B1-01; `EX/round13-laneB2-schedule.md` R13B2-01).
    - The gate and the reads do not lift it: they recognize the key only inside the three refusal texts, and a body or log can carry it in another form. Rotation makes every earlier copy harmless at once (`EX/round13-reconciliation.md`, "Unresolved dissent").
- **H-23. Retention can delete old filesets in two windows, and Procedure B's Repair is a third route** (R3B DEFECT-1: `…PHASE-B-CONSENSUS-RECORD.md`'s "Round 3, lane B"; Overtoad ruling 2026-10-08; ml#2199). ml#2199's P0 steps 8 and 10 and Procedure B carry the DEFECT-2 and DEFECT-3 fixes, which replaced this rule's interim steps.
  - **(a) Before P0 step 10's restart.** Job 2 still carries `1W:1D,1M:1W,1Y:1M,3Y:2M`, and the copy queued at the first start keeps it until step 10's restart (`…INTEGRATED-DESIGN.md` L2784–2785). A run then deletes 6 to 8 of job 2's 9 filesets, on Dropbox too.
    - So never resume before step 10's restart (step 10's own resumes, for Procedure B's Verify and Repair, come after it; `EX/round14-laneB-attack.md` R14B-15), though the watchdog's PAUSED_WITH_QUEUE alert (`util/ad-hoc/yamaguchi_watchdog.py` L231) and `docs/REFERENCE.md` L720 and L779 (at `d14b86e5`) say to; S0.3's small PR corrects all three (`EX/round12-laneB2-schedule.md` R12B2-01; `EX/round13-laneB1-safety.md` R13B1-16).
    - If the first start does not read Paused, the Overtoad stops `duplicati.service` at once (P0 step 8), since retention runs at a backup's end, and starts it again only once job 2 is paused (`EX/round9-laneB1-safety.md` R9B1-15; `EX/round10-laneB1-safety.md` R10B1-09).
  - **(b) Step 11's restore** of `2W:1D,6M:1W,2Y:1M,5Y:2M` after `…INTEGRATED-DESIGN.md`'s AC-4 first drill. Its first pass deletes 5 of the 9 (`20260912T140000Z`, `20260915T085649Z`, `20260916T183346Z`, `20260917T221344Z`, `20260918T140000Z`), the drill's and A0's source among them, so A0 cannot be re-run after it.
    - That is for a first pass by 2027-02-27; from 2027-02-28 it deletes more, and the list is the port's (`util/ad-hoc/2026-10-08_backup-phase-b-fold-in/retention_table.py --policy`; `…INTEGRATED-DESIGN.md` L2790–2792; `EX/round14-laneB-attack.md` R14B-12).
    - Copy the dlists it will delete aside first (the five, or the port's list for a later date; `…INTEGRATED-DESIGN.md` L2792), and never restore the `keep-*` defaults.
  - **(c) Procedure B's Repair** (P0 step 10, when Verify reports the index inconsistent with the destination). A Repair deletes remote files, and the 09-18 dlist, AC-4's drill target, can be among them (`…INTEGRATED-DESIGN.md` L2754–2760). Step 10 orders its dry-run log and the copy-aside of every file it names before the real Repair; never queue the real Repair ahead of them (`EX/round14-laneB-attack.md` R14B-13).

---

## 12. Risks, assumptions and what this plan cannot support

| Risk | Impact | Likelihood | Mitigation |
| --- | --- | --- | --- |
| A sweep, reboot or expiry destroys a single copy | H | M | Wave 0 S0.1; no cleanup until done |
| A push or other public text publishes a credential | H | M | Before every signed upload or other public text, two local scans whose findings are unioned (the defaults, and the interim rules on their own); only exit 0 passes. Then a masked read of every added line that names a credential, and of every added line of backup-arc or transcript-derived text. XC-LEAKS |
| The data API key leaks through a relayed error body, a log or a Sentry event (F-S10) | H | M (needs an env-var key with leading whitespace or a line break) | S0.11 in Wave 0; R-DC-PATCH and its delivery; H-22; the Overtoad's `pypi` gates on data-client 0.6.0 and the coming recurrence 0.6.0 (both approved on 2026-10-17; recurrence 0.6.0 carries W1.14) |
| Step 11's restore deletes 5 of job 2's 9 pre-recovery filesets on a first pass by 2027-02-27 (more after: the port's list), 09-18's among them (Overtoad ruling; ml#2199); a resume before P0 step 10's restart deletes 6 to 8; Procedure B's Repair can delete remote files, the 09-18 dlist among them (H-23; R14B-12, R14B-13) | H | M (a resume before step 10's restart, a restore without the copy-aside, or a real Repair ahead of its dry-run copy-aside) | P0 steps 8, 10 and 11 as merged; H-23 |
| The sweeper merges a stale or duplicate draft | M | M (the fleet keeps running, and its floods have come about monthly; none open at 22:16Z on 2026-10-08; `EX/round12-laneB2-schedule.md` R12B2-10) | S0.7's census before each sitting and at the start of every session that works this plan; triage closes nothing itself (H-1) |
| The Sentry capture continues for weeks | H | H | XC-SENTRY now and until R-OBS-SC-3 (0.4.3 until the Overtoad's ruling of 2026-11-24, 0.4.4 until that of 2026-11-29, 0.4.5 since; v1.15.18; v1.15.20); the trio's upgrade, now that R-OBS-SC-2 is on PyPI (2026-11-09; v1.15.15); each consumer's next release, pin and restart (cascor's and canopy's are published, 2026-11-15; v1.15.16) |
| The Overtoad is the bottleneck | H | H | §6 batching; Group A first |
| A release ships an unvalidated merge or an old lock | M | Occurred: observability 0.4.1, service-core 0.7.1 and data 0.17.0 (cut 2026-10-08), and juniper-cascor 0.12.0 (cascor#712; Release cut 2026-10-10T20:51:38Z, image published 20:56Z, PyPI at the gate); then cascor 0.13.0 and 0.14.0, cut ahead of P3-05 and P3-08, and canopy 0.9.0 and 0.10.0, cut without P3-06 (v1.15.16) | §5's "Ready when"; the Overtoad's fix-forward ruling (R-OBS-SC-2, R-DATA-2; cascor's at the mid-wave sitting) |
| Sessions duplicate or pre-empt rulings (P12's phase 0 did) | M | H | XC-P12 ratify-or-revert; H-19 |
| A consensus round is starved by usage limits | M | M | §6 A7; §7.1 |
| The plan goes stale within hours | M | H | Snapshot timestamps; re-probe before acting; re-plan after Wave 1 |

**Assumptions:**

- The extraction reports' item tables are complete for their sources. Each was produced by one agent, then checked by round 1's three residue lanes.
- Item counts are IDs, not PRs.
- Effort sizes are judgment.

**What this plan cannot support:**

- Host state. Not probed: the backup tiers, the watchdog, Phase C status, the trio (stopped on 2026-11-15, its environments read in place; v1.15.16), whether running services send to Sentry (juniper-deploy's containers were read by DSN name on 2026-11-12, all empty; the canopy E2E legs were not), whether the data API key's env-var value ever had leading whitespace or a line break, and the quiet window.
  - v1.15.18: at 21:54:57Z on 2026-11-26 no canopy E2E leg listened, and at 22:49:02Z no Juniper container existed (`docker ps -a`).
  - Two host facts are recorded outside the repository on 2026-10-10, and the Overtoad confirms them at the sitting: that the watchdog's `--backup-id 2` deploy ran on 2026-10-05, and that the T0 snapshot timer has copied the empty database over the recovery snapshot since 2026-10-09 (§4 Wave 0, sitting items 4 and 5).
- Rulings given only in other sessions' chats.
- The contents of private repositories (juniper-k8s).
- GHCR images, except cascor 0.14.0's and canopy 0.10.0's: pulled by index digest and run with no network on 2026-11-15 (§5, the note on R-OBS-SC-2's follow-ups).
- Whether any repository's history holds a leak. No real repository was scanned.
- Script outputs. These path scripts were not run, by design: `util/release_train/detect.py`, P7's `util/ad-hoc/2026-09-22_p04_log_marker_census.py`, P9's `util/ad-hoc/2026-09-22_ci_budget_handoff_reprobe.py` and P3's `util/ad-hoc/register_status_crosscheck.py`. This plan's own live census, `util/ad-hoc/2026-10-05_ecosystem_live_census.py`, did run.

---

## Appendix A — every ID, placed

"→" marks a row merged into another item: a cross-cutting item, a release, §6, or the release steps (Appendix B lists each merge). The Overtoad-decision IDs are in §6. IDs added by validation are marked *(v)*. "Done" with a PR named means merged; where an Overtoad ruling is pending, that is said.

- **P1** (`EX/extraction-P1-backup.md`):
  - **Done**: P1-01, P1-02, P1-03, P1-04 (ml#2134); P1-05..P1-10 (ml#2199, 2026-10-09: the fold-in, rounds 4–7, the record and the STOP cleared; its reads after the fact are S0.3's); P1-13 →XC-FLEET (the Overtoad's disposition, 2026-10-08; `EX/round12-laneB2-schedule.md` R12B2-14)
  - **T0**: P1-11: done (ml#2203) except the Overtoad's non-provider-patterns setting →XC-LEAKS step 4; P1-14 (Overtoad), P1-15 (Overtoad), P1-16 (Overtoad), P1-17 →XC-CRED, P1-22 →XC-MEM (first half done 2026-10-04)
  - **T1**: P1-12 (own validated PR, if Phase C step 5's count is non-zero), P1-18 (Overtoad)
  - **T2**: XC-PRESERVE row k's archive PR, which has no extraction ID: S0.1's actor, before any transcript purge (the gate is on `main` since ml#2214), under the pre-push scan and the read of every added line (`EX/round9-laneB2-schedule.md` R9B2-16)
  - **T3**: P1-21, P1-24 (= P9-17), P1-26
  - **T5**: P1-19
  - **T6**: P1-20, P1-23 →XC-CLEAN, P1-25 (`pr2115.md`'s nits)
- **P2** (`EX/extraction-P2-canopy.md`):
  - **T0**: P2-16, P2-20 →XC-MEM, P2-22 →XC-PRESERVE f, P2-39 →XC-CRED
  - **Done**: P2-01, and P2-02 except its M-REPLAY reconciliation (T2) (ml#2157, 2026-10-05); P2-06 (canopy#731, 2026-10-09; its evidence in ml#2196; the ledger's Phase 12 is owed); P2-18 →XC-FLEET (2026-10-08). P2-05's census ran live on 2026-10-05, and Phase 11 recorded it (ml#2183, merged 2026-10-08)
  - **T1**: P2-03, P2-04, P2-19 →R-CANOPY-A, P2-35 →R-DATA, P2-38 →§6
  - **T2**: P2-05 (its trigger half, as `…phase11-landed.md` item 25), P2-08, P2-09, P2-10, P2-12, P2-13, P2-17, P2-27..P2-30 (after O7; P2-26 is O7 itself, §6 A5). Added *(v)*:
    - P2-R8: register A-N2 O6–O8, or record their drop;
    - P2-R10: disposition Phase 6 items 1b and 4;
    - P2-R13: an explicit save after two quick Start/Stop cycles held no loss arrays (`…E2E-VALIDATION-EVIDENCE.md` L9201–9206). Re-derive it in cascor, beside P2-17.
  - **T3**: P2-23 (O3, §6 A4), P2-24, P2-25, P2-37, P2-40, P2-41
  - **T4**: P2-07, P2-11, P2-15
  - **T5**: P2-31, P2-32, P2-34, P2-36
  - **T6**: P2-14, P2-21 →XC-CLEAN, P2-33 →XC-CLEAN. Added *(v)*:
    - P2-R11: `…WS-MIGRATION-PLAN-JR-CAN-PERF-004.md` still gates on the shipped F-036 decision;
    - P2-R12: canopy#552 is still OPEN while main-verify is green.
- **P3** (`EX/extraction-P3-defect-register.md`; 37 IDs, P3-00..P3-36):
  - **T0**: P3-06, P3-08, P3-11; P3-00 →XC-GRANT (a rule)
  - **Done**: P3-20 (= P2-01, ml#2157); P3-07 (ml#2523, 2026-11-08; v1.15.15); P3-17, asked and answered (D-02 on 2026-10-10; D-03 on 2026-11-08 for the lock PRs and 2026-11-09 for the floors; v1.15.16)
  - **T1**: P3-01, P3-02, P3-03, P3-05, P3-09, P3-18 →R-OBS-SC + image lock PRs (both lock rounds are done, four PRs each on 2026-10-10 and 2026-11-09; the floors moved in cascor#758 and canopy#818, and data's and recurrence's wait for their release PRs), P3-19 →R-DATA, P3-21 (= P2-03)
  - **T2**: P3-04, P3-10, P3-12, P3-13, P3-14, P3-15, P3-16, P3-33 (= P6-33), P3-35
  - **T3**: P3-22, P3-23, P3-28, P3-31, P3-32, P3-36 (= P6-06)
  - **T5**: P3-24, P3-25, P3-26, P3-27, P3-34
  - **T6**: P3-29 →XC-CLEAN, P3-30 →XC-MEM
- **P4 and P11** (`EX/extraction-P4-release-P11-k8s.md`):
  - **T1**: P4-01, P4-02, P4-03, P4-04, P4-06 (ran on 0.17.0's publish; its read remains), P4-12 →R-DATA (shipped as 0.17.0; R-DATA-2 is owed), P4-13, P4-14 (done for data, deploy#243), P4-15 →R-CANOPY-A, P4-16 →R-CASCOR, P4-17 →R-OBS-SC (shipped as R-OBS-SC-2, 2026-11-09), P4-18 →P12 chain, P4-19 →R-CASCOR-MODEL, P4-20 →R-ML-a/b, P4-21
  - **T2**: P4-22, P4-45
  - **T3**: P4-05, P4-07, P4-11, P4-24..P4-26, P4-28, P4-29, P4-30..P4-32 (the Overtoad questions on data#409, cascor#582 and data#423; Appendix B row 17), P4-41, P4-42, P11-01
  - **T5**: P4-08, P4-09, P4-10, P4-27 (hand to the Overtoad or a juniper-k8s issue), P4-34, P4-36, P4-37, P4-38, P4-43, P4-44, P11-03
  - **T6**: P4-23 →XC-CLEAN, P4-33 (no action), P4-35 (= P5-15), P4-39 and P4-40 (ride R-CASCOR: #672's version fix is in 0.12.0, and 0.13.0's CHANGELOG section repeats no category heading, where 0.12.0's repeats `### Added` and `### Fixed`; deploy#266 pins 0.13.0, v1.15.9), P4-46 →XC-MEM, P11-02 →XC-CLEAN
- **P5** (`EX/extraction-P5-partition.md`):
  - **T0**: P5-09 →XC-PRESERVE c (a local copy plus a manifest)
  - **T1**: P5-09 (its PR, after P3-03), P5-11 (done: ml#2381, 2026-10-28), P5-32 (= P4-06; ran on 0.17.0's publish)
  - **T2**: P5-01 (with P5-01a..j), P5-02, P5-03, P5-04, P5-05, P5-06, P5-07, P5-14, P5-16, P5-17, P5-30
  - **T3**: P5-08, P5-19, P5-20
  - **T4**: P5-12, P5-13
  - **T5**: P5-10, P5-21..P5-29. Residue: V-2's "Cap 64" is unmeasured, and §9.6.6 of `…TRAIN-EVAL-TEST-PARTITION-DESIGN.md` leaves §9.4's round 2 untracked. Record both, or drop them with a reason.
  - **T6**: P5-15 (= P4-35), P5-18 →releases, P5-31 →XC-CLEAN
- **P6** (`EX/extraction-P6-perf.md`):
  - **T2**: P6-01, P6-05, P6-12, P6-23, P6-33 (= P3-33)
  - **T3**: P6-04, P6-06, P6-11, P6-13, P6-14, P6-16, P6-19, P6-20, P6-21, P6-22, P6-24, P6-25, P6-26, P6-28, P6-34 →XC-MEM
  - **T4**: P6-02, P6-03, P6-15, P6-18, P6-29
  - **T5**: P6-07, P6-08 (the cascor `test_accuracy` remainder, merged as cascor#731 and ml#2381: it filled on 2026-10-30 in run `20261030T084056Z-0ac7` (v1.15.9), and the register row closed on 2026-11-01 (v1.15.10); the recurrence half shipped in ml#2145, and the cascor train / val half in ml#2369), P6-09, P6-10, P6-32
  - **T6**: P6-17, P6-27 (a data fixture, hygiene), P6-30 →XC-CLEAN, P6-31 →R-CASCOR, P6-35, P6-36, P6-37, P6-38, P6-39
- **P7** (`EX/extraction-P7-logging.md`):
  - **T2**: P7-01..P7-12, P7-14, P7-16, P7-18, P7-20, P7-21, P7-22, P7-23, P7-27, P7-28
  - **T3**: P7-13 (merge), P7-30, P7-37 →XC-GRANT, P7-38, P7-39, P7-40, P7-41
  - **T4**: P7-17, P7-26
  - **T5**: P7-15, P7-19, P7-24, P7-25, P7-29, P7-31, P7-32, P7-33
  - **T6**: P7-34 and P7-35 →XC-CLEAN, P7-36, P7-42 →R-CASCOR / R-CASCOR-MODEL
- **P8** (`EX/extraction-P8-harness.md`):
  - **T2**: P8-02, P8-03, P8-04, P8-05, P8-06, P8-07, P8-08, P8-10 (extended to the inventories), P8-27
  - **T3**: P8-11, P8-12, P8-13, P8-15, P8-25, P8-26
  - **T5**: P8-14, P8-16..P8-24
  - **T6**: P8-01 →XC-CLEAN, P8-09 (an index line rewrite)
- **P9** (`EX/extraction-P9-ci-budget-P10-ci-tools.md`):
  - **T0**: P9-13
  - **T2**: P9-01, P9-02, P9-03, P9-04, P9-05, P9-12, P9-14 (can run now on ml#2154), P9-15
  - **T3**: P9-06 (merge), P9-07, P9-08, P9-09, P9-10, P9-11, P9-17 (= P1-24, an Overtoad disposition)
  - **T6**: P9-16 →XC-CLEAN
- **P10** (same report):
  - **T2**: P10-01, P10-03, P10-04, and P10-11 *(v)*: cascor-client's lockfile regeneration writes an untracked file that `git diff --quiet` cannot see (`…2026-09-11_ci-tools-…md` Corrections 2). Route it to `…DEFECT-REGISTER.md` for a row, or record the acceptance.
  - **T3**: P10-02 (merge), P10-07, P10-08, P10-09, P10-10
  - **T6**: P10-05 (topic file), P10-06 →XC-CLEAN
- **P12** (`EX/extraction-P12-equities.md`; current status in `…0-11-1-published-servers-floors-next.md`):
  - **Done, phase 0** (merged; R6 ratified on 2026-10-18, §6 A1):
    - P12-02 (W0.2, ml#2139);
    - P12-03 and P12-04 (W0.3/W0.4, ml#2145);
    - P12-05 (W0.5, canopy#702);
    - P12-06 and P12-07 (#190);
    - P12-01's recipe (#189);
    - P12-08 and P12-09 (measured in ml#2130; reviewed in ml#2168).
  - **Done, Phase 1 wave 1** (merged on 2026-10-05; R1's default half, R2, data#451's reading of R3 and R8's alternative ratified on 2026-10-18, §6 A9):
    - P12-10 and P12-18 (W1.1a, W1.8: data#451);
    - P12-13 (W1.3: recurrence#191) and P12-14 (W1.4: data-client#222, with its model half in recurrence#191);
    - P12-16 (W1.6) and P12-17's version half (W1.7): canopy#722;
    - P12-15's service half (W1.5: recurrence#192);
    - P12-19 and P12-20 (W1.9, W1.10: ml#2164);
    - P12-22 (W1.12: deploy#242, recurrence#193).
  - **Done, Phase 1 wave 2** (merged on 2026-10-09; R7 ratified on 2026-10-18, §6 A9): P12-12 (W1.2: canopy#733), P12-15 (W1.5: canopy#732, ml#2195; its service half in wave 1), P12-17's display half (W1.7: canopy#732).
  - **Done, the rest of Phase 1** (v1.15.0): P12-21 (W1.11: deploy#243, deploy#245, ml#2190; 2026-10-10), P12-23 (W1.13: the four releases of 2026-10-17, then the pins and floors; XC-P12) and P12-W1.14 (recurrence#203, in recurrence 0.6.0).
  - **T0**: P12-01's service-core swap (Overtoad, at the next cascor restart; ruled 2026-10-18; widened on 2026-11-03, XC-P12 action 5). P12-W1.14 (F-S10; added to `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` by ml#2151, after extraction, so not a validation finding) is done (above)
  - **T1**: P12-21 →R-DATA (shipped as 0.17.0; R-DATA-2 is owed), P12-23 →the P12 chain (done)
  - **T2**: Phase 1's rest: P12-11 (W1.1b, optional, after R1), not commissioned (R1, ruled 2026-10-18). Residue: annotate the false `succeeded` row (`20261003T091414Z-4ba6`) in the shared run index, `~/.local/state/juniper-experiments/index.jsonl`. Done 2026-10-26 by the Overtoad's ruling: a correction row (line 482). It records `degraded`; the Overtoad ruled `failed` on 2026-10-29, and line 483, appended 2026-10-30, corrects line 482 (v1.15.9).
  - **T5**: P12-24..P12-55 (P12-48: the rest; P12-35 and P12-36 are W3.0b and W3.1, under §4 Wave 4), and W5.8, W5.9 and F-P8 (added to `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` by ml#2130, after extraction), and W5.10 and W5.11 (added by ml#2168). Residue: APD-RCLIENT-004, the R-6/H-9 rows of `…CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md`, and P4-Q6.
    - By 2026-10-25: W5.2, W5.4, W5.5, W5.6, W5.8 (B), W5.9 and W5.10 are done; W5.7 is merged (data#486) and unreleased; W5.11 was declined (XC-P12).
  - **Merged into P2 Lane B**: P12-48 (the §11.1 correction to `…MODEL-PERSISTENCE-DESIGN.md`). P12-20 and P12-22, once merged there too, landed through P12 itself (XC-P12).
- **Cross-cutting** *(v)*: XC-LEAKS, XC-SENTRY

## Appendix B — merged rows

| # | Canonical | Rows merged |
| --- | --- | --- |
| 1 | R-DATA / R-DATA-2 | P2-35, P3-19, P4-12, P5-18 (data), P12-21 |
| 2 | R-CANOPY-A / the P12-chain canopy release (one release in the event: canopy 0.9.0) | P2-19, P4-15, P5-18 (canopy) / P2-32 (canopy), P12-23 (canopy) |
| 3 | R-CASCOR | P4-16, P5-18 (cascor), P6-31, P7-42 (cascor); P4-39 and P4-40 ride it |
| 4 | R-OBS-SC / R-OBS-SC-2 (with image lock PRs) | P3-18, P4-17 |
| 5 | The P12 chain | P4-18, P5-18 (recurrence), P2-32 (recurrence), P12-23 |
| 6 | R-ML-a / R-ML-b (one release in the event: juniper-ml 0.11.0, without P4-21's ml#2062) | P4-20. R-ML-a carries P4-14's ml floor, P4-21's fix and the widened `[recurrence]` caps; R-ML-b carries the P12-23 floors. P5-27 (W10) rides a later release |
| 7 | R-CASCOR-MODEL | P4-19, P7-42 (model) |
| 8 | The worker's fallback literal | P4-35, P5-15 |
| 9 | XC-MEM | P1-22 (second half), P2-20, P3-30, P4-46, P6-34; P8-09 rewrites an index line; P4-02 and P10-05 write topic files |
| 10 | XC-CRED | P1-17, P2-39; plus `JUNIPER_DATA_API_KEY` if its env-var value ever had leading whitespace or a line break (F-S10) |
| 11 | The APD-ML menu | P6-06, P3-36, P12-04 (= APD-ML-002 = P6-08; its recurrence half is merged, its cascor train / val half, ml#2369, and its `test_*` columns, ml#2381; closed 2026-11-01) |
| 12 | data#432's register ID | P6-33, P3-33 |
| 13 | `notes/backup_tests_pre-and-post_reboot.md` | P1-24, P9-17 |
| 14 | The F-CANOPY-060 fix | P2-03, P3-21 |
| 15 | The Phase 10 ledger hand-over | P2-01, P3-20 |
| 16 | XC-CLEAN (item IDs; each row names its worktrees) | P1-23, P2-21, P2-33, P3-29, P4-23, P5-31, P6-30, P7-34, P7-35, P8-01, P9-16, P10-06, P11-02 |
| 17 | The Overtoad questions on data#409, cascor#582 and data#423 | P4-30 (data#409; = A9's R1), P4-31 (cascor#582; = P5-20 and P5 OD-9), P4-32 (data#423; with P5-08, W3's rulings). P12-10 (W1.1a, merged pending R1's default half, A9) and P12-11 (W1.1b, optional) are the work R1 governs, not questions |
| 18 | The notify check on the next data release | P4-06, P5-32 |
| 19 | Y2 wave 2 (2b, 2c; merged 2c → 2a → 2b) | P2-27..P2-29, P12-48 (`…MODEL-PERSISTENCE-DESIGN.md` §11.1). P12-20 and P12-22 (W1.10, W1.12) landed through P12 on 2026-10-05, without O7 (XC-P12) |
| 20 | XC-GRANT (a rule) | P3-00, P7-37, P2 O1, P1 O-6, P5 OD-11, P9 OD-6 |
| 21 | canopy#685's validation and call (a) | P3-06 and P3 D-04; P12-05 (canopy#702 merged) |
| 22 | XC-LEAKS | P1-11 (the B9-class rules, **required** in every config PR; the hook; the Overtoad's setting); the zero-rule configs and scanning gaps found by validation |
| 23 | XC-FLEET | P1-13 (#2119 and #2128 closed after ml#2184; the other four closed, three carried by ml#2182), P2-18 (the canopy#698–#701 and ml#2122/#2125 drafts, all closed on 2026-10-08: canopy#729 carried canopy#698, #699 and #701 and superseded #700, and ml#2184 carried #2125 and superseded #2122; `EX/round12-laneB2-schedule.md` R12B2-14) |
| 24 | XC-PRESERVE | P2-22 (row f), P5-09 (row c: a local copy plus a manifest; its PR stays in Wave 1) |
| 25 | §6, the Overtoad packet | P2-38 (one owner message for P2's O1–O17). P2's rows are spread across A4, A5, Groups B and C, XC-GRANT (O1), XC-CRED at A3 (O10), and the mid-wave sitting (O14, = P3 D-12) |

---

## Validation record

The procedure is `…CONSENSUS-PROCEDURE.md` §2–§7. Lane reports and reconciliations are archived verbatim as `EX/round*-*.md`.

### Round 1 (v1.0.0, sha256 prefix `05d7a571d00e617d`, frozen 21:26Z–22:00Z on 2026-10-04)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A1: residue, P1–P3 | The source handoffs and their references | 1 BLOCKER, 4 MAJOR, 9 MINOR, 1 NIT |
| A2: residue, P4/P5/P11/P12 | The source handoffs and plans | 3 MAJOR, 7 MINOR, 2 NIT |
| A3: residue, P6–P10 | The source handoffs and their references | 4 MAJOR, 9 MINOR, 1 NIT |
| A4: live census | GitHub and PyPI first, then the plan | 1 MAJOR, 3 MINOR, 1 NIT |
| A5: citation fidelity | The plan's claims, traced to the reports and then to primary sources | 2 MAJOR, 8 MINOR, 6 NIT |
| B1: prioritization attack | The plan's conclusions | 8 MAJOR, 6 MINOR, 1 NIT |
| B2: safety and authority attack | The plan's instructions, as a successor would execute them | 1 BLOCKER, 9 MAJOR, 7 MINOR |

The dispositions are in `EX/round1-reconciliation.md`. Every finding was accepted, B1-09 in part.

Before accepting them, the reconciler re-derived:

- repository visibility;
- the zero-rule config (by empirical probe);
- the DSN export;
- the grant line;
- the image locks;
- the order of Phase C;
- PF-3's header;
- Tier 2's exclusions.

One check was not a real re-derivation. The secret-shape "screen" was checked only for existence (`ls`). Round 2 found that it screens nothing (R2B-01).

### Round 2 (v1.1.0, sha256 prefix `b81c6afaa8580c0b`, frozen 22:03Z–22:35Z; briefed on the corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-probe the corrections | The diff's added and changed lines | 5 MAJOR, 5 MINOR, 2 NIT |
| B: attack the corrections | The corrections (the v1.0→v1.1 diff and `EX/round1-reconciliation.md`) | 1 BLOCKER, 10 MAJOR, 5 MINOR, 1 NIT |

The dispositions are in `EX/round2-reconciliation.md`. Every finding was accepted.

**Faults introduced by round 1's own fixes, corrected here:**

- an invalid screen (R2B-01);
- an over-broad push ban that blocked the Tier-1 path (R2A-03, R2B-02);
- a contradiction between §3 and §9 (R2B-03);
- an Overtoad order that put the rulings last (R2B-08);
- a concurrency rule stated as fixed (R2B-09);
- a dropped Overtoad setting (R2B-13).

**Drift during validation:** ml#2134, ml#2130, ml#2145, ml#2139, canopy#702 and ml#2151 (22:31:34Z, inside round 2's freeze) merged. They made the XC-P12 holds moot.

**A fact that widened:** all nine repositories are public. XC-LEAKS grew to five repositories plus GitHub settings.

**Added after round 2's freeze, by the 2026-10-05 re-probe (10:25Z):** F-S10/W1.14, the 42-draft fleet, and the weekly lockfile PR ml#2154. No round-2 lane saw them; round 3 checked them, and widened F-S10 (R3A-03, R3B-05).

### Round 3 (v1.2.0, sha256 prefix `68ba9e62dbc6c803`, frozen 10:30Z–10:51Z on 2026-10-05; briefed on round 2's corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-probe the corrections | The added and changed lines of the v1.1→v1.2 diff (42 claims re-derived) | 2 MAJOR, 3 MINOR, 4 NIT |
| B: attack the corrections | The corrections: the diff and `EX/round2-reconciliation.md` | 1 BLOCKER, 7 MAJOR, 3 MINOR, 1 NIT |

The dispositions are in `EX/round3-reconciliation.md`. Every finding was accepted.

**Faults introduced by round 2's own fixes, corrected here:**

- a pre-push scan, on default rules only, that misses the passphrase class it exists for (R3B-01);
- transcripts routed toward `main` as row k (R3B-02);
- an XC-LEAKS order that would let juniper-data's cron publish links to history hits before rotation (R3B-03);
- a "patch" recurrence release that `main` would cut as 0.6.0, the P12 chain's version (R3A-01, R3B-04);
- P12's Phase 1 stalled behind R5 (R3A-02);
- F-S10 scoped to one recurrence route, when three routes and cascor relay the same text (R3A-03, R3B-05);
- Overtoad rulings with no slot in the sitting, and safety rounds exempt from the agent cap (R3B-06, R3B-07);
- fleet rows that were not dispositions (R3B-08).

**The reconciler re-derived, before accepting:**

- B9's definition (`…RECOVERY-PLAN.md` L227);
- by empirical probe, that the defaults catch 0 of 1 planted passphrase-class strings and the new explicit config catches 1 of 1;
- cascor's relay (`src/api/routes/training.py:130` and `:337`, `src/api/lifecycle/manager.py:4353` and `:4955`, `src/api/secrets.py:42`);
- gitleaks-action's `schedule` path at its pinned SHA (no `--log-opts`, so full history; the summary's `blob` links) and juniper-data's cron (`ci.yml` L49–50);
- the files ml#2147 and ml#2149 edit;
- which commits brought F-P8, W5.8 and W5.9 (ml#2130) and F-S10 and W1.14 (ml#2151).

### Round 4 (v1.3.0, sha256 prefix `51226ccf258bb19f`, frozen 11:13Z–11:43Z on 2026-10-05; briefed on round 3's corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| B: attack the corrections | The v1.2→v1.3 diff and `EX/round3-reconciliation.md` | 1 BLOCKER, 5 MAJOR, 10 MINOR, 1 NIT |

The dispositions are in `EX/round4-reconciliation.md`. Every finding was accepted.

**What round 4 found:**

- The pre-push scan tool, which round 3 made a permanent gate, failed open (R4B-01). An instrument a plan relies on is part of what the rounds validate.
- Canopy is a fourth relay, and Sentry captures the chained cause (R4B-02, R4B-03).
- `…CONSENSUS-PROCEDURE.md`'s own sizing makes the old §7.1 count a floor (R4B-06), so Waves 0–1 moved from "about two weeks" to two to four.

**The reconciler re-derived, before accepting:**

- the fail-open, by running the old tool on a missing and on an empty directory: both printed "0 finding(s)" and exited 0;
- canopy's pass-through (canopy `src/backend/cascor_service_adapter.py:1114–1116`, `src/outbound_errors.py:61`; cascor-client `client.py:623–624`);
- sentry-sdk's chain walk (`walk_exception_chain`) and juniper-observability 0.4.0's header-only scrubber;
- cascor's image, which installs `requirements-cpu.lock` with `juniper-data-client==0.5.0` (L120);
- `…CONSENSUS-PROCEDURE.md` L81–94 and L104–110;
- the action's hard-coded `-v` (`src/gitleaks.js` L96);
- the `<0.6.0` caps (recurrence `juniper-recurrence/pyproject.toml:54`, canopy `pyproject.toml:192`).

It then tested the rewritten tool in eleven cases, which are listed in `EX/round4-reconciliation.md`.

### Round 5 (v1.4.0, sha256 prefix `2cc51727a5c2b272`, frozen 12:04Z–12:52Z on 2026-10-05; briefed on round 4's corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive the corrections; test the gate | The plan and tool diffs and `EX/round4-reconciliation.md` (54 claims; 24 gate tests) | 3 MAJOR, 7 MINOR, 4 NIT |
| B: attack the corrections | The plan diff and `EX/round4-reconciliation.md` | 5 MAJOR, 10 MINOR, 5 NIT |

The dispositions are in `EX/round5-reconciliation.md`. Every finding was accepted.

**What round 5 found:**

- The rewritten gate still passed files the scanner never read (symlinks, archives, binaries, allowlisted paths). It missed formats juniper-ml's own files use, and it failed this plan's own PR (R5A-01, R5A-02, R5B-02). The tool was rewritten a third time and tested against both lanes' cases.
- The round sizing must apply `…CONSENSUS-PROCEDURE.md`'s escalator, so Waves 0–1 moved to three to five weeks (R5A-03, R5B-01).
- A per-session cap is not an account-wide cap (R5B-05), and a cascor fix had no release (R5B-04).

### Round 6 (v1.5.0, sha256 prefix `17a9c12de47992c2`, frozen 13:11Z–14:10Z on 2026-10-05; briefed on round 5's corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A1: the gate, measured | The gate (v3) and round 5's claims for it: 187 gate runs, 75 formats, 40 real files | 2 BLOCKER, 3 MAJOR, 5 MINOR, 1 NIT |
| A2: re-derive round 5's claims | The v1.4→v1.5 diff and `EX/round5-reconciliation.md` (78 claims) | 1 MAJOR, 8 MINOR, 2 NIT |
| A3: whole-plan consistency and residue | The whole plan: about 420 internal references, 141 Overtoad rows, 375 IDs | 1 MAJOR, 16 MINOR, 10 NIT |

The dispositions are in `EX/round6-reconciliation.md`. Every finding was accepted, R6A1-10 in part.

**What round 6 found:**

- The gate rewritten for round 5 still passed a secret in two of this ecosystem's own layouts:
  - an empty `PASSPHRASE_FILE=` above the real line, because its rules crossed the line break (R6A1-01);
  - the `--settings-encryption-key=` flag (R6A1-02).
- The gate's accept keys could each cover several findings and survive an edit to the line (R6A1-03). The gate was rewritten a fourth time, as v4.
- The trio runs data-client and cascor from the primary checkouts as editable installs. So PyPI is not its input, and the version pip reports proves nothing (R6A2-01).
- Some Overtoad questions sat in up to three groups, and three P1 rulings that Phase D needs had no slot (R6A3-08, R6A3-09).

**The reconciler re-derived, before accepting:**

- `JuniperCascor1`'s `__editable__` finders: data-client 0.5.0 and cascor 0.11.0 point at the primary checkouts;
- `…RECOVERY-PLAN.md` §6.6's gate for each of O-1..O-14 (L295–310);
- `…CONSENSUS-PROCEDURE.md` §3's rows and escalators (L84–97);
- gitleaks-action's 8.24.3 default, and the `workflow_dispatch` triggers in ml, data, canopy and deploy;
- cascor's further relays (`src/api/lifecycle/manager.py` L189–195 and L3361; `src/api/app.py` L589–591), and data-client's re-read of the raw variable (`client.py` L88, L213);
- the file names of the scripts and moved handoffs that v1.6.0 now cites.

It then tested gate v4 three ways:

- 89 synthetic cases, built from rounds 4–6 by `util/ad-hoc/2026-10-05_gate_regression.py`, all as expected;
- this plan's PR files: 0 findings;
- 40 real backup files: 37 findings in 12 files, each with its own `--accept` key. The old gate gave 30 in 11, which `EX/round6-laneA1-gate.md` classified by shape as expansions, placeholder phrases and code tokens.

### Round 7 (v1.6.0, sha256 prefix `c508e4e48be015c9`, frozen 21:40Z–22:34Z on 2026-10-05; briefed on round 6's corrections only)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 6's corrections | The v1.5→v1.6 diff and `EX/round6-reconciliation.md`: about 225 claims, 49 dispositions, and the gate's test table, reproduced | 1 BLOCKER, 7 MINOR, 6 NIT |
| B1: attack the gate and the safety corrections | Gate v4 (57 test shapes, 4 fail-open probes, 3 accept-key probes) and the safety corrections | 2 BLOCKER, 5 MAJOR, 6 MINOR, 2 NIT |
| B2: attack the schedule and structure corrections | The corrected sections: about 145 Overtoad rows, 87 T2 IDs, the orders and the arithmetic | 2 MAJOR, 11 MINOR, 7 NIT |

The dispositions are in `EX/round7-reconciliation.md`. Every finding was accepted, R7B1-05 in part.

**What round 7 found:**

- The gate rewritten for round 6 still missed three realistic layouts, and it was rewritten a fifth time, as v5:
  - an empty `PASSPHRASE_FILE=` on the same line as the secret (R7A-01);
  - a credential name in a Markdown code span, or an italic or underscored label, as this repository writes names on 208 lines (R7B1-01);
  - an empty `JUNIPER_DATA_API_KEY_FILE=` line that hid the key below it, through the default rules (R7B1-02).
- Round 6 had moved Phase D's rulings to a second sitting that also waits on late rounds, so the Tier-1 recovery would have waited too (R7B2-01). A fleet draft held a Wave 0 safety fix and had no first-sitting slot (R7B2-02).
- Drift that changes actions: P12's Phase 1 wave 1 merged pending the Overtoad's rulings. It includes a breaking data-client change, which moves R-DC-PATCH to a maintenance branch (`EX/round7-laneA-reprobe.md`).

**The reconciler re-derived, before accepting:**

- the merges after the 10:25Z snapshot, by the live census at 22:33Z and by `gh` reads of each PR's merge time;
- `…p1-wave1-in-flight.md`'s Overtoad items and its two wave-2 conflicts;
- the open state of ml#2121, #2147, #2149 and #2150, and canopy #698 and #704;
- `JuniperCascor1`'s editable recurrence install, beside data-client's and cascor's;
- `…RECOVERY-PLAN.md` L201, L229 and L272, and the P1 extraction's P1-12 and P1-21 rows;
- the twin rows: P4 D-2..D-6, P6 OD-13 and OD-14, P7 D7, and P3 D-08..D-10;
- the scripts and handoff names that v1.7.0 now cites.

It then tested gate v5:

- 123 regression cases, all as expected (121 when v5 was first drafted; the reconciliation added two, after finding that draft had stopped matching a value that starts with a backslash);
- probe mode: canary 25 of 25; default rules alone 2 or 3 of 25, by the canary's random draw; interim rules 24 of 25; `.gitleaks.toml` 0 of 25;
- this plan's PR files: 0 findings;
- 40 real backup files: 43 findings in 13 files.

### Round 8 (v1.7.0, sha256 prefix `c27d41d9259510f0`, frozen 10:30Z–11:34Z on 2026-10-08; briefed on round 7's corrections and the drift taken in)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 7's corrections and the drift | The v1.6→v1.7 diff and `EX/round7-reconciliation.md`: about 230 claims, 49 dispositions, 10 re-derivations and the gate's test table, reproduced; the drift's claims | 1 BLOCKER, 2 MAJOR, 3 MINOR, 8 NIT |
| B1: attack the gate and the safety corrections | Gate v5 and the v4→v5 diff; the XC-PRESERVE method, XC-LEAKS, S0.11, §9's push row, H-17, H-22, H-23 and §12 | 4 BLOCKER, 4 MAJOR, 11 MINOR, 3 NIT |
| B2: attack the schedule and structure corrections | The diff, round 7's 20 R7B2 dispositions and its drift, the sections they changed, and the drift's sources (`…round3-fold-in-pending.md`, `…PHASE-B-CONSENSUS-RECORD.md`, `…p1-wave1-in-flight.md`, `…phase11-owed.md`) | 5 MAJOR, 13 MINOR, 7 NIT |

The dispositions are in `EX/round8-reconciliation.md`. In this section, R8A-, R8B1- and R8B2- IDs are findings of `EX/round8-laneA-reprobe.md`, `EX/round8-laneB1-safety.md` and `EX/round8-laneB2-schedule.md`. Every finding was accepted. Five of B1's MINORs (R8B1-10, -11, -12, -14 and -16) were taken as listed limits of the gate rather than rule changes, because the line read (§3 XC-PRESERVE method) covers them.

**What round 8 found:**

- Gate v5 still missed forms this ecosystem writes, and it was rewritten a sixth time, as v6:
  - the same-line swallow with a prefixed second name, or with no blank after the separator, which round 7 had marked fixed (R8A-01);
  - a PEP 604 annotation (`str | None`), the ecosystem's own settings style (R8B1-01);
  - `aescrypt`'s argv as a list, as the drill tools build it and as Python prints it on a failure (R8B1-02);
  - a JSON-list `*_API_KEYS` value (R8B1-03), F-S10's refusal texts behind JSON, repr or HTML escapes (R8B1-04), escaped JSON keys (R8B1-05) and other env-style layouts (R8B1-06).
- Every round has found forms the gate misses, so the plan now requires a masked read of every added line that names a credential, whatever the gate says, and scans every public text, not only the files (R8B1-01, R8B1-18).
- ml#2179 published `…PHASE-B-CONSENSUS-RECORD.md` before the gate that §9 makes Hard was on `main` (R8A-02).
- v1.7.0 took in ml#2157 but not the P2 handoff it carried, so P2's Phase 11 was missing (R8A-03, R8B2-01). Nothing guarded a maintenance-branch PR, and the forward-port to `main` was required nowhere (R8B2-04, R8B2-05). W1.11's floor and pin PRs would have collided with P4-14 and R-ML-a (R8B2-03). XC-MEM's premise no longer held (R8B2-02).
- H-23's "run no backup" did not stop a restore from starting job 2 (R8B1-08), and S0.11's test missed the three log channels (R8B1-07).

**The reconciler re-derived, before accepting:**

- the record's five findings under gate v5, and the two more that v6's env rules add, read as masked shapes: none is credential-shaped (R8A-02), and the record's blob on `main` matches the copy read;
- `…phase11-owed.md`, the census directory it names, and the severity rule that F-CANOPY-065 waits on, in §6.3 of `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md` (R8B2-07);
- the fleet's 115 drafts by the 10:13Z census, and the conflict states of ml#2121, #2122, #2125, #2137 and #2181;
- the index's size and the two 2026-10-05 compactions; the 10:36Z write that Lane B2 saw was the reconciler's own one-count edit (R8B2-02);
- `…RECOVERY-PLAN.md` L213 and L254, for row k (R8B2-13), and `…round3-fold-in-pending.md` L138–147, for DEFECT-2 and DEFECT-3 (R8B1-08).

It then tested gate v6:

- 163 regression cases, all as expected (123 from v5, 38 for round 8's findings, and two more escaped-JSON forms of R8B1-05);
- probe mode: canary 29 of 29; default rules alone 2 or 3 of 29; interim rules 28 of 29; `.gitleaks.toml` 0 of 29;
- this plan's PR files: exit 0 with one key accepted after reading (a placeholder example at L29 of `EX/round8-laneB1-safety.md`, a verbatim lane report), once five lines of this session's own text that the new rules flagged were restructured; and a masked read of the 165 lines in them that name a credential, which found no credential-shaped value;
- 40 real backup files: 49 findings in 13 files, every one of v5's 43 keys among them. The six new findings are `juniper-b9-swallowed` matches on six lines already classified, each one or two columns before an assignment finding on the same line.

### Round 9 (v1.8.0, sha256 prefix `954cbb0b189de496`, frozen 12:20Z–13:13Z on 2026-10-08; briefed on round 8's corrections and the drift taken in)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 8's corrections and the drift | The v1.7→v1.8 diff and `EX/round8-reconciliation.md`: claims, 61 dispositions, nine re-derivations and the gate's test table, reproduced; the drift's claims | 0 BLOCKER, 1 MAJOR, 7 MINOR, 4 NIT |
| B1: attack gate v6, the line read and the safety corrections | Gate v6, its 163 cases and `--names`; the XC-PRESERVE method, XC-LEAKS, S0.3, S0.11, §9's push rows, H-22, H-23 and §12 | 2 BLOCKER, 4 MAJOR, 9 MINOR, 1 NIT |
| B2: attack the schedule, structure and drift corrections | The diff, round 8's 25 R8B2 dispositions and its drift, the sections they changed, and the drift's sources | 0 BLOCKER, 4 MAJOR, 6 MINOR, 6 NIT |

The dispositions are in `EX/round9-reconciliation.md`. In this section, R9A-, R9B1- and R9B2- IDs are findings of `EX/round9-laneA-reprobe.md`, `EX/round9-laneB1-safety.md` and `EX/round9-laneB2-schedule.md`. Every finding was accepted.

**What round 9 found:**

- Gate v6 let the same-line swallow back in whenever the `_FILE` key itself followed a separator, because the path skip dropped the whole match (`EX/round9-laneB1-safety.md` R9B1-01). It was rewritten a seventh time, as v7.
- The line read, the control that round 9's severity rule leaned on, could not see a value below its name or a credential with no name (R9B1-02). `--names` also read a narrower set of names than the gate, failed open on unreadable input and printed some values in clear (`EX/round9-laneA-reprobe.md` R9A-06; R9B1-08..10). The shape tool was widened.
- P2's Phase 11 would publish canopy leg logs and recorded responses that H-22 keeps out of every PR, and ml#2183 has since done so (R9A-01; `EX/round9-laneB2-schedule.md` R9B2-02).
- Syncing the recurrence primary to the 0.5.1 tag's branch would roll it back 19 commits (R9B2-03), and a cascor pull to `main` would bring all of R-CASCOR's unreleased content into the trio (R9B2-10).
- S0.3 read only the gate-flagged lines of what ml#2179 published, in 1 of its 37 files (R9A-05, R9B2-04, R9B1-03). ml#2182 and canopy#729 already carried 14 of A10's 20 rows (R9A-07, R9B2-01).
- XC-LEAKS step 1 read no commit message and no PR, issue or Release text (R9B1-04). S0.11's test missed response bodies, canopy, non-propagating loggers, `extra=` attributes and the escaped key (R9B1-05, R9B1-06).
- The census tool printed "0 open" for a read that failed (R9A-08).

**The reconciler re-derived, before accepting:** ml#2182's state and the A10 rows its body names, canopy#729's merge and the rows it names, ml#2183's state, the recurrence primary's 19-commit lead over its tag (`gh api` GETs); the final v6's own config as text (32 findings); and the census tool's fail-open, fixed and re-run with every `gh` call failing (27 UNREADABLE lines, exit 3).

It then tested gate v7:

- 180 regression cases, all as expected: v6's 163, round 9's nine swallow layouts, seven must-pass cases of prose, code and examples, and a check of the line read. One earlier full run failed that check by chance, on a random test value under the shape tool's 4.0-bit cut; its values are now fixed at about 4.58 bits;
- probe mode: canary 32 of 32; default rules alone 3 of 32; interim rules 31 of 32; `.gitleaks.toml` 0 of 32;
- 40 real backup files: 49 findings in 13 files, the same keys as v6's;
- this plan's PR files: exit 0, with the one key accepted after reading. A first pass flagged eight placeholder examples quoted at L25 of `EX/round8-laneA-reprobe.md`, so v7 now skips a credential name assigned a placeholder. The line read listed 230 lines in the 56 files, and none holds a credential-shaped value.

### Round 10 (v1.9.0, sha256 prefix `ffeca51e2d86255f`, frozen 14:08Z–14:56Z on 2026-10-08; briefed on round 9's corrections and the drift taken in)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 9's corrections and the drift | The v1.8→v1.9 diff and `EX/round9-reconciliation.md`: claims, 44 dispositions, six re-derivations and the gate's test table, reproduced; this PR's scan and line read; the drift's claims | 0 BLOCKER, 1 MAJOR, 7 MINOR, 6 NIT |
| B1: attack gate v7, the line read and the safety corrections | Gate v7, its 180 cases, the line read and the census tool; the XC-PRESERVE method, XC-LEAKS, S0.3, S0.11, §9's push row, H-22, H-23 and §12 | 0 BLOCKER, 3 MAJOR, 10 MINOR, 3 NIT |
| B2: attack the schedule, structure and drift corrections | The diff, round 9's 16 R9B2 dispositions and its drift, the sections they changed, and the drift's sources | 0 BLOCKER, 2 MAJOR, 15 MINOR, 7 NIT |

The dispositions are in `EX/round10-reconciliation.md`. In this section, R10A-, R10B1- and R10B2- IDs are findings of `EX/round10-laneA-reprobe.md`, `EX/round10-laneB1-safety.md` and `EX/round10-laneB2-schedule.md`. Every finding was accepted. With six MAJORs, the ending rule does not end validation at round 10.

**What round 10 found:**

- The line read, the control the gate-severity rule leans on, missed its own description. A trailing comment or qualifier after a name hid the value below, a value three lines down was out of reach, a name written as separate words and a quoted `pass:` argument were not listed, and some values printed in clear (R10A-01, R10A-02; R10B1-02, R10B1-03, R10B1-07). The gate missed each of those layouts too.
- The local-branch ports that round 9 added (W1.14 on `be081fae`, a cascor fix on the primary's commit) were never validated, while the exit and H-22 counted them as running the fix (R10B2-01).
- ml#2183 published 170 files, validator reports extracted from agent transcripts and leg logs among them, before the gate was on `main`, and no item read them (R10B1-01, R10B2-02).
- H-23's `Schedule.Time` step cited a recipe that does not exist (R10A-12, R10B1-09, R10B2-14), the census tool read a malformed `--since` as "no merges" (R10A-07), and S0.11's telemetry check looked at the locks, not the trio's environments (R10B1-08).

**The reconciler re-derived, before accepting:** five of the six MAJORs (R10B1-03 was fixed and tested): the ports (`be081fae` is 19 commits past the tag, and recurrence `main` 5 past `be081fae` through W1.14's routers, by `gh api` compares), ml#2183's 170 files and the transcript markers in its validator reports, and the read's blindness (synthetic files: gate exit 0, no line printed below);
R10A-02 (KEY mode printed a value's words after twelve em dashes) and R10A-07 (`--since notatime`: exit 0, empty merges); the GETs behind R10B2-03, -04, -10, -16 and -24; and the ledger's F-CANOPY-063 rows for R10B2-08 (`EX/round11-laneA-reprobe.md` R11A-16).

It then gave the read a stated contract and tested the tools:

- the line read prints the five non-blank lines under every listed line, reads blanks as name separators, lists a quoted `pass:` and `openssl`'s `-k`, masks every value, flags long one-case letter runs and counts bytes in KEY mode; the census tool refuses a malformed `--since`; the gate's rules did not change;
- 181 regression cases, all as expected, among them the new contract check, which fails on round 9's read;
- probe mode: canary 32 of 32; default rules alone 3 of 32; interim rules 31 of 32; `.gitleaks.toml` 0 of 32;
- 40 real backup files: 49 findings in 13 files, the same keys as v6's;
- this plan's PR files: exit 0, with the one key accepted after reading. The widened read lists 245 lines in the 61 files and prints 743 below them; an `--all` pass counts 731 random-looking tokens on the frozen files, 717 of them paths and file names and 14 identified by masked shape and context (732 and 15 on a pass that read two drafts; `EX/round11-laneA-reprobe.md` R11A-03). None is credential-shaped.

### Round 11 (v1.10.0, sha256 prefix `9ff76f5b43fbaa64`, frozen 15:29Z–16:27Z on 2026-10-08; briefed on round 10's corrections and the drift taken in)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 10's corrections and the drift | The v1.9→v1.10 diff and `EX/round10-reconciliation.md`: claims, 54 dispositions, eight re-derivations and the tools' table, reproduced with the contract check's mutation claim; this PR's scan and read; the drift | 0 BLOCKER, 2 MAJOR, 8 MINOR, 6 NIT |
| B1: attack the read's contract and the safety corrections | The read, its contract and its check; the gate's limits; the census tool; the XC-PRESERVE method, XC-LEAKS, S0.3, S0.11, S0.13, Wave 1's port rule, §9's push row, H-22, H-23, A10 and the severity rule | 0 BLOCKER, 5 MAJOR, 7 MINOR, 2 NIT |
| B2: attack the schedule, structure and drift corrections | The diff, round 10's dispositions and the sections they changed, and the drift's sources | 0 BLOCKER, 1 MAJOR, 12 MINOR, 9 NIT |

The dispositions are in `EX/round11-reconciliation.md`. In this section, R11A-, R11B1- and R11B2- IDs are findings of `EX/round11-laneA-reprobe.md`, `EX/round11-laneB1-safety.md` and `EX/round11-laneB2-schedule.md`. Every finding was accepted, R11B1-02 in part (`EX/round12-laneA-reprobe.md` R12A-10). With eight MAJORs, round 12 runs.

**What round 11 found:**

- The line read missed its own contract: it printed windows rather than lines, so a value further along a listed line went unseen; it numbered lines unlike the gate in a file with lone CRs; it missed dotted and three-word B9 names; and its docstring promised every value masked while punctuation and name-shaped values print (R11A-02; R11B1-01..04). It passed an empty root (R11B1-08), and the regression's check caught only 3 of 14 mutants of it (R11B1-07).
- v1.10.0's move of W5.10 out of A9 cut W5.8 (B)'s dependency on it (R11A-01, R11B2-03).
- The backup watchdog the plan redeploys advises the resume that H-23 forbids, and Procedure B's `Schedule.Time` moved by a day only (R11B1-05).
- juniper-ml's own experiment driver copies the relayed error text into run manifests, suite registries and reports, sinks no list named (R11B2-01); recurrence's training-status body relays it on `main` since W1.5 (R11B1-06).

**The reconciler re-derived, before accepting:** the experiment driver's lines on `origin/main` (`run_experiment.py`'s `_detail` and train-phase record, `run_suite.py`'s registry rows and "Degraded cells"); the watchdog's alert text on `main`; the read's windows, separators and numbering, from its source; and the Phase B record's listed lines under the new read (71, unchanged).

It then rewrote the read to its contract and pinned it:

- the read prints each listed line whole, with the line above and the five below; masks runs of punctuation by length, as it masks letters and digits; reads any separator of up to three characters inside a B9 name, and "web service" as two words; numbers lines as the gate does; and refuses an empty root and a KEY whose line the file lacks, naming no input byte. The census tool refuses a future `--since` and sends a normalized UTC time;
- the regression's contract check catches each of 23 mutants of the read, the 11 that survived the old check in Lane B1's run among them;
- probe mode: canary 32 of 32; default rules alone 3 of 32; interim rules 31 of 32; `.gitleaks.toml` 0 of 32. The 40 real backup files: 49 findings in 13 files, the same keys as v6's. The regression: 181 of 181 on the final tools;
- this plan's PR files: exit 0, with the one key accepted after reading. The read lists 264 lines in the 65 files and prints 129 above and 797 below them, and an `--all` pass counts 839 random-looking tokens, 821 of them paths and file names and 18 identified in-process. None is credential-shaped (`EX/round11-reconciliation.md`).

### Round 12 (v1.11.0, sha256 prefix `51cb559a84dcc4b2`, frozen 17:28Z–18:30Z on 2026-10-08; briefed on round 11's corrections and the drift taken in)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 11's corrections and the drift | The v1.10→v1.11 diff and `EX/round11-reconciliation.md`: 227 claims, 52 dispositions, five re-derivations and the tools' table, reproduced with the mutation claim and ten more mutants; this PR's scan and read; ml#2184's and ml#2185's files as merged; the drift | 0 BLOCKER, 3 MAJOR, 3 MINOR, 9 NIT |
| B1: attack the read's four clauses and the safety corrections | The read's clauses and limits, its check and round 11's mutation run, the gate's limits, the census tool's `--since`; the XC-PRESERVE method, XC-FLEET's tool note, XC-CRED, XC-LEAKS, S0.11, S0.13, Security step 5, the port rule, H-22, H-23 and the severity rule | 0 BLOCKER, 7 MAJOR, 5 MINOR, 2 NIT |
| B2: attack the schedule, structure and drift corrections | The diff, round 11's 22 R11B2 dispositions and the schedule changes of others, the sections they changed, the drift's sources and `…CURSOR-FLOOD-3-DISPOSITION.md` on `main` | 0 BLOCKER, 4 MAJOR, 8 MINOR, 4 NIT |

The dispositions are in `EX/round12-reconciliation.md`. In this section, R12A-, R12B1- and R12B2- IDs are findings of `EX/round12-laneA-reprobe.md`, `EX/round12-laneB1-safety.md` and `EX/round12-laneB2-schedule.md`. Every finding was accepted, R12B1-05 in part. With fourteen MAJORs, round 13 runs.

**What round 12 found:**

- The line read's check pinned less than its contract: 23 mutants survived it, 6 of Lane A's 10 (and a seventh about one run in 13) and Lane B1's 15 clause mutants and Xrl, each breaking a part of a clause no case exercised (R12A-01; R12B1-01..04, R12B1-11). They are 20 distinct, since both lanes found three (`EX/round13-laneA-reprobe.md` R13A-05, R13A-11).
- Clause 3's one exception was wider than stated: a name's words kept in clear printed any credential word inside a value, so a weak passphrase built on one printed most of its characters (R12A-02, R12B1-06).
- KEY mode read through a symlink, hung on a FIFO and printed a window that could miss a value; `openssl`'s argv-list spellings, `-password` and `HTTP_AUTHORIZATION` were unlisted; and hex keys scored 0 (R12B1-04, R12B1-05, R12B1-10, R12B1-11).
- H-22 named fewer of the driver's sinks than the section on `main` that lists them (R12A-03, R12B1-09, R12B2-09), and its lift read as W1.14 alone while cascor's and canopy's relays need another fix (R12B2-04).
- `main`'s own operator reference prescribes the resume H-23 forbids (R12B2-01); §9 put vehicle (a)'s release in the recurrence primary, which Wave 1 forbids (R12B2-02); and a correction scheduled into W1.14's recurrence PR lives in juniper-ml (R12A-15, R12B2-03).
- XC-CRED's count search was said to settle a question that only a non-zero count settles (R12B1-07, R12B2-08).

**The reconciler re-derived, before accepting:** every MAJOR.

- R12B2-01..04 from `docs/REFERENCE.md` at `81d3fbb3` (L691, L720, L779), the plan's own L646 and L1024, and recurrence's tree (no `docs/`); R12A-03, R12B1-09 and R12B2-09 from the driver, the suite runner and `stats_summary.py` on `origin/main`; R12A-02 and R12B1-06 from the read's code; R12B1-07 from the plan's L439.
- R12A-01 and R12B1-01..04 by rebuilding the 23 mutants (Lane A's six recorded mutants plus X4, and B1's recorded set; all are now in `EX/round12-mutants.json`) and running them through the frozen check: the baseline passed, round 11's 23 were caught, both of B1's controls were caught, and all 16 of B1's and 6 of Lane A's 7 survived (X16 was caught by chance, as Lane A predicted).
- R12B1-04 and R12B1-05 on synthetic files: a KEY through a symlink exited 0, a KEY naming a FIFO hung until killed, and none of the five spellings was listed.

It then fixed the read and pinned it:

- the read masks every run, names included, so nothing prints in clear but blanks, and prints `names=` and `markers=` counts; lists `openssl`'s argv-list spellings, `-password` and `authorization` after `_`; and counts hex keys and UUIDs;
- in KEY mode it prints its range's lines whole with the finding's offset, and refuses by `lstat` a symlink at any step, a special file or a path outside the root. Its docstring's clauses say so, and its listed limits name R12A-14's and R12B1-12's layouts. The gate's docstring lists round 12's misses; no rule changed;
- the contract check gained a case per surviving mutant, a check that no printed line of any mode shows a character in clear, KEY mode's whole lines checked against lines numbered and masked independently, the KEY refusals and three more walk refusals;
- `util/ad-hoc/2026-10-08_line_read_mutation_run.py` runs the 57 entries of `EX/round12-mutants.json`, which build 53 distinct reads (`EX/round13-laneA-reprobe.md` R13A-05): round 11's 23, retargeted where the redesign moved their text; round 12's 23; and 11 of the new code. The baseline passes and all 57 are caught. Its first run caught 56: a symlinked directory on a KEY's path had no case, and now has;
- probe mode: canary 32 of 32; default rules alone 3 of 32; interim rules 31 of 32; `.gitleaks.toml` 0 of 32. The 40 real backup files: 49 findings in 13 files, the same keys as v6's. The regression: 181 of 181 on the final tools. The Phase B record under the new read: 71 lines listed, 36 above and 218 below;
- this plan's PR files (74 and their path list): exit 0, with the one key accepted after reading. The read lists 309 lines in the 75 files and prints 160 above and 957 below them; an in-process screen of the 693 it prints for the 15 new or changed files finds no run that is both absent from the repository and random-looking.
  - An `--all` pass counts 1,085 random-looking tokens on 837 lines: 904 paths, file names or flags, 96 sha256 values (the new hex rule), 69 dated names, 5 identifiers of words and 11 identified in-process. None is credential-shaped (`EX/round12-reconciliation.md`).

### Round 13 (v1.12.0, sha256 prefix `d7d07c3f8931b212`, frozen 22:56Z on 2026-10-08, run 22:58Z–23:30Z; briefed on round 12's corrections)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 12's corrections | The v1.11→v1.12 diff (159 added and changed lines) and `EX/round12-reconciliation.md`: 141 fact claims, 105 citations, 45 dispositions, nine re-derivations, the tools table and the mutation claim, with seven more mutants | 0 BLOCKER, 4 MAJOR, 2 MINOR, 7 NIT |
| B1: attack the redesigned line read, its pins and the safety corrections | The read's four clauses, the check's round-12 cases, the harness and its 57 mutants, then H-22, H-23, S0.3's docs PR and XC-CRED's search, with twelve more mutants (ten survive) | 1 BLOCKER, 9 MAJOR, 6 MINOR, 1 NIT |
| B2: attack the schedule, structure and naming corrections | The diff, round 12's 16 R12B2 dispositions and the schedule changes of others, the sections they changed and their sources on `origin/main` | 0 BLOCKER, 3 MAJOR, 7 MINOR, 6 NIT |

The dispositions are in `EX/round13-reconciliation.md`. In this section, R13A-, R13B1- and R13B2- IDs are findings of `EX/round13-laneA-reprobe.md`, `EX/round13-laneB1-safety.md` and `EX/round13-laneB2-schedule.md`. Every finding was accepted, R13B2-01 with R13B1-01's stricter remedy (`EX/round13-reconciliation.md`, "Unresolved dissent"); R13A-09, R13B2-11 and R13B2-16 were then overtaken by the drift. With one BLOCKER and sixteen MAJORs, round 14 runs.

On 2026-10-10 the Overtoad ruled to land v1.12.0's text first as a record, so v1.12.1 (ml#2214) archived round 13's 46 findings unreconciled, and v1.13.0 reconciles them. The lanes' surviving mutants are in `EX/round13-mutants-laneA.json`, `EX/round13-mutants-laneB1.json` and `EX/round13-mutants-laneB1-2.json`.

**What round 13 found:**

- **The BLOCKER**, R13B1-01, conditional on F-S10's key condition: H-22's lift was keyed to the running service, not to when a text was written, so a record written before a relay's fix still carries the key afterwards. R13B2-01 made the same point with a different remedy.
- Canopy's own data-client relay was unlisted (R13B2-02); XC-CRED's search waited on S0.11's actor, whose scope A1 sets only at sitting item 8 (R13B2-03); and row q named a stale worktree (R13B1-02).
- 17 mutants of the line read survived both of its checks (R13A-01..04, R13B1-03..07); the read printed a value-dependent `names=` count (R13B1-09) and echoed a malformed KEY in clear (R13B1-10); and `--names` missed names the gate reads (R13B1-08).
- Round 12's record miscounted its mutants: 23 survivors are 20 distinct, and 57 entries build 53 distinct reads (R13A-05); Lane B1 had 15 clause mutants and Xrl (R13A-11). Its re-derivation row's "the plan's own L646 and L1024" and "the plan's L439" are v1.11.0's lines (R13A-10), a correction recorded here, not in place.

**The reconciler re-derived, before accepting:**

- H-22's lift, against XC-CRED's count search (R13B1-01, R13B2-01); v1.12.1's L571, L590 and L625 (R13B2-03); and row q (R13B1-02).
- Canopy's relay at tag `v0.8.1` (`src/demo_mode.py` L1037–1039, L1065, L1079; no outbound-key screen in `src/settings.py`), and juniper-deploy's canopy pin (`docker-compose.yml` L686, L830 and L921 on `main`) (R13B2-02).
- On the frozen tools: the 17 survivors (19 entries, 18 built, the baseline passing and M2 caught); R13B1-09's identical masks with `names=2` against `names=1`; and R13B1-10's echo in clear (exit 3, the value once on stderr).

**It then reconciled them:**

- H-22 lifts per relay, and only for text produced after the restart that loaded that relay's fix; text written before stays banned until the data key has been rotated after it was written (XC-CRED). Canopy's bodies and logs lift only where the running canopy also carries canopy#683/#685's screen, and a declined relay only by an Overtoad ruling (R13B2-08).
- XC-CRED's search became S0.14, with no A1 dependency; row q is done by ml#2214; and H-23, S0.3's docs PR (which now also corrects the watchdog's alert text, R13B1-16) and §5 follow the Overtoad's rulings of 2026-10-10.
- The read, its regression and the mutation run were fixed and pinned (§3 XC-PRESERVE method): the regression's 181 cases all behave as expected, and `EX/round13-mutants.json`'s 81 entries are all caught.

### Round 14 (v1.13.0, sha256 prefix `ccb1ee2b976d02cb`, frozen 21:35Z on 2026-10-10, run 21:36Z–22:08Z; briefed on round 13's corrections and the drift)

| Lane | Entry point | Findings |
| --- | --- | --- |
| A: re-derive round 13's corrections and the drift | The v1.12.1→v1.13.0 diff (398 added and changed lines) and `EX/round13-reconciliation.md`: 80 items, 53 fact claims, 20 dispositions, 5 tools and 2 censuses | 0 BLOCKER, 1 MAJOR, 5 MINOR, 4 NIT |
| B: attack the read's round-13 fixes, H-22 and H-23 | The read's round-13 fixes and their cases, the harness's accounting and `EX/round13-mutants.json`, and the plan's safety text: 52 cases and claims, with 12 mutants (all survive) | 0 BLOCKER, 7 MAJOR (all pins), 7 MINOR, 2 NIT |

The dispositions are in `EX/round14-reconciliation.md`. In this section, R14A- and R14B- IDs are findings of `EX/round14-laneA-reprobe.md` and `EX/round14-laneB-attack.md`. Every finding was accepted, and Lane B's surviving mutants are in `EX/round14-mutants-laneB.json`.

**What round 14 found:**

- **One MAJOR that is not a pin**, R14A-01. Cascor 0.12.0's GHCR image was published at 20:56Z (run 38085392650), 34 minutes before the final census, so withholding its PyPI gate does not withdraw 0.12.0, and the plan named data's 0.17.1 image but not cascor's.
- **Seven MAJOR pins**: 12 mutants of the line read that survive both checks, in four classes (R14B-01..07; §3 XC-PRESERVE method).
- The mutation run's accounting was open twice (R14B-08, R14B-09), and the read had two unlisted limits (R14B-10, R14B-11).
- Counts and citations had gone stale before the snapshot (R14A-02..05, R14A-07..10). The consequence of withdrawing 0.17.1 was unstated (R14A-06).
- H-23 lacked its date bound, its third route and the exact end of its window (R14B-12, R14B-13, R14B-15), and §5 had no row for the 0.6.x F-S10 patch (R14B-14). S0.3 left the watchdog docstring's "Always a fault" standing (R14B-16).

**The reconciler re-derived, before accepting:**

- R14A-01: run 38085392650, "Publish Container Image", event `release`, `completed`/`success`, 20:51:40Z–20:56:03Z, head `41ea53e5`.
- R14A-02: canopy `compare/v0.8.1...c25ca20c`, 74 ahead; data `compare/381e660b...94ce8b1f`, 2 ahead and 26 behind.
- R14A-03: the gate on a scratch copy of `docs/REFERENCE.md` at `6f5de915`, two open keys on L6228, columns 120 and 121, HASH `617fbd3a74`.
- R14A-04: `…RECOVERY-PLAN.md` on `main` at `f694a450`, unchanged since `6f5de915`. L224 is the release's second limit, L240 B11 and L296 P0 step 3's key probe.
- R14B-01..07: the 12 mutants on the frozen read and again on the edited tools, 12 built, 12 distinct reads, 12 SURVIVED, the baseline passing.
- R14B-08 and R14B-09: Lane B's runs of the frozen harness, not re-run, and its code (the baseline's branch keyed on the id; `json.loads` with no member check). On the fixed harness, synthetic probes: an entry with the id `BASELINE`, one with `..` and one with `.` are each BUILD-FAIL, with nothing written outside `--out`; a repeated member name, in the object form or inside an entry, refuses the file.

**It then reconciled them** (Overtoad ruling 2026-10-24: correct and land, with no round 15):

- R14A-01 and every MINOR and NIT are applied where `EX/round14-reconciliation.md` places them.
- The 12 pins are listed limits of the checks, in the read's docstring and §3 XC-PRESERVE method. The frozen read does as its clauses say on each, so the limit is on what the checks would catch, not on what the read prints.
- The harness refuses a repeated member name, reports a `BASELINE` id or an id with no directory of its own as BUILD-FAIL, and fails a run whose tallies do not add up to its entry count. The regression's 181 cases all behave as expected, and `EX/round13-mutants.json`'s 81 entries are all caught.
- CodeQL on v1.14.0's PR (ml#2318) found three alerts that `util/ad-hoc/2026-10-05_codeql_python_prescreen.py`'s queries do not cover (`EX/round14-reconciliation.md`).
  - Two are high: round 13 had named three synthetic keys of the regression after credential words, and CodeQL read those values as credentials written to a file. The keys were renamed, one of them twice, since CodeQL reads `apikey` as a password too.
  - The third is a warning: the read's range refusal re-tests `first <= last` after the START > END refusal. It stays, since four mutants anchor on that line and the ruleset blocks only errors and high security alerts.
- Round 14 did not meet the ending rule as written: R14A-01 is a MAJOR that is not a pin. Validation ends by the Overtoad's ruling instead (Ending rule).
- Round 14 **sampled** v1.13.0; it did not read every change. Lane A checked 80 items against the diff's 398 added and changed lines, and Lane B 52 cases and claims. The rest of the roughly 150 edits an editor agent made for v1.13.0 (`EX/round13-reconciliation.md`, "How v1.13.0 was written") were read by no round, and that file's "Round 14 re-derives the rest" overstates what ran (`EX/round14-reconciliation.md`, "Corrections to round 13's record").

**Termination rule.** `…CONSENSUS-PROCEDURE.md` §4 says to stop when a round changes no number, disposition or action. A plan whose subject is live state never fully satisfies that: every re-probe finds drift. So drift alone does not reopen this plan. Only an error in its reasoning or facts *as of its snapshot* does.

From round 10, a round whose re-derived findings hold no BLOCKER and no MAJOR also ends validation: its MINOR and NIT corrections change no action, and they are applied in its reconciliation without another round.

From round 13 (Overtoad ruling 2026-10-10), a round whose only MAJORs are the line read's pins, its surviving mutants, also ends validation. Those MAJORs are recorded as the read's listed limits (§3 XC-PRESERVE method), not fixed. Round 13 did not end on it: it had a BLOCKER and MAJORs of other kinds. Nor did round 14, whose R14A-01 is a MAJOR of another kind; validation ended on the Overtoad's ruling of 2026-10-24 instead (Ending rule, below).

### Deviations and instruments

- **Concurrency.** This planning session ran ten extraction agents, then seven, then two, while other arcs (P1, P12) were active. That exceeded the soft rule in §1.3. No usage-limit kill occurred. Rounds 3, 4 and 5 ran two agents, one and two; rounds 6–13 ran three at once, and round 14 two.
- **Round size.** Rounds 2–5 ran two, two, one and two agents. A document of record with a fix hanging on it belongs in `…CONSENSUS-PROCEDURE.md` §3's top cell, 3+ Lane A and 2+ Lane B (`EX/round5-laneB-attack.md` R5B-15).
  - Round 6's Lane A batch ran on v1.5.0. Its Lane B batch did not, because round 6's own corrections had already superseded v1.5.0.
  - Round 7 ran that Lane B pair on v1.6.0, with one Lane A, in one batch. Rounds 6 and 7 together reach the top cell's size, but across two artifacts rather than one. Rounds 8 to 13 have the same shape as round 7. Round 14 is narrower: one Lane A and one Lane B.
- **A usage-limit cut.** The session ran out of usage while it was writing v1.6.0. It wrote `HO/HANDOFF_2026-10-05_consolidated-development-plan-finish-v1.6-round-7-then-pr.md` and later resumed from it. No round was running at the cut.
- **An idle gap.** The session sat idle from 2026-10-05T23:20Z to 2026-10-08T10:13Z, between reconciling round 7 and freezing v1.7.0. It re-ran the live census at 10:13Z and took in the drift before the freeze, so round 8 checks it. No round was running during the gap.
- **A second idle gap.** After round 14's lanes reported on 2026-10-10, the session waited for the Overtoad's ruling on ending validation until 2026-10-24. No round was running. v1.14.0 takes in no drift from the gap and is marked stale instead (Snapshot).
- **The drift exemption.** The termination rule above departs from `…CONSENSUS-PROCEDURE.md` §4, which has no such exemption. Drift alone does not reopen the plan, but an action that drift adds (F-S10's fixes, the fleet dispositions) is validated by the next round, as round 3 did.
  - v1.7.0 took in P12's Phase 1 wave 1 and its effect on R-DC-PATCH, and P1's ml#2179, and round 8 checked them.
  - v1.8.0 took in P2's Phase 11 handoff, the `MEMORY.md` compactions and the 12:05Z re-probe's changes, and round 9 checked them.
  - v1.9.0 took in canopy#729's merge, ml#2182 and the nine rows it carried, ml#2183, cascor#709, data#454 and data#475, and round 10 checked them.
  - v1.10.0 took in no drift: the lanes' censuses at 14:24Z, 14:30Z and 14:48Z and the reconciler's at 15:21Z found no merge since 14:02Z and no release (`EX/round10-laneA-reprobe.md`, `EX/round10-laneB2-schedule.md`, `EX/round10-reconciliation.md`), and round 11 checked that.
  - v1.11.0 took in the fleet's end (ml#2181 closed at 16:10:16Z, ml#2184 merged at 16:40:27Z, ml#2185's record merged at 17:17:37Z), and round 12 checked it.
  - v1.12.0 took in no drift: the lanes' censuses to 18:22Z and the reconciler's at 22:16Z found no open PR, no merge since 17:26Z and no release, and round 13 checked that.
  - v1.13.0 took in the drift from 2026-10-08T22:16Z to the final census of 2026-10-10T21:30Z: Phase B and B9, the releases cut ahead of their gates and the fix-forwards owed for them, the P12 chain's first cuts, W1.11, Phase 1 wave 2, P2-06 and juniper-cascor 0.12.0's cut. Round 14 checks it.
  - v1.14.0 took in no drift. It records the plan as of 2026-10-10T21:30Z with round 14's corrections, marked stale (Snapshot), and no round checks it (Overtoad ruling 2026-10-24).
  - v1.15.0 is a record of P12's drift to 2026-10-25 and of the releases P12's rows name (Snapshot). No round checks it (Overtoad ruling 2026-10-24); its facts cite the census, `util/ad-hoc/2026-10-25_p12_arc_state_reprobe.py` and `…EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` v1.7.16.
  - v1.15.1 is a record of ml#2320's merge and re-check, ml#2330, ml#2326 and the Overtoad's 0.11.2 ruling (2026-10-25). No round checks it (Overtoad ruling 2026-10-24); its facts cite those PRs and `util/ad-hoc/2026-10-25_consolidated_plan_v1_15_1_session_record.py`.
  - v1.15.2 is a record of juniper-ml 0.11.2's publish (2026-10-26), which ships R-ML-SERVERS, and of ml#2330's ruling and its fix, ml#2345. No round checks it (Overtoad ruling 2026-10-24); its facts cite PyPI's 0.11.2 metadata, publish run 40247789317, ml#2345's diff and `util/ad-hoc/2026-10-26_consolidated_plan_v1_15_2_r_ml_servers_shipped.py`.
  - v1.15.3 is a correction (2026-10-26) of how §5 says `[servers]` got the shared security patches, with a pointer to juniper-ml 0.11.3 at its gate. No round checks it (Overtoad ruling 2026-10-24); its facts cite PyPI's `requires_dist`, juniper-cascor's `CHANGELOG.md` at `v0.12.0`, Release v0.11.3, run 40306687867 and `util/ad-hoc/2026-10-26_consolidated_plan_v1_15_3_servers_patch_path_corrected.py`.
  - v1.15.4 is a record of juniper-ml 0.11.3's publish (2026-10-26) and of the Overtoad's P4 D-1 ruling (2026-10-25). No round checks it (Overtoad ruling 2026-10-24); its facts cite PyPI's and TestPyPI's 0.11.3 metadata, run 40306687867's jobs and approvals, juniper-ml's `CHANGELOG.md` `[0.11.3]`, and `util/ad-hoc/2026-10-26_consolidated_plan_v1_15_4_juniper_ml_0_11_3_published.py`.
  - v1.15.5 is a record of juniper-recurrence-client 0.3.1's publish (2026-10-27), P12's follow-ups and the Overtoad's rulings of 2026-10-26, the 0.11.2 erratum and APD-ML-002's cascor train / val half. No round checks it (Overtoad ruling 2026-10-24); its facts cite the PRs it names, PyPI's and TestPyPI's 0.3.1 metadata, run 40417898021's jobs and approvals, `…DEFECT-REGISTER.md` §4.9, and `util/ad-hoc/2026-10-27_consolidated_plan_v1_15_5_client_0_3_1_published.py`.
  - v1.15.6 is a record of P5-11's close (2026-10-28) and of juniper-cascor 0.13.0 at its `pypi` gate. No round checks it (Overtoad ruling 2026-10-24); its facts cite ml#2381 and #2379, cascor#731 and #733, Release v0.13.0, runs 40608671287 and 40608671351, PyPI's, TestPyPI's and GHCR's answers for 0.13.0, the `v0.12.0...v0.13.0` compare, and `util/ad-hoc/2026-10-28_consolidated_plan_v1_15_6_p5_11_closed_cascor_0_13_0_at_gate.py`.
  - v1.15.7 is a record of juniper-cascor 0.13.0's publish (2026-10-28). No round checks it (Overtoad ruling 2026-10-24); its facts cite run 40608671287's jobs, approvals and `pypi` deployment, PyPI's and TestPyPI's 0.12.0 and 0.13.0 metadata, juniper-cascor's `publish.yml`, juniper-deploy's `docker-compose.yml` and PR list, and `util/experiment_stack.bash`.
    - Also the cascor primary's `classification_metrics.py`, `util/ad-hoc/2026-10-28_verify_cascor_0_13_0_published_wheel.py` and `util/ad-hoc/2026-10-28_consolidated_plan_v1_15_7_cascor_0_13_0_published.py`.
  - v1.15.8 is a record of the cascor primary's move onto cascor#731 (2026-10-29). No round checks it (Overtoad ruling 2026-10-24); its facts cite the primary's `main` reflog, the `752a797f...e8e8bf4d` compare, the primary's `classification_metrics.py` and `manager.py`, juniper-deploy's compose file and helm values, PyPI's juniper-ml 0.11.3 and juniper-cascor 0.12.0 / 0.13.0 metadata, and a `[servers]` pip dry-run.
  - v1.15.9 is a record of P12's state on 2026-10-30. No round checks it (Overtoad ruling 2026-10-24); its facts cite deploy#266 with deploy's compose file and helm values, juniper-data#501, runs 41027844552, 41027857909 and 41027858881, GHCR's `juniper-cascor:0.13.0` index, cascor's `requirements-cpu.lock` and CHANGELOG at `v0.13.0`, and `index.jsonl` lines 482-484.
    - Also run `20261030T084056Z-0ac7`'s results and its suite's `aggregate.csv`, `ss` and `/proc`, `util/experiment_stack.bash`, the trio's stop record, the cascor primary's reflog with the `e8e8bf4d...d042de23` and `0d2d826b...v0.12.0` compares, and the Overtoad's answers with their timestamps in session `904851c9`'s transcript.
    - One independent read-only reviewer checked the first draft: its BLOCKER was the ruling dates (three answers came on 2026-10-29), its MAJORs a `/proc` claim and the Overview's cascor 0.12.0 pin; all are applied.
  - v1.15.10 is a record of APD-ML-002's close and the parent `AGENTS.md` edit (2026-11-01). No round checks it (Overtoad ruling 2026-10-24); its facts cite the register's §2 line, §4 row and §5.1 row, `util/ad-hoc/register_open_set.py`, `util/ad-hoc/register_status_crosscheck.py`, the parent file's diff against its backup, and the Overtoad's answers to session `856140dc`'s questions.
  - v1.15.11 is a record of the Overtoad's eight rulings of 2026-11-03 on P12's open questions (2026-11-04). No round checks it (Overtoad ruling 2026-10-24); its rulings are as session `ff40b833` relayed them, and its other facts cite `juniper-recurrence/pyproject.toml` on recurrence `main` (`e9d0026e`), the `pyproject.toml` of canopy (`af650373`), cascor, juniper-ml and juniper-cascor-worker on `main`, canopy#788 and #778, ml#2408, ml#2411 and ml#1237, Release `juniper-config-tools-v0.1.1`, its tag and its run 41820362912's jobs and approvals, the Release-Train Archive Guard's rule in `.github/workflows/ci.yml`, PyPI's juniper-config-tools metadata (0.1.0 and 0.1.1) and 0.1.0 wheel, the archive directory's listing and `MEMORY.md`'s size (2026-11-04).
    - Also a re-run of `util/ad-hoc/2026-11-01_simulate_w0_1_env_refresh_pip_check.py` in `JuniperCascor1` (it installs and writes nothing). The two scripts landed with v1.15.11 differ from the session's copies in three ways only: their home paths derive from `$HOME` (`util/home_path_literal_check.py`, G5); the simulation's two `open()` calls are closed by `with` (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`); and the cleanup check fails closed, keeping a tree when a git or gh read fails or when an open PR sits beside a merged one (a Cursor review thread on ml#2415).
  - v1.15.12 is a record of the Overtoad's four rulings of 2026-11-06, W0.1's run and juniper-recurrence 0.8.1's publish (2026-11-06). No round checks it (Overtoad ruling 2026-10-24). Its PR, ml#2467, added no entry here; v1.15.13 adds this one.
  - v1.15.13 is a record of the `[recurrence]` floor (ml#2473), juniper-recurrence#230, juniper-ml 0.11.4's cut and O13's narrowing (2026-11-06). No round checks it (Overtoad ruling 2026-10-24); its facts cite PyPI's `juniper-recurrence/0.8.1` metadata, the pre-flight's output, the merge commits of ml#2473 (`84569b4a`) and ml#2482 (`957f0e94`), recurrence `main` at `3529dfd9` with its post-merge runs, the TestPyPI job log of run 39197693617 (job 117883986182), Release `v0.11.4` with publish run 42230617125, and session `0b8fa86a`'s transcript lines 2029 and 2033.
  - v1.15.14 is a record of juniper-ml 0.11.4's publish and the two edits the Overtoad approved on 2026-11-07. No round checks it (Overtoad ruling 2026-10-24); its facts cite PyPI's and TestPyPI's 0.11.4 metadata and files, run 42230617125's jobs and approvals, Release `v0.11.4`, ml#2497's merge, the dry-run resolutions, PyPI's newest release of each package the parent paragraph names, and session `a02ac3a2`'s transcript (lines 547 and 558).
  - v1.15.15 is a record of R-OBS-SC-2, from P3-07 to the second lock round (2026-11-08 and 2026-11-09). No round checks it (Overtoad ruling 2026-10-24). Its rulings are dated from the four sessions' transcripts (`util/ad-hoc/2026-11-09_r_obs_sc_2_owner_answers.py`), and `util/ad-hoc/2026-11-09_r_obs_sc_2_record_reprobe.py` re-checked its other facts on 2026-11-09 (0 FAIL).
    - Those are the PRs' states, merge commits and files; the two Releases' tags; runs 42500706778 and 42499466753 with their jobs, approvals and `pypi` deployments; PyPI's and TestPyPI's files; each consumer lock, `pyproject.toml` and newest Release on `main`; and the source lines the follow-ups cite. The probe's before and after results are in the lock PRs' bodies, and P3-07's rounds in ml#2523's.
    - The trio's environments were read in place, read-only: `JuniperCascor1`'s `direct_url.json` files and the juniper-ml primary's `_version.py` and source, and the installed versions in `JuniperData` (`python3.14t`) and `JuniperCanopy1`.
    - Two independent agents reviewed the first draft, one re-deriving each fact from its source and one attacking its conclusions and scope. They found 1 BLOCKER (the draft read as if 0.4.2 ended the Sentry exposure), 8 MAJORs, 9 MINORs and 7 NITs, some found by both; this version applies them.
  - v1.15.16 is a record of R-OBS-SC-2's follow-ups (2026-11-09 to 2026-11-15). No round checks it (Overtoad ruling 2026-10-24). Its rulings are dated from seven sessions' transcripts, the arc's six (`b9dfa450` among them) and flood-4's `f2b4e7c3` (`util/ad-hoc/2026-11-09_r_obs_sc_2_owner_answers.py`; the two answers it prints as `None` are dated from the `user` entries that carry them), and the Overtoad's directive of 2026-11-15 from `b9dfa450`'s.
    - `util/ad-hoc/2026-11-15_r_obs_sc_2_followups_record_reprobe.py` re-checked these on 2026-11-15 (0 FAIL): the PRs' states, merge commits, times and files; the canopy PRs' and the fixes' ancestry in `v0.10.0` and `v0.14.0`; the three Releases' tags; the three publish runs' jobs, approvals and `pending_deployments`, the two image runs, GHCR's tags and the images' revision labels; PyPI's and TestPyPI's files (cascor 0.13.0's and 0.14.0's member by member, canopy 0.10.0's by sha256);
      - the floors (0.11.5's `[recurrence]` one among them), the caps and juniper-deploy's pins on `main` (`docker-compose.yml:598` among them, against GHCR's highest recurrence tag and the stale-pin check's lines); the register's `APD-ECO-016` rows; run 43669737463; the source lines each finding cites; the service-core commits past `juniper-service-core-v0.7.2` at `eeb5c694`; the v2 draft's stale lines; the archived reviews' tallies and the archive's `--check`; and the Overtoad's answers and directive.
      - since the gates: deploy#278 and deploy `main`'s pins (cascor 0.14.0 twice, canopy 0.10.0 three times, both helm tags), GHCR's highest cascor and canopy tags against them, the parent `Juniper/AGENTS.md`'s sha256 and both 2026-11-15 copies', and the 2026-11-15 dialog's three labels and times.
    - The two `pypi` gates and the recurrence pin move, so the probe accepts either state and prints the one it read: on its run of 2026-11-15 06:04Z, both gates PUBLISHED and the recurrence pin BEHIND. The trio's environments and ports, the primary's reflog, the parent `Juniper/AGENTS.md` and its copies were read in place, read-only. The memory records were read by hand, and the option texts from the transcripts.
    - Two independent Opus reviews read the first draft (session `b9dfa450`): a fact-check (agent `a26341d463f77d37d`: 1 BLOCKER, the canopy review tally; 3 MAJORs, 3 MINORs and 10 NITs) and an adversarial read (agent `a1665ffe2f43192ea`: 1 BLOCKER, `JuniperCascor1` "Unchanged"; 9 MAJORs, 19 MINORs and 9 NITs).
      - Every finding of both is applied, each re-checked at its source first, and none is declined. Both are archived, briefs and reports, in `reports/2026-11-15_r-obs-sc-2-follow-ups-reviews/`, beside the four other reviews v1.15.16 cites (the guard's two and the release bodies' two) and the five PRs' fix pass.
  - v1.15.17 is a record of the one-artifact publish (2026-11-15 to 2026-11-23). No round checks it (Overtoad ruling 2026-10-24). Its rulings are dated from three sessions' transcripts, `b9dfa450`, `85756bf1` and `0f9a729e` (session `crispy-forging-falcon`), each question read with its options, and the directive from `b9dfa450`'s.
    - Its facts were re-read on 2026-11-23: from `gh`, the PRs' states, merge and head commits, auto-merge events and bodies, the Releases, and run 38045867684's jobs; from PyPI's and TestPyPI's JSON, every PyPI release of the 18 publishers' packages; six releases' provenance, canopy 0.10.0's and cascor 0.14.0's at 12:09Z, and juniper-data 0.17.1's, juniper-ml 0.11.5's, juniper-recurrence 0.8.1's and juniper-observability 0.4.2's at 12:57Z; and the logs and files it names.
    - The audit and the identity check were re-run on every `main`, and the simulation on `main` at `81b8eaf7`. Their outputs are kept in `juniper-ml/tmp/2026-11-23-plan-v1-15-17-evidence/`.
    - An independent fact-check (an Opus agent of this record's session) read the draft before its PR: 1 MAJOR (three rename PRs merged at 12:30Z, after the draft's read), 8 MINORs and 7 NITs, no BLOCKER. Each was re-checked at its source and applied; none is declined. Its report and scripts are kept in `juniper-ml/tmp/2026-11-23-plan-v1-15-17-evidence/` too.
    - A second independent fact-check, of ml#2610's text, found 1 MAJOR (the rename census missed juniper-recurrence#237 and juniper-deploy#281), 3 MINORs and 2 NITs, and the sweep's workflow review settled `filter=latest`. Each was re-checked at its source and applied in ml#2610's second commit.
  - v1.15.18 is a record of the template sweep and its ports (2026-11-23 to 2026-11-26). No round checks it (Overtoad ruling 2026-10-24). Its rulings are quoted from the arc's record (`SW/dispositions.md`), where each session wrote them as its dialog returned them, not re-dated from the transcripts as v1.15.17's were, but for the three messages it dates from the transcripts' first timestamped entries (11:26:35Z in `3792e0cc`; 21:40:06Z and 21:40:15Z in `d769e173`).
    - Its facts were re-read on 2026-11-26: from `gh`, every PR's state, merge time, merge and head commits; from PyPI's and TestPyPI's JSON, juniper-observability 0.4.2 and 0.4.3; on the host, the primary's HEAD and reflog, the parent backups' sha256, the containers, the listening ports (21:54:57Z to 22:51:36Z) and the trio's environments (21:55:36Z); and the checker on every `main` ("18 of 18 pass").
    - Two independent Opus agents of this record's session read its first draft (launched after 22:08:05Z): a fact re-probe (0 BLOCKER, 3 MAJOR, 11 MINOR, 10 NIT) and a completeness and consequence attack (1 BLOCKER, 8 MAJOR, 18 MINOR, 11 NIT), overlapping on about a dozen items.
      - The BLOCKER: the plan still gave juniper-observability 0.4.3 to R-OBS-SC-3 in eleven passages. The MAJORs: the proof archive overstated, the three findings `…seven-worktrees-archived.md` sends here and the system temp-directory write `plan_v1_15_18_inputs.md` records, R45 to R52, two decisions the record leaves to the Overtoad, SWEEP item 28's second path, gap 16's owner, and what the 2026-11-23 archive backs.
      - Each was re-checked at its source and applied in the writer; none is declined. Both are archived, briefs, findings and fixes, in `SW/`.
    - A third independent Opus agent read the corrections, draft 2 (round 2, launched after 22:56:11Z): 0 BLOCKER, 1 MAJOR, 8 MINOR and 14 NIT, and seven round-1 findings applied wrongly and one part missed. The MAJOR: the archived parent copy in `buzzing-growing-whale` is the substituted text, not the restored backup, as round 1's A09 had read that archive's README.
      - Each was re-checked at its source and applied; none is declined. It is archived, brief, findings and fixes, in `SW/`.
    - Gates on the final files: the CodeQL prescreen predicts 0 alerts in the 17 new `.py` files; flake8 reports 0 for B914 and for F and E9; shellcheck is clean; the tmp- and home-path literal gates pass on the named files; `pre-commit run --files` exits 0 on every changed file outside `reports/`, which the hooks exclude; the doc-link check passes as CI runs it; and the markdown-structure screen counts 0 problems in the plan before and after.
  - v1.15.19 is a record of fix pass 12 (2026-11-29). No round checks it (Overtoad ruling 2026-10-24). Its facts were read on 2026-11-29: the alerts, their instances and the analyses from `gh`'s code-scanning API, and the Overtoad's choice and ruling from this session's transcript, each dated by its first timestamped entry (01:57:01Z and 10:40:30Z).
    - Round 1, one independent Opus agent of this record's session, read the change, its proof and this text before the PR: 1 BLOCKER, 2 MAJOR, 8 MINOR and 9 NIT.
      - The BLOCKER: this session's handoff still listed juniper-observability 0.4.3's `pypi` gate as open, though PyPI had served 0.4.3 since 2026-11-27. The MAJORs: the proof's expected diff for the probes named a place, not the statement, so a mutant that broke `suite()` passed it; and the record presented the session's reading of the stopping rule as settled, which the Overtoad had not ruled on.
      - Each was re-checked at its source and applied, but n1 (deferred to fix pass 13: §5, the note on the template sweep), n5 (its brief stays as the reviewer read it) and n6 (an auto-memory line, due after the merge).
    - Round 2, a second agent, read the corrections: 0 BLOCKER, 1 MAJOR, 8 MINOR and 6 NIT. The MAJOR: the corrected text said a run directory copies with any tool, while each kept a dangling symlink; the proof now removes it too. Each was re-checked and applied, R2-M1 by its alternative.
    - Both rounds are archived, briefs, findings and fixes, in `reports/2026-11-29_fix-pass-12-review/`.
    - Gates on the final files, each passing:
      - the CodeQL prescreen (0 predicted alerts in the four `.py` files) and the helpers check (`util/ad-hoc/2026-11-26_flood4_s16_helpers_check.py`, the scripts given as arguments: 0 problems); flake8 (0 for B914, F and E9 in all four, and 0 for E2 and B in the two new ones; the two changed ones keep the eight E203s their landed copies had); `bash -n` and shellcheck;
      - the tmp- and home-path literal gates, on the named files and, with the new files staged, on the whole scope; `pre-commit run --files` (exit 0, no file changed), which reaches neither `reports/` nor `prompts/`, both excluded by its configuration, so the handoff was checked by hand (no trailing space, a final newline); and the doc-link check as CI runs it;
      - on a probe commit, the symbol-loss and docs-deletion screens (no unwaived finding) and the markdown-structure delta (0 regressions).
  - v1.15.20 is a record of the first Release through a swept publisher and of `…REMAINING-TASKS.md`'s news of 2026-11-29. No round checks it (Overtoad ruling 2026-10-24). Its facts were read on 2026-11-29 and 2026-11-30: the Release, its run's jobs, steps, approvals, artifact and logs from `gh`; the files and their provenance from PyPI's and TestPyPI's JSON and integrity APIs; the image digest from GHCR's registry API.
    - The R-OBS-SC-2 news is `…REMAINING-TASKS.md`'s (ml#2695, ml#2705). Its two merges and PyPI's 0.4.3 were re-read against `gh` and PyPI the same day, and agree.
    - v1.15.19's verification, re-run on `main` at `98d41b97`: alerts 1145 and 1144 `fixed` (11:19:28Z); `main`'s analysis of the merge `d8224b66` reads 326 results, its parent's 328; the equivalence proof `RESULT: PASS` (13 of 13); the review archive's check 70 PASS; the done-check "18 of 18 pass" (run 20261129T232455Z).
    - v1.15.19's writer's `--check` exits 1 there, reporting its section 5 note pending. A word diff of the plan's note against the writer's text finds three differences, each the same word respelled by juniper-ml#2703, and none else. `main` then moved to `8e27da33` (ml#2706, no files; ml#2708, ten new files), `fbf8f621` (ml#2709, merged 2026-11-30 00:49:25Z, four files) and `f63ccdf2` (ml#2712, merged 01:19:57Z, `CHANGELOG.md` only), which touch neither the plan nor `…REMAINING-TASKS.md`.
    - The outputs are kept in this record's session's `tmp/s30dd287a/evidence/`: the proof's (`RESULT: PASS (statement diff as expected; 13 of 13 cases equal)`, from its re-run of 00:39:23Z on `8e27da33`, cases in `tmp/fix-pass-12-equivalence/20261130T003923Z-nsuset05/`), the word diff's, GHCR's manifest read and the `pypi` deployment's statuses.
    - Round 1, one independent agent of this record's session, read the change and its sources before the PR: 1 BLOCKER, 1 MAJOR, 8 MINOR and 7 NIT.
      - The BLOCKER: six stale passages unmarked (three gave R-OBS-SC-3 0.4.4, three had R21's second pass and R22 to come). The MAJOR: "no record of the template's review holds a digest" was false, the canopy port review's saved log holding `sha256:411241df…`.
      - Each was re-checked at its source and applied. The check's step names were widened past the round's fix to the install step's three names on `main` ("Verify TestPyPI install", "Verify install from TestPyPI" and "Verify install from TestPyPI (no-deps, version-only import)"), and it allows juniper-data's notify-consumers jobs, the one extra job the port checker allows (review round 2).
    - Round 2, a second independent agent, read the corrections and the new text (the rulings, the archive, the handoff): 0 BLOCKER, 3 MAJOR, 4 MINOR and 5 NIT.
      - The MAJORs: the check failed good Releases of 3 of the 18 publishers (two name their install step a third way, and juniper-data has its `notify-consumers` job); the removals read as ready, though git refuses five of the six; and the merge ruling lacked its condition.
      - Each was re-checked at its source and applied; the archive of the five worktrees' uncommitted files and `remove_worktrees.bash` version 2 followed (§6).
    - Round 3, a third independent agent, read round 2's three MAJORs and the work added after round 2: each MAJOR CLOSED; and 0 BLOCKER, 1 MAJOR, 7 MINOR and 3 NIT in the new work.
      - The MAJOR, R3-01: `verify_archived.py` never hashed the live files, so a dirty file edited again after the archive would pass, and `--force` would delete its new content. It now hashes each live file too; the round's own harness, re-run by this session, refuses that case.
      - It re-derived all 7,911 archived rows rather than trusting the classifier: each rename-only and link-copy row equals git byte for byte but where "owner" became "Overtoad" (46,414 such words, and no other change). Each MINOR and NIT was applied.
    - Merge approval: the Overtoad's **"Yes, merge when green (Recommended)"** (AskUserQuestion asked 2026-11-29 23:46:54Z, answered 2026-11-30 00:33:05Z; this record's session), to "May I merge this session's juniper-ml PR with util/safe_merge.py once its required checks pass on the current head and its independent review leaves no BLOCKER or MAJOR open?".
    - Gates on the final files, each passing:
      - the CodeQL prescreen (0 predicted alerts in the two `.py` files), the helpers check (0 problems) and flake8 (0 for B914, F, E9, E2 and B);
      - the tmp- and home-path literal gates (the first caught one line of the writer, reworded); `pre-commit run --files` (exit 0, no file changed), which reaches neither `reports/` nor `prompts/`; and the doc-link check as CI runs it;
      - on a probe commit, the symbol-loss and docs-deletion screens (no unwaived finding) and the markdown-structure delta (0 regressions).
- **Gate severity, from round 9.** The gate is a screen, and every round has found forms it misses.
  - From round 9, a gate finding is a BLOCKER only when the gate fails open or misses a form in the case list of `util/ad-hoc/2026-10-05_gate_regression.py`.
  - A variant of a listed form (other quoting, escaping, separators or wrappers) is a MINOR, because the line read (§3 XC-PRESERVE method) is its control. This is not in `…CONSENSUS-PROCEDURE.md`; it keeps a variant from reopening the plan while still adding each one to the case list.
  - Round 9 showed that this holds only where the read lists the variant (`EX/round9-laneB1-safety.md` R9B1-02). So, from round 10, a variant is a MINOR only when it sits on a line that names a credential or carries a marker, or on one of the two lines below one; since round 9's reconciliation `--names` prints all three, which round 10 refuted. A variant the read would not list is a MAJOR.
  - Round 10 found the read missing layouts its own description covered (`EX/round10-laneA-reprobe.md` R10A-01; `EX/round10-laneB1-safety.md` R10B1-02, R10B1-03). Its docstring now states a contract, and the regression tests it: every line that names a credential or carries a marker, and the five non-blank lines under each, with every value masked.
  - So, from round 11: a variant is a MINOR when the read lists it, which the round tests rather than infers from position.
    - A layout outside the contract (six or more lines below its name, a name split across lines, a credential with neither a name nor a marker among the lines the read prints) is a listed limit of both instruments, a MINOR, added to the case list; the every-line read is its control where the plan requires that read. A layout inside the contract that the read misses is a defect of the read, a MAJOR.
  - Round 11 found the read missing its own contract, and its check missing most mutants of it (`EX/round11-laneB1-safety.md` R11B1-01..04, R11B1-07). From round 12, the contract is the four clauses of the read's docstring, each pinned by the regression's contract check, and a reconciliation that changes the read reruns the mutation run (`EX/round11-reconciliation.md`).
  - Round 12 found 23 mutants (20 distinct) that survived that check (`EX/round12-laneA-reprobe.md` R12A-01; `EX/round12-laneB1-safety.md` R12B1-01..04; `EX/round13-laneA-reprobe.md` R13A-05). From round 13 the mutation run is a kept script, `util/ad-hoc/2026-10-08_line_read_mutation_run.py`, over an archived set, `EX/round12-mutants.json` and since round 13 `EX/round13-mutants.json`.
    - A lane gives each surviving mutant as an exact replacement, the reconciliation adds it to the set, and the reconciliation's rerun must catch every mutant in it (`EX/round12-reconciliation.md`; `EX/round13-laneA-reprobe.md` R13A-12).
  - Round 13 found 17 more that survived both checks (`EX/round13-laneA-reprobe.md` R13A-01..04; `EX/round13-laneB1-safety.md` R13B1-03..07), each fixed and pinned (`EX/round13-reconciliation.md`).
  - Round 14 found 12 more that survived both checks, all pins (`EX/round14-laneB-attack.md` R14B-01..07). By the Overtoad's rulings they are listed limits of the checks, not fixed (§3 XC-PRESERVE method), and `EX/round14-mutants-laneB.json` keeps them, each still surviving, for the next edit of the read.
- **Ending rule, from round 10.** See the termination rule above: a round with no BLOCKER and no MAJOR ends validation. This is not in `…CONSENSUS-PROCEDURE.md` either. Round 10 had six MAJORs, round 11 eight and round 12 fourteen; round 13 had one BLOCKER and sixteen MAJORs, so round 14 runs.
  - From round 13, by the Overtoad's ruling of 2026-10-10, a round whose only MAJORs are the line read's pins (its surviving mutants) also ends validation, those MAJORs recorded as the read's listed limits. This is not in `…CONSENSUS-PROCEDURE.md` either.
  - Round 14 had seven pins and one MAJOR of another kind, R14A-01, so by these rules round 15 would run. On 2026-10-24 the Overtoad ruled to correct and land instead, with no round 15. R14A-01 was re-derived by the reconciler and applied, and no round checks v1.14.0's text (Round 14). This is not in `…CONSENSUS-PROCEDURE.md` either.
- **The snapshot.** "As of" covers what the live census measured: open PRs, merges, releases and PyPI. Host state, CI budgets and file contents are as of each report's own `measured_at`.
- **Instruments.** These live in `util/ad-hoc/`.
  - `2026-10-04_gitleaks_zero_rule_probe.py`, `2026-10-04_plan_id_coverage.py`, `2026-10-04_markdown_secret_shape_scan.py`, `2026-10-04_markdownlint_rule_summary.py` and `2026-10-05_ecosystem_live_census.py` were moved there from the session scratchpad, per juniper-ml's `AGENTS.md` § Script placement.
  - A sixth, `2026-10-05_archive_report_headers.py`, added the archive headers to the agent-written reports.
  - The scan tool was rewritten after each of rounds 4–9:
    - round 4 found it failing open (`EX/round4-laneB-attack.md` R4B-01), and it was rewritten before v1.4.0;
    - round 5 found it still trusting the scanner to read what it counted (`EX/round5-laneA-reprobe.md` R5A-01), and it was rewritten again before v1.5.0;
    - round 6 found its rules crossing lines and missing the ecosystem's own flag (`EX/round6-laneA1-gate.md` R6A1-01, R6A1-02), and it was rewritten a fourth time, as v4, before v1.6.0;
    - round 7 found the same swallow within one line, Markdown labels it missed, and the default rules' swallow (`EX/round7-laneA-reprobe.md` R7A-01; `EX/round7-laneB1-safety.md` R7B1-01, R7B1-02), and it was rewritten a fifth time, as v5, before v1.7.0;
    - round 8 found a prefixed swallow, PEP 604 annotations, argv lists, JSON-list values and escaped refusal texts (`EX/round8-laneA-reprobe.md` R8A-01; `EX/round8-laneB1-safety.md` R8B1-01..04), and it was rewritten a sixth time, as v6, before v1.8.0;
    - round 9 found the swallow back after a separator (`EX/round9-laneB1-safety.md` R9B1-01), and it was rewritten a seventh time, as v7, before v1.9.0;
    - round 10 changed none of its rules: the misses it found went into the docstring's limits, each one the line read lists (`EX/round10-laneB1-safety.md` R10B1-03..05); its over-reach (`EX/round10-laneB1-safety.md` R10B1-06) is listed too;
    - round 11 changed none of its rules either; its limits grew (`EX/round11-laneB1-safety.md` R11B1-11, R11B1-14);
    - round 12 changed none of its rules; its docstring lists round 12's misses (`EX/round12-laneB1-safety.md` R12B1-05, R12B1-12);
    - round 13 changed nothing in it (`4e2158c8b6fc15e8`, unchanged; `EX/round13-reconciliation.md`), and nor did round 14 (`EX/round14-reconciliation.md`).
  - A seventh, `2026-10-05_gate_regression.py`, replays rounds 4–12's cases against the gate, so a later edit can be checked against every case that broke an earlier version; since round 9 it also checks the line read, since round 10 the read's contract, and since round 13 the read's stderr and the exact form of each output line (`EX/round13-laneB2-schedule.md` R13B2-13; `EX/round13-laneB1-safety.md` R13B1-03, R13B1-04).
    - Since round 14's reconciliation, round 13's three synthetic keys name no credential word, because CodeQL read those values as credentials (ml#2318, code-scanning alerts 1059 and 1060).
  - An eighth, `2026-10-05_masked_finding_shape.py`, prints a masked shape around each gate finding (letters and digits replaced by class and length), so a finding can be classified without printing its value.
    - Since round 8's reconciliation its `--names` mode does the same around every credential name in a set of files, for the line read.
    - Since round 9's, it also lists credentials with no name, prints the lines below a name with no value beside it, has an `--all` mode for the every-line read, fails closed, and masks Unicode and every word after a name.
    - Since round 10's, it prints the five lines under every listed line, reads blanks as name separators, masks every value, counts bytes in KEY mode, and states its contract (`EX/round10-reconciliation.md`).
    - Since round 11's, it prints each listed line whole with the line above, reads any short separator inside a name, numbers lines as the gate does, masks punctuation and refuses an empty root, and the regression's check catches 23 mutants of it (`EX/round11-reconciliation.md`).
    - Since round 12's, it masks names too, so nothing prints in clear but blanks; lists `openssl`'s argv-list spellings, `-password` and `HTTP_AUTHORIZATION`; counts hex keys and UUIDs; and in KEY mode prints whole lines with the finding's offset and refuses by `lstat`. The regression's check catches the 57 entries of `EX/round12-mutants.json` (`EX/round12-reconciliation.md`).
    - Since round 13's, it prints no `names=` or `markers=` count and only ASCII spaces and tabs as they are; lists bare `TOKEN=`, `PASSWORD=` and `SECRET=` lines and env-style names after leading underscores; names a malformed KEY by its position, masked; and checks the keys-file by `lstat`. The regression's check catches the 81 entries of `EX/round13-mutants.json` (`EX/round13-reconciliation.md`).
    - Since round 14's, its docstring lists the 12 pins as limits of the checks, a raw file name in the PATH field (R14B-10), and the lower-case bare keys and `authid` queries `--names` misses (R14B-11). Its code is unchanged (`EX/round14-reconciliation.md`).
  - A ninth, `2026-10-08_line_read_mutation_run.py`, builds each mutant of the line read in a mutants file and runs the regression's two line-read checks against it, so a mutation claim can be re-run rather than rebuilt (`EX/round12-reconciliation.md`).
    - Since round 13's reconciliation it counts every entry, reports an entry with no replacement as BUILD-FAIL and prints each file's entry count (`EX/round13-laneB1-safety.md` R13B1-12).
    - Since round 14's it refuses a file that repeats a member name, reports an entry with the id `BASELINE` or with no directory of its own under `--out` as BUILD-FAIL, and fails a run whose tallies do not add up to its entry count (`EX/round14-laneB-attack.md` R14B-08, R14B-09).
    - `2026-10-08_build_round12_mutants.py` shows how `EX/round12-mutants.json` was assembled from the three rounds' mutant files, and rebuilds it byte for byte.
    - `2026-10-10_build_round13_mutants.py` builds `EX/round13-mutants.json` (81 entries, from 87 read; six collapse by built read and the empty one is left out by name): round 12's 57, the round-13 lanes' surviving mutants and twelve mutants of the code round 13 added, deduplicated by the read each builds.
    - `2026-10-08_pr_printed_line_screen.py` screens, in-process, the lines the masked read prints for a PR's new or changed files, since a read that masks names no longer shows what a listed line holds.
    - `2026-10-10_all_pass_token_classes.py` classifies, in-process, the tokens the `--all` pass counts as random-looking (paths, session ids, hashes, published text, dated names, word identifiers and the rest), printing none of them.
  - Three more support a push: `2026-10-10_verify_blobs_on_ref.py` checks that a merged ref carries exactly the blobs sent, `2026-10-10_precommit_on_path_list.py` runs the pre-commit hooks over a PR's path list, and `2026-10-24_sequence_safety_on_paths.py` runs CI's two sequence-safety screens over that list before any commit exists (`EX/round14-reconciliation.md`).
  - Four of these tools carried CodeQL-only edits in ml#2214.
  - `2026-10-04_plan_id_coverage.py` was corrected in round 8's reconciliation: it had missed R-IDs with one digit (`P2-R8`).
  - `2026-10-05_ecosystem_live_census.py` was made to fail closed in round 9's: a failed read used to print "0 open" or "none" (`EX/round9-laneA-reprobe.md` R9A-08); in round 10's, it refuses a malformed `--since` (`EX/round10-laneA-reprobe.md` R10A-07), and in round 11's a future one, sending a normalized UTC time (`EX/round11-laneA-reprobe.md` R11A-09; `EX/round11-laneB1-safety.md` R11B1-10).

---

## Changed by this plan

- **Created**:
  - this file, `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`;
  - in `reports/2026-10-04_consolidated-development-plan/`:
    - the ten extraction reports: `extraction-P1-backup.md`, `extraction-P2-canopy.md`, `extraction-P3-defect-register.md`, `extraction-P4-release-P11-k8s.md`, `extraction-P5-partition.md`, `extraction-P6-perf.md`, `extraction-P7-logging.md`, `extraction-P8-harness.md`, `extraction-P9-ci-budget-P10-ci-tools.md`, `extraction-P12-equities.md`;
    - the round-1 lane reports: `round1-laneA1-residue-P1-P3.md`, `round1-laneA2-residue-P4-P5-P11-P12.md`, `round1-laneA3-residue-P6-P10.md`, `round1-laneA4-live-census.md`, `round1-laneA5-citation-fidelity.md`, `round1-laneB1-prioritization-attack.md`, `round1-laneB2-safety-actionability-attack.md`;
    - the round-2 lane reports: `round2-laneA-reprobe-corrections.md`, `round2-laneB-attack-the-corrections.md`;
    - the round-3 lane reports: `round3-laneA-reprobe.md`, `round3-laneB-attack.md`;
    - the round-4 lane report: `round4-laneB-attack.md`;
    - the round-5 lane reports: `round5-laneA-reprobe.md`, `round5-laneB-attack.md`;
    - the round-6 lane reports: `round6-laneA1-gate.md`, `round6-laneA2-claims.md`, `round6-laneA3-consistency.md`;
    - the round-7 lane reports: `round7-laneA-reprobe.md`, `round7-laneB1-safety.md`, `round7-laneB2-schedule.md`;
    - the round-8 lane reports: `round8-laneA-reprobe.md`, `round8-laneB1-safety.md`, `round8-laneB2-schedule.md`;
    - the reconciliations: `round1-reconciliation.md`, `round2-reconciliation.md`, `round3-reconciliation.md`, `round4-reconciliation.md`, `round5-reconciliation.md`, `round6-reconciliation.md`, `round7-reconciliation.md`, `round8-reconciliation.md`, `round9-reconciliation.md`, `round10-reconciliation.md`, `round11-reconciliation.md`;
    - the round-9 lane reports: `round9-laneA-reprobe.md`, `round9-laneB1-safety.md`, `round9-laneB2-schedule.md`;
    - the round-10 lane reports: `round10-laneA-reprobe.md`, `round10-laneB1-safety.md`, `round10-laneB2-schedule.md`;
    - the round-11 lane reports: `round11-laneA-reprobe.md`, `round11-laneB1-safety.md`, `round11-laneB2-schedule.md`;
    - the round-12 lane reports: `round12-laneA-reprobe.md`, `round12-laneB1-safety.md`, `round12-laneB2-schedule.md`; its reconciliation, `round12-reconciliation.md`; and the mutant set its reconciliation ran, `round12-mutants.json`;
    - the round-13 lane reports: `round13-laneA-reprobe.md`, `round13-laneB1-safety.md`, `round13-laneB2-schedule.md`; the lanes' mutant files, `round13-mutants-laneA.json`, `round13-mutants-laneB1.json` and `round13-mutants-laneB1-2.json`; its reconciliation, `round13-reconciliation.md`; and the mutant set its reconciliation ran, `round13-mutants.json`;
    - the round-14 lane reports: `round14-laneA-reprobe.md`, `round14-laneB-attack.md`; Lane B's mutant file, `round14-mutants-laneB.json`, whose 12 entries are the listed limits; and its reconciliation, `round14-reconciliation.md`;
  - in `util/ad-hoc/`: `2026-10-04_gitleaks_zero_rule_probe.py`, `2026-10-04_plan_id_coverage.py`, `2026-10-04_markdown_secret_shape_scan.py`, `2026-10-04_markdownlint_rule_summary.py`, `2026-10-05_ecosystem_live_census.py`, `2026-10-05_archive_report_headers.py`, `2026-10-05_gate_regression.py`, `2026-10-05_masked_finding_shape.py`, `2026-10-08_line_read_mutation_run.py`, `2026-10-08_build_round12_mutants.py`, `2026-10-08_pr_printed_line_screen.py`;
    - and `2026-10-10_all_pass_token_classes.py`, landed with the record (ml#2214); then, with v1.13.0 and v1.14.0's PR, `2026-10-10_build_round13_mutants.py`, `2026-10-10_precommit_on_path_list.py`, `2026-10-10_verify_blobs_on_ref.py` and `2026-10-24_sequence_safety_on_paths.py`; then, with v1.15.0's PR, `2026-10-25_p12_arc_state_reprobe.py` and `2026-10-25_consolidated_plan_v1_15_0_p12_arc.py`;
    - with v1.15.1's PR, `2026-10-25_consolidated_plan_v1_15_1_session_record.py`; with v1.15.2's, `2026-10-26_consolidated_plan_v1_15_2_r_ml_servers_shipped.py`; with v1.15.3's, `2026-10-26_consolidated_plan_v1_15_3_servers_patch_path_corrected.py`; with v1.15.4's, `2026-10-26_consolidated_plan_v1_15_4_juniper_ml_0_11_3_published.py`;
    - with v1.15.5's, `2026-10-27_consolidated_plan_v1_15_5_client_0_3_1_published.py` and `2026-10-27_verify_recurrence_client_0_3_1_published_wheel.py`;
    - with v1.15.6's, `2026-10-28_consolidated_plan_v1_15_6_p5_11_closed_cascor_0_13_0_at_gate.py`;
    - with v1.15.7's, `2026-10-28_consolidated_plan_v1_15_7_cascor_0_13_0_published.py` and `2026-10-28_verify_cascor_0_13_0_published_wheel.py`;
    - with v1.15.8's, `2026-10-29_consolidated_plan_v1_15_8_cascor_primary_carries_731.py`;
    - with v1.15.9's, `2026-10-30_consolidated_plan_v1_15_9_deploy_pin_test_accuracy_trio_stopped.py`, which cites `2026-10-30_index_correction_row_failed.py` and `2026-10-30_test_accuracy_731_smoke_suite.yaml` (both landed by ml#2390);
    - with v1.15.10's, `2026-11-01_consolidated_plan_v1_15_10_apd_ml_002_closed.py` and `2026-11-01_register_close_apd_ml_002.py`;
    - with v1.15.11's, `2026-11-01_simulate_w0_1_env_refresh_pip_check.py` and `2026-11-04_p12_worktree_cleanup_check.bash`;
    - with v1.15.12's, `2026-11-06_plan_v1_15_12_spec_v0_2_2_owner_rulings.py`, `2026-11-04_dirty_worktree_files_landed_check.py` and `2026-11-04_p12_force_remove_landed_worktrees.bash`;
    - with v1.15.13's, `2026-11-06_consolidated_plan_v1_15_13_floor_0_11_4_o13_narrowed.py`; the floor's `2026-11-06_raise_recurrence_floor_0_8_1.py` and the cut's `2026-11-06_juniper_ml_0_11_4_cut_cochanges.py` landed with ml#2473 and ml#2482;
    - with v1.15.14's, `2026-11-07_consolidated_plan_v1_15_14_juniper_ml_0_11_4_published.py`, `2026-11-07_parent_agents_released_paragraph_reprobe.py` and `2026-11-07_parent_agents_md_juniper_ml_0_11_4.py`; the publish check `2026-11-07_verify_juniper_ml_0_11_4_published.py` landed with ml#2510;
    - with v1.15.15's, `2026-11-09_consolidated_plan_v1_15_15_r_obs_sc_2_shipped.py`, `2026-11-09_r_obs_sc_2_record_reprobe.py`, `2026-11-09_r_obs_sc_2_owner_answers.py` and `2026-11-09_wait_for_pypi_gates.py`; P3-07's `2026-11-08_p3_07_sentry_wire_probe.py` and `2026-11-08_p3_07_mutation_check.py` landed with ml#2523;
      - and the second lock round's eight, each named `2026-11-09_lock_round_2_` and then `fetch_consumers.py`, `facts.py`, `env_record.py`, `probe.py`, `run_probes.py`, `refresh.py`, `changelog_insert.py` or `tested_section.py`;
    - with v1.15.16's, `2026-11-15_consolidated_plan_v1_15_16_r_obs_sc_2_followups.py` (the writer) and `2026-11-15_r_obs_sc_2_followups_record_reprobe.py` (the re-probe), and eight tools of session `b9dfa450`:
      - `2026-11-15_archive_r_obs_sc_2_reviews.py`, which ran and built the reviews' archive (below), and whose `--check` passes;
      - `2026-11-15_probe_published_images_cascor_0_14_0_canopy_0_10_0.py`, which ran at 03:33Z (exit 0); and `2026-11-15_verify_cascor_0_14_0_canopy_0_10_0_published.py`, which ran on TestPyPI (all PASS) and on `--control` (the floors and the round-up FAIL, as designed), and, after both gates, against PyPI (05:41:45Z, 0 failed checks);
      - `2026-11-15_image_lock_moves_cascor_canopy.py`, which ran (cascor's CPU lock: 17 pins moved and `six` dropped; canopy's: 21 moved and `lazy-importer` added); and `2026-11-15_deploy_pin_cascor_0_14_0_canopy_0_10_0.py`, which ran on base `6c9e57f8` and produced juniper-deploy#278;
      - `2026-11-15_pre_push_gate_run.bash`, which ran the pre-push gate for #278 and for this plan's PR (PASS both); `2026-11-15_masked_read_random_token_triage.py`, which triaged the masked `--all` read of the review archive (54 random-looking tokens: 40 parts of repository paths, 11 commit shas, 3 path-shaped; none a credential); and `2026-11-15_parent_agents_released_paragraph_cascor_0_14_0_canopy_0_10_0.py`, which ran and made the parent edit (XC-P12);
      - and the follow-ups' own tools, landed with their PRs: ml#2555's six `2026-11-12_` tools, `tools_floors_observability_0_4_2_service_core_0_7_2.py`, `run_with_blank_sentry_dsns.py`, `fastapi_telemetry_opt_out_mutation_check.py`, `fork_retry_after_round_up_mutation_check.py`, `upload_set_hashes.py` and `rehome_worktree_edits_on_new_main.py`; and ml#2576's `2026-11-12_retry_after_guard_mutation_check.py`;
      - ml#2558's `2026-11-13_juniper_ml_0_11_5_cut_cochanges.py` and `2026-11-13_juniper_ml_0_11_5_security_notes_header.py`; and ml#2568's `2026-11-14_cascor_canopy_release_cochanges.py`, `2026-11-14_parent_agents_released_paragraph_0_11_5.py`, `2026-11-15_cascor_0_14_0_canopy_0_10_0_security_notes_header.py` and `2026-11-15_cascor_canopy_release_notes_corrections.py`;
    - and with v1.15.17's, `2026-11-23_consolidated_plan_v1_15_17_one_artifact.py` (the writer), `2026-11-23_one_artifact_carry_scripts_verified.py`, `2026-11-23_jobs_filter_latest_after_rerun_failed_probe.py` and `2026-11-23_ceremony_install_job_simulation.py`, and the one-artifact arc's 26 scripts, uncommitted until then:
      - the audit, `2026-11-15_publish_workflow_artifact_audit.py`; cascor's writers, `2026-11-15_cascor_one_artifact_publish_edits.py` and `2026-11-15_cascor_one_artifact_followup_tree.py`; `2026-11-15_cascor_one_artifact_live_index_rehearsal.py`; and the ten helpers in `2026-11-15_cascor_one_artifact_helpers/`;
      - the seven port writers, `2026-11-15_<repo>_one_artifact_publish_port.py` (canopy, cascor-client, cascor-worker, data, data-client, juniper-ml and recurrence); and `2026-11-15_publish_port_clone.py`, `2026-11-15_publish_port_survey.py`, `2026-11-15_publish_port_template_identity.py`, `2026-11-15_fetch_pr_files.py` and `2026-11-15_build_gate_payload.py`.
    - and with v1.15.18's, `2026-11-26_consolidated_plan_v1_15_18_template_sweep.py` (the writer) and `2026-11-26_archive_one_artifact_sweep_reviews.py` (the review archive, below), and the template sweep's scripts, uncommitted until then:
      - its seven, byte for byte as `tmp/arc/sweep_scripts.sha256` in `ethereal-munching-peacock` lists them: cascor's writer `2026-11-23_cascor_one_artifact_sweep_edits.py`; the checker `2026-11-23_publish_port_template_identity.py` and its pins `2026-11-24_publish_port_install_pins.json`; `2026-11-23_publish_one_artifact_test_lens_mutations.py` and `…_test_lens_proposed_fixes.py`; and `2026-11-23_publish_sweep_r2_review_probes.py` and `…_r4_review_probes.py`;
      - the eight port writers of 2026-11-26, `<repo>_one_artifact_sweep_port.py` (canopy, cascor-client, cascor-worker, data, data-client, juniper-ml and recurrence) and `juniper-cascor-client_pypi_check_two_causes.py`, byte for byte but juniper-ml's, whose five unused tuple targets are renamed `_` for CodeQL. Run on `bceac63c`, the original and the renamed copy write the same 18 files, each equal to `main`'s at `e2e463ea`;
      - three of session `3792e0cc`'s tools, promoted with headers and made to run from any juniper-ml checkout (paths from the script's own place, a `PYTHON` override, a fresh output directory under the checkout's `tmp/`; the pin tool reads earlier pins from git history and no longer rewrites `ethereal-munching-peacock`'s manifest): `2026-11-26_publish_port_verify_all_mains.bash` (the done-check), `2026-11-26_publish_port_check_pr_head.bash` and `2026-11-26_publish_port_apply_install_pin.py`.
  - the arc's five mid-arc handoffs, each consumed:
    - `HO/HANDOFF_2026-10-04_consolidated-development-plan-round-2-reconcile-then-pr.md`, `HO/HANDOFF_2026-10-05_consolidated-development-plan-finish-v1.6-round-7-then-pr.md` and `HO/HANDOFF_2026-10-08_consolidated-development-plan-finish-round-10-reconcile-then-round-11-and-pr.md`, by the session that wrote them;
    - `HO/HANDOFF_2026-10-08_consolidated-development-plan-reconcile-round-12-then-round-13-and-pr.md`, by the session that reconciled round 12;
    - `HO/HANDOFF_2026-10-10_consolidated-development-plan-reconcile-round-13-rebaseline-drift-then-pr.md`, by session `560c1ec5`.
  - with v1.15.0's PR, the recurrence × equities arc's handoff `HO/HANDOFF_2026-10-25_recurrence-equities-juniper-ml-0-11-1-published-servers-floors-next.md` (P12's, not this plan's).
  - with v1.15.15's PR, R-OBS-SC-2's handoffs `HO/HANDOFF_2026-11-08_r-obs-sc-2-cut-pypi-gates-lock-round-next.md`, `HO/HANDOFF_2026-11-09_r-obs-sc-2-lock-round-prepped-probe-ruled-gates-pending.md` and `HO/HANDOFF_2026-11-09_r-obs-sc-2-published-lock-round-merged-plan-v1-15-15-next.md`, and the session's own, `HO/HANDOFF_2026-11-09_r-obs-sc-2-recorded-plan-v1-15-15-owner-items-next.md` (not this plan's).
  - R-OBS-SC-2's follow-up handoffs, each landed by its own PR (not this plan's): `…four-ruled-four-open.md` (ml#2546), `…five-prs-validated-opening-next.md` (ml#2556), `…0-11-5-at-pypi-gate-guard-cuts-plan-next.md` (ml#2563, and its 2026-11-14 update, ml#2565) and `…guard-pr-plan-v1-15-16-next.md` (ml#2574).
  - with v1.15.16's PR, the reviews' archive `reports/2026-11-15_r-obs-sc-2-follow-ups-reviews/`, 14 files: its `README.md`, six reviews' briefs and reports, and the five PRs' fix pass, built by `util/ad-hoc/2026-11-15_archive_r_obs_sc_2_reviews.py`.
  - the one-artifact publish's handoffs, each landed by its own PR (not this plan's): `…one-artifact-landed-ports-plan-v1-15-17-next.md` (ml#2591), `…8-prs-open-reviews-then-merge-plan-v1-15-17-next.md` (ml#2594) and `…sweep-ruled-brief-cascor-plan-v1-15-17-next.md` (ml#2603).
  - with v1.15.18's PR, the review archive `reports/2026-11-23_one-artifact-template-sweep-reviews/` (`SW/`): its `README.md`, the arc's record (`dispositions.md`), the briefs of rounds 4 to 12, of fix passes 3 to 11 and of the landing, the reports of rounds 6 to 12, the sweep's and the ports' briefs, the ports' reviews and executor reports, and this record's own validation, built by `util/ad-hoc/2026-11-26_archive_one_artifact_sweep_reviews.py`.
  - the template sweep's handoffs, each landed by its own PR (not this plan's): `…land-after-cascor-772.md` (ml#2614), `…round-7-then-ports-plan-v1-15-18.md` (ml#2620), `…fix-pass-7-round-9-then-ports.md` (ml#2630), `…fix-pass-11-final-ports-next.md` (ml#2658) and `…18-of-18-plan-v1-15-18-next.md` (ml#2676).
  - with v1.15.19's PR: `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py` (the writer) and `util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py` (the proof); its review, `reports/2026-11-29_fix-pass-12-review/` (both rounds' briefs, findings and fixes);
    - and this record's session's handoff `HO/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`, which supersedes `HO/HANDOFF_2026-11-27_one-artifact-sweep-plan-v1-15-18-landed-overtoad-decisions-and-worktree-archive-next.md` (ml#2687, the same session's handoff of 2026-11-27, landed by its own PR).
  - with v1.15.20's PR: `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py` (the writer) and `util/ad-hoc/2026-11-29_swept_release_sha256_check.py` (the check); its review, `reports/2026-11-29_plan-v1-15-20-review/`; and this record's session's handoff `HO/HANDOFF_2026-11-30_one-artifact-sweep-plan-v1-15-20-first-swept-release-checked-fix-pass-13-next.md`, which supersedes `HO/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md` (ml#2700).
- **Modified** (v1.15.19's PR): `util/ad-hoc/2026-11-23_publish_port_template_identity.py` (fix pass 12: `a452db3d…` → `859a20c7…`), `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py` (`bc697f2b…` → `9f7e4add…`), `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash` (its pin and header) and `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash` (its header).
- **Created outside the repository**:
  - the auto-memory file `reference_a_vanished_finding_is_a_narrowing_until_explained.md` (diff finding keys across gate versions on a fixed corpus; a finding that vanishes is a narrowing until explained);
  - by session `560c1ec5` (2026-10-10), the auto-memory file `reference_ci_parity_gitleaks_local_scan.md`.
  - by session `f58cf63e` (2026-11-08), recorded with v1.15.15, the auto-memory file `reference_host_grep_is_ugrep_honouring_ignore_files.md` (the host's `grep` is ugrep, which honors `.gitignore`).
  - by session `218ff61e` (2026-11-13), recorded with v1.15.16, the auto-memory file `reference_owner_dialog_blocks_the_session.md` (an Overtoad dialog blocks the session until it is answered).
  - by v1.15.17's writer session (2026-11-23): `juniper-ml/tmp/2026-11-23-plan-v1-15-17-evidence/`, the 2026-11-23 re-reads' outputs, kept under the 2026-10-26 retention rule.
  - by session `11a98f94` (2026-11-23), unrecorded by v1.15.17, the auto-memory file `reference_blind_substitution_rewrites_untracked_files_in_sibling_worktrees.md` (a repo-wide substitution also rewrites untracked and `tmp/` files in sibling worktrees).
  - by session `d935c226` (2026-11-24 01:34:13Z), the auto-memory file `reference_agents_md_date_check_crosses_midnight_utc.md` (`Verify AGENTS.md Last Updated` wants the UTC day at CI time), and at 01:34:15Z its line in `MEMORY.md`.
  - by v1.15.18's session (2026-11-26): `juniper-ml/tmp/worktree-archive-2026-11-26/` (its `README.md` and `MANIFEST.sha256`, and under `ethereal-munching-peacock/tmp/sweep/` copies of the sweep's proof drivers and evidence), kept under the 2026-10-26 retention rule; its done-check re-run's output, `tmp/ports/verify-all-mains-v3/20261126T214015Z/` in `moonlit-percolating-sun`; and `tmp/v1_15_18/` in worktree `purring-hugging-hippo` (its probes, landing proofs and replay trees).
    - and beside it there, the landed tools' outputs from the landing check: `tmp/publish-port-verify-all-mains/20261126T220941Z/`, `tmp/publish-port-check-pr-head/juniper-cascor-client-207/` and `tmp/publish-port-apply-install-pin/20261126T221123Z/`.
  - by v1.15.19's session (2026-11-29), in its worktree `juniper-ml/.claude/worktrees/purring-hugging-hippo/` (gitignored `tmp/`, kept under the 2026-10-26 retention rule; to archive before that worktree is removed):
    - `tmp/v1_15_19/`: the reviewed files' copies (`orig/`, `as_reviewed/`), the mutation driver and its runs, both done-check outputs, the review's own scripts, outputs and mutants (`review/`), and the 91 untracked copies moved aside to fast-forward to `main` (`pre-ff-untracked/`), each first proved byte-identical to `origin/main`'s blob;
    - the landed tools' runs: `tmp/fix-pass-12-equivalence/`, `tmp/publish-port-verify-all-mains/20261129T020712Z/` and `…20261129T020731Z/`, and `tmp/publish-port-check-pr-head/juniper-cascor-client-207/20261129T020759Z/`;
    - and, unrecorded until now, `tmp/plan-pr/` (v1.15.18's landing gate's tracked-file list) and `tmp/publish-port-verify-all-mains/20261127T001810Z/` (the done-check of 2026-11-27 00:18Z, after #2685 merged).
  - by v1.15.20's session (2026-11-29 and 2026-11-30), in its worktree `juniper-ml/.claude/worktrees/quiet-inventing-penguin/` (gitignored `tmp/`, kept under the 2026-10-26 retention rule; to archive before that worktree is removed):
    - `tmp/swept-release-check/` (the check's runs, each with the artifact it read), `tmp/publish-port-verify-all-mains/20261129T232455Z/` (the done-check), `tmp/fix-pass-12-equivalence/20261129T232408Z-5ck02cck/` (the proof's re-run on `98d41b97`) and `…/20261130T003923Z-nsuset05/` (its re-run on `8e27da33`, whose output `evidence/` keeps);
    - `tmp/s30dd287a/`: `evidence/` (the outputs the Validation record cites), `review1/` and `review2/` (the reviews' briefs, findings and fixes, copied into the review archive), `housekeeping/` (the archive's script and log), the job logs, this session's scripts and scratch.
  - by v1.15.20's session, on the Overtoad's ruling of 2026-11-30: `juniper-ml/tmp/worktree-archive-2026-11-30/` (new; its `README.md`, `MANIFEST.sha256`, `LINKS.txt`, `SOURCES.tsv` and `archive_run.log`, with copies of `archive_tmp.py`, `holders.py` and `remove_worktrees.bash`): the `tmp/` of six worktrees and `juniper-ml/tmp/retry-after-guard-ssq1mano/`, moved there (§6, mid-wave sitting).
    - and, after the Overtoad's dry run, copies of the five dirty worktrees' 7,911 uncommitted files outside `tmp/` (`<name>/uncommitted/`, with `uncommitted.tsv` and `uncommitted.MANIFEST.sha256` for all six), with `archive_uncommitted.py` and its log, `explain_unexplained.out`, `verify_archived.py`, and `remove_worktrees.bash` version 2 beside version 1, now `remove_worktrees.v1.bash`.
- **Modified outside the repository**:
  - the auto-memory index `MEMORY.md`: one line, replaced at net −25 bytes; and on 2026-10-08 the verification hub's count on its line, 26 → 27;
  - `reference_verification_discipline_hub.md`: one line added, pointing to the new file;
  - `project_backup_service_user_migration_2026-09-21.md`: a dated correction stating that `…INTEGRATED-DESIGN.md`'s §8 STOP is still on `main` and that Phase B has not landed;
  - by session `560c1ec5` (2026-10-10): `reference_worktree_isolated_session_command_refusals.md`, `reference_signed_commit_api_499_on_large_payloads.md` and the index `MEMORY.md`.
  - by session `2988c32a` (2026-10-25), with v1.15.0: `project_recurrence_equities_p0_arc_2026-10-04.md` and its line in `MEMORY.md`.
  - by session `53dbcc4b` (2026-10-26), with v1.15.2: the parent `Juniper/AGENTS.md` RELEASED paragraph (juniper-ml 0.11.2), and `project_recurrence_equities_p0_arc_2026-10-04.md` and its line in `MEMORY.md`.
  - by session `53dbcc4b` (2026-10-26), with v1.15.3: `project_recurrence_equities_p0_arc_2026-10-04.md` and its line in `MEMORY.md`.
  - by session `53dbcc4b` (2026-10-26), with v1.15.4: `project_recurrence_equities_p0_arc_2026-10-04.md` and its line in `MEMORY.md`.
  - by session `77e26938` (2026-10-27), with v1.15.5: the parent `Juniper/AGENTS.md` RELEASED paragraph (juniper-recurrence-client 0.3.1), and `project_recurrence_equities_p0_arc_2026-10-04.md` and its line in `MEMORY.md`.
  - by session `1fc78df5` (2026-10-28), with v1.15.6: `project_recurrence_equities_p0_arc_2026-10-04.md`, `project_pypi_publish_workflow_dual_gate.md` (a waiting gate's working deadline is day 30) and their lines in `MEMORY.md`.
  - by session `22169b88` (2026-10-28), with v1.15.7: `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description) and `project_pypi_publish_workflow_dual_gate.md` (cascor's PyPI files are a second build, not TestPyPI's); `MEMORY.md` is unchanged.
  - by session `3ca2d3e4` (2026-10-29), with v1.15.8: the parent `Juniper/AGENTS.md` RELEASED paragraph (juniper-cascor 0.13.0), and `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description); this session did not change `MEMORY.md`.
  - by session `904851c9` (`ListAgents` ref `6f4d37`; 2026-10-30), recorded with v1.15.9: `~/.local/state/juniper-experiments/index.jsonl` (lines 483 and 484 appended), the trio guard's three pid files (removed by `--down`), `juniper-ml/tmp/2026-10-30-trio-stop/` and `juniper-ml/tmp/2026-10-30-recurrence-equities-y2/` (new), and `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block); `MEMORY.md` is unchanged.
  - by session `856140dc` (2026-10-30), with v1.15.9: `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description); this session did not change `MEMORY.md`.
  - by session `856140dc` (2026-11-01), with v1.15.10: the parent `Juniper/AGENTS.md` (the cascor 0.13.0 bullet's deploy pin, and Last Updated; both versions in `juniper-ml/tmp/2026-11-01-parent-agents-md-backup/`) and `project_recurrence_equities_p0_arc_2026-10-04.md`; `MEMORY.md` is unchanged.
    - v1.15.18: the rename's substitution rewrote both copies on disk; they were restored to their recorded sha256 on 2026-11-23 (§5, the note on the template sweep).
  - by session `ff40b833` (2026-11-04), recorded with v1.15.11: `MEMORY.md` (21,218 → 19,608 bytes, closed arcs' lines retired into the new hub `project_closed_arcs_hub.md`) and `juniper-ml/tmp/worktree-cleanup-2026-11-03-p12/` (new: six worktrees' `tmp/`).
  - by session `61859b4a` (2026-11-06), recorded with v1.15.13: `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description); this session did not change `MEMORY.md`.
  - by session `a02ac3a2` (2026-11-07), recorded with v1.15.14: the parent `Juniper/AGENTS.md` (juniper-ml 0.11.4, recurrence 0.8.1, the re-probe date and Last Updated; both versions in `juniper-ml/tmp/2026-11-07-parent-agents-md-backup/`) and `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description); this session did not change `MEMORY.md`.
    - v1.15.18: the rename's substitution rewrote both copies on disk; they were restored to their recorded sha256 on 2026-11-23 (§5, the note on the template sweep).
  - by sessions `e97264c3` and `f58cf63e` (2026-11-08) and `b4208d23` and `e21d1414` (2026-11-09), recorded with v1.15.15: `project_recurrence_equities_p0_arc_2026-10-04.md` (a state block each; `b4208d23`'s handoff says it changed nothing outside the repository, but its transcript records the write); and by `f58cf63e`, `MEMORY.md` (the new file's pointer, in the verification-hub line).
  - by session `09366253` (2026-11-09), with v1.15.15: `project_recurrence_equities_p0_arc_2026-10-04.md` (a new state block and its description); this session did not change `MEMORY.md`.
  - by R-OBS-SC-2's follow-up sessions, recorded with v1.15.16 (their transcripts' Write and Edit calls and memory-writing commands): by `a4e1e914` (2026-11-12), `project_recurrence_equities_p0_arc_2026-10-04.md` and `feedback_validate_handoff_prompts_independently.md`; by `7d425759` (2026-11-14), `project_recurrence_equities_p0_arc_2026-10-04.md`.
    - by `6e3bdef0` (2026-11-13, one command at 00:50:27Z): `reference_commit_pr_mechanics_hub.md`, `reference_mutation_check_stale_pyc_and_piped_exit.md` and `reference_subagents_killed_by_session_limit_resume_with_sendmessage.md`; it read `MEMORY.md` but did not change it.
    - by `218ff61e` (2026-11-13): `reference_release_train_ceremony_traps_2026-09-09.md` (a section appended) and `MEMORY.md` (a line appended, for its new file).
    - by `1b4fec84` (2026-11-14 23:54:29Z): the parent `Juniper/AGENTS.md` (juniper-ml 0.11.5, observability 0.4.2 and service-core 0.7.2, the re-probe date; sha256 `90df2783…` → `f3f69b34…`), whose prior copy is `tmp/s2/parent_AGENTS_before_2026-11-14.md` in worktree `buzzing-growing-whale`.
      - v1.15.18: that worktree was removed on 2026-11-23. Its copy, `buzzing-growing-whale/tmp/s2/parent_AGENTS_before_2026-11-14.md` in `juniper-ml/tmp/worktree-archive-2026-11-23/`, is the substituted text (sha256 `d8ab5749…`, the backup's `*.substituted-2026-11-20`), not the prior copy, whose bytes (`90df2783…`) are the restored backup below (re-read 2026-11-26 23:31:39Z).
      - and on 2026-11-15 (one command at 02:53:56Z): `reference_worktree_isolated_session_command_refusals.md` (a bullet inserted before its index digest) and `reference_commit_pr_mechanics_hub.md` (a bullet appended); it did not change `MEMORY.md`.
    - by session `b9dfa450` (2026-11-15), with v1.15.16: `juniper-ml/tmp/2026-11-14-parent-agents-md-backup/AGENTS.md.before-2026-11-14-edit` (new: the same bytes as that prior copy, sha256 `90df2783…`); the parent `Juniper/AGENTS.md` (05:49:09Z, `f3f69b34…` → `3009c3f4…`; XC-P12), with both copies in `juniper-ml/tmp/2026-11-15-parent-agents-md-backup/` (new).
  - by v1.15.18's and v1.15.19's session, `d769e173`, recorded with v1.15.19: `reference_commit_pr_mechanics_hub.md` (four bullets appended, 2026-11-27 00:01:58Z) and `reference_codeql_unused_global_cascor.md` (a paragraph appended at 00:40:33Z: the prescreen's two blind spots and the PR analyses that read 0); it did not change `MEMORY.md`.
  - by v1.15.20's session, `30dd287a` (2026-11-30): `reference_host_grep_is_ugrep_honouring_ignore_files.md` (a bullet: `xargs command grep` runs nothing, which reads as no match) and `reference_worktree_isolated_session_command_refusals.md` (a paragraph: `git -C` into another worktree of the same repository is refused, even `status`); it did not change `MEMORY.md`.
