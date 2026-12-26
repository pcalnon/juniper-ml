"""The precedence resolver: LR-31's eight layers, read each time a value is used (LR-30 to LR-32, LR-34).

Every logging parameter (level, mode, format, directory, ...) is decided by the
first of these layers that holds a value, highest first:

1. ``object``: the object's own setting (a setter or an explicit constructor argument)
2. ``class``: the class setting (a class setter or an explicit class parameter)
3. ``app_env``: ``JUNIPER_<APP>_LOG_<PARAM>``, or a legacy name for it (LR-34)
4. ``project_env``: ``JUNIPER_LOG_<PARAM>``
5. ``app_config``: the application's configuration file
6. ``project_config``: the project-wide configuration file
7. ``app_constant``: the application's constant
8. ``project_constant``: the project's constant

:func:`resolve` reads the environment when it is called, never at import, so a
caller that calls it each time it needs the value cannot let an import-time read
outrank a later setter (LR-32; cascor#814's failure). The package reads no files:
the caller parses its configuration files and passes each file's logging
mapping, keyed by the parameter in lower case (``{"level": "INFO"}``).

``None`` means a layer is unset, and so does an empty environment variable: a
compose file that passes ``${UNSET_HOST_VAR}`` hands the process an empty string,
which falls through to the next layer instead of failing as an unknown value. An
empty canonical name still shadows its legacy name, as in juniper-config-tools.
"""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from juniper_config_tools import env_with_legacy_alias

LAYERS: tuple[str, ...] = ("object", "class", "app_env", "project_env", "app_config", "project_config", "app_constant", "project_constant")
"""LR-31's layers, highest first."""

_NAME = re.compile(r"[A-Z][A-Z0-9_]*")


@dataclass(frozen=True)
class Resolution:
    """The value a parameter resolved to, the layer that decided it, and where that layer found it.

    ``source`` names what a person would change: an environment variable's name,
    or ``"<layer> setting"`` for the others. ``layer`` is ``None`` and ``value``
    is ``None`` when no layer holds a value.
    """

    value: Any
    layer: str | None
    source: str | None


def _part(name: str, what: str) -> str:
    part = name.strip().upper().replace("-", "_")
    if not _NAME.fullmatch(part):
        raise ValueError(f"{what} {name!r} must be letters, digits, '-' or '_', starting with a letter")
    return part


def env_names(app: str, param: str) -> tuple[str, str]:
    """The application and project variable names for ``param``: ``("JUNIPER_CASCOR_LOG_LEVEL", "JUNIPER_LOG_LEVEL")``.

    ``app`` and ``param`` are upper-cased and ``-`` becomes ``_``, so
    ``env_names("cascor-worker", "level")`` gives ``JUNIPER_CASCOR_WORKER_LOG_LEVEL``.
    """
    app_part, param_part = _part(app, "app"), _part(param, "param")
    return f"JUNIPER_{app_part}_LOG_{param_part}", f"JUNIPER_LOG_{param_part}"


def _app_env(name: str, legacy: Iterable[str]) -> tuple[str | None, str]:
    value = os.environ.get(name)
    if value is not None:
        return value or None, name
    for old in legacy:
        # The legacy read goes through juniper-config-tools so it warns the one way the ecosystem does (LR-34).
        value = env_with_legacy_alias(name, old)
        if value:
            return value, old
    return None, name


def resolve(
    param: str,
    *,
    app: str,
    object_value: Any = None,
    class_value: Any = None,
    app_config: Mapping[str, Any] | None = None,
    project_config: Mapping[str, Any] | None = None,
    app_constant: Any = None,
    project_constant: Any = None,
    legacy_env: Iterable[str] = (),
    parse: Callable[[Any], Any] | None = None,
) -> Resolution:
    """Resolve ``param`` for ``app`` through LR-31's eight layers, reading the environment now.

    ``legacy_env`` lists older names for ``JUNIPER_<APP>_LOG_<PARAM>``, such as
    ``("CASCOR_LOG_LEVEL",)``; one is used only when the canonical name is unset,
    and using it emits a ``DeprecationWarning``. ``parse`` converts the winning
    value (``juniper_logging.level_number`` for a level); a ``ValueError`` it
    raises is re-raised naming the source, so a bad value says where to fix it.
    """
    key = _part(param, "param").lower()
    app_name, project_name = env_names(app, param)
    app_env_value, app_env_source = _app_env(app_name, legacy_env)
    project_env_value = os.environ.get(project_name) or None
    candidates = (
        ("object", object_value, "object setting"),
        ("class", class_value, "class setting"),
        ("app_env", app_env_value, app_env_source),
        ("project_env", project_env_value, project_name),
        ("app_config", None if app_config is None else app_config.get(key), f"application config '{key}'"),
        ("project_config", None if project_config is None else project_config.get(key), f"project config '{key}'"),
        ("app_constant", app_constant, "application constant"),
        ("project_constant", project_constant, "project constant"),
    )
    for layer, value, source in candidates:
        if value is not None:
            if parse is not None:
                try:
                    value = parse(value)
                except ValueError as exc:
                    raise ValueError(f"{source}: {exc}") from exc
            return Resolution(value, layer, source)
    return Resolution(None, None, None)
