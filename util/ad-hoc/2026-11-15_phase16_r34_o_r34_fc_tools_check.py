# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_tools_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: (1) replay the move tool's 35 moves on its pre-move copies (``orch/pre_move/``) in
memory and compare each result with the tool as it stands in ``o/`` (or, for the two edited after the move, with its
kept moved form in ``orch/pre_hand/``), and with the first run's copies in ``orch/move_run1/``; (2) compare each of lane
``o``'s 91 archived ``.py`` files below its archiver header with its ``o/`` source, naming every one that differs; (3)
compare the two hand-archived gate scripts' bodies with their sources. Reads only; writes nothing. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_tools_check.py
"""

import importlib.util
from pathlib import Path

R = Path("tmp/phase16-round34")
O = R / "o"
ORCH = R / "orch"
AD = Path("util/ad-hoc")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    mv = load(O / "r34_move_tools.py", "mv")
    texts = {}
    for name, _o, _n in mv.MOVES:
        texts.setdefault(name, (ORCH / "pre_move" / name).read_text(encoding="utf-8"))
    for name, old, new in mv.MOVES:
        assert texts[name].count(old) == 1, (name, old[:60])
        texts[name] = texts[name].replace(old, new, 1)
    moved_forms = {"r34_fill_facts.py": ORCH / "pre_hand/r34_fill_facts.py.moved.txt", "r34_build_pass.py": ORCH / "pre_hand/r34_build_pass.py.moved.txt"}
    for name, text in sorted(texts.items()):
        target = moved_forms.get(name, O / name)
        run1 = ORCH / "move_run1" / name
        print(f"move replay {name}: equals {target}: {text == target.read_text(encoding='utf-8')}; equals run 1's copy: {text == run1.read_text(encoding='utf-8')}")
    # (2) the archived scripts
    diffs = []
    n = 0
    for arch in sorted(AD.glob("2026-11-15_phase16_r34_o_*.py")):
        n += 1
        src = O / arch.name.replace("2026-11-15_phase16_r34_o_", "")
        a = arch.read_text(encoding="utf-8").split("\n")
        s = src.read_text(encoding="utf-8").split("\n")
        # the archiver keeps a shebang first, then its three header lines
        body = a[4:] if a[0].startswith("#!") else a[3:]
        if s and s[0].startswith("#!"):
            s = s[1:]
        if body != s:
            extra = [ln for ln in body if ln.startswith("# Edited ")]
            diffs.append((arch.name, len(body), len(s), bool(extra)))
    print(f"archived .py: {n}; differing below the header: {len(diffs)}")
    for d in diffs:
        print("  differs:", d)
    # (3) the hand-archived gate scripts
    for name in ("r34_rebuild_and_gate.bash", "r34_pre_rebuild_and_gate.bash"):
        arch = (AD / f"2026-11-15_phase16_r34_o_{name}").read_text(encoding="utf-8").split("\n")
        src = (O / name).read_text(encoding="utf-8").split("\n")
        print(f"{name}: shebang kept {arch[0] == src[0]}; body equal {arch[4:] == src[1:]}; header lines {arch[1:4] != src[1:4]}")


if __name__ == "__main__":
    main()
