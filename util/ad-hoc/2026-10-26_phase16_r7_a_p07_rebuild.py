#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: rebuild each frozen round-6 probe from its lane source under the archiver's header.

For each frozen file (extracted from 9c285e55): read its header's lane and scratch-relative path, rebuild with the
archiver's header() and shebang rule (2026-10-24_archive_phase16_lane_probes.py at 9c285e55). If the frozen file
carries the fixer's header line, run the prescreen copy on the rebuilt pre-fix text and apply the fixer's
fix_file() (2026-10-24_phase16_probes_codeql_fixes.py at 9c285e55) with those alerts, then compare. Prints per-file
results and, on a mismatch, a unified diff. Writes only under <out>.

usage: p07_rebuild.py <frozen_dir> <laneA_dir> <laneB_dir> <ext_dir> <out_dir>
"""

import difflib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ALERT = re.compile(r"^(?P<file>.+?):(?P<line>\d+): (?P<rule>[a-z-]+): (?P<msg>.*)$")
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


def load_fixer(ext):
    spec = importlib.util.spec_from_file_location("p16fixer", ext / "2026-10-24_phase16_probes_codeql_fixes.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["p16fixer"] = mod
    spec.loader.exec_module(mod)
    return mod


def prescreen(ext, files):
    r = subprocess.run([sys.executable, "-I", "-B", str(ext / "prescreen.py"), *map(str, files)], capture_output=True, text=True, check=False)
    out = []
    for line in r.stdout.splitlines():
        m = ALERT.match(line)
        if m:
            out.append((m["file"], int(m["line"]), m["rule"], m["msg"]))
    return out


def main():
    frozen_dir, la, lb, ext, out = (Path(x) for x in sys.argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    fixer = load_fixer(ext)
    lanes = {"a": la, "b": lb}
    ok = 0
    files = sorted(frozen_dir.glob("2026-10-26_phase16_r6_*.py"))
    labels = {}
    for f in files:
        frozen = f.read_text(encoding="utf-8")
        lines = frozen.split("\n")
        hdr_i = next(i for i, ln in enumerate(lines[:6]) if ln.startswith("# Archived "))
        m1 = re.match(r"# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w+)'\)\.$", lines[hdr_i])
        m2 = re.match(r"# Its own probe, copied from the lane's tmpfs scratch path '(.+)'; content unchanged below this header\.$", lines[hdr_i + 1])
        date, rnd, label, lane = m1.group(1), int(m1.group(2)), m1.group(3), m1.group(4)
        rel = m2.group(1)
        labels.setdefault(lane, set()).add(label)
        expect_name = f"{date}_phase16_r{rnd}_{lane}_{rel.replace('/', '_')}"
        src_path = lanes[lane] / rel
        if not src_path.is_file():
            print(f"{f.name}: SOURCE MISSING {src_path}")
            continue
        src = src_path.read_text(encoding="utf-8")
        body, shebang = src, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + header(date, rnd, lane, label, rel) + body
        fixer_line = next((ln for ln in lines[:8] if ln.startswith("# CodeQL fixes by ")), None)
        note = ""
        if fixer_line:
            pre = out / f.name
            pre.write_text(rebuilt, encoding="utf-8")
            alerts = prescreen(ext, [pre])
            fixed = fixer.fix_file(pre, alerts)
            note = f" fixer-applied(alerts={[(a[1], a[2]) for a in alerts]}) header={fixer_line!r}"
            rebuilt = fixed
        same = rebuilt == frozen
        name_ok = expect_name == f.name
        print(f"{f.name}: lane={lane} rel={rel} name_ok={name_ok} identical={same}{note}")
        if same and name_ok:
            ok += 1
        elif not same:
            for dl in list(difflib.unified_diff(frozen.split("\n"), rebuilt.split("\n"), "frozen", "rebuilt", lineterm="", n=1))[:40]:
                print("    " + dl)
    print(f"identical {ok} of {len(files)}; labels: { {k: sorted(v) for k, v in labels.items()} }")
    return 0


if __name__ == "__main__":
    sys.exit(main())
