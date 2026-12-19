#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_rebuild_r14.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p13: rebuild each of round 14's 33 archived files (216b4985's
util/ad-hoc/2026-10-28_phase16_r14_{a,b,o}_*.py, read from ext216/) from its source under the archiver's header, and
show every difference. Sources: lane a -> tmp/phase16-round14/lane16PR14A/<rel>, lane b -> .../lane16PR14B/<rel>,
lane o -> .../orch/<rel>. The header is rebuilt with the archiver's own ``header()`` (loaded from ext216/), the label
taken from the archived first header line, the date 2026-10-28 and round 14. Also compiles each archived file.
Read-only on round 14's sources. Writes nothing.
"""

import difflib
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent.parent
R14 = WT / "tmp" / "phase16-round14"
SRC = {"a": R14 / "lane16PR14A", "b": R14 / "lane16PR14B", "o": R14 / "orch"}


def load_archiver():
    p = HERE / "ext216" / "util" / "ad-hoc" / "2026-10-24_archive_phase16_lane_probes.py"
    spec = importlib.util.spec_from_file_location("archiver_216", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["archiver_216"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    arch = load_archiver()
    files = sorted((HERE / "ext216" / "util" / "ad-hoc").glob("2026-10-28_phase16_r14_*_*.py"))
    first = re.compile(r"^# Archived 2026-10-28: Phase 16 review, round 14, (?P<label>.*) \(lane '(?P<lane>[a-z])'\)\.$")
    second = re.compile(r"^# Its own probe, copied from the lane's scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")
    exact, differ, missing, bad_compile = [], [], [], []
    labels = {}
    for f in files:
        text = f.read_text(encoding="utf-8")
        try:
            compile(text, str(f), "exec")
        except SyntaxError as e:
            bad_compile.append((f.name, str(e)))
        lines = text.split("\n")
        i = 1 if lines[0].startswith("#!") else 0
        m1, m2 = first.match(lines[i]), second.match(lines[i + 1])
        if not (m1 and m2):
            differ.append((f.name, "header not recognised", []))
            continue
        lane, rel, label = m1["lane"], m2["rel"], m1["label"]
        labels.setdefault(lane, set()).add(label)
        src = SRC[lane] / rel
        if not src.is_file():
            missing.append((f.name, str(src)))
            continue
        body = src.read_text(encoding="utf-8")
        shebang = ""
        if body.startswith("#!"):
            first_line, _, body = body.partition("\n")
            shebang = first_line + "\n"
        want = shebang + arch.header("2026-10-28", 14, lane, label, rel) + body
        if want == text:
            exact.append(f.name)
        else:
            d = list(difflib.unified_diff(want.splitlines(), text.splitlines(), "rebuilt", "archived", n=0, lineterm=""))
            differ.append((f.name, "differs", d))
    print(f"archived files: {len(files)}  compile errors: {len(bad_compile)}  exact rebuilds: {len(exact)}  differ: {len(differ)}  source missing: {len(missing)}")
    for name, why, d in differ:
        print(f"--- {name}: {why}")
        for ln in d:
            if ln.startswith(("---", "+++")):
                continue
            print("      ", ln[:200])
    for m in missing:
        print("MISSING", m)
    for b in bad_compile:
        print("COMPILE", b)
    for lane, labs in sorted(labels.items()):
        for lab in labs:
            print(f"label lane {lane}: {lab[:300]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
