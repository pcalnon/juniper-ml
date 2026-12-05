"""Pin the engine-pin check at the release it names, and at the next minor.

``_engine_pin_note`` decides whether ``run_tests`` may offer to install a workflow's pin of
``juniper-ci-tools``. ``test_run_tests.py`` covers wide ranges (``>=0.9.0,<0.10.0``, ``>=0.10.0,<0.11.0``,
``>0.10.0``, ``~=0.10``, ``==0.10.*`` while the engine is 0.10.0). Those notes stay the same when:

- ``<=`` becomes ``<``, or the zero-pad is dropped, on a bound of ``0.10`` / ``0.10.0`` while the engine is that release;
- ``>=`` becomes ``>`` (the dict, and ``~=``'s own lower bound) on a pin that admits that release and nothing past it —
  a wider pin still samples a release just above the bound, so its note stays empty;
- ``>`` becomes ``>=`` on a pin that excludes the release it is compared with;
- a ``<=`` bound equal to 0.10.0 is treated as "no run_tests engine" while the engine is 0.10.1 — 0.10.0 has the engine;
- ``~=``'s prefix keeps the patch as well as the minor: ``~=0.9.0`` in the wide-range suite still fails if the
  prefix check is deleted, and still passes if the prefix is the whole release. ``~=0.11.0`` must admit 0.11.2,
  and ``~=0.10.0`` / ``==0.10.*`` must not, or the check offers an install that downgrades an 0.11 engine.

The strings are the ones ``_engine_pin_note`` returns. No workflow is read and nothing is installed.
"""

from __future__ import annotations

import pytest

from juniper_ci_tools import run_tests as rt


def _excludes(version: str) -> str:
    major_minor = version.rsplit(".", 1)[0]
    minor = int(major_minor.split(".")[1])
    return f"the workflow pins a range that excludes this engine ({version}): move the pin to juniper-ci-tools>={major_minor}.0,<{major_minor.split('.')[0]}.{minor + 1}.0"


def test_an_inclusive_bound_includes_the_release_it_names(monkeypatch: pytest.MonkeyPatch) -> None:
    """0.10.0 is the first release with this engine, so a pin that names it may be installed."""
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.0")
    for requirement in (
        "juniper-ci-tools<=0.10.0",
        "juniper-ci-tools<=0.10",
        "juniper-ci-tools>=0.10.0,<=0.10.0",
        "juniper-ci-tools~=0.10.0,<=0.10.0",
        "juniper-ci-tools==0.10.0",
    ):
        assert rt._engine_pin_note(requirement) == "", requirement
        assert rt._withheld(requirement) is None

    # Strictly above 0.10.0 and at most 0.10.0 admits no release. ``>`` becoming ``>=`` would accept it.
    refused = _excludes("0.10.0")
    requirement = "juniper-ci-tools>0.10.0,<=0.10.0"
    assert rt._engine_pin_note(requirement) == refused
    assert rt._withheld(requirement) == ("pinned", refused)


def test_a_bound_at_the_first_engine_release_still_has_an_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """``<=0.10.0`` excludes 0.10.1 and still admits 0.10.0, which has run_tests.

    ``<0.10.0`` admits nothing that has it. Treating the inclusive bound as engine-less tells the
    operator that no release of the engine satisfies a pin that 0.10.0 satisfies.
    """
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.10.1")
    excludes = _excludes("0.10.1")
    for requirement in ("juniper-ci-tools<=0.10.0", "juniper-ci-tools<=0.10"):
        assert rt._engine_pin_note(requirement) == excludes, requirement
        assert rt._withheld(requirement) == ("pinned", excludes)

    no_engine = "the workflow pins a range with no run_tests engine (this engine is 0.10.1): move the pin to juniper-ci-tools>=0.10.0,<0.11.0"
    assert rt._engine_pin_note("juniper-ci-tools<0.10.0") == no_engine
    assert rt._engine_pin_note("juniper-ci-tools<0.10") == no_engine


def test_a_compatible_release_stops_at_the_next_minor(monkeypatch: pytest.MonkeyPatch) -> None:
    """``~=0.10.0`` and ``==0.10.*`` do not admit 0.11.2, so the check must not offer them.

    Offering either would let pip install 0.10.x over an 0.11 engine. The same forms on 0.11 do admit it.
    """
    monkeypatch.setattr(rt, "ENGINE_VERSION", "0.11.2")
    excludes = _excludes("0.11.2")
    for requirement in ("juniper-ci-tools~=0.10.0", "juniper-ci-tools==0.10.*"):
        assert rt._engine_pin_note(requirement) == excludes, requirement
        assert rt._withheld(requirement) == ("pinned", excludes)
    for requirement in ("juniper-ci-tools~=0.11.0", "juniper-ci-tools==0.11.*"):
        assert rt._engine_pin_note(requirement) == "", requirement
        assert rt._withheld(requirement) is None
