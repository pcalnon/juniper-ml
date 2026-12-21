"""The shared pool's releases after stage 2 of the cascor worker-pool migration.

``notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`` rules four of them
(the Overtoad's rulings of 2026-12-20):

* Row 18 (Q3). A refused result frees its worker only for the task it names, only while the coordinator
  has that task assigned to the worker, and only while the worker's registry slot holds that task or
  nothing. It requeues that one task. Before, the shared pool requeued every task the coordinator had
  assigned to the worker, whatever the slot held.
* Row 4 (Q4). A soft abort (a text frame where an attachment belongs, an attachment over the per-frame
  cap) goes through the same keyed, once-per-round release. Before, it freed the worker and requeued
  every task assigned to it, every time, whatever the result named.
* juniper-cascor#792 (§4.3, Q7). A result ``parse_result`` rejects is requeued at once only once per task
  per round, sharing the cap above. Before, it was requeued every time.
* Row 8. A session's end requeues the worker's tasks and deregisters it in one hold of the coordinator
  lock. Before, the deregister ran after the lock was released.

The two books disagree only in states a test builds by hand (the slot set directly), as they did in
juniper-cascor before its stage 1; the keyed release is what keeps such a state from losing a task.
"""

from __future__ import annotations

import json
from collections import deque
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.workers import ParsedResult, WorkerCoordinator, WorkerRegistry


class _Protocol:
    """Declares the attachments a result lists; rejects a result whose ``valid`` is false."""

    def build_assignment(self, task):
        return ({"type": "task_assign", "task_id": task.task_id, "round_id": task.round_id}, [])

    def result_attachments(self, msg):
        return list(msg.get("attachments", []))

    def parse_result(self, worker_id, msg, frames):
        if not msg.get("valid", True):
            return None
        return ParsedResult(success=True, result=msg.get("task_id"))


def _coordinator(*workers: str, registry: WorkerRegistry | None = None) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = registry if registry is not None else WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, _Protocol()), registry


def _assign(coordinator: WorkerCoordinator, worker_id: str) -> str:
    assignment = coordinator.get_next_assignment(worker_id)
    assert assignment is not None
    return assignment[0]["task_id"]


# -- row 18: the key --------------------------------------------------------------------------------


def test_a_refused_result_requeues_only_the_task_it_names() -> None:
    """The books disagree: the coordinator has two tasks on w1. Only the named one moves."""
    coordinator, registry = _coordinator("w1")
    named, other = coordinator.submit_tasks("r", [{}, {}])
    assert _assign(coordinator, "w1") == named
    coordinator._unassigned_tasks.remove(other)
    coordinator._pending_tasks[other].assigned_worker_id = "w1"

    assert coordinator.release_refused_result("w1", named) == 1

    assert coordinator._unassigned_tasks == [named]
    assert coordinator._pending_tasks[other].assigned_worker_id == "w1"
    assert registry.get("w1").idle is True


def test_a_refused_result_frees_nothing_while_the_slot_holds_another_task() -> None:
    coordinator, registry = _coordinator("w1")
    named, held = coordinator.submit_tasks("r", [{}, {}])
    assert _assign(coordinator, "w1") == named
    registry.get("w1").active_task_id = held

    assert coordinator.release_refused_result("w1", named) == 0

    assert coordinator._pending_tasks[named].assigned_worker_id == "w1"
    assert registry.get("w1").active_task_id == held
    assert coordinator._unassigned_tasks == [held]


def test_a_refused_result_with_an_empty_slot_requeues_the_named_task() -> None:
    coordinator, registry = _coordinator("w1")
    (named,) = coordinator.submit_tasks("r", [{}])
    assert _assign(coordinator, "w1") == named
    registry.complete_task("w1", success=False)

    assert coordinator.release_refused_result("w1", named) == 1

    assert coordinator._unassigned_tasks == [named]
    assert coordinator._pending_tasks[named].assigned_worker_id is None


# -- row 4: soft aborts, keyed and capped -----------------------------------------------------------

