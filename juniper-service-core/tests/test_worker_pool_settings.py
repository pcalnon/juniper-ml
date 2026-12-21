"""The four settings juniper-cascor needs from the shared worker pool before it can run on it.

Stage 2 of the cascor worker-pool migration (``notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md``;
the Overtoad's rulings Q5, Q9 and Q10 of 2026-12-20, and row 14):

* Row 14. ``attach_worker_pool(admission=...)``: a hook admits each connection before ``accept`` and is
  released exactly once after, on every path. cascor caps its worker connections this way (SEC-F19 D4).
* Row 19. ``attach_worker_pool(endpoint=...)``: the connection bucket and the ``channel`` name. cascor's
  dashboards read ``"workers"``; the package default stays ``"worker"``.
* Row 12. ``attach_worker_pool(max_total_binary_size=...)``: the total attachment budget, configurable,
  defaulting to the package's 100 MiB.
* Row 3. ``WorkerCoordinator.collect_round_results``: each result with the round of the task the
  coordinator dispatched, recorded server-side, so a consumer need not trust a round the worker echoes.
"""

from __future__ import annotations

import json
from collections import deque
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.websocket import worker_stream as worker_stream_module
from juniper_service_core.workers import JsonTaskProtocol, ParsedResult, WorkerCoordinator, WorkerRegistry

_REGISTER = json.dumps({"type": "register", "worker_id": "node-a", "capabilities": {}})


class _FakeWorkerWebSocket:
    def __init__(self, app, inbound=()) -> None:
        self._inbound = deque(inbound)
        self.headers: dict = {}
        self.client = ("10.0.0.9", 5000)
        self.app = app
        self.sent: list[dict] = []
        self.accepted = False

    async def accept(self) -> None:
        self.accepted = True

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


def _app(**settings):
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, settings.pop("protocol", JsonTaskProtocol()))
    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coordinator, **settings)
    return app, registry, coordinator


class _Admission:
    def __init__(self, *, admit: bool = True) -> None:
        self._admit = admit
        self.calls: list[str] = []

    async def admit(self, websocket) -> bool:
        self.calls.append("admit" if websocket.accepted is False else "admit-after-accept")
        return self._admit

    async def release(self, websocket) -> None:
        self.calls.append("release")


# -- row 14: admission ------------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_an_admitted_session_is_released_once_when_it_ends() -> None:
    admission = _Admission()
    app, _registry, _coordinator = _app(admission=admission)
    ws = _FakeWorkerWebSocket(app, [("text", _REGISTER)])

    await worker_stream_handler(ws)

    assert ws.accepted is True
    assert admission.calls == ["admit", "release"]


@pytest.mark.asyncio
async def test_a_refused_connection_is_never_accepted_or_released() -> None:
    admission = _Admission(admit=False)
    app, registry, _coordinator = _app(admission=admission)
    ws = _FakeWorkerWebSocket(app, [("text", _REGISTER)])

    await worker_stream_handler(ws)

    assert ws.accepted is False
    assert ws.sent == []
    assert registry.worker_count == 0
    assert admission.calls == ["admit"]


@pytest.mark.asyncio
async def test_the_admission_is_released_when_the_session_raises() -> None:
    admission = _Admission()
    app, _registry, _coordinator = _app(admission=admission)

    class _AcceptFails(_FakeWorkerWebSocket):
        async def accept(self) -> None:
            raise RuntimeError("accept failed")

    with pytest.raises(RuntimeError):
        await worker_stream_handler(_AcceptFails(app))

    assert admission.calls == ["admit", "release"]


# -- row 19: the bucket and channel name ------------------------------------------------------------


class _Manager:
    def __init__(self) -> None:
        self.registered: list[str] = []
        self.unregistered = 0

    def register_endpoint_connection(self, websocket, endpoint: str) -> None:
        self.registered.append(endpoint)

    def unregister_endpoint_connection(self, websocket) -> None:
        self.unregistered += 1


