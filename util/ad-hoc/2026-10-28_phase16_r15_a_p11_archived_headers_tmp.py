#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_archived_headers_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p11: does any archived header in 216b4985 name a /tmp path? Reads every util/ad-hoc/ file
under ext216/ (an extraction of ``git archive 216b4985 util/ad-hoc``) whose name is an archived lane or orchestrator
probe (Phase 16's ``2026-10-2X_phase16_r<N>_<lane>_*`` and the 2026-10-10 ``phase12_r<N>_*``), takes its archiver
header (the lines from the first ``# Archived`` line up to the first line not starting with ``#``), and tests each
header line with #2360's G-TMP pattern (gitobj/gtmp/) and for any ``/tmp`` substring. Also reports header lines over
512 characters and the distinct labels per round and lane. Writes nothing.
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP_WORD = "/" + "tmp"


def load_checker():
    spec = importlib.util.spec_from_file_location("gtmp_checker", HERE / "gitobj" / "gtmp" / "tmp_path_literal_check.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    chk = load_checker()
    root = HERE / "ext216" / "util" / "ad-hoc"
    pat16 = re.compile(r"2026-10-2\d_phase16_r(\d+)_([a-z])_.*\.py$")
    pat12 = re.compile(r"2026-10-10_phase12_r(\d+)_.*\.py$")
    n_files, hits, long_lines, no_header = 0, [], [], []
    labels = {}
    for f in sorted(root.iterdir()):
        m16 = pat16.match(f.name)
        m12 = pat12.match(f.name)
        if not (m16 or m12):
            continue
        n_files += 1
        lines = f.read_text(encoding="utf-8").split("\n")
        start = next((i for i, ln in enumerate(lines[:4]) if ln.startswith("# Archived")), None)
        if start is None:
            no_header.append(f.name)
            continue
        hdr = []
        for ln in lines[start:]:
            if not ln.startswith("#"):
                break
            hdr.append(ln)
        for ln in hdr:
            if chk.PATTERN.search(ln) or TMP_WORD in ln:
                hits.append((f.name, ln[:160]))
            if len(ln) > 512:
                long_lines.append((f.name, len(ln)))
        key = (("16", m16.group(1), m16.group(2)) if m16 else ("12", m12.group(1), "-"))
        lab = re.sub(r"^# Archived [0-9-]+: ", "", hdr[0])
        labels.setdefault(key, set()).add(lab[:150])
    print("archived files read:", n_files)
    print("without an '# Archived' header in their first 4 lines:", len(no_header), no_header[:5])
    print("header lines naming /tmp or matching G-TMP:", len(hits))
    for h in hits:
        print("   ", h)
    print("header lines over 512 chars:", len(long_lines), long_lines[:5])
    multi = {k: v for k, v in labels.items() if len(v) > 1}
    print("round/lane keys:", len(labels), " with more than one label:", len(multi))
    for k, v in sorted(multi.items()):
        print("   ", k, sorted(v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
