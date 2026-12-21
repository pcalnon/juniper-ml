"""A refused result that names its worker's task frees the worker and requeues the task, once per task per round.

R53-F1 (flood-4 rulings S23-Q1, "Keyed + one retry", and S24-Q1, "Wait, like an unknown id"; the first
follow-up to ruling 53) frees the worker and appends its task to the queue when the stream refuses its
result for one of two reasons:

* more than ``_MAX_ATTACHMENTS`` names (``Too many binary attachments``), before any binary frame is read;
* attachments whose lengths sum to more than ``_MAX_TOTAL_BINARY_SIZE``
  (``Binary attachments exceed total size limit``).

``WorkerCoordinator.release_refused_result`` does it, keyed on the id the result names: only the task
the worker holds. The dispatch that follows the refusal then hands the worker the next task.
juniper-ml#2788 pinned the opposite for both (the worker kept its task until the reassignment sweep);
these tests replace those two pins. ``tests/test_refused_result_keeps_the_task.py`` pins what still
keeps the task: a result that names no ``task_id`` or an unknown one (#2788's third pin, unchanged), a
refused result that names no task or another task, and a second refusal of the same task in a round.

Since stage 2 of the cascor worker-pool migration the per-frame oversize and text-for-bytes aborts go
through the same keyed, capped release, and a parse failure's requeue spends the same cap
(``tests/test_worker_release_is_keyed_and_capped.py``).
"""

from __future__ import annotations

import json
from collections import deque
from types import SimpleNamespace

import pytest
from fastapi import WebSocketDisconnect

from juniper_service_core.websocket import attach_worker_pool, worker_stream_handler
from juniper_service_core.websocket import worker_stream as worker_stream_module
from juniper_service_core.workers import ParsedResult, WorkerCoordinator, WorkerRegistry

TOO_MANY = [f"t{i}" for i in range(worker_stream_module._MAX_ATTACHMENTS + 1)]


@pytest.fixture(autouse=True)
def _small_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each frame fits a per-frame cap of 100 bytes; two 6-byte frames cross a total budget of 10."""
    monkeypatch.setattr(worker_stream_module, "_MAX_BINARY_SIZE", 100)
    monkeypatch.setattr(worker_stream_module, "_MAX_TOTAL_BINARY_SIZE", 10)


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
    """Frames in order. A callable step runs when the handler next receives.

    It returns the frame to deliver, or ``None`` to go on to the next step. The end of the script is a
    disconnect.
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
                step = step()
                if step is None:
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
            return {"text": payload if isinstance(payload, str) else json.dumps(payload)}
        return {"bytes": payload}


_REGISTER = ("text", {"type": "register", "worker_id": "node-a", "capabilities": {}})


class _Pool:
    """One registry and coordinator, a first round, and snapshots taken between frames."""

    def __init__(self, payloads: list) -> None:
        self.registry = WorkerRegistry()
        self.coord = WorkerCoordinator(self.registry, _AttachmentProtocol())
        self.ids = self.coord.submit_tasks("round-1", payloads)
        self.app = SimpleNamespace(state=SimpleNamespace())
        attach_worker_pool(self.app, registry=self.registry, coordinator=self.coord)
        self.seen: list[dict] = []

    def held(self) -> str | None:
        (worker,) = self.registry.get_all_workers()
        return worker.active_task_id

    def snapshot(self) -> None:
        (worker,) = self.registry.get_all_workers()
        self.seen.append(
            {
                "active": worker.active_task_id,
                "failed": worker.tasks_failed,
                "completed": worker.tasks_completed,
                "queued": list(self.coord._unassigned_tasks),
                "assignees": {tid: task.assigned_worker_id for tid, task in self.coord._pending_tasks.items()},
                "fast_reclaims": {tid: task.fast_reclaims for tid, task in self.coord._pending_tasks.items()},
                "worker_id": worker.worker_id,
            }
        )

    async def run(self, script: list) -> list[dict]:
        socket = _ScriptedSocket(self.app, [_REGISTER, *script])
        await worker_stream_handler(socket)
        return socket.sent


