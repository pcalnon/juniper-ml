"""Regression pins: a busy worker is refused a second task, and ``cancel_round()`` releases its workers.

The Cursor flood-4 disposition record (juniper-ml
``notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md``, section 8, ruling 53) has
``WorkerCoordinator`` port two juniper-cascor fixes together, because each needs the other:

- **The busy-worker refusal** (juniper-cascor 0.6.0). ``get_next_assignment`` marked the task assigned and then
  called ``WorkerRegistry.assign_task``, ignoring its ``False``, so a worker the registry had busy with one task
  could be handed a second, which the registry never tracked. It now asks the registry first and, on a refusal, puts
  the task back at the head of the queue and returns ``None``.
- **The ``cancel_round()`` release** (juniper-cascor 0.8.0). ``cancel_round()`` dropped the round's tasks but
  left each worker that still held one busy in the registry. It now releases them with
  ``complete_task(..., success=False)``, as a new round's ``submit_tasks`` has since ruling 50.

The refusal alone would strand a worker that ``cancel_round()`` left busy: nothing tracks its task any more, so
its registry slot stays set and every dispatch refuses it. Without the refusal, any release leaves the hoard that
ruling 50's code lens measured: a worker released while it still computes the abandoned task is handed one task
of the new round on its next heartbeat and a second by the dispatch that follows its late, refused result. The
last two tests drive both scenarios through the real ``/ws/workers`` handler on a scripted socket (no port);
with both fixes the worker is handed exactly one task of the new round in each, and with either fix alone the
``cancel_round()`` one fails.

The first four tests follow juniper-cascor's own (``src/tests/unit/api/test_coordinator_health_monitor_race.py``'s
``TestBusyWorkerAssignmentRefused`` and ``src/tests/unit/api/test_worker_coordinator.py``'s
``test_cancel_frees_registry_active_task``), and the seventh pins the refusal's other half, a worker that leaves
between the registry check and the assignment. Tests marked "Control" pass before the fix too; against ``main``'s
coordinator before it, the other six fail.
"""

from __future__ import annotations

import json
from collections import deque
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.workers import JsonTaskProtocol, ParsedResult, PendingTask, WorkerCoordinator, WorkerRegistry


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def _result(task_id: str, value: object) -> dict:
    return {"task_id": task_id, "result": value}


def _assign(coord: WorkerCoordinator, worker_id: str) -> str:
    assignment = coord.get_next_assignment(worker_id)
    assert assignment is not None
    msg, _frames = assignment
    return msg["task_id"]


def _counts(registry: WorkerRegistry, *workers: str) -> dict[str, tuple[int, int]]:
    return {worker_id: (registry.get(worker_id).tasks_completed, registry.get(worker_id).tasks_failed) for worker_id in workers}


class _CountingProtocol:
    """``JsonTaskProtocol``, wrapped (it is final), recording the task id of every ``build_assignment`` call."""

    def __init__(self) -> None:
        self._inner = JsonTaskProtocol()
        self.built: list[str] = []

    def build_assignment(self, task: PendingTask) -> tuple[dict, list[bytes]]:
        self.built.append(task.task_id)
        return self._inner.build_assignment(task)

    def result_attachments(self, msg: dict) -> list[str]:
        return self._inner.result_attachments(msg)

    def parse_result(self, worker_id: str, msg: dict, frames: dict[str, bytes]) -> ParsedResult | None:
        return self._inner.parse_result(worker_id, msg, frames)


# ======================================================================================
# juniper-cascor's tests, ported
# ======================================================================================


def test_a_busy_worker_is_refused_a_second_task() -> None:
    registry = WorkerRegistry()
    registry.register("w1", {})
    registry.register("w2", {})
    protocol = _CountingProtocol()
    coord = WorkerCoordinator(registry, protocol)
    first, second, third = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}, {"n": 2}])
    assert _assign(coord, "w1") == first
    coord._pending_tasks[second].dispatched_at = 0.0  # a stamp the refusal must not rewrite

    assert coord.get_next_assignment("w1") is None  # w1 has not finished its first task

    # One coordinator-level assignment, matching the registry's single active slot.
    assert [task_id for task_id, task in coord._pending_tasks.items() if task.assigned_worker_id is not None] == [first]
    assert registry.get("w1").active_task_id == first
    # The refused task went back to the FRONT untouched, and nothing was built for it.
    assert coord._unassigned_tasks == [second, third]
    assert coord._pending_tasks[second].assigned_worker_id is None
    assert coord._pending_tasks[second].dispatched_at == 0.0
    assert protocol.built == [first]
    # So the next idle worker takes it in its old place.
    assert _assign(coord, "w2") == second
    assert registry.get("w2").active_task_id == second


