#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_compile_prescreen_g5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: over 0f552d03's 307 archived Phase 16 lane probes (extracted to arch_all/): compile each, run
the frozen CodeQL prescreen on rounds 1-8 (286) and round 9 (21), count G5 literal lines with the frozen G5 checker's
own literal_lines() against its frozen baseline, and check r9_b_p04's hand edit against its lane source."""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
ARCH = S / "arch_all" / "util" / "ad-hoc"
R9B = S.parent.parent / "phase16-round9" / "lane16PR9B"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    files = sorted(ARCH.glob("2026-10-2*_phase16_r*_*.py"))
    rnd = {f: int(re.search(r"_phase16_r(\d+)_", f.name).group(1)) for f in files}
    r18 = [f for f in files if rnd[f] <= 8]
    r9 = [f for f in files if rnd[f] == 9]
    print(f"files {len(files)}: rounds 1-8 {len(r18)}, round 9 {len(r9)}")
    bad = []
    for f in files:
        try:
            compile(f.read_bytes(), str(f), "exec")
        except SyntaxError as e:
            bad.append((f.name, str(e)))
    print(f"compile failures: {len(bad)} {bad[:3]}")
    for tag, group in (("rounds 1-8", r18), ("round 9", r9)):
        p = subprocess.run([sys.executable, "-I", "-B", str(S / "prescreen_0f.py"), *map(str, group)], capture_output=True, text=True)
        lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
        print(f"prescreen {tag}: exit {p.returncode}; {len(lines)} output line(s)")
        for ln in lines[:10]:
            print("    " + ln[:200])
        if p.stderr.strip():
            print("    stderr: " + p.stderr.strip()[:300])
    g5 = load("g5check", S / "g5check_0f.py")
    import json
    base = json.loads((S / "g5baseline_0f.json").read_text())["files"]
    over = []
    for f in files:
        hits = g5.literal_lines(f.read_bytes())
        rel = "util/ad-hoc/" + f.name
        if len(hits) > base.get(rel, 0):
            over.append((f.name, len(hits), base.get(rel, 0)))
    print(f"G5 (frozen checker, frozen baseline): files over baseline {len(over)} {over[:5]}")
    # r9_b_p04's hand edit, undone as its marker line describes.
    a = (ARCH / "2026-10-26_phase16_r9_b_p04_settings_and_rule_texts.py").read_text(encoding="utf-8").splitlines(keepends=True)
    marker = a[1]
    print("p04 marker line:", marker.strip()[:300])
    m = re.search(r"line (\d+)'s path", marker)
    n = int(m.group(1))
    edited = a[n - 1]
    print(f"p04 line {n}: {edited.strip()[:160]}")
    restored = edited.replace('(Path.home() / "Development/python/Juniper/AGENTS.md")', 'Path("' + "/home/" + "pcalnon" + '/Development/python/Juniper/AGENTS.md")')
    undone = [a[0]] + a[2:n - 1] + [restored] + a[n:]
    src = (R9B / "p04_settings_and_rule_texts.py").read_text(encoding="utf-8")
    shebang, _, body = src.partition("\n")
    hdr = "".join(undone[1:4])
    rebuilt = shebang + "\n" + hdr + body
    print("p04 undone == rebuild from source:", "".join(undone) == rebuilt)
    if "".join(undone) != rebuilt:
        import difflib
        for d in list(difflib.unified_diff(rebuilt.splitlines(), "".join(undone).splitlines(), lineterm="", n=0))[:12]:
            print("    " + d[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
