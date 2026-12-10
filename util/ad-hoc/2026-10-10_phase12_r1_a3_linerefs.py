# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/linerefs.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens; py/empty-except: an empty handler now says why it is empty),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import sys
root = sys.argv[1]
with open(root + "/src/frontend/dashboard_manager.py") as fh:
    dm = fh.read().split("\n")
with open(root + "/src/canopy_constants.py") as fh:
    cc = fh.read().split("\n")
with open(root + "/CHANGELOG.md") as fh:
    cl = fh.read().split("\n")
tg = None
for cand in ("/src/tests/unit/frontend/test_poll_gating.py", "/src/tests/frontend/test_poll_gating.py", "/src/tests/unit/test_poll_gating.py"):
    try:
        with open(root + cand) as fh:
            tg = fh.read().split("\n")
        print("test_poll_gating at", cand)
        break
    except FileNotFoundError:
        pass  # this candidate path is absent at this pin; the next one is tried


def show(name, lines, a, b=None):
    b = b or a
    print(f"--- {name}:{a}-{b}")
    for i in range(a, b + 1):
        print(f"{i:5d} {lines[i - 1][:150]}")

for a, b in ((2657, 2659), (2699, 2701), (4274, 4276), (4289, 4291), (4917, 4917), (4933, 4933), (526, 526), (585, 585), (597, 597), (520, 523), (464, 464), (506, 507), (2645, 2645), (446, 446)):
    show("dashboard_manager.py", dm, a, b)
show("canopy_constants.py", cc, 500, 506)
show("CHANGELOG.md", cl, 244, 252)
if tg:
    show("test_poll_gating.py", tg, 228, 230)