_REGISTER = json.dumps({"type": "register", "worker_id": "node-a", "capabilities": {}})


class _FakeWorkerWebSocket:
    def __init__(self, app, inbound) -> None:
        self._inbound = deque(inbound)
        self.headers: dict = {}
        self.client = ("10.0.0.9", 5000)
        self.app = app
        self.sent: list[dict] = []

    async def accept(self) -> None:
        pass

    async def send_json(self, message: dict) -> None:
        self.sent.append(message)

    async def send_bytes(self, data: bytes) -> None:
        pass

    async def close(self, code: int = 1000, reason: str = "") -> None:
        pass

    async def receive_text(self) -> str:
        if not self._inbound:
            raise WebSocketDisconnect(1000)
        return self._inbound.popleft()[1]

    async def receive(self) -> dict:
        if not self._inbound:
            raise WebSocketDisconnect(1000)
        kind, payload = self._inbound.popleft()
        return {kind: payload}


def _text(payload: dict) -> tuple[str, str]:
    return ("text", json.dumps(payload))


def _run(registry: WorkerRegistry, coordinator: WorkerCoordinator, inbound) -> _FakeWorkerWebSocket:
    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coordinator)
    return _FakeWorkerWebSocket(app, [("text", _REGISTER), *inbound])


def _assigned(ws: _FakeWorkerWebSocket) -> list[str]:
    return [m["task_id"] for m in ws.sent if m.get("type") == "task_assign"]


@pytest.mark.asyncio
async def test_a_soft_abort_naming_the_held_task_requeues_it_once_per_round() -> None:
    """The same worker sends text where its attachment belongs, twice. The first abort requeues the task, and
    the dispatch after it hands the task back; the second leaves it with the worker, so nothing is re-sent."""
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, _Protocol())
    (task_id,) = coordinator.submit_tasks("r", [{}])
    bad = {"type": "task_result", "task_id": task_id, "attachments": ["blob"]}
    ws = _run(registry, coordinator, [_text(bad), _text({"type": "x"}), _text(bad), _text({"type": "x"})])

    await worker_stream_handler(ws)

    assert _assigned(ws) == [task_id, task_id]
    assert [m["error"] for m in ws.sent if m.get("type") == "error"].count("Expected binary frame for: blob") == 2
    assert coordinator._pending_tasks[task_id].fast_reclaims == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("named", [None, "a-task-of-no-round"])
async def test_a_soft_abort_that_names_no_held_task_leaves_the_worker_on_its_task(named) -> None:
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, _Protocol())
    held, queued = coordinator.submit_tasks("r", [{}, {}])
    bad = {"type": "task_result", "task_id": named, "attachments": ["blob"]}
    seen: list = []

    class _Probe(_FakeWorkerWebSocket):
        async def receive(self) -> dict:
            if len(self._inbound) == 0 and not seen:
                (worker,) = registry.get_all_workers()
                seen.append((worker.active_task_id, list(coordinator._unassigned_tasks)))
            return await super().receive()

    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coordinator)
    ws = _Probe(app, [("text", _REGISTER), _text(bad), _text({"type": "x"})])

    await worker_stream_handler(ws)

    assert _assigned(ws) == [held]
    assert seen == [(held, [queued])]


@pytest.mark.asyncio
async def test_an_oversize_attachment_goes_through_the_same_key(monkeypatch: pytest.MonkeyPatch) -> None:
    import juniper_service_core.websocket.worker_stream as worker_stream_mod

    monkeypatch.setattr(worker_stream_mod, "_MAX_BINARY_SIZE", 4)
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, _Protocol())
    held, queued = coordinator.submit_tasks("r", [{}, {}])
    bad = {"type": "task_result", "task_id": None, "attachments": ["blob"]}
    ws = _run(registry, coordinator, [_text(bad), ("bytes", b"12345")])

    await worker_stream_handler(ws)

    assert any(m.get("error") == "Binary frame too large" for m in ws.sent)
    # The worker kept its task through the abort: no second assignment went out before the session ended.
    assert _assigned(ws) == [held]