def test_control_an_unregistered_worker_is_refused_without_consuming_a_task() -> None:
    """Control: the registry check ahead of the pop (CONC-10) refused an unknown worker before the fix too."""
    coord, _registry = _coordinator()
    task_ids = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])

    assert coord.get_next_assignment("w-ghost") is None

    assert coord._unassigned_tasks == task_ids
    assert all(task.assigned_worker_id is None for task in coord._pending_tasks.values())


def test_control_a_worker_that_finished_its_task_takes_the_next() -> None:
    """Control: an accepted result frees the worker's registry slot, so the refusal must let its next assignment through."""
    coord, registry = _coordinator("w1")
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert _assign(coord, "w1") == first
    assert coord.submit_result("w1", _result(first, "one"), {})
    assert registry.get("w1").idle is True

    assert _assign(coord, "w1") == second
    assert registry.get("w1").active_task_id == second


def test_cancel_round_releases_the_worker_holding_its_task() -> None:
    coord, registry = _coordinator("w1")
    (task_a,) = coord.submit_tasks("round-1", [{"n": 0}])
    assert _assign(coord, "w1") == task_a
    assert registry.get("w1").active_task_id == task_a

    coord.cancel_round()

    assert registry.get("w1").active_task_id is None
    assert registry.get("w1").idle is True
    # The worker takes the next round's work without reconnecting.
    (task_b,) = coord.submit_tasks("round-2", [{"n": 1}])
    assert _assign(coord, "w1") == task_b
    assert registry.get("w1").active_task_id == task_b


# ======================================================================================
# The release: every holder, as a failure, and no one else
# ======================================================================================


def test_cancel_round_releases_every_holder_and_counts_a_failure() -> None:
    coord, registry = _coordinator("w1", "w2")
    coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}, {"n": 2}])
    _assign(coord, "w1")
    _assign(coord, "w2")  # the third task is never dispatched

    coord.cancel_round()

    for worker_id in ("w1", "w2"):
        registration = registry.get(worker_id)
        assert registration.idle is True, worker_id
        assert registration.active_task_id is None, worker_id
    assert _counts(registry, "w1", "w2") == {"w1": (0, 1), "w2": (0, 1)}  # abandoned, not completed
    assert coord.pending_tasks_count() == 0
    assert coord.has_pending_tasks() is False


def test_control_cancel_round_leaves_idle_workers_and_finished_tasks_alone() -> None:
    """Control: the release must not reach a worker whose task finished, or one that had none (before the fix it reached no one)."""
    coord, registry = _coordinator("w1", "w2")
    done, _queued = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert _assign(coord, "w1") == done
    assert coord.submit_result("w1", _result(done, "value"), {})  # w1 finished; w2 never had work
    before = _counts(registry, "w1", "w2")

    coord.cancel_round()

    assert _counts(registry, "w1", "w2") == before == {"w1": (1, 0), "w2": (0, 0)}
    assert registry.get("w1").idle is True
    assert registry.get("w2").idle is True


class _LeavesBeforeTheAssignment(WorkerRegistry):
    """A worker that disconnects between ``get_next_assignment``'s registry check and its ``assign_task``."""

    def assign_task(self, worker_id: str, task_id: str) -> bool:
        self.deregister(worker_id)
        return super().assign_task(worker_id, task_id)


def test_a_worker_that_left_after_the_registry_check_is_refused_without_consuming_a_task() -> None:
    """The refusal's other half: the registry also refuses a worker that is no longer registered.

    The check ahead of the pop (CONC-10) refuses a worker that is already gone, so the control above never reaches
    ``assign_task``. Nothing in the package deregisters a worker between that check and the assignment: the
    stale-heartbeat sweep deregisters under the coordinator's lock, which this call holds throughout, and the stream's
    ``finally`` runs on the coroutine that dispatches to that worker. A caller that deregisters outside that lock could,
    and the registry refuses an unknown worker by contract, so the test pins the outcome: the task goes back to the
    head of the queue, not to a worker that no longer exists, and is not lost.
    """
    registry = _LeavesBeforeTheAssignment()
    registry.register("w1", {})
    coord = WorkerCoordinator(registry, JsonTaskProtocol())
    task_ids = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])

    assert coord.get_next_assignment("w1") is None

    assert registry.get("w1") is None
    assert coord._unassigned_tasks == task_ids  # back at the head, in order: nothing lost or reordered
    assert all(task.assigned_worker_id is None for task in coord._pending_tasks.values())


# ======================================================================================
# The two together, through the real /ws/workers handler (ruling 50's code lens, finding C1)
# ======================================================================================

_REGISTER = {"type": "register", "worker_id": "node-a", "capabilities": {}}


