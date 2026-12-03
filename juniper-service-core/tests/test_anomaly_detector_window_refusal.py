"""Regression pins: ``AnomalyDetector`` refuses a ``duplicate_window`` that could never flag.

The Cursor flood-4 disposition record (juniper-ml
``notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md``, section 8, ruling 52, "Refuse window 1
or 2"): the duplicate-score check fires only when the worker's history holds at least three scores and they are all
equal to six decimals, and the history is trimmed to the last ``duplicate_window`` records after each append. With a
window of 1 or 2 it never holds three, so the check could never fire, and the constructor accepted such a window
silently. It now raises ``ValueError``. A window of 0 (no trimming: every result recorded for the worker is compared)
and one of 3 or more behave as before, and so does a negative window, which the ruling does not cover. Against the
previous ``security.py`` the two refusal cases fail and the other seven pass: the controls, and the two cases of
``test_before_the_refusal_such_a_window_never_flagged``, which pin why the refusal exists.
"""

from __future__ import annotations

import pytest

from juniper_service_core.workers import AnomalyDetector


def _flags_after_three_identical(detector: AnomalyDetector) -> bool:
    found = []
    for n in range(3):
        found = detector.check_result("w1", score=0.5, training_duration=1.0, task_id=f"t{n}")
    return any(a.startswith("duplicate_scores:") for a in found)


@pytest.mark.parametrize("window", [1, 2])
def test_a_window_that_could_never_flag_is_refused(window: int) -> None:
    with pytest.raises(ValueError, match=rf"duplicate_window={window} could never flag duplicate scores"):
        AnomalyDetector(duplicate_window=window)


@pytest.mark.parametrize("window", [1, 2])
def test_before_the_refusal_such_a_window_never_flagged(window: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """Why the refusal exists: built past the guard, a window of 1 or 2 never reports duplicate scores."""
    detector = AnomalyDetector()
    monkeypatch.setattr(detector, "_duplicate_window", window)
    assert not _flags_after_three_identical(detector)
    assert detector.get_worker_stats("w1")["total_results"] == window


@pytest.mark.parametrize("window", [0, 3, 10])
def test_control_windows_of_0_and_3_or_more_still_flag(window: int) -> None:
    assert _flags_after_three_identical(AnomalyDetector(duplicate_window=window))


def test_control_the_default_window_is_accepted() -> None:
    assert _flags_after_three_identical(AnomalyDetector())


def test_control_a_negative_window_is_still_accepted_and_never_flags() -> None:
    """Outside the ruling, unchanged: a negative window is accepted, and the trim empties the history after every result."""
    detector = AnomalyDetector(duplicate_window=-1)
    assert not _flags_after_three_identical(detector)
    assert detector.get_worker_stats("w1")["total_results"] == 0
