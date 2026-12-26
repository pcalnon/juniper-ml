"""The resolver (LR-30 to LR-32, LR-34) and the LR-33 kit, run through a stdlib logger's real emit path."""

from __future__ import annotations

import io
import logging
import warnings
from typing import Any

import pytest

from juniper_logging import level_number
from juniper_logging.resolve import LAYERS, Resolution, env_names, resolve
from juniper_logging.testing import PrecedenceCase, precedence_cases

APP_ENV, PROJECT_ENV = "JUNIPER_DEMO_LOG_LEVEL", "JUNIPER_LOG_LEVEL"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (APP_ENV, PROJECT_ENV, "DEMO_LOG_LEVEL", "DEMO_OLD_LEVEL"):
        monkeypatch.delenv(name, raising=False)


class _DemoLogger:
    """A minimal implementation of LR-31: it resolves its level on every emit, as LR-32 asks."""

    class_level: str | None = None
    app_config: dict[str, Any] = {}
    project_config: dict[str, Any] = {}
    app_constant: str | None = None
    project_constant: str | None = None

    def __init__(self, level: str | None = None) -> None:
        self.level = level
        self.stream = io.StringIO()
        self._logger = logging.getLogger(f"juniper_logging.test.resolve.{id(self)}")
        handler = logging.StreamHandler(self.stream)
        handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        self._logger.handlers[:] = [handler]
        self._logger.propagate = False

    def info(self, message: str) -> None:
        cls = type(self)
        resolved = resolve("level", app="demo", object_value=self.level, class_value=cls.class_level, app_config=cls.app_config, project_config=cls.project_config, app_constant=cls.app_constant, project_constant=cls.project_constant, parse=level_number)
        self._logger.setLevel(resolved.value)
        self._logger.info(message)


def _apply(case: PrecedenceCase, layers: set[str], logger_cls: type[_DemoLogger], monkeypatch: pytest.MonkeyPatch) -> None:
    routes = {
        "class": lambda v: monkeypatch.setattr(logger_cls, "class_level", v),
        "app_env": lambda v: monkeypatch.setenv(APP_ENV, v),
        "project_env": lambda v: monkeypatch.setenv(PROJECT_ENV, v),
        "app_config": lambda v: monkeypatch.setattr(logger_cls, "app_config", {"level": v}),
        "project_config": lambda v: monkeypatch.setattr(logger_cls, "project_config", {"level": v}),
        "app_constant": lambda v: monkeypatch.setattr(logger_cls, "app_constant", v),
        "project_constant": lambda v: monkeypatch.setattr(logger_cls, "project_constant", v),
    }
    for layer in layers - {"object"}:
        routes[layer](case.settings[layer])


@pytest.mark.parametrize("case", precedence_cases(), ids=lambda c: c.id)
def test_the_kit_through_a_real_emit_path(case: PrecedenceCase, monkeypatch: pytest.MonkeyPatch) -> None:
    logger_cls = type("Demo", (_DemoLogger,), {})
    _apply(case, set(case.settings) - case.after_import, logger_cls, monkeypatch)
    logger = logger_cls(case.settings["object"] if "object" in case.settings and "object" not in case.after_import else None)
    _apply(case, set(case.settings) & case.after_import, logger_cls, monkeypatch)
    if "object" in case.after_import:
        logger.level = case.settings["object"]
    logger.info("probe")
    assert (logger.stream.getvalue() == "INFO probe\n") == (case.expected == "INFO")


def _first_wins(order: tuple[str, ...], settings: dict[str, str]) -> str | None:
    return next((settings[layer] for layer in order if layer in settings), None)


@pytest.mark.parametrize("index", range(len(LAYERS) - 1))
def test_the_kit_catches_any_adjacent_pair_ranked_the_wrong_way(index: int) -> None:
    order = list(LAYERS)
    order[index], order[index + 1] = order[index + 1], order[index]
    wrong = [c.id for c in precedence_cases() if _first_wins(tuple(order), dict(c.settings)) != c.expected]
    assert wrong, f"swapping {LAYERS[index]} and {LAYERS[index + 1]} passes every case"


@pytest.mark.parametrize("ignored", LAYERS)
def test_the_kit_catches_a_layer_that_is_never_read(ignored: str) -> None:
    order = tuple(layer for layer in LAYERS if layer != ignored)
    assert any(_first_wins(order, dict(c.settings)) != c.expected for c in precedence_cases())


def test_the_kit_names_issue_814_and_rejects_equal_values() -> None:
    (case,) = [c for c in precedence_cases() if c.id == "issue-814"]
    assert dict(case.settings) == {"app_env": "INFO", "class": "ERROR"} and case.after_import == {"class"} and case.expected == "ERROR"
    assert {c.expected for c in precedence_cases(("/a", "/b"))} == {"/a", "/b"}
    with pytest.raises(ValueError):
        precedence_cases(("INFO", "INFO"))


def test_the_environment_is_read_when_resolve_is_called_not_before(monkeypatch: pytest.MonkeyPatch) -> None:
    assert resolve("level", app="demo", project_constant="INFO") == Resolution("INFO", "project_constant", "project constant")
    monkeypatch.setenv(PROJECT_ENV, "DEBUG")
    assert resolve("level", app="demo", project_constant="INFO") == Resolution("DEBUG", "project_env", PROJECT_ENV)
    monkeypatch.setenv(APP_ENV, "WARNING")
    assert resolve("level", app="demo", project_constant="INFO").source == APP_ENV


def test_an_empty_variable_is_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(APP_ENV, "")
    monkeypatch.setenv(PROJECT_ENV, "")
    assert resolve("level", app="demo", app_config={"level": "DEBUG"}).layer == "app_config"


def test_a_legacy_name_is_used_with_a_deprecation_warning_only_when_the_canonical_name_is_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEMO_LOG_LEVEL", "ERROR")
    monkeypatch.setenv(PROJECT_ENV, "DEBUG")
    with pytest.warns(DeprecationWarning, match=f"DEMO_LOG_LEVEL is deprecated; use {APP_ENV} instead"):
        assert resolve("level", app="demo", legacy_env=("DEMO_OLD_LEVEL", "DEMO_LOG_LEVEL")) == Resolution("ERROR", "app_env", "DEMO_LOG_LEVEL")
    monkeypatch.setenv(APP_ENV, "WARNING")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert resolve("level", app="demo", legacy_env=("DEMO_LOG_LEVEL",)).value == "WARNING"
    # An empty canonical name shadows its legacy name (juniper-config-tools' rule) and falls through to the project layer.
    monkeypatch.setenv(APP_ENV, "")
    assert resolve("level", app="demo", legacy_env=("DEMO_LOG_LEVEL",)) == Resolution("DEBUG", "project_env", PROJECT_ENV)


def test_parse_errors_name_the_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(APP_ENV, "WARN")
    with pytest.raises(ValueError, match=f"^{APP_ENV}: "):
        resolve("level", app="demo", parse=level_number)
    assert resolve("level", app="demo", object_value="verbose", parse=level_number) == Resolution(5, "object", "object setting")


def test_names_and_config_keys() -> None:
    assert env_names("cascor-worker", "level") == ("JUNIPER_CASCOR_WORKER_LOG_LEVEL", "JUNIPER_LOG_LEVEL")
    assert resolve("LEVEL", app="demo", project_config={"level": "DEBUG", "LEVEL": "ERROR"}).value == "DEBUG"
    assert resolve("level", app="demo") == Resolution(None, None, None)
    for bad in ("", "1abc", "a b"):
        with pytest.raises(ValueError):
            env_names(bad, "level")
