"""The LR-33 kit: the precedence table every Juniper logger implementation runs against itself.

:func:`precedence_cases` returns data, not tests. Each implementation writes one
parametrized test that, for each case, applies every entry of ``settings``
through its own route for that layer (the object setter, the class setter, the
two environment variables, the two config files, the two constants), applies the
layers named in ``after_import`` only after the logger module is imported and
the logger built, then checks through the real emit path (LR-80) that the logger
behaves as ``expected``. For the default level values that means: emit an INFO
record, and it appears exactly when ``expected == "INFO"``.

The table covers each adjacent pair of LR-31's layers twice, with the two values
swapped, so an implementation that ignores either layer, or ranks the pair the
wrong way round, fails one of the two. cascor#814 is the named case ``issue-814``.
Run it against every distributed form: the source tree, the package tree and
the built wheel (LR-33, LR-73).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from juniper_logging.resolve import LAYERS


@dataclass(frozen=True)
class PrecedenceCase:
    """One row: set ``settings`` (layer to value), and ``expected_layer``'s value, ``expected``, must decide."""

    id: str
    settings: Mapping[str, str]
    expected_layer: str
    expected: str
    after_import: frozenset[str] = field(default_factory=frozenset)


def precedence_cases(values: tuple[str, str] = ("INFO", "ERROR")) -> list[PrecedenceCase]:
    """The table: two cases per adjacent pair of layers, all eight layers at once, each layer alone, and #814.

    ``values`` are the two distinct values the cases set; the defaults suit the
    level, and a test of another parameter passes two values of its own, such as
    two directories.
    """
    low, high = values
    if low == high:
        raise ValueError("precedence_cases needs two different values")
    cases: list[PrecedenceCase] = []
    for upper, lower in zip(LAYERS, LAYERS[1:], strict=False):
        for winner, loser in ((low, high), (high, low)):
            cases.append(PrecedenceCase(f"{upper}-over-{lower}-{winner}", {upper: winner, lower: loser}, upper, winner))
    everything = {layer: (high if layer == "object" else low) for layer in LAYERS}
    cases.append(PrecedenceCase("all-layers-object-wins", everything, "object", high, frozenset({"object", "class"})))
    for layer in LAYERS:
        cases.append(PrecedenceCase(f"{layer}-alone", {layer: high}, layer, high))
    # cascor#814: the level variable is set before import, the class setter runs after it, and info() must emit nothing.
    cases.append(PrecedenceCase("issue-814", {"app_env": low, "class": high}, "class", high, frozenset({"class"})))
    return cases
