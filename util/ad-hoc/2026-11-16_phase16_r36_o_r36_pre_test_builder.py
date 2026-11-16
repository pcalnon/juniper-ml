# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's pre-launch pass (the fork of session 6d72d0f4 that drafts it): check the spec builder before the pass's
first build.

The pre-launch pass uses round 35's builder unmoved: ``tmp/phase16-round36/o/r36_spec_build.py`` is the copy tool's
copy of ``tmp/phase16-round35/o/r35_spec_build.py``, and no move tool has run on it. The round's own builder test
(``r36_test_builder.py``) is round 35's and reads trees that round 36 has not extracted, so it is left for the session
that moves the tools for round 36's pass. Round 35's pre-launch check, moved one round on by hand (its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_pre_test_builder.py.copied.txt``; that form still named round 34's builder,
spec and tree, which the copy tool does not move), stands in for it, with two checks:

- P1: the builder's code, its module docstring dropped, parses to the same tree as round 35's builder's (which round
  35's builder test, T1 to T6, checked before round 35's pass's first build, at 2026-11-15 12:26:13Z).
- P2, regression: run on round 35's own source spec (``tmp/phase16-round35/orch/r35_spec_src.txt``) with its six
  files as they were at ``9645cbbc``, the base its gate script restored before each build (extracted to
  ``tmp/phase16-round36/orch/tree_9645/`` by ``o/r36_fp_extract_tree.py``), it must write round 35's spec
  (``tmp/phase16-round35/orch/r35_spec.txt``) byte for byte, and every window's stop it prints must be the one round
  35's own last build printed (``tmp/phase16-round35/orch/r35_build_stdout.txt``).

The six file constants are read from round 35's ``template_mid_consts.txt``. Usage, from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round36/o/r36_pre_test_builder.py
Prints one line per check and exits 1 if either fails.
"""

import ast
import re
import subprocess  # nosec B404 - runs the round's own builder with fixed argv
import sys
from pathlib import Path

R35 = Path("tmp/phase16-round35")
R36 = Path("tmp/phase16-round36")
BUILDER = R36 / "o/r36_spec_build.py"
OLD_BUILDER = R35 / "o/r35_spec_build.py"
TREE = R36 / "orch/tree_9645"
OUT = R36 / "orch/r36_pre_test_p2_spec.txt"


def code_tree(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
        tree.body = body[1:]
    return ast.dump(tree)


def stops_of(text):
    return [ln.split("stop: ", 1)[1] for ln in text.splitlines() if "stop: " in ln]


def main():
    fails = 0
    equal = code_tree(BUILDER) == code_tree(OLD_BUILDER)
    print(f"P1 the builder's code equals round 35's (docstrings dropped): {equal}")
    fails += not equal
    consts = re.findall(r'^(\w+) = "([^"]+)"$', (R35 / "orch/template_mid_consts.txt").read_text(encoding="utf-8"), re.MULTILINE)
    missing = [p for _c, p in consts if not (TREE / p).is_file()]
    if missing:
        sys.exit(f"P2 cannot run: not extracted under {TREE}: {missing}")
    argv = [sys.executable, "-B", str(BUILDER), str(R35 / "orch/r35_spec_src.txt"), str(OUT)] + [f"{c}={TREE / p}" for c, p in consts]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv, no shell
    same = r.returncode == 0 and OUT.read_bytes() == (R35 / "orch/r35_spec.txt").read_bytes()
    got = stops_of(r.stdout)
    want = stops_of((R35 / "orch/r35_build_stdout.txt").read_text(encoding="utf-8"))
    print(f"P2 round 35's spec rebuilt from its sources on 9645cbbc's {len(consts)} files: exit {r.returncode}, byte-identical {same}")
    print(f"P2 stops: {len(got)} printed, {len(want)} in round 35's build, equal {got == want}")
    fails += (not same) + (got != want) + (not got)
    if r.returncode:
        print(r.stderr.strip()[:600])
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
