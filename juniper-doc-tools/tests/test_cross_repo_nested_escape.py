"""A ``..`` after a real directory is still a cross-repo escape.

``_validate_cross_repo_structure`` refuses a sibling link when any path part
after the repo name is ``..``, before skip or warn counts the link.
``test_check_doc_links.py`` uses ``../juniper-data/../../etc/passwd``, so the
first part of what follows the repo name is already ``..``. Looking only at
that first part, treating ``..`` as a substring of a part, or running the
check only in skip mode all stay green there. The nested path below has three
``..`` substrings, under the traversal cap of five, so the depth check does
not refuse it either.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from juniper_doc_tools.check_doc_links import validate_file

_ESCAPE = "../juniper-data/docs/../../etc/passwd"
_DOTDOT_NAME = "../juniper-data/docs/foo..bar.md"
_LAUNDERED = "../juniper-data/docs/../README.md"
_DIRECT = "../juniper-data/README.md"


def _page(repo: Path, body: str) -> Path:
    page = repo / "README.md"
    page.write_text("# Title\n" + body + "\n", encoding="utf-8")
    return page


def test_a_later_dotdot_is_an_escape_and_a_dotdot_in_a_name_is_not(make_repo: Callable[..., Path]) -> None:
    """Skip mode must refuse ``docs/../../etc`` and still skip ``foo..bar.md``.

    ``remainder.parts[0] == ".."`` skips the escape (its first part is
    ``docs``). ``".." in part`` refuses the filename.
    """
    repo = make_repo("juniper-ml")
    page = _page(repo, f"[escape]({_ESCAPE})\n[name]({_DOTDOT_NAME})")

    errors, skipped = validate_file(page, repo, cross_repo_mode="skip", ecosystem_root=None)

    assert skipped == 1
    assert len(errors) == 1
    assert _ESCAPE in errors[0]
    assert "cross-repo link escapes target repository" in errors[0]
    assert "foo..bar.md" not in errors[0]


def test_warn_mode_refuses_a_later_dotdot_instead_of_counting_it(
    make_repo: Callable[..., Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Warn mode must not count the escape. A clean sibling link still warns."""
    repo = make_repo("juniper-ml")
    page = _page(repo, f"[escape]({_ESCAPE})\n[ok]({_DIRECT})")

    errors, skipped = validate_file(page, repo, cross_repo_mode="warn", ecosystem_root=None)

    captured = capsys.readouterr()
    assert skipped == 1
    assert len(errors) == 1
    assert _ESCAPE in errors[0]
    assert "WARN (cross-repo): README.md:3 -> " + _DIRECT in captured.out
    assert _ESCAPE not in captured.out


def test_check_mode_refuses_a_dotdot_that_resolves_inside_the_sibling(tmp_path: Path) -> None:
    """``docs/../README.md`` names a file that exists. Resolve must not launder it.

    Deleting the structure check, or applying it only in skip and warn, reports
    no error: the resolved path is ``juniper-data/README.md`` and it is inside
    the sibling. The direct link to that same file stays legal.
    """
    ecosystem = tmp_path / "ecosystem"
    repo = ecosystem / "juniper-ml"
    sibling = ecosystem / "juniper-data"
    repo.mkdir(parents=True)
    sibling.mkdir()
    (sibling / "README.md").write_text("# Sibling\n\n## Present\n", encoding="utf-8")
    page = _page(repo, f"[bad]({_LAUNDERED})\n[ok]({_DIRECT}#present)")

    errors, skipped = validate_file(page, repo, cross_repo_mode="check", ecosystem_root=ecosystem)

    assert skipped == 0
    assert len(errors) == 1
    assert _LAUNDERED in errors[0]
    assert "cross-repo link escapes target repository" in errors[0]
    assert _DIRECT not in errors[0]