def _refused(kind: str, task_id) -> list:
    """The frames of a result that is refused. ``task_id`` may be a callable, read when the frame is received."""

    def envelope():
        tid = task_id() if callable(task_id) else task_id
        return ("text", {"type": "task_result", "task_id": tid, "attachments": TOO_MANY if kind == "too_many" else ["a", "b"]})

    frames: list = [envelope]
    if kind == "over_budget":
        frames += [("bytes", b"aaaaaa"), ("bytes", b"bbbbbb")]
    return frames


def _assigned(sent: list[dict]) -> list[str]:
    return [message["task_id"] for message in sent if message.get("type") == "task_assign"]


def _assert_freed_and_requeued(sent: list[dict], pool: _Pool, first: str, second: str) -> None:
    (seen,) = pool.seen
    assert _assigned(sent) == [first, second]
    assert seen["active"] == second
    assert seen["queued"] == [first]
    assert seen["assignees"] == {first: None, second: seen["worker_id"]}
    assert seen["fast_reclaims"] == {first: 1, second: 0}
    assert (seen["failed"], seen["completed"]) == (1, 0)


@pytest.mark.asyncio
async def test_too_many_attachments_frees_the_worker_and_requeues_its_task() -> None:
    """33 names: error frame, no ack, the task to the tail, and the dispatch hands over the next task."""
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids

    sent = await pool.run([*_refused("too_many", first), pool.snapshot])

    assert any(message.get("error") == "Too many binary attachments" for message in sent)
    assert not any(message.get("type") == "result_ack" for message in sent)
    _assert_freed_and_requeued(sent, pool, first, second)


@pytest.mark.asyncio
async def test_an_over_budget_sum_frees_the_worker_and_requeues_its_task() -> None:
    """Each frame fits the per-frame cap, so this is the sum's refusal, not the oversize-frame abort."""
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids

    sent = await pool.run([*_refused("over_budget", first), pool.snapshot])

    assert any(message.get("error") == "Binary attachments exceed total size limit" for message in sent)
    assert not any(message.get("type") == "result_ack" for message in sent)
    _assert_freed_and_requeued(sent, pool, first, second)


@pytest.mark.asyncio
async def test_a_task_of_the_next_round_gets_its_own_fast_reclaim() -> None:
    """The cap is per task per round. A worker that used up a task's reclaim gets one for the next round's task."""
    pool = _Pool([{"n": 0}])
    (first,) = pool.ids
    later: dict[str, str] = {}

    def next_round() -> None:
        (later["task"],) = pool.coord.submit_tasks("round-2", [{"n": 10}])

    sent = await pool.run(
        [
            *_refused("too_many", first),  # the reclaim: requeued and handed straight back
            *_refused("too_many", first),  # the cap: the worker keeps it
            next_round,  # the boundary drops it and releases the worker
            ("text", {"type": "heartbeat"}),  # idle, so the new round's task goes out
            *_refused("too_many", lambda: later["task"]),  # that task's own reclaim
            pool.snapshot,
        ]
    )

    (seen,) = pool.seen
    nxt = later["task"]
    assert _assigned(sent) == [first, first, nxt, nxt]
    assert seen["active"] == nxt
    assert seen["fast_reclaims"] == {nxt: 1}
    assert seen["failed"] == 3  # the first task's reclaim, the boundary release, the new task's reclaim


@pytest.mark.asyncio
async def test_frames_sent_after_a_refusal_are_ignored_and_the_round_completes() -> None:
    """The declared frames arrive as strays after the release. The next two results are read in step."""
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids

    def result_for_the_held_task():
        return ("text", {"type": "task_result", "task_id": pool.held(), "attachments": ["a"]})

    sent = await pool.run(
        [
            *_refused("too_many", first),
            *[("bytes", b"x") for _ in TOO_MANY],
            result_for_the_held_task,
            ("bytes", b"ok"),
            result_for_the_held_task,
            ("bytes", b"ok"),
        ]
    )

    acks = [message for message in sent if message.get("type") == "result_ack"]
    assert acks == [{"type": "result_ack", "task_id": second, "status": "accepted"}, {"type": "result_ack", "task_id": first, "status": "accepted"}]
    assert pool.coord._results_ready.is_set()
