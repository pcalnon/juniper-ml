# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_archive_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 27 (orchestrator): archive one of the orchestrator's ``.bash`` gate scripts by hand, since the lane archiver
(``util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py``) copies ``*.py`` only (Lane 16P-R26A's MINOR 3). It writes
the script's shebang, then the archiver's own three header lines, built by its ``header()`` with the last line naming
the hand copy, then, if asked, one file-wide ``# shellcheck disable=`` line, the last header line, for a script whose
lines as run pre-commit's shellcheck hook (``--severity=warning``) would refuse, then the script's body unchanged. It
refuses to overwrite a file, checks that the body below the header equals the source's, and prints both sha256s.
Round 26's ``r26_archive_bash.py`` with its third header line naming the round it is given, where round 26's named
round 26 whatever round it was given (round 27's orchestrator found it in its first lane-``o`` archive).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_archive_bash.py <source .bash> <target> <date> <round> <label> [<SCnnnn,...>]
"""

import hashlib
import importlib.util
import sys
from pathlib import Path

ARCHIVER = Path("util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py")


def main():
    src, target, date, round_no, label = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    disable = sys.argv[6] if len(sys.argv) > 6 else ""
    if target.exists():
        sys.exit(f"refusing to overwrite {target}")
    spec = importlib.util.spec_from_file_location("archiver", ARCHIVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    text = src.read_text(encoding="utf-8")
    if not text.startswith("#!"):
        sys.exit(f"{src}: no shebang")
    first, _, body = text.partition("\n")
    head = mod.header(date, round_no, "o", label, src.name).split("\n")
    head[2] = (
        f"# Paths and ports inside are the lane's own. Archived by hand in round {round_no} with the header of "
        f"util/ad-hoc/{ARCHIVER.name}, which copies *.py only."
    )
    lines = head[:3]
    if disable:
        lines.append(
            f"# shellcheck disable={disable} # added at archiving: pre-commit's shellcheck hook reads util/, and the script as run splits these words."
        )
    out = first + "\n" + "\n".join(lines) + "\n" + body
    target.write_text(out, encoding="utf-8")
    back = target.read_text(encoding="utf-8").split("\n", len(lines) + 1)[-1]
    if back != body:
        sys.exit("the body below the header differs from the source's")
    print(f"{src} -> {target}: {len(lines)} header lines; body sha256 {hashlib.sha256(body.encode()).hexdigest()[:16]} (source's), {hashlib.sha256(back.encode()).hexdigest()[:16]} (archived)")


if __name__ == "__main__":
    main()
