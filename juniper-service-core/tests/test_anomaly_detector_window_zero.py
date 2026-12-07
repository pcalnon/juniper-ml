"""A ``duplicate_window`` of 0 keeps every score, so an older one never ages out.

Ruling 52 (``notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md``, section 8,
"Refuse window 1 or 2") says a window of 0 compares every result recorded for the worker, and one of 3 or
more keeps the last that many. The trim is ``history[-duplicate_window:]``. At 0 that slice is the whole
list, because ``-0`` is ``0``. ``tests/test_anomaly_detector_window_refusal.py`` only sends three identical
scores, which a window of 3 and the default of 10 flag too, and it never reads the history length. Treating
0 as either of those stays green there: the older different score is dropped, and the later run is reported
as a stuck worker. ``clear_worker`` is what drops the row. Nothing here changes ``security.py``.
"""

from __future__ import annotations

from juniper_service_core.workers import AnomalyDetector

_DEFAULT_WINDOW = 10


def _duplicate(anomalies: list[str]) -> str | None:
    for item in anomalies:
        if item.startswith("duplicate_scores:"):
            return item
    return None


def test_an_older_different_score_never_ages_out_of_a_zero_window() -> None:
    """One past the default window. A trim of 10 would have dropped the 0.10 and flagged the tail."""
    detector = AnomalyDetector(duplicate_window=0)
    scores = (0.10, *([0.50] * _DEFAULT_WINDOW))
    for index, score in enumerate(scores):
        flagged = _duplicate(detector.check_result("w", score=score, training_duration=1.0, task_id=f"t{index}"))
        assert flagged is None
    assert detector.get_worker_stats("w")["total_results"] == len(scores)


def test_clearing_the_worker_is_what_lets_a_zero_window_flag() -> None:
    """The same tail flags once the older score is gone, and the history is only the new three."""
    detector = AnomalyDetector(duplicate_window=0)
    detector.check_result("w", score=0.10, training_duration=1.0, task_id="old")
    for index in range(3):
        assert _duplicate(detector.check_result("w", score=0.50, training_duration=1.0, task_id=f"t{index}")) is None
    detector.clear_worker("w")
    last: list[str] = []
    for index in range(3):
        last = detector.check_result("w", score=0.50, training_duration=1.0, task_id=f"n{index}")
    flagged = _duplicate(last)
    assert flagged is not None and flagged.startswith("duplicate_scores: 1/3 unique")
    assert detector.get_worker_stats("w")["total_results"] == 3
