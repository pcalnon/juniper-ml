#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_test_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 02: mutation controls for round 24's builder test (T3 and T5).

Run from the lane's tbuild/ root (which holds the round-22, round-23 and round-24 builders at the test's paths):
    python3 ../p02_test_controls.py
T5: compare code_tree() of mutated copies of round 24's builder against round 23's:
  - a code change (0.8 -> 0.7 in the window-end rule) must compare unequal;
  - a comment and docstring change only must compare equal;
  - a module docstring removed (code the same) shows what body[1:] does then;
  - a function docstring added (code the same) shows what ast.dump does then.
T3: run the test's own T3 control logic on a round-22 builder whose grow() raises SystemExit, to see whether the
    test's control assertion (fails += ok) still counts that as round 22 "failing" T3.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(".")
test_path = ROOT / "tmp/phase16-round24/o/r24_test_builder.py"
spec = importlib.util.spec_from_file_location("t24", test_path)
t24 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t24)

b24 = (ROOT / "tmp/phase16-round24/o/r24_spec_build.py").read_text(encoding="utf-8")
b23p = ROOT / "tmp/phase16-round23/o/r23_spec_build.py"
mut = Path("../mut")
mut.mkdir(exist_ok=True)


def write(name, text):
    p = mut / name
    p.write_text(text, encoding="utf-8")
    return p


base = t24.code_tree(b23p)
cases = {
    "as_is": b24,
    "code_change_0.8_to_0.7": b24.replace("len(out[-1]) >= 0.8 * width", "len(out[-1]) >= 0.7 * width", 1),
    "comment_and_docstring_only": b24.replace("Build round 24's spec", "Build ROUND 24's spec", 1).replace("def opens(body, rest):", "# an extra comment\ndef opens(body, rest):", 1),
    "module_docstring_removed": b24[: b24.index('"""Build round 24')] + b24[b24.index('"""\n\nimport re') + 4 :],
    "function_docstring_added": b24.replace("def prefix(tok):\n", 'def prefix(tok):\n    """The prefix."""\n', 1),
}
for name, text in cases.items():
    if name != "as_is" and text == b24:
        print(f"T5 control {name}: MUTATION DID NOT APPLY")
        continue
    p = write(f"b24_{name}.py", text)
    print(f"T5 control {name}: code_tree equal to round 23's: {t24.code_tree(p) == base}")

# T3 control: a round-22 builder that raises inside grow().
b22 = (ROOT / "tmp/phase16-round22/o/r22_spec_build.py").read_text(encoding="utf-8")
marker = "def grow(lines, a, b, first, rest, width, pairs, limit"
i = b22.index(marker)
j = b22.index("\n", i)
raising = b22[: j + 1] + '    raise SystemExit("deliberate control: grow raises")\n' + b22[j + 1 :]
p22 = write("b22_raises.py", raising)
old = t24.load(p22, "b22_raises")
syn = ["  a short line", "  >=0.6.0 floors it", "  more text after the opener"]
old.STOPS.clear()
end, _out, _p = t24.quiet_grow(old, syn, 1, 1, "  ", "  ", 60, [], len(syn))
stop = old.STOPS[-1] if old.STOPS else "(raised)"
ok = end == 1 and stop == "paragraph end"
print(f"T3 control with a raising round-22 builder: grew to {end}, stop {stop!r}; test adds {int(ok)} failure(s) for it")
one = ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"]
old.STOPS.clear()
_end, out, _p = t24.quiet_grow(old, one, 1, 1, "  ", "  ", 30, [], len(one))
bad = bool([ln for ln in out[1:] if ln[2:].startswith(">")])
print(f"T4 control with a raising round-22 builder: out {out!r}; test adds {int(not bad)} failure(s) for it")
sys.exit(0)
