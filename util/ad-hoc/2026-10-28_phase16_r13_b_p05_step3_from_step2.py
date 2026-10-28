#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_step3_from_step2.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p05: step 3 of the signed sequence, built from step 2's merged files (p04's model).

Re-inserts #2360's two-suite blocks after main's block in mt/step2_ci.yml.txt and mt/step2_REFERENCE.md.txt,
and sets AGENTS.md's suite count to 228, writing mt/final_<name>. Then compares each with a union resolution
of the direct merge (mt/union_<name>, written beforehand by `git merge-file -p --union`), which keeps #2360's
block before main's. Prints counts and booleans only.
"""
from pathlib import Path

MT = Path(__file__).resolve().parent / "mt"


def read(name):
    return (MT / name).read_text(encoding="utf-8").splitlines(keepends=True)


def block_after(lines, base, anchor):
    i = next(k for k, l in enumerate(lines) if l.rstrip("\n") == anchor)
    j_b = next(k for k, l in enumerate(base) if l.rstrip("\n") == anchor)
    nxt = base[j_b + 1]
    j = i + 1
    while lines[j] != nxt:
        j += 1
    return i, lines[i + 1 : j]


for name, base_n, ours_n, theirs_n, anchor in [
    ("ci.yml", "ci_ff6c.yml.txt", "ci_96c5.yml.txt", "ci_c77b.yml.txt", "          python3 -m unittest -v tests/test_mcp_setup.py"),
    ("REFERENCE.md", "REF_ff6c.md.txt", "REF_96c5.md.txt", "REF_c77b.md.txt", "python3 -m unittest -v tests/test_mcp_setup.py"),
]:
    base, ours, theirs, step2 = read(base_n), read(ours_n), read(theirs_n), read(f"step2_{name}.txt")
    _, b_ours = block_after(ours, base, anchor)
    _, b_theirs = block_after(theirs, base, anchor)
    i2, b2 = block_after(step2, base, anchor)
    assert b2 == b_theirs, f"{name}: step 2 does not hold main's block alone"
    final = step2[: i2 + 1 + len(b2)] + b_ours + step2[i2 + 1 + len(b2) :]
    (MT / f"final_{name}.txt").write_text("".join(final), encoding="utf-8")
    union = read(f"union_{name}.txt")
    # the union keeps ours' block first; reorder to compare as sets of lines and as sequences
    print(f"{name}: final {len(final)} lines; union {len(union)} lines; same multiset {sorted(final) == sorted(union)}; same order {final == union}")

a2 = read("step2_AGENTS.md.txt")
final_a = [l.replace("full ordered list of 226 ", "full ordered list of 228 ") for l in a2]
(MT / "final_AGENTS.md.txt").write_text("".join(final_a), encoding="utf-8")
print(f"AGENTS.md: count lines set to 228: {sum(1 for x, y in zip(a2, final_a) if x != y)}; Last Updated line: {[l.strip() for l in final_a if 'Last Updated' in l][:1]}")
