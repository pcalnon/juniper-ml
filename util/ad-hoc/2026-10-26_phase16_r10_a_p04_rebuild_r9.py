#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_rebuild_r9.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: rebuild each of round 9's 21 archived probes (0f552d03's copies, extracted to arch0f/) from
its lane source in tmp/phase16-round9/lane16PR9{A,B}/ under the archiver's header, undo the G5 rewrite with the
rewrite tool's own reverse() where its marker is present, and print every remaining difference."""
import difflib
import importlib.util
import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
ARCH = S / "arch0f" / "util" / "ad-hoc"
R9 = S.parent.parent / "phase16-round9"
LANES = {"a": R9 / "lane16PR9A", "b": R9 / "lane16PR9B"}
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"
H1 = re.compile(r"^# Archived (?P<date>\S+): Phase 16 review, round (?P<round>\d+), (?P<label>.+) \(lane '(?P<lane>[a-z])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's (?P<tmpfs>tmpfs )?scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    rw = load("rewrite_tool", S / "rewrite_0f.py")
    files = sorted(ARCH.glob("2026-10-26_phase16_r9_*.py"))
    print(f"{len(files)} archived round-9 probes")
    summary = []
    for f in files:
        a = f.read_text(encoding="utf-8")
        lines = a.splitlines(keepends=True)
        k = 1 if lines[0].startswith("#!") else 0
        # A rewritten file has the G5 marker as its first line, or second after a shebang; the archive header follows.
        has_marker = rw.MARKER in lines
        a_rev = rw.reverse(a) if has_marker else a
        rlines = a_rev.splitlines(keepends=True)
        m1, m2 = H1.match(rlines[k].rstrip("\n")), H2.match(rlines[k + 1].rstrip("\n"))
        if not (m1 and m2):
            print(f"{f.name}: HEADER NOT RECOGNISED: {rlines[k][:120]!r} / {rlines[k + 1][:120]!r}")
            continue
        lane, rel, label = m1["lane"], m2["rel"], m1["label"]
        want_name = f"2026-10-26_phase16_r9_{lane}_{rel.replace('/', '_')}"
        src = LANES[lane] / rel
        if not src.is_file():
            print(f"{f.name}: SOURCE MISSING {src}")
            continue
        text = src.read_text(encoding="utf-8")
        shebang = ""
        body = text
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        header = (
            f"# Archived 2026-10-26: Phase 16 review, round 9, {label} (lane '{lane}').\n"
            f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
            f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
        )
        rebuilt = shebang + header + body
        n_assign = sum(1 for ln in a.splitlines() if rw.REV_STR.match(ln) or rw.REV_PATH.match(ln))
        added_import = rw.ADDED in lines
        diff = [d for d in difflib.unified_diff(rebuilt.splitlines(), a_rev.splitlines(), lineterm="", n=0) if not d.startswith(("---", "+++", "@@"))]
        flags = []
        if f.name != want_name:
            flags.append(f"NAME {want_name}")
        if m2["tmpfs"]:
            flags.append("TMPFS-WORD")
        if m1["date"] != "2026-10-26" or m1["round"] != "9":
            flags.append("DATE/ROUND")
        print(f"{f.name}: lane {lane} rel {rel}; G5 marker {has_marker} (assignments {n_assign}, import added {added_import}); "
              f"diff lines after reverse {len(diff)} {' '.join(flags)}")
        for d in diff:
            print("    " + d[:240])
        summary.append((f.name, has_marker, n_assign, len(diff)))
    print("marker files", sum(1 for s in summary if s[1]), "assignments", sum(s[2] for s in summary if s[1]),
          "files with residual diffs", [s[0] for s in summary if s[3]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
