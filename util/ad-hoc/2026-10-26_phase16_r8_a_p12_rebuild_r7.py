#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_rebuild_r7.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 12: rebuild each of round 7's 20 archived probes from its lane source (read-only on round 7's
scratch) under the archiver's header, and, where that differs from the freeze, through the CodeQL fixer's own
fix_file with the prescreen's alerts on the rebuilt text. Reports, per file: DIRECT, VIA-FIXER or MISMATCH, the
alerts by rule, and whether the fixer's header line names exactly those edits. Writes only under this lane's scratch.

usage: p12_rebuild_r7.py <frozen probe dir> <fixer> <prescreen>
"""

import importlib.util
import re
import subprocess  # nosec B404 - runs a scratch copy of a repository script
import sys
from collections import Counter
from pathlib import Path

ME = Path(__file__).resolve().parent
R7 = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad")
LANES = {
    "a": (R7 / "lane16PR7A", "Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes)"),
    "b": (R7 / "lane16PR7B", "Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing)"),
}
ARCHIVER_NAME = "2026-10-24_archive_phase16_lane_probes.py"
ALERT = re.compile(r"^(?P<file>.+?):(?P<line>\d+): (?P<rule>[a-z-]+): (?P<msg>.*)$")


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER_NAME}.\n"
    )


def main():
    frozen = Path(sys.argv[1])
    spec = importlib.util.spec_from_file_location("p16fixer", sys.argv[2])
    fixer = importlib.util.module_from_spec(spec)
    sys.modules["p16fixer"] = fixer
    spec.loader.exec_module(fixer)
    stage = ME / "rebuild_stage"
    stage.mkdir(exist_ok=True)
    totals = Counter()
    fixed_files = 0
    for f in sorted(frozen.glob("2026-10-26_phase16_r7_*.py")):
        m = re.match(r"^2026-10-26_phase16_r7_([ab])_(.+)$", f.name)
        lane, rel = m.group(1), m.group(2)
        root, label = LANES[lane]
        text = (root / rel).read_text(encoding="utf-8")
        body, shebang = text, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        expected = shebang + header("2026-10-26", 7, lane, label, rel) + body
        archived = f.read_text(encoding="utf-8")
        if expected == archived:
            print(f"DIRECT     {f.name}")
            continue
        q = stage / f.name
        q.write_text(expected, encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-I", sys.argv[3], str(q)], capture_output=True, text=True, check=False)  # nosec B603
        alerts = []
        for line in r.stdout.splitlines():
            a = ALERT.match(line)
            if a:
                alerts.append((a["file"], int(a["line"]), a["rule"], a["msg"]))
        rules = Counter(a[2] for a in alerts)
        totals.update(rules)
        got = fixer.fix_file(q, alerts)
        state = "VIA-FIXER" if got == archived else "MISMATCH"
        if got == archived:
            fixed_files += 1
        hdr = [ln for ln in archived.split("\n")[:8] if ln.startswith("# CodeQL fixes by")]
        hdr_open = re.search(r"(\d+) open\(\) closed", hdr[0]).group(1) if hdr else None
        hdr_imports = len(re.findall(r"\(from `", hdr[0])) if hdr else None
        hdr_ok = hdr and int(hdr_open) == rules.get("open-not-closed", 0) and hdr_imports == rules.get("unused-import", 0)
        print(f"{state:10} {f.name}: alerts {dict(rules)}; header records open={hdr_open} imports={hdr_imports}; header matches alerts: {bool(hdr_ok)}")
        if state == "MISMATCH":
            for i, (x, y) in enumerate(zip(got.split("\n"), archived.split("\n"))):
                if x != y:
                    print(f"    first difference at line {i + 1}")
                    break
    print(f"fixer-edited files: {fixed_files}; alerts by rule: {dict(totals)}; total {sum(totals.values())}")


if __name__ == "__main__":
    sys.exit(main())
