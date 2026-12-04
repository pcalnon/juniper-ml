"""A refused result leaves the worker holding its task, and the dispatch after it sends nothing.

juniper-ml#2773 (flood-4 ruling 53) made ``get_next_assignment`` refuse a worker the registry
already has busy. Three refusals return without ``release_worker_tasks``, so that dispatch sends
nothing and the task stays assigned until the reassignment sweep (120 s by default):

* more than ``_MAX_ATTACHMENTS`` names, before any binary frame is read;
* attachments whose lengths sum to more than ``_MAX_TOTAL_BINARY_SIZE``;
* a result ``submit_result`` cannot match to a task (no ``task_id``, or a ``task_id`` of no task).

``tests/test_worker_stream_edges.py`` and ``tests/test_attachment_budget_exact.py`` call
``_handle_task_result`` on its own. They pin the error text and that nothing is submitted. They
never run the handler's following ``_try_dispatch_task``, and they never assert that the worker
still holds the task. A second task is waiting here, so copying the oversize-frame reclaim
(``release_worker_tasks(..., free_worker=True)``, which those suites require when one frame is too
large or a text frame arrives where bytes were expected) onto either return would hand that task
over and still pass them. Freeing the worker when the result matches no task would do the same.

The snapshot runs on the receive after that dispatch, before the handler's ``finally`` requeues
the task because the socket closed.
"""

from __future__ import annotations

import json
from collections import deque
from collections.abc import Callable
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.websocket import worker_stream as worker_stream_module
from juniper_service_core.workers import ParsedResult, WorkerCoordinator, WorkerRegistry


class _AttachmentProtocol:
    """Declares the result's ``attachments`` and accepts a result that names a ``task_id``."""

    def build_assignment(self, task):
        return ({"type": "task_assign", "task_id": task.task_id, "round_id": task.round_id, "payload": task.payload}, [])

    def result_attachments(self, msg):
        return list(msg.get("attachments", []))

    def parse_result(self, worker_id, msg, frames):
        if "task_id" not in msg:
            return None
        return ParsedResult(success=True, result={"task_id": msg["task_id"]}, score=None)


class _ScriptedSocket:
    """Frames in order. A callable runs when the handler next receives, then the script continues.

    The callable is the observation point between the post-result dispatch and the disconnect.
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

    def _pop(self):
        while self._script:
            step = self._script.popleft()
            if callable(step):
                step()
                continue
            return step
        raise WebSocketDisconnect(1000)

    async def receive_text(self) -> str:
        kind, payload = self._pop()
        assert kind == "text"
        return payload if isinstance(payload, str) else json.dumps(payload)

    async def receive(self) -> dict:
        kind, payload = self._pop()
        if kind == "text":
            text = payload if isinstance(payload, str) else json.dumps(payload)
            return {"text": text}
        return {"bytes": payload}


_REGISTER = ("text", {"type": "register", "worker_id": "node-a", "capabilities": {}})


def _hold(coord: WorkerCoordinator, registry: WorkerRegistry, first: str, second: str) -> dict:
    """What the worker holds after the refusal's dispatch and before disconnect."""
    (worker,) = registry.get_all_workers()
    return {
        "active": worker.active_task_id,
        "failed": worker.tasks_failed,
        "completed_count": worker.tasks_completed,
        "held": [task.task_id for task in coord._pending_tasks.values() if task.assigned_worker_id == worker.worker_id and not task.completed],
        "queued": list(coord._unassigned_tasks),
        "first_assignee": coord._pending_tasks[first].assigned_worker_id,
        "second_assignee": coord._pending_tasks[second].assigned_worker_id,
        "first_completed": coord._pending_tasks[first].completed,
        "worker_id": worker.worker_id,
    }


async def _drive(after_register: Callable[[str], list]) -> tuple[list[dict], dict, str, str]:
    registry = WorkerRegistry()
    coord = WorkerCoordinator(registry, _AttachmentProtocol())
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    app = SimpleNamespace(state=SimpleNamespace())
    attach_worker_pool(app, registry=registry, coordinator=coord)
    seen: dict = {}

    def snapshot() -> None:
        seen.update(_hold(coord, registry, first, second))

    socket = _ScriptedSocket(app, [_REGISTER, *after_register(first), snapshot])
    await worker_stream_handler(socket)
    return socket.sent, seen, first, second


def _assert_still_holds_the_first_task(sent: list[dict], seen: dict, first: str, second: str) -> None:
    assert [message["task_id"] for message in sent if message.get("type") == "task_assign"] == [first]
    assert seen["active"] == first
    assert seen["held"] == [first]
    assert seen["queued"] == [second]
    assert seen["first_assignee"] == seen["worker_id"]
    assert seen["second_assignee"] is None
    assert seen["first_completed"] is False
    assert seen["failed"] == 0
    assert seen["completed_count"] == 0


@pytest.mark.asyncio
async def test_too_many_attachments_keeps_the_task_and_sends_nothing_more() -> None:
    """A declaration past the shipped ``_MAX_ATTACHMENTS`` is refused, and the sibling stays queued."""
    names = [f"t{i}" for i in range(worker_stream_module._MAX_ATTACHMENTS + 1)]

    def after_register(first: str) -> list:
        return [("text", {"type": "task_result", "task_id": first, "attachments": names})]

    sent, seen, first, second = await _drive(after_register)

    assert any(message.get("error") == "Too many binary attachments" for message in sent)
    assert not any(message.get("type") == "result_ack" for message in sent)
    _assert_still_holds_the_first_task(sent, seen, first, second)


@pytest.mark.asyncio
async def test_an_over_budget_sum_keeps_the_task_and_sends_nothing_more(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each frame fits the per-frame cap. The sum return leaves the task assigned.

    That return does not call ``release_worker_tasks``. The per-frame cap stays above either
    frame, so the oversize path, which does free the worker, is not what fires here.
    """
    monkeypatch.setattr(worker_stream_module, "_MAX_BINARY_SIZE", 100)
    monkeypatch.setattr(worker_stream_module, "_MAX_TOTAL_BINARY_SIZE", 10)

    def after_register(first: str) -> list:
        return [
            ("text", {"type": "task_result", "task_id": first, "attachments": ["a", "b"]}),
            ("bytes", b"aaaaaa"),
            ("bytes", b"bbbbbb"),
        ]

    sent, seen, first, second = await _drive(after_register)

    assert any(message.get("error") == "Binary attachments exceed total size limit" for message in sent)
    assert not any(message.get("type") == "result_ack" for message in sent)
    _assert_still_holds_the_first_task(sent, seen, first, second)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("result", "acked_task_id"),
    [
        ({"type": "task_result", "result": "no-id"}, None),
        ({"type": "task_result", "task_id": "not-a-task", "result": "unknown"}, "not-a-task"),
    ],
    ids=["no-task-id", "unknown-task-id"],
)
async def test_an_unmatched_result_keeps_the_task_and_sends_nothing_more(result: dict, acked_task_id: str | None) -> None:
    """``submit_result`` returns without freeing the worker when the id matches no task.

    The ack says rejected. The worker is still busy, so the dispatch that follows the ack
    does not take the queued sibling.
    """

    def after_register(_first: str) -> list:
        return [("text", result)]

    sent, seen, first, second = await _drive(after_register)

    acknowledgements = [message for message in sent if message.get("type") == "result_ack"]
    assert acknowledgements == [{"type": "result_ack", "task_id": acked_task_id, "status": "rejected"}]
    _assert_still_holds_the_first_task(sent, seen, first, second)
