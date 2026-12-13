"""Regression pins: a round's release stays inside the coordinator's lock.

The Cursor flood-4 disposition record (juniper-ml
``notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md``, section 8, ruling 53's
second follow-up) records that no test pins where ``cancel_round()`` and ``submit_tasks`` release a
worker. Both name the workers that still hold an unfinished task, drop that round's maps, and call
``WorkerRegistry.complete_task(..., success=False)`` before leaving ``with self._lock``. The suites
that check the worker is idle afterwards still pass if that call moves to after the block: on one
thread nothing can enter the gap, and the release still happens before the test looks. The gap is
where a concurrent ``get_next_assignment`` runs after the maps are gone and before the registry slot
is cleared, or where that late ``complete_task`` clears a task assigned in between.

``_ReleaseGenerationLock`` counts one generation each time the coordinator's critical section ends.
The probe records the generation it sees at each abandonment. A call that stayed inside the section
open when the method started sees the generation from before the call, and the method itself advances
the generation by one. Moving the call past the block, or into a later ``with self._lock``, advances
the generation first.

``release_refused_result`` (R53-F1) is pinned the same way: its key check, its cap, the count and the release
run in the one section the call opens.
"""

from __future__ import annotations

from threading import Lock

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry


class _ReleaseGenerationLock:
    """Stands in for the coordinator's lock and counts each time a critical section ends."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.generation = 0

    def __enter__(self) -> _ReleaseGenerationLock:
        self._lock.acquire()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.generation += 1
        self._lock.release()


class _AbandonmentProbe(WorkerRegistry):
    """Records the coordinator-lock generation at each ``complete_task(..., success=False)``."""

    def __init__(self) -> None:
        super().__init__()
        self.coordinator: WorkerCoordinator | None = None
        self.armed = False
        self.releases: list[tuple[str, int]] = []

    def complete_task(self, worker_id: str, success: bool) -> bool:
        if self.armed and success is False:
            coordinator = self.coordinator
            assert coordinator is not None
            lock = coordinator._lock
            assert isinstance(lock, _ReleaseGenerationLock)
            self.releases.append((worker_id, lock.generation))
        return super().complete_task(worker_id, success)


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, _AbandonmentProbe, _ReleaseGenerationLock]:
    registry = _AbandonmentProbe()
    for worker_id in workers:
        registry.register(worker_id, {})
    coordinator = WorkerCoordinator(registry, JsonTaskProtocol())
    lock = _ReleaseGenerationLock()
    coordinator._lock = lock
    registry.coordinator = coordinator
    return coordinator, registry, lock


def _assign(coord: WorkerCoordinator, worker_id: str) -> str:
    assignment = coord.get_next_assignment(worker_id)
    assert assignment is not None
    message, _frames = assignment
    return message["task_id"]


def _assert_released_in_the_open_section(
    registry: _AbandonmentProbe,
    lock: _ReleaseGenerationLock,
    generation_before: int,
    holders: tuple[str, ...],
) -> None:
    assert sorted(worker_id for worker_id, _generation in registry.releases) == sorted(holders)
    assert [generation for _worker_id, generation in registry.releases] == [generation_before] * len(holders)
    assert lock.generation == generation_before + 1
    for worker_id in holders:
        registration = registry.get(worker_id)
        assert registration is not None
        assert registration.idle is True
        assert registration.active_task_id is None
        assert registration.tasks_failed == 1
        assert registration.tasks_completed == 0


def test_cancel_round_releases_holders_inside_the_section_that_drops_the_round() -> None:
    coord, registry, lock = _coordinator("w1", "w2")
    coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    _assign(coord, "w1")
    _assign(coord, "w2")
    registry.armed = True
    generation_before = lock.generation

    coord.cancel_round()

    _assert_released_in_the_open_section(registry, lock, generation_before, ("w1", "w2"))
    assert coord.pending_tasks_count() == 0
    assert coord.has_pending_tasks() is False


def test_submit_tasks_releases_prior_holders_inside_the_section_that_drops_the_round() -> None:
    coord, registry, lock = _coordinator("w1", "w2")
    coord.submit_tasks("round-old", [{"n": 0}, {"n": 1}])
    _assign(coord, "w1")
    _assign(coord, "w2")
    registry.armed = True
    generation_before = lock.generation

    new_ids = coord.submit_tasks("round-new", [{"n": 2}])

    _assert_released_in_the_open_section(registry, lock, generation_before, ("w1", "w2"))
    assert list(coord._pending_tasks) == new_ids
    assert coord._unassigned_tasks == new_ids
    assert coord._current_round_id == "round-new"


def test_a_refused_results_release_runs_inside_one_section() -> None:
    """``release_refused_result`` checks its key and cap, counts the reclaim, requeues and frees in one section.

    Without the lock, or with the key check and the release in two sections, a concurrent sweep or new round
    can change the worker's task between the check and the release. One thread cannot show that race, so the
    generation lock does: the release must run in the one section the call opens.
    """
    coord, registry, lock = _coordinator("w1")
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert _assign(coord, "w1") == first
    registry.armed = True
    generation_before = lock.generation

    assert coord.release_refused_result("w1", first) == 1

    _assert_released_in_the_open_section(registry, lock, generation_before, ("w1",))
    assert coord._unassigned_tasks == [second, first]
    assert coord._pending_tasks[first].fast_reclaims == 1