@pytest.mark.asyncio
@pytest.mark.parametrize(("settings", "expected"), [({}, "worker"), ({"endpoint": "workers"}, "workers")])
async def test_the_bucket_and_channel_follow_the_endpoint_setting(settings, expected) -> None:
    manager = _Manager()
    app, _registry, _coordinator = _app(ws_manager=manager, **settings)
    ws = _FakeWorkerWebSocket(app, [("text", _REGISTER)])

    await worker_stream_handler(ws)

    assert ws.sent[0] == {"type": "connection_established", "data": {"channel": expected}}
    assert manager.registered == [expected]
    assert manager.unregistered == 1


# -- row 12: the total attachment budget ------------------------------------------------------------


class _Blobs:
    def build_assignment(self, task):
        return ({"type": "task_assign", "task_id": task.task_id}, [])

    def result_attachments(self, msg):
        return ["a", "b"]

    def parse_result(self, worker_id, msg, frames):
        return ParsedResult(success=True, result=sorted(frames))


async def _submit_two_frames(app, coordinator, size: int) -> list[dict]:
    (task_id,) = coordinator.submit_tasks("r", [{}])
    result = json.dumps({"type": "task_result", "task_id": task_id})
    ws = _FakeWorkerWebSocket(app, [("text", _REGISTER), ("text", result), ("bytes", b"x" * size), ("bytes", b"x" * size)])
    await worker_stream_handler(ws)
    return ws.sent


@pytest.mark.asyncio
async def test_a_service_budget_above_the_default_admits_a_result_the_default_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(worker_stream_module, "_MAX_TOTAL_BINARY_SIZE", 10)
    app, _registry, coordinator = _app(protocol=_Blobs(), max_total_binary_size=12)

    sent = await _submit_two_frames(app, coordinator, 6)

    assert {"type": "result_ack", "task_id": sent[2]["task_id"], "status": "accepted"} in sent


@pytest.mark.asyncio
async def test_a_service_budget_below_the_default_refuses_at_the_frame_that_crosses_it() -> None:
    app, _registry, coordinator = _app(protocol=_Blobs(), max_total_binary_size=11)

    sent = await _submit_two_frames(app, coordinator, 6)

    assert any(m.get("error") == "Binary attachments exceed total size limit" for m in sent)
    assert not any(m.get("type") == "result_ack" for m in sent)


@pytest.mark.asyncio
async def test_without_a_service_budget_the_package_default_applies(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(worker_stream_module, "_MAX_TOTAL_BINARY_SIZE", 11)
    app, _registry, coordinator = _app(protocol=_Blobs())

    sent = await _submit_two_frames(app, coordinator, 6)

    assert any(m.get("error") == "Binary attachments exceed total size limit" for m in sent)


@pytest.mark.parametrize("bad", [0, -1, True, 1.5, "100"])
def test_a_budget_that_is_not_a_positive_int_is_refused(bad) -> None:
    with pytest.raises(ValueError, match="max_total_binary_size"):
        _app(max_total_binary_size=bad)


def test_an_empty_endpoint_is_refused() -> None:
    with pytest.raises(ValueError, match="endpoint"):
        _app(endpoint="")


# -- row 3: the round on each result ----------------------------------------------------------------


def test_each_collected_result_carries_the_round_the_coordinator_dispatched() -> None:
    from juniper_service_core.workers import RoundResult

    registry = WorkerRegistry()
    registry.register("w1", {})
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol())
    coordinator.submit_tasks("round-1", [{}])
    (task_id,) = coordinator.submit_tasks("round-2", [{}])
    assert coordinator.get_next_assignment("w1") is not None

    # The worker echoes a different round; the coordinator records its own.
    assert coordinator.submit_result("w1", {"task_id": task_id, "round_id": "round-1", "result": 7}, {}) is True

    assert coordinator.collect_round_results(timeout=0) == [RoundResult(round_id="round-2", task_id=task_id, result=7)]
    assert coordinator.collect_results(timeout=0) == [7]


def test_a_new_round_drops_the_recorded_rounds_with_the_results() -> None:
    registry = WorkerRegistry()
    registry.register("w1", {})
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol())
    (task_id,) = coordinator.submit_tasks("round-1", [{}])
    assert coordinator.get_next_assignment("w1") is not None
    coordinator.submit_result("w1", {"task_id": task_id, "result": 1}, {})

    coordinator.submit_tasks("round-2", [])

    assert coordinator.collect_round_results(timeout=0) == []
    assert coordinator._result_rounds == {}
