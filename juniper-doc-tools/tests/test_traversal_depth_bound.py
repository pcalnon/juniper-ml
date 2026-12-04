"""The traversal cap is five ``..`` occurrences, and it runs before cross-repo policy.

``validate_file`` refuses a destination when ``file_part.count("..") > MAX_TRAVERSAL_DEPTH``
(5), before it classifies a sibling link. ``test_check_doc_links.py`` sends six
``../`` segments at a file that is not a sibling repo (and an absolute path). Six is
still over the cap if ``>`` becomes ``>=``, so that comparison stays green there.
The same six segments do not match the cross-repo pattern, so moving the cap to
after skip mode stays green there too. A five-deep link to a real heading is legal,
and a six-deep link into ``juniper-data/`` must be refused rather than skipped.

The count is of the substring, which for a run of ``../`` segments is the segment count.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from juniper_doc_tools.check_doc_links import validate_file

_DEPTH = 5


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _ups(n: int, rest: str) -> str:
    return "../" * n + rest


def test_five_ups_to_a_real_heading_is_legal_and_six_is_not(make_repo: Callable[..., Path]) -> None:
    """A link that resolves inside the repo is still refused at six.

    ``>=`` refuses the five-deep link. Raising the cap to 6, or applying the cap
    only once the resolved path has left the repo, accepts the six-deep link:
    from six directories down it is ``README.md``.
    """
    repo = make_repo()
    _write(repo / "README.md", "# Present\n")
    five = _write(repo.joinpath(*(("nest",) * _DEPTH)) / "note.md", f"[home]({_ups(_DEPTH, 'README.md#present')})\n")
    six = _write(repo.joinpath(*(("nest",) * (_DEPTH + 1))) / "note.md", f"[home]({_ups(_DEPTH + 1, 'README.md#present')})\n")

    ok, skipped = validate_file(five, repo, cross_repo_mode="check")
    assert ok == []
    assert skipped == 0

    errors, skipped = validate_file(six, repo, cross_repo_mode="check")
    assert skipped == 0
    assert errors == [f"  {six.relative_to(repo)}:1: excessive directory traversal in link"]


def test_six_ups_into_a_sibling_is_refused_before_skip_mode(make_repo: Callable[..., Path]) -> None:
    """Skip mode must not swallow a link the cap already rejected.

    Five ``../`` plus ``juniper-data/`` is a cross-repo link and is skipped.
    Six is over the cap, so it is an error and does not increment the skip count.
    Moving the cap to after cross-repo classification, or raising it to 6, skips
    the six-deep link. ``>=`` refuses the five-deep one.
    """
    repo = make_repo("juniper-ml")
    source = _write(repo / "README.md", "\n".join(["# Title", f"[five]({_ups(_DEPTH, 'juniper-data/README.md')})", f"[six]({_ups(_DEPTH + 1, 'juniper-data/README.md')})", ""]))

    errors, skipped = validate_file(source, repo, cross_repo_mode="skip", ecosystem_root=None)

    assert skipped == 1
    assert errors == ["  README.md:3: excessive directory traversal in link"]
