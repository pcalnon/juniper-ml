# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_archive_py_by_hand.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 29 (orchestrator): archive by hand one ``.py`` script that a lane-``o`` archive missed (Lane 16P-R29A's MINOR
3: round 28's one-off ``orch/r28_main_3_edits.py``, run after round 28's lane-``o`` archive and outside ``o/``). It
writes the archiver's own three header lines, built by its ``header()`` with the given date, round and label, the third
line naming the hand copy and the round that made it, then the script's body unchanged. It refuses to overwrite a file,
checks that the body below the header equals the source's, and prints both sha256s. ``r32_archive_bash.py``'s method
for a ``.py`` file, which has no shebang to keep. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_archive_py_by_hand.py <source .py> <target> <date> <round> <label file> <by round>
"""

import hashlib
import importlib.util
import sys
from pathlib import Path

ARCHIVER = Path("util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py")


def main():
    src, target, date, round_no, label_file, by_round = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]), sys.argv[6]
    if target.exists():
        sys.exit(f"refusing to overwrite {target}")
    label = label_file.read_text(encoding="utf-8").strip()
    spec = importlib.util.spec_from_file_location("archiver", ARCHIVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    body = src.read_text(encoding="utf-8")
    head = mod.header(date, round_no, "o", label, src.name).split("\n")[:3]
    head[2] = (
        f"# Paths and ports inside are the lane's own. Archived by hand in round {by_round} with the header of "
        f"util/ad-hoc/{ARCHIVER.name}, after round {round_no}'s lane-o archive had run."
    )
    target.write_text("\n".join(head) + "\n" + body, encoding="utf-8")
    back = target.read_text(encoding="utf-8").split("\n", 3)[-1]
    if back != body:
        sys.exit("the body below the header differs from the source's")
    lens = [len(h) for h in head]
    print(f"{src} -> {target}: 3 header lines {lens}; body sha256 {hashlib.sha256(body.encode()).hexdigest()[:16]} (source's), {hashlib.sha256(back.encode()).hexdigest()[:16]} (archived)")


if __name__ == "__main__":
    main()
