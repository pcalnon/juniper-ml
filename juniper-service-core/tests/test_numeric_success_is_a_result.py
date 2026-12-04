"""A JSON success of 0 or null is a failure, and 1 is a success.

``JsonTaskProtocol.parse_result`` projects ``success`` with ``bool``. A worker
that sends a number (``0`` or ``1``) or JSON ``null`` is not sending a boolean.
``tests/test_workers_coverage.py`` sends boolean ``False`` and boolean ``True``
only, so two coercions stay green there:

* ``bool(...)`` replaced by ``is not False`` counts ``0`` and ``null`` as successes.
* ``bool`` dropped leaves ``0`` and ``1`` as numbers, so ``0 is False`` and ``1 is True`` fail.

The coordinator still accepts the numeric failure: it stores the result, frees
the worker, counts a failure, and does not put the task back on the queue. The
next round can dispatch to that worker. Rejecting a non-boolean the way a parse
failure is rejected would leave the worker busy, and ``get_next_assignment``
would then send nothing (juniper-ml#2773).
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry


def test_zero_and_null_are_false_and_one_is_true() -> None:
    """``bool`` is the coercion. Identity against boolean False and True does not reach these values."""
    protocol = JsonTaskProtocol()

    failed = protocol.parse_result("w", {"task_id": "t", "success": 0}, {})
    assert failed is not None
    assert failed.success is False

    absent = protocol.parse_result("w", {"task_id": "t", "success": None}, {})
    assert absent is not None
    assert absent.success is False

    succeeded = protocol.parse_result("w", {"task_id": "t", "success": 1}, {})
    assert succeeded is not None
    assert succeeded.success is True


def test_a_numeric_failure_is_stored_and_frees_the_worker_and_a_one_is_a_success() -> None:
    """0 is an accepted failure that frees the worker. 1 is an accepted success on the next round."""
    registry = WorkerRegistry()
    registry.register("w1", {})
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol())

    (failed_id,) = coordinator.submit_tasks("round-fail", [{"n": 0}])
    assert coordinator.get_next_assignment("w1") is not None
    assert coordinator.submit_result("w1", {"task_id": failed_id, "success": 0, "result": "nope"}, {}) is True
    assert coordinator.collect_results(timeout=0.0) == ["nope"]
    assert coordinator._unassigned_tasks == []
    worker = registry.get("w1")
    assert worker is not None
    assert worker.tasks_failed == 1
    assert worker.tasks_completed == 0
    assert worker.idle is True
    assert worker.active_task_id is None

    (ok_id,) = coordinator.submit_tasks("round-ok", [{"n": 1}])
    assignment = coordinator.get_next_assignment("w1")
    assert assignment is not None
    assert assignment[0]["task_id"] == ok_id
    assert coordinator.submit_result("w1", {"task_id": ok_id, "success": 1, "result": "kept"}, {}) is True
    assert coordinator.collect_results(timeout=0.0) == ["kept"]
    worker = registry.get("w1")
    assert worker is not None
    assert worker.tasks_failed == 1
    assert worker.tasks_completed == 1
    assert worker.idle is True
