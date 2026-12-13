"""NaN does not sit outside a finite bound, and three NaN scores are still one duplicate.

``test_anomaly_detector_edges.py`` pins the strict bounds with finite scores. For every
finite value, ``score > bound`` agrees with ``not score <= bound``, and ``duration < bound``
agrees with ``not duration >= bound``. A NaN comparison is false either way, so only the
strict form stays quiet. The duplicate window prints each score with ``f"{score:.6f}"``.
``nan`` is one printed value, and ``nan != nan``, so a filter that keeps only scores equal
to themselves drops a stuck worker that emits NaN and leaves the finite suite green.
"""

from __future__ import annotations

import re

from juniper_service_core.workers import AnomalyDetector

_DUPLICATE = re.compile(r"duplicate_scores: 1/3 unique \(hash=[0-9a-f]{8}\)\Z")


def _kinds(anomalies: list[str]) -> set[str]:
    return {item.split(":", 1)[0] for item in anomalies}


def test_a_nan_is_not_outside_a_finite_bound() -> None:
    """Infinity is past the perfect bound. A NaN is not fast, perfect, or stale."""
    det = AnomalyDetector()
    nan = float("nan")

    assert det.check_result("duration", score=0.5, training_duration=nan, task_id="t") == []
    assert det.check_result("score", score=nan, training_duration=1.0, task_id="t") == []
    assert _kinds(det.check_result("inf", score=float("inf"), training_duration=1.0, task_id="t")) == {"perfect_score"}


def test_three_nan_scores_are_one_duplicate() -> None:
    """The printed form is what is compared. ``nan`` is not equal to itself."""
    assert f"{float('nan'):.6f}" == "nan"
    det = AnomalyDetector()
    last: list[str] = []
    for index in range(3):
        last = det.check_result("w", score=float("nan"), training_duration=1.0, task_id=f"t{index}")
        if index < 2:
            assert last == []
    assert _kinds(last) == {"duplicate_scores"}
    assert any(_DUPLICATE.fullmatch(item) for item in last)
    assert det.get_worker_stats("w")["total_results"] == 3

    cleared = det.check_result("w", score=0.5, training_duration=1.0, task_id="t3")
    assert cleared == []
    assert det.get_worker_stats("w")["total_results"] == 4
