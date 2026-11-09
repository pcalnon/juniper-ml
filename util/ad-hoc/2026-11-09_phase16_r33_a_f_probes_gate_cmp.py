# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/gate_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): compare round 32's archived gate script (as at the freeze, ``arch36/``) with its source
``tmp/phase16-round32/o/r32_rebuild_and_gate.bash`` below the archiver's header, and print the header's lines and the
shebang's place. Usage, from this fork's scratch directory:
    python3 -B gate_cmp.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCH = HERE / "arch36/util/ad-hoc/2026-11-09_phase16_r32_o_r32_rebuild_and_gate.bash"
SRC = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round32/o/r32_rebuild_and_gate.bash"
LABEL = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round32/orch/r32_o_label.txt"


def main():
    a = ARCH.read_bytes().decode("utf-8").split("\n")
    s = SRC.read_bytes().decode("utf-8").split("\n")
    print("source line 1:", s[0])
    print("archived line 1:", a[0])
    for i in (1, 2, 3):
        print(f"archived header line {i}: {a[i][:230]}")
    print("archived from line 5 == source from line 2:", a[4:] == s[1:], len(a), len(s))
    print("shebang kept first:", a[0] == s[0])
    label = LABEL.read_text(encoding="utf-8").rstrip("\n")
    print("header line 1 carries the 448-character label:", f", {label} (lane 'o')." in a[1])
    print("header line 3 names round 32:", "round 32" in a[3])
    body_a = "\n".join(a[4:])
    print("bytes below the header equal:", body_a.encode() == "\n".join(s[1:]).encode())


if __name__ == "__main__":
    main()
