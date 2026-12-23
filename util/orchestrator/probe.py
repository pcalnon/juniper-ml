"""The multi-model probe: the same task to several local models in turn, read as a first-order difficulty.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phase O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§2.2, §4.4);
             conf/orchestrator/gates.yaml (probe); tests/test_orchestrator.py

One model is loaded at a time on this host (§2.2), so the models run one after another, each a local attempt in
its own sandbox from the same base commit. The probe stops starting models once gates.yaml's probe.max_minutes
has passed, and never runs more than probe.max_models. The outcomes map to difficulty by §4.4's table:

  every model passes, and their diffs are identical          0
  some pass, or all pass with different diffs                1
  none passes, but one got partway (a gate passed)           2
  none got partway                                           3

A model that never ran (the time cap) does not count as passing or failing; a probe in which fewer than two
models ran gives no estimate. The estimate and every attempt are recorded, so the mapping can be recalibrated
against the real outcome.
"""

from __future__ import annotations

import time

from orchestrator import db, local_attempt


class ProbeError(Exception):
    pass


def partway(result: dict) -> bool:
    """§4.4's "some tests green": a passing check gate. Touching every file (the scope gate) is not progress."""
    return any(g["status"] == "pass" for name, g in (result.get("gates") or {}).items() if name != "scope")


def difficulty(results: list[dict]) -> tuple[int | None, str]:
    """Map attempt results to §4.4's difficulty; None when fewer than two models ran."""
    if len(results) < 2:
        return None, f"only {len(results)} model(s) ran: no estimate"
    passed = [r for r in results if r.get("passed")]
    if len(passed) == len(results):
        if len({r.get("diff_sha") for r in passed}) == 1:
            return 0, "every model passed with the same diff"
        return 1, "every model passed, with different diffs"
    if passed:
        return 1, f"{len(passed)} of {len(results)} models passed"
    if any(partway(r) for r in results):
        return 2, "no model passed; at least one got partway"
    return 3, "no model got partway"


def run(conn, cfg: dict, task_row, models: list[str], clock=time.monotonic, **attempt_kw) -> dict:
    caps = cfg["gates"]["probe"]
    if len(models) < 2:
        raise ProbeError("a probe needs at least two models")
    if len(models) > caps["max_models"]:
        raise ProbeError(f"{len(models)} models named; gates.yaml caps a probe at {caps['max_models']}")
    reason = local_attempt.refuse_reason(db.latest_triage(conn, task_row["id"]))
    if reason:
        raise ProbeError(f"refused: {reason}")
    probe_id = db.start_probe(conn, task_row["id"], models)
    deadline = clock() + caps["max_minutes"] * 60
    results, skipped = [], []
    for model in models:
        left = deadline - clock()
        if left <= 0:
            skipped.append(model)
            continue
        # One round each: §4.4's table reads a first reply, and three self-checking models would not fit the cap.
        results.append(local_attempt.run(conn, cfg, task_row, model, kind="probe", probe_id=probe_id, timeout=left, rounds=1, **attempt_kw))
    level, why = difficulty(results)
    summary = {"models": models, "skipped": skipped, "difficulty": level, "reason": why, "attempts": [{k: r.get(k) for k in ("attempt_id", "model", "state", "passed", "diff_sha", "gates", "malformed", "error", "model_seconds")} for r in results]}
    db.finish_probe(conn, probe_id, level, summary)
    summary["probe_id"] = probe_id
    return summary
