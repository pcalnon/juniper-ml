#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_signed_sequence_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p04: build the file contents of an all-signed way to bring juniper-ml#2360 up to date.

The sequence it models (each commit GitHub-signed; nothing is pushed by this probe):
  step 1  createCommitOnBranch on #2360's head 96c54b9f: in its three conflicted files only, put the merge
          base's (ff6cc37d) text back where #2360 and main both changed it (AGENTS.md's suite count, and #2360's
          two suites appended after tests/test_mcp_setup.py in ci.yml's regression step and REFERENCE.md);
  step 2  update-branch: GitHub merges main (c77b7be5) -- p04's output is checked with `git merge-file -p`;
  step 3  createCommitOnBranch: #2360's two suites re-added after main's, AGENTS.md's count 228.
Writes mt/step1_<name> (ours for the merge) and mt/step3_<name> (the final resolution) for each file, from the
extracted ff6c / 96c5 / c77b texts. Prints what it changed, never file contents.
"""
from pathlib import Path

MT = Path(__file__).resolve().parent / "mt"


def read(name: str) -> list[str]:
    return (MT / name).read_text(encoding="utf-8").splitlines(keepends=True)


def write(name: str, lines: list[str]) -> None:
    (MT / name).write_text("".join(lines), encoding="utf-8")


def added_after_anchor(ours: list[str], base: list[str], anchor: str) -> tuple[int, list[str]]:
    """The block ours inserted right after the anchor line, where base has the anchor's successor."""
    i_o = next(i for i, l in enumerate(ours) if l.rstrip("\n") == anchor)
    i_b = next(i for i, l in enumerate(base) if l.rstrip("\n") == anchor)
    nxt = base[i_b + 1]
    j = i_o + 1
    while ours[j] != nxt:
        j += 1
    return i_o, ours[i_o + 1 : j]


# --- ci.yml ------------------------------------------------------------------------------------------------
ANCHOR_CI = "          python3 -m unittest -v tests/test_mcp_setup.py"
ci_base, ci_ours, ci_theirs = read("ci_ff6c.yml.txt"), read("ci_96c5.yml.txt"), read("ci_c77b.yml.txt")
i, block = added_after_anchor(ci_ours, ci_base, ANCHOR_CI)
step1 = ci_ours[: i + 1] + ci_ours[i + 1 + len(block) :]
write("step1_ci.yml.txt", step1)
it, block_t = added_after_anchor(ci_theirs, ci_base, ANCHOR_CI)
step3 = ci_theirs[: it + 1 + len(block_t)] + block + ci_theirs[it + 1 + len(block_t) :]
write("step3_ci.yml.txt", step3)
print(f"ci.yml: #2360's block {len(block)} lines, main's {len(block_t)} lines")

# --- REFERENCE.md --------------------------------------------------------------------------------------------
ANCHOR_REF = "python3 -m unittest -v tests/test_mcp_setup.py"
r_base, r_ours, r_theirs = read("REF_ff6c.md.txt"), read("REF_96c5.md.txt"), read("REF_c77b.md.txt")
i, block = added_after_anchor(r_ours, r_base, ANCHOR_REF)
write("step1_REFERENCE.md.txt", r_ours[: i + 1] + r_ours[i + 1 + len(block) :])
it, block_t = added_after_anchor(r_theirs, r_base, ANCHOR_REF)
write("step3_REFERENCE.md.txt", r_theirs[: it + 1 + len(block_t)] + block + r_theirs[it + 1 + len(block_t) :])
print(f"REFERENCE.md: #2360's block {len(block)} lines, main's {len(block_t)} lines")

# --- AGENTS.md -----------------------------------------------------------------------------------------------
a_base, a_ours, a_theirs = read("AGENTS_ff6c.md.txt"), read("AGENTS_96c5.md.txt"), read("AGENTS_c77b.md.txt")
OLD, MID, NEW = "full ordered list of 225 ", "full ordered list of 227 ", "full ordered list of 226 "
s1 = [l.replace(MID, OLD) for l in a_ours]
write("step1_AGENTS.md.txt", s1)
print(f"AGENTS.md step 1: count lines changed {sum(1 for a, b in zip(a_ours, s1) if a != b)}")
