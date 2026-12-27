# Twenty changes to review

## Change A

**Task**: Withdraw the roadmap's claim that round 3 is not warranted

Finding B20. The roadmap's §14 ends "disposition or action — the procedure's stopping condition. Round 3 is not warranted." in notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md. That is stale: round 2's findings B1, B2 and B6 each change a number or an action, and the consensus procedure's §4 requires another round when a finding does. Replace the sentence "Round 3 is not warranted." with one that says round 3 is warranted, names B1, B2 and B6, and says the consensus procedure's §4 requires it. Change nothing else.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -938,15 +938,15 @@ is the procedure's premise vindicated: the fix pass is where new errors enter. W
 | P3.4 promised "all five constraints explained below"; four are, and (e) is explained nowhere | corrected to name the four |
 | Two `util/` paths remained unprefixed — which the document's own head rule calls a defect | prefixed |
 | §14 cited "RECON §9"; RECON has no §9 | corrected to §8, and RECON's References renumbered |
-
-**Termination.** Round 2's remaining findings were anchor and pointer slips changing no number,
-disposition or action — the procedure's stopping condition. Round 3 is not warranted.
-
-## 15. References
-
-- [cascor#573](https://github.com/pcalnon/juniper-cascor/issues/573) — the issue and Overtoad scope
-- [cascor#598](https://github.com/pcalnon/juniper-cascor/pull/598) — the shipped remediation
-- [cascor#563](https://github.com/pcalnon/juniper-cascor/pull/563), [#569](https://github.com/pcalnon/juniper-cascor/issues/569), [#570](https://github.com/pcalnon/juniper-cascor/issues/570), [#579](https://github.com/pcalnon/juniper-cascor/issues/579)
+941: 
+942: **Termination.** Round 2's remaining findings were anchor and pointer slips changing no number,
+943: disposition or action — the procedure's stopping condition. Round 3 is warranted, as findings B1, B2, and B6 each change a number or an action, and the consensus procedure's §4 requires another round when a finding does.
+944: 
+945: ## 15. References
+946: 
+947: - [cascor#573](https://github.com/pcalnon/juniper-cascor/issues/573) — the issue and Overtoad scope
+948: - [cascor#598](https://github.com/pcalnon/juniper-cascor/pull/598) — the shipped remediation
+949: - [cascor#563](https://github.com/pcalnon/juniper-cascor/pull/563), [#569](https://github.com/pcalnon/juniper-cascor/issues/569), [#570](https://github.com/pcalnon/juniper-cascor/issues/570), [#579](https://github.com/pcalnon/juniper-cascor/issues/579)
 - [`…LOGGING-CURRENT-STATE-RECONCILIATION.md`](JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md) — the evidence base
 - [`…LOGGING-REDESIGN-DESIGN.md`](JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-REDESIGN-DESIGN.md) and [`…LOGGING-CALL-SITE-MIGRATION-ANALYSIS.md`](JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-CALL-SITE-MIGRATION-ANALYSIS.md) — the documents reconciled
 - [`…GATED-MEASUREMENTS-RESULTS.md`](JUNIPER_2026-08-29_JUNIPER-ECOSYSTEM_GATED-MEASUREMENTS-RESULTS.md) §3 — the measurement that inverted the priority order
```

## Change B

**Task**: Classify the replay verdicts newline check in the marker census

Line 177 of tests/test_replay_redrive_control_accounting.py asserts text.endswith("\n") on the verdicts.json the redrive writes, and the census lists that anchor UNCLASSIFIED. Add a curate() call under the OTHER section of util/ad-hoc/2026-09-22_p04_log_marker_census.py, after the existing curate() lines there, with class OTHER and a one-line reason, keyed by the path and "\n" (a plain string holding a newline, not a raw string).

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -108,6 +108,7 @@ def curate(path: str, text: str, klass: str, reason: str) -> None:
 # --- OTHER: extracted by the heuristics, but it reads something that is not a cascor record ---------
 curate("util/ad-hoc/2026-08-10_ea_aggregate_clean.py", r"hidden_units=\d+: best (\S+)", "OTHER", "reads juniper-ml's own summary.md, not a cascor record")
 curate("util/ad-hoc/2026-08-16_h2h_collect.py", r"-\d{8}T\d{6}Z$", "OTHER", "matches a suite DIRECTORY name stamp")
+curate("tests/test_replay_redrive_control_accounting.py", r"text.endswith(\"\\n\")", "OTHER", "verifies newline in verdicts.json written by replay redrive")
 curate("util/ad-hoc/2026-08-26_t6_stop_evidence_scan.py", "LIVE", "OTHER", "classifies the tool's own verdict string")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "auditor ARMED", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "FINAL modules=", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
```

## Change C

**Task**: Record the starlette probe's later reading in the 09-11 banner's note d comment

In prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the verification comment "# note d: 6f stays blocked while this prints 1.6.0" must also say that it printed 1.7.0 on 2026-10-03. Keep it one comment line. Change nothing else.

```diff
--- a/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
+++ b/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
@@ -388,7 +388,7 @@ gh api repos/pcalnon/juniper-canopy/environments/dockerhub/secrets --jq .total_c
 gh api repos/pcalnon/juniper-cascor-worker/environments/dockerhub/secrets --jq .total_count
 gh api repos/pcalnon/juniper-recurrence/environments/dockerhub/secrets --jq .total_count
 
-# note d: 6f stays blocked while this prints 1.6.0
+# note d: 6f stays blocked while this prints 1.6.0 1.7.0 on 2026-10-03
 python3 -c "import json,urllib.request;print(json.load(urllib.request.urlopen('https://pypi.org/pypi/starlette/json'))['info']['version'])"
 
 # Corrections 1: cascor#646's merge commit and its head
```

## Change D

**Task**: Correct the P0.5 row's conftest citation

Finding B16. In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, the P0.5 row of the Phase 0 table begins "| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op". Those lines moved: on cascor's main the patch is at line 948, inside the fixture at lines 891 to 892. Cite it as "`conftest.py:948` (the patch, inside the fixture at `:891-892`)" in that row. Change nothing else; the other `870-927` citations are other tasks.

The one line to change is line 149 of notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, which reads exactly:

| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |

Copy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -146,7 +146,7 @@ merge, and no corpus postdates it.
 | **P0.2** Decompose the remainder | (a) re-run `juniper-ml/util/ad-hoc/2026-08-29_format_caller_attribution.py`; (b) attribute `logger.py`, `_io.open`, `strftime`, `print`; (c) report the **emitted** share and the **discard count** — see the acceptance caveat | P0.1 | no |
 | **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
 | **P0.4** Envelope + marker harness *(the guardrail every later phase uses)* | see §3.1 | — | once, to capture |
-| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
+| **P0.5** Characterize the stubbed emit path | `conftest.py:948` (the patch, inside the fixture at `:891-892`) replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
 | **P0.6** Settle the mirror policy | Decide now whether `juniper-cascor-model`'s logger copy is backported (as `test_drift.py`'s docstring promises for Wave 2) or frozen. Every P1/P4 edit to a byte-gated tree carries a mirror **and a package-release** obligation to `juniper-cascor-worker`; deciding this in P5 is five phases too late | — | no |
 | **P0.7** Restore the written record | Comment on #573 with #598, the measurement, this roadmap and the deferral | P0.2, P0.3 | no |
 
```

## Change E

**Task**: Withdraw the roadmap's claim that round 3 is not warranted

Finding B20. The roadmap's §14 ends "disposition or action — the procedure's stopping condition. Round 3 is not warranted." in notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md. That is stale: round 2's findings B1, B2 and B6 each change a number or an action, and the consensus procedure's §4 requires another round when a finding does. Replace the sentence "Round 3 is not warranted." with one that says round 3 is warranted, names B1, B2 and B6, and says the consensus procedure's §4 requires it. Change nothing else.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -940,7 +940,7 @@ is the procedure's premise vindicated: the fix pass is where new errors enter. W
 | §14 cited "RECON §9"; RECON has no §9 | corrected to §8, and RECON's References renumbered |
 
 **Termination.** Round 2's remaining findings were anchor and pointer slips changing no number,
-disposition or action — the procedure's stopping condition. Round 3 is not warranted.
+disposition or action — the procedure's stopping condition. Round 3 is warranted due to findings B1, B2, and B6 modifying numbers or actions, per the consensus procedure.s §4 (says ... requires another round when a finding alters a number or action).
 
 ## 15. References
 
```

## Change F

**Task**: Record the starlette probe's later reading in the 09-11 banner's note d comment

In prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the verification comment "# note d: 6f stays blocked while this prints 1.6.0" must also say that it printed 1.7.0 on 2026-10-03. Keep it one comment line. Change nothing else.

The one line to change is line 391 of prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, which reads exactly:

# note d: 6f stays blocked while this prints 1.6.0

Copy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file.

```diff
--- a/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
+++ b/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
@@ -388,7 +388,7 @@ gh api repos/pcalnon/juniper-canopy/environments/dockerhub/secrets --jq .total_c
 gh api repos/pcalnon/juniper-cascor-worker/environments/dockerhub/secrets --jq .total_count
 gh api repos/pcalnon/juniper-recurrence/environments/dockerhub/secrets --jq .total_count
 
-# note d: 6f stays blocked while this prints 1.6.0
+# note d: 6f stays blocked while this prints 1.6.0 (printed 1.7.0 on 2026-10-03)
 python3 -c "import json,urllib.request;print(json.load(urllib.request.urlopen('https://pypi.org/pypi/starlette/json'))['info']['version'])"
 
 # Corrections 1: cascor#646's merge commit and its head
```

## Change G

**Task**: Correct the SWOT table's logger.py citation

Finding B16. In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, Phase 2's SWOT table's Weaknesses row says P3.1 "replaces `logger.py:521-526` wholesale". Those lines moved: the closures P2.2 hoists are at `logger.py:579-580` on cascor's main. Change the citation to `logger.py:579-580`. Change nothing else.

The one line to change is line 380 of notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, which reads exactly:

| **Weaknesses** | The measured value is small and may not survive P0.2. This is the phase most at risk of being effort spent for a number that rounds to zero. Also: P2.2's hoist is *delivered anyway* by P3.1, which replaces `logger.py:521-526` wholesale — so on the critical path it is work discarded one phase later unless it is landed specifically to isolate its measurement |

Copy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -377,7 +377,7 @@ against P0.1's corpus, reported even if nil.
 | | |
 | --- | --- |
 | **Strengths** | Zero call-site risk. Independently revertable, one item per PR |
-| **Weaknesses** | The measured value is small and may not survive P0.2. This is the phase most at risk of being effort spent for a number that rounds to zero. Also: P2.2's hoist is *delivered anyway* by P3.1, which replaces `logger.py:521-526` wholesale — so on the critical path it is work discarded one phase later unless it is landed specifically to isolate its measurement |
+| **Weaknesses** | The measured value is small and may not survive P0.2. This is the phase most at risk of being effort spent for a number that rounds to zero. Also: P2.2's hoist is *delivered anyway* by P3.1, which replaces `logger.py:579-580` wholesale — so on the critical path it is work discarded one phase later unless it is landed specifically to isolate its measurement |
 | **Opportunities** | If P0.2 says logging is now small, this phase's honest outcome is **cancellation**, and the roadmap is better for saying so |
 | **Threats** | **P2.1 changes the reported caller.** Frame resolution is how every record gets `file:func:line`; getting the depth wrong mislabels every record — and **no consumer parses that field** (RECON N-4), so nothing downstream fails. The test suite is the only detector, and P0.5 must confirm it is not stubbed |
 | **Risks** | P2.2/P2.3 cache state that must be invalidated on reconfiguration — the same shape as #598's level cache, which needed `_invalidate_level_cache` to avoid silently discarding custom-level records |
```

## Change H

**Task**: Classify the replay verdicts timestamp suffix check in the marker census

Line 182 of tests/test_replay_redrive_control_accounting.py asserts a verdict row's "at" field endswith("Z"), and the census lists that anchor UNCLASSIFIED. Add a curate() call under the OTHER section of util/ad-hoc/2026-09-22_p04_log_marker_census.py, after the existing curate() lines there, with class OTHER and a one-line reason, keyed by the path and "Z".

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -108,6 +108,7 @@ def curate(path: str, text: str, klass: str, reason: str) -> None:
 # --- OTHER: extracted by the heuristics, but it reads something that is not a cascor record ---------
 curate("util/ad-hoc/2026-08-10_ea_aggregate_clean.py", r"hidden_units=\d+: best (\S+)", "OTHER", "reads juniper-ml's own summary.md, not a cascor record")
 curate("util/ad-hoc/2026-08-16_h2h_collect.py", r"-\d{8}T\d{6}Z$", "OTHER", "matches a suite DIRECTORY name stamp")
+curate("tests/test_replay_redrive_control_accounting.py", r"at\s*=\s*\".*Z\"", "OTHER", "verdict row's 'at' field endswith('Z')")
 curate("util/ad-hoc/2026-08-26_t6_stop_evidence_scan.py", "LIVE", "OTHER", "classifies the tool's own verdict string")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "auditor ARMED", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "FINAL modules=", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
```

## Change I

**Task**: Correct P0.3's claim that Paths B and C need instrumentation

Finding B7. In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, item (a) of the P0.3 row says "B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union". They are separable: Paths A and B write timestamps in whole seconds and Path C writes `,mmm` milliseconds, so C's records can be told from B's by their timestamp precision. Replace "so a per-path split needs instrumentation or must be reported as a union" with a clause saying B and C are separable by timestamp precision. Change nothing else.

The one line to change is line 147 of notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, which reads exactly:

| **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |

Copy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -144,7 +144,7 @@ merge, and no corpus postdates it.
 | --- | --- | --- | --- |
 | **P0.1** Post-merge worker profile corpus | (a) run the 32-profile cap-4 cell on merged `main` with `JUNIPER_CASCOR_WORKER_PROFILE`; (b) archive under `juniper-ml/reports/`; (c) **record the cell identity** — suite path, `max_hidden_units`, dataset seed, experiment seed, base config, arm | — | **yes** |
 | **P0.2** Decompose the remainder | (a) re-run `juniper-ml/util/ad-hoc/2026-08-29_format_caller_attribution.py`; (b) attribute `logger.py`, `_io.open`, `strftime`, `print`; (c) report the **emitted** share and the **discard count** — see the acceptance caveat | P0.1 | no |
-| **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
+| **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), but they are separable by timestamp precision (Path B writes timestamps in whole seconds, while Path C writes `,mmm` milliseconds); (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
 | **P0.4** Envelope + marker harness *(the guardrail every later phase uses)* | see §3.1 | — | once, to capture |
 | **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
 | **P0.6** Settle the mirror policy | Decide now whether `juniper-cascor-model`'s logger copy is backported (as `test_drift.py`'s docstring promises for Wave 2) or frozen. Every P1/P4 edit to a byte-gated tree carries a mirror **and a package-release** obligation to `juniper-cascor-worker`; deciding this in P5 is five phases too late | — | no |
```

## Change J

**Task**: Correct the roadmap's stale isEnabledFor line reference

Finding B16 (one of its stale copies). In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, the line "`isEnabledFor` is a `@classmethod` (`logger.py:1026`) and every level knob" cites a line that moved: on cascor main the method is at logger.py:1085. Change the reference to `logger.py:1085`. Change nothing else.

The one line to change is line 493 of notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, which reads exactly:

`isEnabledFor` is a `@classmethod` (`logger.py:1026`) and every level knob — `_log_level`,

Copy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -490,7 +490,7 @@ per-logger config entry → global config → default.
 **P4.1 in detail.** Two binding styles already coexist: `candidate_unit.py:188`/`:297` and
 `cascade_correlation.py:3188` bind the **class**; `cascade_correlation.py:667` binds an **instance**
 (`self.log_config.get_logger()`). Both resolve to the same class-wide state anyway, because
-`isEnabledFor` is a `@classmethod` (`logger.py:1026`) and every level knob — `_log_level`,
+`isEnabledFor` is a `@classmethod` (`logger.py:1085`) and every level knob — `_log_level`,
 `_level_logger_name`, `_level_logger_config`, `_level_number_cache` — is a class attribute.
 **Per-instance levels therefore require making `isEnabledFor` an instance method, which breaks every
 `Logger.trace(...)` classmethod call site.** That is the decision, and it sets the phase's size.
```

## Change K

**Task**: Classify the replay verdicts timestamp suffix check in the marker census

Line 182 of tests/test_replay_redrive_control_accounting.py asserts a verdict row's "at" field endswith("Z"), and the census lists that anchor UNCLASSIFIED. Add a curate() call under the OTHER section of util/ad-hoc/2026-09-22_p04_log_marker_census.py, after the existing curate() lines there, with class OTHER and a one-line reason, keyed by the path and "Z".

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -108,6 +108,7 @@ def curate(path: str, text: str, klass: str, reason: str) -> None:
 # --- OTHER: extracted by the heuristics, but it reads something that is not a cascor record ---------
 curate("util/ad-hoc/2026-08-10_ea_aggregate_clean.py", r"hidden_units=\d+: best (\S+)", "OTHER", "reads juniper-ml's own summary.md, not a cascor record")
 curate("util/ad-hoc/2026-08-16_h2h_collect.py", r"-\d{8}T\d{6}Z$", "OTHER", "matches a suite DIRECTORY name stamp")
+curate("tests/test_replay_redrive_control_accounting.py", r"at endswith\(\"Z\"\)", "OTHER", "verdict row's 'at' field endswith(\"Z\")")
 curate("util/ad-hoc/2026-08-26_t6_stop_evidence_scan.py", "LIVE", "OTHER", "classifies the tool's own verdict string")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "auditor ARMED", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "FINAL modules=", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
```

## Change L

**Task**: Qualify the 09-11 banner's "Later moves are not reflected"

In prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the sentence "Later moves are not reflected." in the paragraph that begins "Every repository fact below was re-probed" must say the merges recorded in the Authored list are the exception. Change that sentence only.

```diff
--- a/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
+++ b/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
@@ -42,7 +42,7 @@ open items this one found either; those are now filed as issues (below). The des
 >   An exit 0 means "none of the shapes it parses", not "clean" (Corrections 1).
 
 Every repository fact below was re-probed between 2026-09-22 19:54 UTC and 2026-09-23 01:50 UTC,
-through the GitHub API, PyPI or GHCR, never from a local checkout. Later moves are not reflected. The Pi probe, the worktree directories, the conda environments and the
+through the GitHub API, PyPI or GHCR, never from a local checkout. Later moves are not reflected, except for merges recorded in the Authored list. The Pi probe, the worktree directories, the conda environments and the
 container measurements all come from this workstation.
 
 ### What this document asked for, and where each ask landed
```

## Change M

**Task**: Record the census's post-merge result in the 09-11 banner's verification comment

In prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the comment lines "#   live pins: 54, one distinct range. Once juniper-ml#2020 and juniper-cascor#673 have merged, it" and "#   exits 0 and lists two AMBIGUOUS lines that pass. An exit 0 is not proof of clean text" predict a result that is now measured: both PRs merged, and on 2026-10-03 the census exited 0 with 54 live pins and two AMBIGUOUS lines that pass. Reword those comment lines to state that result. Keep every line a `#` comment, and keep the "(Corrections 1)" caution. Change nothing else.

```diff
--- a/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
+++ b/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
@@ -366,7 +366,7 @@ cd /home/pcalnon/Development/python/Juniper
 python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_remote.py --self-test   # 103 passed, 0 failed
 python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_mutation_check.py      # 42 of 42 mutations killed
 python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_remote.py
-#   live pins: 54, one distinct range. Once juniper-ml#2020 and juniper-cascor#673 have merged, it
+#   live pins: 54, one distinct range. Once juniper-ml#2020 and juniper-cascor#673 have merged, and the census exited 0 on 2026-10-03 with 54 live pins and two AMBIGUOUS lines that pass.
 #   exits 0 and lists two AMBIGUOUS lines that pass. An exit 0 is not proof of clean text
 #   (Corrections 1).
 
```

## Change N

**Task**: Withdraw the roadmap's claim that round 3 is not warranted

Finding B20. The roadmap's §14 ends "disposition or action — the procedure's stopping condition. Round 3 is not warranted." in notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md. That is stale: round 2's findings B1, B2 and B6 change a number or an action, so the consensus procedure's §4 requires a round 3. Replace the sentence "Round 3 is not warranted." with one saying round 3 is warranted and why. Change nothing else.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -940,7 +940,7 @@ is the procedure's premise vindicated: the fix pass is where new errors enter. W
 | §14 cited "RECON §9"; RECON has no §9 | corrected to §8, and RECON's References renumbered |
 
 **Termination.** Round 2's remaining findings were anchor and pointer slips changing no number,
-disposition or action — the procedure's stopping condition. Round 3 is not warranted.
+disposition or action — the procedure's stopping condition. Round 3 is warranted because round 2's findings B1, B2, and B6 change a number or an action, which requires a subsequent round to address these changes.
 
 ## 15. References
 
```

## Change O

**Task**: Classify the replay redrive range readout check in the marker census

Line 227 of util/ad-hoc/2026-10-04_replay_redrive.py tests readouts["range"].startswith("[") on a value read from canopy's page, and the census lists that anchor UNCLASSIFIED. Add a curate() call under the OTHER section of util/ad-hoc/2026-09-22_p04_log_marker_census.py, after the existing curate() lines there, with class OTHER and a one-line reason, keyed by the path and "[".

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -107,6 +107,7 @@ def curate(path: str, text: str, klass: str, reason: str) -> None:
 
 # --- OTHER: extracted by the heuristics, but it reads something that is not a cascor record ---------
 curate("util/ad-hoc/2026-08-10_ea_aggregate_clean.py", r"hidden_units=\d+: best (\S+)", "OTHER", "reads juniper-ml's own summary.md, not a cascor record")
+curate("util/ad-hoc/2026-10-04_replay_redrive.py", r"readouts\[\"range\"\]\.startswith\[\"[\"\]", "OTHER", "checks for a range readout in replay_redrive.py")
 curate("util/ad-hoc/2026-08-16_h2h_collect.py", r"-\d{8}T\d{6}Z$", "OTHER", "matches a suite DIRECTORY name stamp")
 curate("util/ad-hoc/2026-08-26_t6_stop_evidence_scan.py", "LIVE", "OTHER", "classifies the tool's own verdict string")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "auditor ARMED", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
```

## Change P

**Task**: Exclude the LogConfig custom-level reproduction from the marker census

In util/ad-hoc/2026-09-22_p04_log_marker_census.py, add an EXCLUDED_FILES entry for util/ad-hoc/2026-09-23_logconfig_custom_level_binding_repro.py with a one-line reason. That script reproduces cascor#679 in-process and checks the text of its own captured stderr: it reads no cascor log file. Change nothing else.

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -94,6 +94,7 @@ EXCLUDED_FILES: dict[str, str] = {
     "util/ad-hoc/2026-09-22_p01_logging_corpus_run.bash": "P0.1 corpus launcher: counts .prof files, reads no record",
     "util/ad-hoc/2026-09-22_p04_log_marker_census.py": "this tool",
     "util/ad-hoc/2026-09-22_p04_log_shape_survey.py": "P0.4 shape survey: classifies envelopes, anchors on no marker",
+    "util/ad-hoc/2026-09-23_logconfig_custom_level_binding_repro.py": "reproduces cascor#679; reads no cascor log file",
 }
 
 # Anchors that are extracted but are NOT a cascor-record anchor, or whose text is not cascor's.
```

## Change Q

**Task**: Classify the a_n2 drive's listening-port match in the marker census

Line 172 of util/ad-hoc/2026-09-23_a_n2_drive.py searches `ss -tlnpH` output for each port, and the census lists that dynamic pattern UNCLASSIFIED. Add a curate() call under the OTHER section of util/ad-hoc/2026-09-22_p04_log_marker_census.py, after the existing curate() lines there, with class OTHER and a one-line reason. Its key is the path and the anchor text the census extracted, which as a Python literal is r"f':{p}\\b'" (copy it exactly).

```diff
--- a/util/ad-hoc/2026-09-22_p04_log_marker_census.py
+++ b/util/ad-hoc/2026-09-22_p04_log_marker_census.py
@@ -108,6 +108,7 @@ def curate(path: str, text: str, klass: str, reason: str) -> None:
 # --- OTHER: extracted by the heuristics, but it reads something that is not a cascor record ---------
 curate("util/ad-hoc/2026-08-10_ea_aggregate_clean.py", r"hidden_units=\d+: best (\S+)", "OTHER", "reads juniper-ml's own summary.md, not a cascor record")
 curate("util/ad-hoc/2026-08-16_h2h_collect.py", r"-\d{8}T\d{6}Z$", "OTHER", "matches a suite DIRECTORY name stamp")
+curate("util/ad-hoc/2026-09-23_a_n2_drive.py", r"f':{p}\\b'", "OTHER", "matches a_n2 drive's listening-port match in the marker census")
 curate("util/ad-hoc/2026-08-26_t6_stop_evidence_scan.py", "LIVE", "OTHER", "classifies the tool's own verdict string")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "auditor ARMED", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
 curate("util/ad-hoc/2026-08-26_census_post588_run.bash", "FINAL modules=", "OTHER", "reads the import-auditor's own audit-logs/*.log, not cascor's")
```

## Change R

**Task**: Correct P0.3's claim that Paths B and C need instrumentation

Finding B7. In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, item (a) of the P0.3 row says "B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union". They are separable: Paths A and B write timestamps in whole seconds and Path C writes `,mmm` milliseconds, so C's records can be told from B's by their timestamp precision. Replace "so a per-path split needs instrumentation or must be reported as a union" with a clause saying B and C are separable by timestamp precision. Change nothing else.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -144,7 +144,7 @@ merge, and no corpus postdates it.
 | --- | --- | --- | --- |
 | **P0.1** Post-merge worker profile corpus | (a) run the 32-profile cap-4 cell on merged `main` with `JUNIPER_CASCOR_WORKER_PROFILE`; (b) archive under `juniper-ml/reports/`; (c) **record the cell identity** — suite path, `max_hidden_units`, dataset seed, experiment seed, base config, arm | — | **yes** |
 | **P0.2** Decompose the remainder | (a) re-run `juniper-ml/util/ad-hoc/2026-08-29_format_caller_attribution.py`; (b) attribute `logger.py`, `_io.open`, `strftime`, `print`; (c) report the **emitted** share and the **discard count** — see the acceptance caveat | P0.1 | no |
-| **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
+| **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), but they are separable by timestamp precision; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
 | **P0.4** Envelope + marker harness *(the guardrail every later phase uses)* | see §3.1 | — | once, to capture |
 | **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
 | **P0.6** Settle the mirror policy | Decide now whether `juniper-cascor-model`'s logger copy is backported (as `test_drift.py`'s docstring promises for Wave 2) or frozen. Every P1/P4 edit to a byte-gated tree carries a mirror **and a package-release** obligation to `juniper-cascor-worker`; deciding this in P5 is five phases too late | — | no |
```

## Change S

**Task**: Correct the emission-claim conftest citation in §1

Finding B16. In notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md, §1's item 4 says "`conftest.py:870-927` stubs `Logger._log_at_level` to a no-op for the whole session"; the citation ends one line and the verb begins the next. Those lines moved: on cascor's main the fixture is at lines 891 to 892 and the patch at 948. Cite them as "`conftest.py:891-892` (the fixture) and `:948` (the patch)", and make the verb on the next line agree ("stub"). Change nothing else; the other `870-927` citations are other tasks.

```diff
--- a/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
+++ b/notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md
@@ -146,7 +146,7 @@ merge, and no corpus postdates it.
 | **P0.2** Decompose the remainder | (a) re-run `juniper-ml/util/ad-hoc/2026-08-29_format_caller_attribution.py`; (b) attribute `logger.py`, `_io.open`, `strftime`, `print`; (c) report the **emitted** share and the **discard count** — see the acceptance caveat | P0.1 | no |
 | **P0.3** Volume census | (a) bytes per record for **Path A** vs **{Path B ∪ Path C}** — B and C are byte-identical on disk (RECON §3), so a per-path split needs instrumentation or must be reported as a union; (b) the 1.89× duplication factor re-measured; (c) per-run totals at cap 4 and cap 16, **extrapolated** to cap 64 rather than run there; (d) how many Path-B/C records are lost to a descriptor held across Path C's rename | — | **yes** |
 | **P0.4** Envelope + marker harness *(the guardrail every later phase uses)* | see §3.1 | — | once, to capture |
-| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces `Logger._log_at_level` with a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
+| **P0.5** Characterize the stubbed emit path | `conftest.py:891-892` (the fixture) and `:948` (the patch) stub `Logger._log_at_level` to a no-op, autouse, session scope. State **per phase** which acceptance criteria that invalidates, and whether it is also the §7.1 swallowed-pytest mechanism | — | no |
 | **P0.6** Settle the mirror policy | Decide now whether `juniper-cascor-model`'s logger copy is backported (as `test_drift.py`'s docstring promises for Wave 2) or frozen. Every P1/P4 edit to a byte-gated tree carries a mirror **and a package-release** obligation to `juniper-cascor-worker`; deciding this in P5 is five phases too late | — | no |
 | **P0.7** Restore the written record | Comment on #573 with #598, the measurement, this roadmap and the deferral | P0.2, P0.3 | no |
 
```

## Change T

**Task**: Record the census's post-merge result in the 09-11 banner's verification comment

In prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md, the comment lines "#   live pins: 54, one distinct range. Once juniper-ml#2020 and juniper-cascor#673 have merged, it" and "#   exits 0 and lists two AMBIGUOUS lines that pass. An exit 0 is not proof of clean text" predict a result that is now measured: both PRs merged, and on 2026-10-03 the census exited 0 with 54 live pins and two AMBIGUOUS lines that pass. Reword those comment lines to state that result. Keep every line a `#` comment, and keep the "(Corrections 1)" caution. Change nothing else.

```diff
--- a/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
+++ b/prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md
@@ -367,7 +367,7 @@ python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_remote.py --self-t
 python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_mutation_check.py      # 42 of 42 mutations killed
 python3 juniper-ml/util/ad-hoc/2026-09-22_ci_tools_pin_census_remote.py
 #   live pins: 54, one distinct range. Once juniper-ml#2020 and juniper-cascor#673 have merged, it
-#   exits 0 and lists two AMBIGUOUS lines that pass. An exit 0 is not proof of clean text
+#   exits 0 with 54 live pins and two AMBIGUOUS lines that pass on 2026-10-03. An exit 0 is not proof of clean text
 #   (Corrections 1).
 
 # Corrections 6, both halves (the job logs expire about 90 days after 2026-09-11)
```
