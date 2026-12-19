# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_unrecognised_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare each file the by-blob step calls NOT A COPY with the scratch or tree file it names, byte for byte, and,
where no file of that path matches, search the round scratch directories and util/ad-hoc/ for a byte-identical file.
Read-only. Prints one line per file: ``COPY  <lane path> == <match>``, or ``NONE  <lane path>`` with the candidate it
tried. Round 29's tool with round 30's lane prefix ``buildroot/`` added and its search widened to rounds 10 to 39
scratch directories (round 30's lane copies round 19's wrappers); round 31 adds lane A's ``moveroot/``, the move
tool's replay. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round32/o/r32_unrecognised_cmp.py <r32_unrecognised_by_blob.txt> <lane a dir>
"""

import hashlib
import sys
from pathlib import Path

PREFIXES = ("buildroot/", "moveroot/", "build_nocomma/", "build/", "testroot_mut/", "testroot/", "onefix/")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def candidates(rel):
    for pre in PREFIXES:
        if rel.startswith(pre):
            rest = rel[len(pre):]
            if pre == "onefix/":
                return [Path("tmp/phase16-round28/orch") / rest]
            return [Path(rest)]
    return []


def search_all(want):
    roots = [Path("util/ad-hoc")] + sorted(Path("tmp").glob("phase16-round[123][0-9]"))
    hits = []
    for root in roots:
        for f in root.rglob("*.py"):
            if "lane16PR" in str(f) or not f.is_file():
                continue
            try:
                if f.stat().st_size and digest(f) == want:
                    hits.append(str(f))
            except OSError:
                continue
    return hits


def main():
    report, lane = Path(sys.argv[1]), Path(sys.argv[2])
    for line in report.read_text(encoding="utf-8").splitlines():
        if not line.endswith(": NOT A COPY"):
            continue
        rel = line.split(": ", 1)[1].rsplit(": NOT A COPY", 1)[0]
        f = lane / rel
        want = digest(f)
        done = False
        for c in candidates(rel):
            if c.is_file() and digest(c) == want:
                print(f"COPY  {rel} == {c}")
                done = True
        if not done:
            hits = search_all(want)
            if hits:
                print(f"COPY  {rel} == {' ; '.join(hits[:3])}{' …' if len(hits) > 3 else ''}")
            else:
                print(f"NONE  {rel} (tried {[str(c) for c in candidates(rel)]})")


if __name__ == "__main__":
    main()
