# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, tmp.ARbJPNm0rf/bin/reverse_r2_edits.py
# Written by Lane 12-R3B (analysis review, adversarial, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Rebuild round 2's probes as archived (before the CodeQL edits) by reversing the six W() edits; read-only."""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / "probes"
OUT = BASE / "probes_before"
OUT.mkdir(exist_ok=True)
VERBATIM = "# Everything below this block is the lane's file, unmodified."


def W(old):
    indent = old[: len(old) - len(old.lstrip())]
    body = old.strip()
    starts = [m.start() for m in re.finditer(r"(?<![\w.])open\(", body)]
    i = starts[0]
    j, depth = i + len("open("), 1
    while depth:
        depth += {"(": 1, ")": -1}.get(body[j], 0)
        j += 1
    call = body[i:j]
    return (old, f"{indent}with {call} as fh:\n{indent}    {body[:i]}fh{body[j:]}\n")


EDITS = {
    "r2_a_clamp_and_110.py": [W('    d = json.load(open(f"{base}/{f}"))\n'), W('d = json.load(open(f"{base}/f058-census-demo-training-parent-4f69524b.json"))\n')],
    "r2_a_gate_check.py": [W("    d = json.load(open(path))\n")],
    "r2_a_inj_reader.py": [W("    d = json.load(open(path))\n")],
    "r2_a_my_census_reader.py": [W("    d = json.load(open(path))\n")],
    "r2_b_fires_scan.py": [W("            d = json.load(open(p))\n")],
}
for p in sorted(SRC.glob("*.py")):
    text = p.read_text(encoding="utf-8")
    suffix = p.name.replace("2026-10-10_phase12_", "")
    for old, new in EDITS.get(suffix, []):
        assert text.count(new) == 1, (p.name, new)
        text = text.replace(new, old)
    (OUT / p.name).write_text(text, encoding="utf-8")
print("rebuilt", len(list(OUT.glob("*.py"))))
