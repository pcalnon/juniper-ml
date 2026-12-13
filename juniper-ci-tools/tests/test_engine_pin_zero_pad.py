"""A release is the same version once its missing zeros are written out, on either side of a compare.

PEP 440 says ``==0.10`` matches ``0.10.0``, ``!=0.10`` excludes only 0.10.0, ``>0.10`` does not
include 0.10.0, and ``<0.10.0.0`` excludes 0.10.0 while ``>=0.10.0.0`` admits it.
``_clause_admits`` and ``_has_no_engine`` pad the shorter side with zeros before they compare. The
rest of this directory (``test_run_tests.py`` and ``test_engine_pin_operator_bounds.py`` among it)
fails when ``_padded`` adds no zeros or cuts both sides to the shorter one, when ``_clause_admits``
compares ``==`` or ``<=`` as written, and when ``_has_no_engine``'s ``<=`` arm does. It stays green
when only one of the others compares the tuples as written, and each fails a test here:

- ``!=``: ``!=0.10`` is then offered while this engine is 0.10.0, so pip may replace this release;
- ``>``: ``>0.10,<=0.10.0`` then admits 0.10.0 and is offered;
- ``<``: ``<0.10.0.0`` then admits 0.10.0 and is offered;
- ``>=``: ``>=0.10.0.0,<=0.10.0`` is then called a range that excludes this engine;
- ``_has_no_engine``'s ``==`` arm: ``==0.10`` while the engine is 0.10.1 is then called a range with
  no run_tests engine, though 0.10.0 is an older release that has run_tests;
- ``_has_no_engine``'s ``<`` arm: ``<0.10.0.0`` is then called a range that excludes this engine,
  though no release it admits has run_tests.

The strings are the ones ``_engine_pin_note`` returns. No workflow is read and nothing is installed.
"""

from __future__ import annotations

import pytest

from juniper_ci_tools import run_tests as rt


def _excludes(version: str) -> str:
    return f"the workflow pins a range that excludes this engine ({version}): move the pin to juniper-ci-tools>=0.10.0,<0.11.0"


def _either(version: str) -> str:
    return f"the workflow pins a range that excludes this engine ({version}) and admits older and newer releases, so pip may install an older one: install a newer release it admits"


def test_a_short_exact_pin_is_that_release(monkeypatch: pytest.MonkeyPatch) -> None:
    """``==0.10`` and ``==0.10.0.0`` are ``==0.10.0``.

    While this engine is 0.10.0 the pin may be installed. While it is 0.10.1 the pin is an older
    release that has run_tests, so the note says to move it, not that no engine release satisfies it.
    """
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.0")
    for requirement in ("juniper-ci-tools==0.10", "juniper-ci-tools==0.10.0", "juniper-ci-tools==0.10.0.0"):
        assert rt._engine_pin_note(requirement) == "", requirement
        assert rt._withheld(requirement) is None

    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.1")
    excludes = _excludes("0.10.1")
    no_engine = "the workflow pins a range with no run_tests engine (this engine is 0.10.1): move the pin to juniper-ci-tools>=0.10.0,<0.11.0"
    for requirement in ("juniper-ci-tools==0.10", "juniper-ci-tools==0.10.0"):
        note = rt._engine_pin_note(requirement)
        assert note == excludes, requirement
        assert note != no_engine
        assert rt._withheld(requirement) == ("pinned", excludes)


def test_a_short_exclusion_omits_only_that_release(monkeypatch: pytest.MonkeyPatch) -> None:
    """``!=0.10`` excludes 0.10.0 and admits 0.10.1.

    It is not ``!=0.10.*``. Offering it while this engine is 0.10.0 lets pip replace this release.
    """
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.0")
    either = _either("0.10.0")
    for requirement in ("juniper-ci-tools!=0.10", "juniper-ci-tools!=0.10.0"):
        assert rt._engine_pin_note(requirement) == either, requirement
        assert rt._withheld(requirement) == ("pinned", either)

    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.1")
    assert rt._engine_pin_note("juniper-ci-tools!=0.10") == ""
    assert rt._withheld("juniper-ci-tools!=0.10") is None


def test_a_short_strict_lower_bound_excludes_the_release_it_names(monkeypatch: pytest.MonkeyPatch) -> None:
    """``>0.10`` does not include 0.10.0, so ``>0.10,<=0.10.0`` admits no release and must not be offered."""
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.0")
    excludes = _excludes("0.10.0")
    requirement = "juniper-ci-tools>0.10,<=0.10.0"
    assert rt._engine_pin_note(requirement) == excludes
    assert rt._withheld(requirement) == ("pinned", excludes)


def test_a_longer_release_in_the_pin_is_padded_too(monkeypatch: pytest.MonkeyPatch) -> None:
    """``<0.10.0.0`` excludes 0.10.0, and ``>=0.10.0.0,<=0.10.0`` admits only 0.10.0: the engine's side is padded too."""
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.0")
    no_engine = "the workflow pins a range with no run_tests engine (this engine is 0.10.0): move the pin to juniper-ci-tools>=0.10.0,<0.11.0"
    assert rt._engine_pin_note("juniper-ci-tools<0.10.0.0") == no_engine
    assert rt._withheld("juniper-ci-tools<0.10.0.0") == ("pinned", no_engine)
    assert rt._engine_pin_note("juniper-ci-tools>=0.10.0.0,<=0.10.0") == ""
    assert rt._withheld("juniper-ci-tools>=0.10.0.0,<=0.10.0") is None
