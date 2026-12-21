"""Three ``/ws/workers`` faults that no longer end a worker's session, and the history its end drops.

Stage 2 of the cascor worker-pool migration (``notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md``,
rows 9, 11 and 20) brings three of juniper-cascor's stream behaviors to the shared pool:

* Row 11. A JSON text that is not an object (a list, a scalar, null) is answered with an error frame and the
  loop goes on. Before, ``msg.get`` raised ``AttributeError`` and the session ended, so the worker was
  deregistered and had to reconnect.
* Row 9. A ``task_assign`` send that raises rolls the assignment back at once: the task goes back on the
  queue and the worker is freed, and the session goes on. Before, the exception ended the session.
* Row 20. When a session ends, the anomaly detector drops the worker's history, so a recycled id cannot
  inherit it and the history cannot grow across churn.

Each test checks a frame or a state that the old code does not produce: a heartbeat answered after the
fault, a second ``task_assign`` of the same task, an empty history.
"""

from __future__ import annotations

import json
from collections import deque
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.workers import AnomalyDetector, JsonTaskProtocol, WorkerCoordinator, WorkerRegistry

_REGISTER = json.dumps({"type": "register", "worker_id": "node-a", "capabilities": {}})
_HEARTBEAT = json.dumps({"type": "heartbeat"})


class _FakeWorkerWebSocket:
    """Scripted inbound text frames; ``fail_sends`` makes the first N ``task_assign`` sends raise."""

    def __init__(self, app, inbound, *, fail_sends: int = 0) -> None:
        self._inbound = deque(inbound)
        self.headers: dict = {}
        self.client = ("10.0.0.9", 5000)
        self.app = app
        self.sent: list[dict] = []
        self.closed: tuple[int, str] | None = None
        self._fail_sends = fail_sends

    async def accept(self) -> None:
        pass

    async def send_json(self, message: dict) -> None:
        if message.get("type") == "task_assign" and self._fail_sends > 0:
            self._fail_sends -= 1
            raise RuntimeError("send failed")
        self.sent.append(message)

    async def send_bytes(self, data: bytes) -> None:
        pass

    async def close(self, code: int = 1000, reason: str = "") -> None:
        self.closed = (code, reason)

    async def receive_text(self) -> str:
        if not self._inbound:
            raise WebSocketDisconnect(1000)
        return self._inbound.popleft()

    async def receive(self) -> dict:
        if not self._inbound:
            raise WebSocketDisconnect(1000)
        return {"text": self._inbound.popleft()}


def _pool(**coordinator_kwargs):
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol(), **coordinator_kwargs)
    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coordinator)
    return app, registry, coordinator


@pytest.mark.asyncio
@pytest.mark.parametrize("raw", ["[]", "null", "42", '"heartbeat"', "[{}]"])
async def test_non_object_json_is_answered_and_the_session_goes_on(raw: str) -> None:
    app, _registry, _coordinator = _pool()
    ws = _FakeWorkerWebSocket(app, [_REGISTER, raw, _HEARTBEAT])

    await worker_stream_handler(ws)

    types = [m.get("type") for m in ws.sent]
    assert types == ["connection_established", "registration_ack", "error", "heartbeat"]
    assert ws.sent[2]["error"] == "Message must be a JSON object"


@pytest.mark.asyncio
async def test_a_failed_dispatch_send_requeues_the_task_and_the_next_heartbeat_resends_it() -> None:
    app, registry, coordinator = _pool()
    (task_id,) = coordinator.submit_tasks("round-1", [{"n": 0}])
    seen_after_failure: dict = {}

    class _Probe(_FakeWorkerWebSocket):
        async def receive(self) -> dict:
            # The first receive runs after the failed dispatch on registration: record the state then.
            if not seen_after_failure:
                (worker,) = registry.get_all_workers()
                task = coordinator._pending_tasks[task_id]
                seen_after_failure.update(idle=worker.idle, assignee=task.assigned_worker_id, queue=list(coordinator._unassigned_tasks))
            return await super().receive()

    ws = _Probe(app, [_REGISTER, _HEARTBEAT], fail_sends=1)

    await worker_stream_handler(ws)

    assert seen_after_failure == {"idle": True, "assignee": None, "queue": [task_id]}
    # The session survived the failed send: the heartbeat is answered, and it dispatches the same task again.
    assert [m.get("type") for m in ws.sent] == ["connection_established", "registration_ack", "heartbeat", "task_assign"]
    assert ws.sent[3]["task_id"] == task_id


def test_the_rollback_leaves_a_task_the_worker_no_longer_holds() -> None:
    """The sweep or a round boundary got there first: the task is someone else's, or gone, and nothing moves."""
    registry = WorkerRegistry()
    registry.register("w1", {})
    registry.register("w2", {})
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol())
    (task_id,) = coordinator.submit_tasks("round-1", [{"n": 0}])
    assert coordinator.get_next_assignment("w2") is not None

    assert coordinator.requeue_after_dispatch_failure("w1", task_id) == 0
    assert coordinator.requeue_after_dispatch_failure("w1", "no-such-task") == 0
    assert coordinator.requeue_after_dispatch_failure("w2", None) == 0

    assert coordinator._pending_tasks[task_id].assigned_worker_id == "w2"
    assert registry.get("w2").active_task_id == task_id
    assert coordinator._unassigned_tasks == []


@pytest.mark.asyncio
async def test_a_session_end_drops_the_workers_anomaly_history() -> None:
    detector = AnomalyDetector()
    app, registry, coordinator = _pool(anomaly_detector=detector)
    ids: list[str] = []

    class _Recorder(_FakeWorkerWebSocket):
        async def receive(self) -> dict:
            if not ids:
                (worker,) = registry.get_all_workers()
                ids.append(worker.worker_id)
                detector.check_result(worker_id=worker.worker_id, score=0.5, training_duration=1.0, task_id="t")
                assert detector.get_worker_stats(worker.worker_id)["total_results"] == 1
            return await super().receive()

    await worker_stream_handler(_Recorder(app, [_REGISTER]))

    assert detector.get_worker_stats(ids[0]) == {"total_results": 0}
