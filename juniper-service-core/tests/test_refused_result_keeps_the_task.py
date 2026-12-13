"""A refused result that does not name the task its worker holds leaves that task where it is.

juniper-ml#2773 (flood-4 ruling 53) made ``get_next_assignment`` refuse a worker the registry has busy,
so a refused result that leaves the worker on its task is followed by a dispatch that sends nothing.
R53-F1 (rulings S23-Q1 and S24-Q1) frees the worker and requeues its task when the stream refuses its
result (more than ``_MAX_ATTACHMENTS`` names, or attachments over ``_MAX_TOTAL_BINARY_SIZE``), but only
when the result names the task the worker holds, and only once per task per round
(``tests/test_refused_result_frees_the_worker.py``). These refusals still leave the task with its
worker until the reassignment sweep (120 s by default):

* a result ``submit_result`` cannot match to a task: no ``task_id`` (absent or ``null``), or a
  ``task_id`` of no task (``Result for unknown task``). juniper-ml#2788 pinned both, and its pin is
  unchanged;
* a result the stream refuses that names no task: no ``task_id``, or a falsy one (``""``, ``0``,
  ``false``). Ruling S24-Q1: such a result cannot be told from a late copy, so it waits for the sweep,
  as an unknown id does;
* a refused result that names another task (a late copy, a task this round already finished, a garbled
  id) while the worker holds its current one: freeing there would take back the task the worker already
  has, so it would compute that task twice, and its genuine result for it could be refused;
* a second refusal of the same task in one round: past ``_MAX_FAST_RECLAIMS`` the worker keeps it until
  the sweep, so a result that is refused every time is not handed straight back again and again.

The snapshots run on the receive after each refusal's dispatch, before the handler's ``finally``
requeues the task because the socket closed.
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

TOO_MANY = [f"t{i}" for i in range(worker_stream_module._MAX_ATTACHMENTS + 1)]
REFUSAL_ERRORS = {"too_many": "Too many binary attachments", "over_budget": "Binary attachments exceed total size limit"}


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


class _Pool:
    """One registry and coordinator, a first round, and snapshots taken between frames."""

    def __init__(self, payloads: list) -> None:
        self.registry = WorkerRegistry()
        self.coord = WorkerCoordinator(self.registry, _AttachmentProtocol())
        self.ids = self.coord.submit_tasks("round-1", payloads)
        self.app = SimpleNamespace(state=SimpleNamespace())
        attach_worker_pool(self.app, registry=self.registry, coordinator=self.coord)
        self.seen: list[dict] = []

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
    """The frames of a result the stream refuses. ``task_id`` may be a callable, read when the frame is received."""

    def envelope():
        tid = task_id() if callable(task_id) else task_id
        return ("text", {"type": "task_result", "task_id": tid, "attachments": TOO_MANY if kind == "too_many" else ["a", "b"]})

    frames: list = [envelope]
    if kind == "over_budget":
        frames += [("bytes", b"aaaaaa"), ("bytes", b"bbbbbb")]
    return frames


def _assigned(sent: list[dict]) -> list[str]:
    return [message["task_id"] for message in sent if message.get("type") == "task_assign"]


def _assert_still_holds(sent: list[dict], pool: _Pool, *, holding: str, queued: list[str], assigned: list[str], failed: int, completed: int) -> None:
    (seen,) = pool.seen
    assert _assigned(sent) == assigned
    assert seen["active"] == holding
    assert seen["queued"] == queued
    assert seen["assignees"][holding] == seen["worker_id"]
    assert (seen["failed"], seen["completed"]) == (failed, completed)
    assert all(count == 0 for count in seen["fast_reclaims"].values())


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


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "result",
    [{"type": "task_result", "result": "no-id"}, {"type": "task_result", "task_id": None, "result": "null-id"}],
    ids=["absent", "null"],
)
async def test_a_result_with_no_task_id_keeps_the_task_until_the_sweep(result: dict) -> None:
    """Ruling S24-Q1: a result that names no task frees nothing, however often it comes; the sweep frees the worker.

    It spends no fast reclaim, so the queued sibling stays queued. The reassignment sweep then frees the
    worker and requeues its task behind the sibling, and the next idle heartbeat hands over the sibling.
    """
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids

    def sweep() -> None:
        pool.coord._pending_tasks[first].dispatched_at -= 1000
        pool.coord._check_task_timeouts()

    sent = await pool.run(
        [
            ("text", result),  # refused: the worker keeps its task
            ("text", result),  # and again: there is still nothing to reclaim
            ("text", {"type": "heartbeat"}),  # still busy, so the heartbeat dispatches nothing
            pool.snapshot,
            sweep,  # the reassignment sweep frees it, as before R53-F1
            ("text", {"type": "heartbeat"}),  # idle again: the head of the queue goes out
            pool.snapshot,
        ]
    )

    kept, swept = pool.seen
    assert [message for message in sent if message.get("type") == "result_ack"] == [{"type": "result_ack", "task_id": None, "status": "rejected"}] * 2
    assert (kept["active"], kept["queued"], kept["fast_reclaims"]) == (first, [second], {first: 0, second: 0})
    assert (kept["failed"], kept["completed"]) == (0, 0)
    assert (swept["active"], swept["queued"], swept["failed"]) == (second, [first], 1)
    assert _assigned(sent) == [first, second]


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["too_many", "over_budget"])
async def test_an_attachment_refusal_naming_no_task_id_keeps_the_task(kind: str) -> None:
    """Ruling S24-Q1: refused for its attachments while it names no ``task_id``, a result frees nothing."""
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids
    script: list = [("text", {"type": "task_result", "attachments": TOO_MANY if kind == "too_many" else ["a", "b"]})]
    if kind == "over_budget":
        script += [("bytes", b"aaaaaa"), ("bytes", b"bbbbbb")]

    sent = await pool.run([*script, pool.snapshot])

    assert [message.get("error") for message in sent if message.get("type") == "error"] == [REFUSAL_ERRORS[kind]]
    assert not any(message.get("type") == "result_ack" for message in sent)
    _assert_still_holds(sent, pool, holding=first, queued=[second], assigned=[first], failed=0, completed=0)


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["plain", "too_many", "over_budget"])
@pytest.mark.parametrize("value", ["", 0, False], ids=["empty", "zero", "false"])
async def test_a_falsy_task_id_names_no_task_and_keeps_it(kind: str, value: object) -> None:
    """``""``, ``0`` and ``false`` name no task, like a garbled id: the worker keeps its task."""
    pool = _Pool([{"n": 0}, {"n": 1}])
    first, second = pool.ids
    script = [("text", {"type": "task_result", "task_id": value, "result": "falsy"})] if kind == "plain" else _refused(kind, value)

    sent = await pool.run([*script, pool.snapshot])

    _assert_still_holds(sent, pool, holding=first, queued=[second], assigned=[first], failed=0, completed=0)


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["too_many", "over_budget"])
@pytest.mark.parametrize("named", ["late_copy", "finished", "garbled"])
async def test_a_refused_result_naming_a_task_the_worker_does_not_hold_keeps_its_task(kind: str, named: str) -> None:
    """The release is keyed on the id the result names, so the worker's current task is not taken back.

    ``late_copy``: the round boundary freed the worker, its heartbeat took a task of the new round, and
    then its result for the dropped task arrived. ``finished``: the result names a task this round
    already accepted. ``garbled``: an id of no task.
    """
    if named == "late_copy":
        pool = _Pool([{"n": 0}])
        (first,) = pool.ids
        later: dict[str, list[str]] = {}

        def next_round() -> None:
            later["ids"] = pool.coord.submit_tasks("round-2", [{"n": 10}, {"n": 11}])

        sent = await pool.run([next_round, ("text", {"type": "heartbeat"}), *_refused(kind, first), pool.snapshot])
        new_first, new_second = later["ids"]
        _assert_still_holds(sent, pool, holding=new_first, queued=[new_second], assigned=[first, new_first], failed=1, completed=0)
    elif named == "finished":
        pool = _Pool([{"n": 0}, {"n": 1}, {"n": 2}])
        first, second, third = pool.ids
        sent = await pool.run([("text", {"type": "task_result", "task_id": first, "attachments": []}), *_refused(kind, first), pool.snapshot])
        _assert_still_holds(sent, pool, holding=second, queued=[third], assigned=[first, second], failed=0, completed=1)
    else:
        pool = _Pool([{"n": 0}, {"n": 1}])
        first, second = pool.ids
        sent = await pool.run([*_refused(kind, "not-a-task"), pool.snapshot])
        _assert_still_holds(sent, pool, holding=first, queued=[second], assigned=[first], failed=0, completed=0)


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["too_many", "over_budget"])
async def test_a_second_refusal_of_the_same_task_keeps_it_until_the_sweep(kind: str) -> None:
    """One reclaim per task per round. The second refusal leaves the task with its worker until the sweep."""
    pool = _Pool([{"n": 0}])
    (first,) = pool.ids

    def sweep() -> None:
        pool.coord._pending_tasks[first].dispatched_at -= 1000
        pool.coord._check_task_timeouts()

    sent = await pool.run(
        [
            *_refused(kind, first),  # the reclaim: requeued and handed straight back
            *_refused(kind, first),  # the second refusal: kept
            ("text", {"type": "heartbeat"}),  # still busy, so the heartbeat dispatches nothing
            pool.snapshot,
            sweep,  # the reassignment sweep frees it, as every refusal did before R53-F1
            ("text", {"type": "heartbeat"}),  # idle again: the task goes out once more
            pool.snapshot,
        ]
    )

    kept, swept = pool.seen
    assert (kept["active"], kept["queued"], kept["fast_reclaims"]) == (first, [], {first: 1})
    assert (kept["failed"], kept["completed"]) == (1, 0)
    assert (swept["active"], swept["failed"]) == (first, 2)
    assert _assigned(sent) == [first, first, first]


def test_a_refused_result_naming_another_workers_task_frees_nothing() -> None:
    """Called for one worker with another worker's task, the release changes nothing. Its own task: one requeue."""
    registry = WorkerRegistry()
    registry.register("w1", {})
    registry.register("w2", {})
    coord = WorkerCoordinator(registry, _AttachmentProtocol())
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert coord.get_next_assignment("w1") is not None
    assert coord.get_next_assignment("w2") is not None

    assert coord.release_refused_result("w1", second) == 0
    w1 = registry.get("w1")
    assert w1 is not None and w1.active_task_id == first
    assert coord._pending_tasks[second].assigned_worker_id == "w2"
    assert coord._unassigned_tasks == []

    assert coord.release_refused_result("w1", first) == 1
    assert w1.active_task_id is None
    assert coord._unassigned_tasks == [first]


@pytest.mark.parametrize("named", [None, "", 0, False, ["x"], {"task_id": "x"}], ids=["none", "empty", "zero", "false", "list", "dict"])
def test_the_release_needs_the_id_of_the_task_the_worker_holds(named: object) -> None:
    """No id, a falsy one or an unhashable one names no task: nothing is released. The held task's own id frees.

    The id is compared by equality, never hashed, so a list or a dict changes nothing and raises nothing.
    """
    registry = WorkerRegistry()
    registry.register("w1", {})
    coord = WorkerCoordinator(registry, _AttachmentProtocol())
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert coord.get_next_assignment("w1") is not None

    assert coord.release_refused_result("w1", named) == 0
    w1 = registry.get("w1")
    assert w1 is not None and (w1.active_task_id, w1.tasks_failed) == (first, 0)
    assert coord._unassigned_tasks == [second]
    assert coord._pending_tasks[first].fast_reclaims == 0

    assert coord.release_refused_result("w1", first) == 1
    assert (w1.active_task_id, w1.tasks_failed) == (None, 1)
    assert coord._unassigned_tasks == [second, first]
