"""``expand`` substitutes a workflow value only when it is one plain word.

The engine suite expands a digit string and refuses a pin that contains ``<`` or ``>``.
It never expands a value whose characters are the rest of the plain-word class, so
dropping ``=`` (or ``.``, ``/``, ``-``) from that class still leaves ``pip install $PKG``
as a shell variable. A glob stays literal unquoted, where bash would expand it, and is
substituted inside double quotes, where bash reads it literally. An empty value is set
and expands; a value only CI knows (``None``) does not. ``$FLOORx`` is a different name
from ``FLOOR``; ``${FLOOR}x`` is that value plus ``x``.
"""

from __future__ import annotations

from juniper_ci_tools import run_tests as rt

# Every character the plain-word class names, once. Digits and letters already expand
# in the engine suite; the punctuation in this string does not.
_WORD = "Ab9._,:/@%+=-"


def test_an_unquoted_plain_word_expands_and_a_glob_does_not() -> None:
    env = {"PKG": _WORD, "GLOB": "pkg*", "EMPTY": "", "UNKNOWN": None, "FLOOR": "80"}

    for line in ("pip install $PKG", "pip install ${PKG}", "pip install ${{ env.PKG }}"):
        expanded = rt.expand(line, env)
        assert expanded == f"pip install {_WORD}", line
        assert rt.split_command(expanded, "t") == ["pip", "install", _WORD]
        assert rt.shell_need(rt.split_command(expanded, "t")) is None

    assert rt.expand("pip install $GLOB", env) == "pip install $GLOB"
    assert rt.expand("pip install ${GLOB}", env) == "pip install ${GLOB}"
    assert rt.expand('pip install "$GLOB"', env) == 'pip install "pkg*"'
    assert rt.split_command(rt.expand('pip install "$GLOB"', env), "t") == ["pip", "install", "pkg*"]

    assert rt.expand("x $EMPTY y", env) == "x  y"
    assert rt.expand("x ${EMPTY} y", env) == "x  y"
    assert rt.expand("x $UNKNOWN y", env) == "x $UNKNOWN y"
    assert rt.expand("x $FLOORx", env) == "x $FLOORx"
    assert rt.expand("x ${FLOOR}x", env) == "x 80x"