# -- juniper-cascor#792: the parse reject's cap -----------------------------------------------------


def test_a_rejected_result_is_requeued_once_per_round() -> None:
    coordinator, registry = _coordinator("w1")
    (task_id,) = coordinator.submit_tasks("r", [{}])
    reject = {"task_id": task_id, "valid": False}

    assert _assign(coordinator, "w1") == task_id
    assert coordinator.submit_result("w1", reject, {}) is False
    assert coordinator._unassigned_tasks == [task_id]
    assert registry.get("w1").idle is True

    assert _assign(coordinator, "w1") == task_id
    assert coordinator.submit_result("w1", reject, {}) is False
    assert coordinator._unassigned_tasks == []
    assert coordinator._pending_tasks[task_id].assigned_worker_id == "w1"
    assert registry.get("w1").active_task_id == task_id

    # A valid result still completes the task the worker kept.
    assert coordinator.submit_result("w1", {"task_id": task_id}, {}) is True


def test_the_cap_is_shared_with_the_refused_result_release() -> None:
    coordinator, registry = _coordinator("w1")
    (task_id,) = coordinator.submit_tasks("r", [{}])
    assert _assign(coordinator, "w1") == task_id
    assert coordinator.release_refused_result("w1", task_id) == 1
    assert _assign(coordinator, "w1") == task_id

    assert coordinator.submit_result("w1", {"task_id": task_id, "valid": False}, {}) is False

    assert coordinator._pending_tasks[task_id].assigned_worker_id == "w1"
    assert registry.get("w1").active_task_id == task_id


def test_a_new_round_resets_the_cap() -> None:
    coordinator, _registry = _coordinator("w1")
    (first,) = coordinator.submit_tasks("r1", [{}])
    assert _assign(coordinator, "w1") == first
    coordinator.submit_result("w1", {"task_id": first, "valid": False}, {})

    (second,) = coordinator.submit_tasks("r2", [{}])
    assert _assign(coordinator, "w1") == second
    assert coordinator.submit_result("w1", {"task_id": second, "valid": False}, {}) is False

    assert coordinator._unassigned_tasks == [second]


# -- row 8: the disconnect ---------------------------------------------------------------------------


class _LockWitness(WorkerRegistry):
    """Records whether the coordinator lock is held at each deregister."""

    def __init__(self) -> None:
        super().__init__()
        self.coordinator: WorkerCoordinator | None = None
        self.held_at_deregister: list[bool] = []

    def deregister(self, worker_id: str):
        assert self.coordinator is not None
        self.held_at_deregister.append(self.coordinator._lock.locked())
        return super().deregister(worker_id)


def test_a_disconnect_requeues_every_assigned_task_and_deregisters_under_the_lock() -> None:
    registry = _LockWitness()
    coordinator, _ = _coordinator("w1", registry=registry)
    registry.coordinator = coordinator
    first, second = coordinator.submit_tasks("r", [{}, {}])
    assert _assign(coordinator, "w1") == first
    coordinator._unassigned_tasks.remove(second)
    coordinator._pending_tasks[second].assigned_worker_id = "w1"
    coordinator.register_send_callback("w1", object())

    assert coordinator.handle_worker_disconnect("w1") == 2

    assert registry.held_at_deregister == [True]
    assert registry.get("w1") is None
    assert sorted(coordinator._unassigned_tasks) == sorted([first, second])
    assert "w1" not in coordinator._send_callbacks


@pytest.mark.asyncio
async def test_the_streams_session_end_deregisters_under_the_lock() -> None:
    registry = _LockWitness()
    coordinator = WorkerCoordinator(registry, _Protocol())
    registry.coordinator = coordinator
    (task_id,) = coordinator.submit_tasks("r", [{}])

    await worker_stream_handler(_run(registry, coordinator, []))

    assert registry.held_at_deregister == [True]
    assert coordinator._unassigned_tasks == [task_id]
