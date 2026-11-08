# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'recon_copy_move.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Reconstruct round 29's copied tools: round 28's o/ tools through r29_copy_tools.py's two pairs, then the archived
r29_move_tools.py's MOVES (its first form, from pre_codeql_o/, header dropped), and diff each against round 29's o/ as
it stands, and against lane o's pre-fix archive copies (header dropped). Prints, per file, whether the reconstruction
equals the final source, and the unified diff where it does not. Writes nothing outside its out dir.

Usage (from the juniper-ml worktree root):
    python3 -I tmp/phase16-round30/lane16PR30A/recon_copy_move.py <out dir>
"""

import ast
import difflib
import sys
from pathlib import Path

R28 = Path("tmp/phase16-round28/o")
R29 = Path("tmp/phase16-round29/o")
PRE = Path("tmp/phase16-round29/orch/pre_codeql_o")
PAIRS = (("phase16-round28", "phase16-round29"), ("r28_", "r29_"))


def ev(node):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return ev(node.left) + ev(node.right)
    if isinstance(node, (ast.List, ast.Tuple)):
        vals = [ev(e) for e in node.elts]
        return vals if isinstance(node, ast.List) else tuple(vals)
    return ast.literal_eval(node)


def moves_of(path):
    src = path.read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MOVES":
            return ev(node.value)
    raise SystemExit("no MOVES")


def strip_header(text, bash=False):
    lines = text.splitlines(keepends=True)
    if bash:
        return lines[0] + "".join(lines[4:])
    return "".join(lines[3:])


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    first_move = strip_header((PRE / "2026-11-07_phase16_r29_o_r29_move_tools.py").read_text(encoding="utf-8"))
    (out / "move_tools_first.py").write_text(first_move, encoding="utf-8")
    moves = moves_of(out / "move_tools_first.py")
    final_moves = moves_of(R29 / "r29_move_tools.py")
    print("moves:", len(moves), "final form's moves equal first form's:", moves == final_moves)
    recon = {}
    for src in sorted(R28.iterdir()):
        if not (src.name.startswith("r28_") and src.suffix in (".py", ".bash") and src.name != "r28_copy_tools.py"):
            continue
        text = src.read_text(encoding="utf-8")
        for old, new in PAIRS:
            text = text.replace(old, new)
        recon["r29_" + src.name[len("r28_"):]] = text
    print("copied:", len(recon))
    for k, (name, old, new) in enumerate(moves):
        n = recon[name].count(old)
        if n != 1:
            print(f"move {k} ({name}) matches {n} times in the reconstruction")
            continue
        recon[name] = recon[name].replace(old, new, 1)
    same = []
    for name, text in sorted(recon.items()):
        final = (R29 / name).read_text(encoding="utf-8")
        if final == text:
            same.append(name)
            continue
        diff = list(difflib.unified_diff(text.splitlines(keepends=True), final.splitlines(keepends=True), f"recon/{name}", f"final/{name}", n=0))
        (out / f"{name}.diff").write_text("".join(diff), encoding="utf-8")
        plus = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
        minus = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
        print(f"DIFFERS {name}: -{minus} +{plus} lines (diff in {out / (name + '.diff')})")
    print("identical to final source:", len(same))
    print("  " + " ".join(same))


if __name__ == "__main__":
    main()
