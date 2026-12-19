#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_r9_archive_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: classify every .py file in round 9's two lane directories as the archiver does (blob listings
in tmp/phase16-round9/blobs/, the excludes probe_archive_runs.md records for round 9), and split the excluded files
by content: a copy the listings recognise, or not. Writes the ids of recognised copies' blobs to a file, so their
existence can be checked with one `git cat-file --batch-check`."""
import fnmatch
import hashlib
import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
R9 = S.parent.parent / "phase16-round9"
LANES = {"a": R9 / "lane16PR9A", "b": R9 / "lane16PR9B"}
EXCL = {
    "a": ["replay/*", "frozen/*", "before33/*", "frozen_probes/*", "tools/*", "arch33/*", "arch76/*", "ext76/*",
          "extf694/*", "ext_tar/*", "mylistings/*", "rebuild_stage_r8/*", "triage/*", "pass_r8.py"],
    "b": ["ext76/*", "ext76_all/*", "ext_f694/*", "replay/*", "dl_pr2360/*", "pass_r8.py", "archiver_76d.py"],
}
SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|pypi-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    listing_of = {}
    for p in sorted((R9 / "blobs").glob("*.txt")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                listing_of.setdefault(line.split(" ", 1)[0], set()).add(p.name)
    print(f"blob listings: {len(list((R9 / 'blobs').glob('*.txt')))} files, {len(listing_of)} distinct ids")
    total = 0
    cls = {"archive": [], "copy": [], "excluded": [], "refused": []}
    excl_unrecognised, excl_by_glob, copy_ids = [], {}, set()
    pycache = 0
    for lane, root in LANES.items():
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                pycache += 1
                continue
            total += 1
            data = f.read_bytes()
            rel = f.relative_to(root).as_posix()
            bid = blob_id(data)
            globs = [g for g in EXCL[lane] if fnmatch.fnmatch(rel, g)]
            if globs:
                cls["excluded"].append((lane, rel))
                excl_by_glob[(lane, globs[0])] = excl_by_glob.get((lane, globs[0]), 0) + 1
                if bid in listing_of:
                    copy_ids.add(bid)
                else:
                    excl_unrecognised.append((lane, rel))
                continue
            if bid in listing_of:
                cls["copy"].append((lane, rel))
                copy_ids.add(bid)
                continue
            text = data.decode("utf-8", errors="replace")
            em = [m.group(0) for m in EMAIL.finditer(text) if not (m.group(1).lower().endswith("noreply") or HEXISH.match(m.group(2)))]
            if SECRET.search(text) or em:
                cls["refused"].append((lane, rel))
                continue
            cls["archive"].append((lane, rel))
    print(f".py files (excluding __pycache__ {pycache}): {total}")
    print("TOTAL " + " ".join(f"{k}={len(v)}" for k, v in cls.items()))
    print("archive:", ", ".join(f"{l}:{r}" for l, r in cls["archive"]))
    print("excluded per glob:", {f"{l}:{g}": n for (l, g), n in sorted(excl_by_glob.items())})
    print(f"excluded and NOT recognised by the listings: {len(excl_unrecognised)} {excl_unrecognised}")
    print(f"excluded and recognised: {len(cls['excluded']) - len(excl_unrecognised)}")
    unused = [f"{l}:{g}" for l in EXCL for g in EXCL[l] if (l, g) not in excl_by_glob]
    print(f"exclude globs that matched nothing (first-match attribution): {unused}")
    (S / "r9_copy_ids.txt").write_text("\n".join(sorted(copy_ids)) + "\n")
    print(f"distinct recognised blob ids written: {len(copy_ids)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
