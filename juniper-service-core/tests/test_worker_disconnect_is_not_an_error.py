"""A worker that disconnects ends its session as a disconnect, not as an unexpected error (juniper-ml#3072).

Starlette's ``websocket.receive()`` returns the peer's ``websocket.disconnect`` message instead of raising, and a
second ``receive()`` raises ``RuntimeError``. The message loop and the attachment-frame loop read with raw
``receive()``, so every worker disconnect reached the session's ``except Exception`` and was logged at ``ERROR``
with a traceback; one that came mid-result, where an attachment frame was due, was logged as "Expected binary
frame ..., got text". The cleanup in ``finally`` still ran, so only the logs were wrong.

The scripted fake sockets in the other worker-stream tests raise ``WebSocketDisconnect`` when their script runs
out, which is not what Starlette does, so these cases go through Starlette's ``TestClient`` and the real stack.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from juniper_service_core.websocket import attach_worker_pool
from juniper_service_core.websocket.router import build_worker_router
from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry

_STREAM_LOGGER = "juniper_service_core.websocket.worker_stream"


class _OneAttachmentProtocol:
    """``JsonTaskProtocol``, except that every result is followed by one binary frame."""

    def __init__(self) -> None:
        self._json = JsonTaskProtocol()

    def build_assignment(self, task):
        return self._json.build_assignment(task)

    def result_attachments(self, msg):
        return ["weights"]

    def parse_result(self, worker_id, msg, frames):
        return self._json.parse_result(worker_id, msg, frames)


def _client(protocol=None) -> tuple[TestClient, WorkerRegistry, WorkerCoordinator]:
    app = FastAPI()
    app.include_router(build_worker_router())
    registry = WorkerRegistry()
    coordinator = WorkerCoordinator(registry, protocol or JsonTaskProtocol())
    attach_worker_pool(app, registry=registry, coordinator=coordinator)
    return TestClient(app), registry, coordinator


def _register(ws) -> None:
    assert ws.receive_json()["type"] == "connection_established"
    ws.send_json({"type": "register", "worker_id": "node-a", "capabilities": {}})
    assert ws.receive_json()["type"] == "registration_ack"


def _stream_records(caplog) -> list[logging.LogRecord]:
    return [r for r in caplog.records if r.name == _STREAM_LOGGER]


def test_a_worker_closing_between_messages_is_logged_as_a_disconnect(caplog) -> None:
    client, registry, _ = _client()
    with caplog.at_level(logging.INFO, logger=_STREAM_LOGGER):
        with client, client.websocket_connect("/ws/workers") as ws:
            _register(ws)
            ws.send_json({"type": "heartbeat"})
            assert ws.receive_json()["type"] == "heartbeat"
        records = _stream_records(caplog)
    assert [r.getMessage() for r in records if r.levelno >= logging.ERROR] == []
    assert any(r.getMessage().endswith("disconnected") for r in records)
    assert registry.worker_count == 0


def test_a_worker_closing_before_its_result_frames_is_logged_as_a_disconnect_and_requeues_the_task(caplog) -> None:
    client, registry, coordinator = _client(_OneAttachmentProtocol())
    (task_id,) = coordinator.submit_tasks("round-1", [{"c": 0}])
    with caplog.at_level(logging.INFO, logger=_STREAM_LOGGER):
        with client, client.websocket_connect("/ws/workers") as ws:
            _register(ws)
            assert ws.receive_json()["task_id"] == task_id
            # The result promises one binary frame; the worker closes before sending it.
            ws.send_json({"type": "task_result", "task_id": task_id, "result": {}})
        records = _stream_records(caplog)
    assert [r.getMessage() for r in records if r.levelno >= logging.ERROR] == []
    assert any(r.getMessage().endswith("disconnected") for r in records)
    assert registry.worker_count == 0
    assert coordinator.has_pending_tasks() is True
