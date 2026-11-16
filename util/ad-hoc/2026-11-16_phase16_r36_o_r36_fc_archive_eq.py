# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_archive_eq.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): (1) for each archived lane-o script
``util/ad-hoc/2026-11-16_phase16_r36_o_r36_*.py``, compare its body below the archiver's header lines with its source
``tmp/phase16-round36/o/r36_*.py``: EQUAL, or FIXED when it differs but its pre-fix copy in
``tmp/phase16-round36/orch/pre_codeql_o/`` equals the source below the header (the difference then the CodeQL fix's),
or DIFFER; the hand-fixed file's fourth header line is reported. (2) the two archived gate scripts against their
sources (shebang kept, three header lines, body below), and the archived tail script against
``tmp/phase16-round35/orch/r35_tail_transcript.py``. (3) every edit ``o/r36_repoint_paths.py`` applied: per tool in
``orch/pre_repoint/``, each changed line, the one path it replaced and its new path, and whether that new path exists
and the line is otherwise unchanged. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_archive_eq.py
"""

import re
from pathlib import Path

AD = Path("util/ad-hoc")
O = Path("tmp/phase16-round36/o")
PRE = Path("tmp/phase16-round36/orch/pre_codeql_o")
KEEP = Path("tmp/phase16-round36/orch/pre_repoint")
PREFIX = "2026-11-16_phase16_r36_o_"


def body(lines):
    n = 3
    while n < len(lines) and lines[n].startswith("# Edited ") and "by hand" in lines[n]:
        n += 1
    return n, lines[n:]


def main():
    counts = {}
    for arch in sorted(AD.glob(PREFIX + "r36_*.py")):
        src = O / arch.name[len(PREFIX):]
        alines = arch.read_text(encoding="utf-8").split("\n")
        n, abody = body(alines)
        sbody = src.read_text(encoding="utf-8").split("\n") if src.exists() else None
        if sbody is None:
            state = "NO SOURCE"
        elif abody == sbody:
            state = "EQUAL"
        else:
            pre = PRE / arch.name
            pbody = pre.read_text(encoding="utf-8").split("\n")[3:] if pre.exists() else None
            state = "FIXED" if pbody == sbody else "DIFFER"
        counts[state] = counts.get(state, 0) + 1
        if state != "EQUAL" or n != 3:
            print(f"{state:9} {arch.name}  header lines {n}" + (f"; extra header: {alines[3][:110]}" if n > 3 else ""))
    print("lane o: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for name in ("r36_rebuild_and_gate.bash", "r36_pre_rebuild_and_gate.bash"):
        a = (AD / (PREFIX + name)).read_text(encoding="utf-8").split("\n")
        s = (O / name).read_text(encoding="utf-8").split("\n")
        print(f"gate {name}: shebang kept {a[0] == s[0]}; body equal {a[4:] == s[1:]}; header 1 starts {a[1][:40]!r}")
    a = (AD / "2026-11-16_phase16_r35_o_r35_tail_transcript.py").read_text(encoding="utf-8").split("\n")
    s = Path("tmp/phase16-round35/orch/r35_tail_transcript.py").read_text(encoding="utf-8").split("\n")
    print(f"tail script: body equal {a[3:] == s}; header lengths {[len(x) for x in a[:3]]}; line 3 {a[2][:120]!r}")
    path_re = re.compile(r"tmp/phase16-round\d+/[A-Za-z0-9_./-]+")
    total = 0
    for keep in sorted(KEEP.glob("*.txt")):
        tool = O / keep.name[:-4]
        old = keep.read_text(encoding="utf-8").split("\n")
        new = tool.read_text(encoding="utf-8").split("\n")
        if len(old) != len(new):
            print(f"REPOINT {tool.name}: line count changed {len(old)} -> {len(new)}")
            continue
        for i, (a, b) in enumerate(zip(old, new), 1):
            if a == b:
                continue
            olds = [m.group(0).rstrip(".,;:)`'\"") for m in path_re.finditer(a)]
            news = [m.group(0).rstrip(".,;:)`'\"") for m in path_re.finditer(b)]
            pairs = [(x, y) for x, y in zip(olds, news) if x != y]
            ok = len(olds) == len(news) and all(Path(y.rstrip("/")).exists() for _x, y in pairs)
            back = b
            for x, y in pairs:
                back = back.replace(y, x)
            total += len(pairs)
            print(f"REPOINT {tool.name}:{i}  {len(pairs)} path(s); new exist {ok}; only paths changed {back == a}")
            for x, y in pairs:
                print(f"        {x}  ->  {y}")
    print(f"repoint: {total} paths in {len(list(KEEP.glob('*.txt')))} tools")


if __name__ == "__main__":
    main()