class _ScriptedWorkerSocket:
    """A scripted ``/ws/workers`` peer with no port: JSON frames in order, and callables run between them.

    A callable stands for the service's own caller acting between two frames (starting or canceling a round);
    it runs when the handler asks for the next frame. When the script runs out, the peer disconnects.
    """

    def __init__(self, app: SimpleNamespace, script: list) -> None:
        self.app = app
        self.headers: dict[str, str] = {}
        self.client = ("10.0.0.9", 5000)
        self._script = deque(script)
        self.sent: list[dict] = []

    async def accept(self) -> None:
        pass

    async def send_json(self, message: dict) -> None:
        self.sent.append(message)

    async def send_bytes(self, data: bytes) -> None:
        pass

    async def close(self, code: int = 1000, reason: str = "") -> None:
        pass

    async def _next_frame(self) -> str:
        while self._script:
            step = self._script.popleft()
            if callable(step):
                step()
                continue
            return json.dumps(step)
        raise WebSocketDisconnect(1000)

    async def receive_text(self) -> str:
        return await self._next_frame()

    async def receive(self) -> dict:
        return {"text": await self._next_frame()}


def _wired() -> tuple[WorkerCoordinator, WorkerRegistry, SimpleNamespace]:
    registry = WorkerRegistry()
    coord = WorkerCoordinator(registry, JsonTaskProtocol())
    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coord)
    return coord, registry, app


def _snapshot(coord: WorkerCoordinator, registry: WorkerRegistry, seen: dict) -> None:
    """Record what the worker holds before the socket closes (the disconnect requeues it)."""
    (worker,) = registry.get_all_workers()
    seen["active"] = worker.active_task_id
    seen["held"] = [task.task_id for task in coord._pending_tasks.values() if task.assigned_worker_id == worker.worker_id]
    seen["queued"] = list(coord._unassigned_tasks)


@pytest.mark.asyncio
async def test_stream_a_worker_released_at_a_round_boundary_is_handed_one_task_of_the_new_round() -> None:
    coord, registry, app = _wired()
    (task_a,) = coord.submit_tasks("round-A", [{"n": "A1"}])
    seen: dict = {}

    def new_round() -> None:  # the caller gives up on round A while the worker still computes task_a
        seen["round_b"] = coord.submit_tasks("round-B", [{"n": "B1"}, {"n": "B2"}, {"n": "B3"}])

    ws = _ScriptedWorkerSocket(
        app,
        [
            _REGISTER,  # connect: task_a is dispatched at once
            new_round,  # the boundary releases the worker, which is still computing task_a
            {"type": "heartbeat"},  # sent while it computes task_a; it reads idle, so it is handed B1
            {"type": "task_result", "task_id": task_a, "result": "A1, late"},  # refused; the dispatch after it must send nothing
            lambda: _snapshot(coord, registry, seen),
        ],
    )
    await worker_stream_handler(ws)

    round_b = seen["round_b"]
    assert [m["task_id"] for m in ws.sent if m.get("type") == "task_assign"] == [task_a, round_b[0]]
    assert [(m["task_id"], m["status"]) for m in ws.sent if m.get("type") == "result_ack"] == [(task_a, "rejected")]
    assert seen["active"] == round_b[0]
    assert seen["held"] == [round_b[0]]  # the coordinator and the registry agree on one task
    assert seen["queued"] == round_b[1:]


@pytest.mark.asyncio
async def test_stream_a_worker_whose_round_was_canceled_is_handed_one_task_of_the_next() -> None:
    coord, registry, app = _wired()
    (task_a,) = coord.submit_tasks("round-A", [{"n": "A1"}])
    seen: dict = {}

    def cancel_then_new_round() -> None:  # the caller cancels round A while the worker still computes task_a
        coord.cancel_round()
        (worker,) = registry.get_all_workers()
        seen["idle_after_cancel"] = worker.idle
        seen["round_b"] = coord.submit_tasks("round-B", [{"n": "B1"}, {"n": "B2"}, {"n": "B3"}])

    ws = _ScriptedWorkerSocket(
        app,
        [
            _REGISTER,  # connect: task_a is dispatched at once
            cancel_then_new_round,
            {"type": "heartbeat"},  # released by the cancel, so it is handed B1
            {"type": "task_result", "task_id": task_a, "result": "A1, late"},  # refused; the dispatch after it must send nothing
            {"type": "heartbeat"},  # busy with B1: no dispatch
            {"type": "heartbeat"},
            lambda: _snapshot(coord, registry, seen),
        ],
    )
    await worker_stream_handler(ws)

    round_b = seen["round_b"]
    assert seen["idle_after_cancel"] is True
    assert [m["task_id"] for m in ws.sent if m.get("type") == "task_assign"] == [task_a, round_b[0]]
    assert [(m["task_id"], m["status"]) for m in ws.sent if m.get("type") == "result_ack"] == [(task_a, "rejected")]
    assert seen["active"] == round_b[0]
    assert seen["held"] == [round_b[0]]
    assert seen["queued"] == round_b[1:]
