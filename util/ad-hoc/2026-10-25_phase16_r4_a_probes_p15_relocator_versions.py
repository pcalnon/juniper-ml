# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p15_relocator_versions.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p15: run the relocator as it stood at 3050eaec (first version), 486e05ba (second), 5b6fdb57
(third) and 45f3281f (third, docstring changed) on the archived inputs, and report for each:
 - its output's blob-identity with the JSONL archived at the same commit;
 - its tally by status;
 - whether it writes a row for each of the three references round 2's Lane 16P-R2A found hidden by a
   double-backticked span: test_poll_gating.py:228-230, dashboard_manager.py:2645, CHANGELOG.md:244-252.
The claim checked (ledger and port README at 45f3281f): "neither its first nor its second wrote one for three
references a double-backticked span hid". Also prints the 45f3281f relocator's --self-test result.
"""
import collections
import json
import subprocess
import sys
import tarfile
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
W = LANE / "work" / "reloc"
W.mkdir(parents=True, exist_ok=True)
with tarfile.open(LANE / "objs" / "port_45f3281f.tar") as tf:
    tf.extractall(W, filter="data")
PORT = W / "reports" / "e2e-canopy-2026-09-02" / "phase16-port"
archived = {
    "3050eaec": (LANE / "objs" / "reloc_3050eaec.jsonl").read_text(encoding="utf-8"),
    "486e05ba": (LANE / "objs" / "reloc_486e05ba.jsonl").read_text(encoding="utf-8"),
    "5b6fdb57": (PORT / "relocation_25c5c887_to_afed03f0.jsonl").read_text(encoding="utf-8"),
    "45f3281f": (PORT / "relocation_25c5c887_to_afed03f0.jsonl").read_text(encoding="utf-8"),
}
WANT = [("test_poll_gating.py", "228"), ("dashboard_manager.py", "2645"), ("CHANGELOG.md", "244")]
for c in ["3050eaec", "486e05ba", "5b6fdb57", "45f3281f"]:
    tool = LANE / "trees" / f"t_{c}" / "util" / "ad-hoc" / "2026-10-23_phase16_canopy_line_relocator.py"
    r = subprocess.run([sys.executable, "-I", "-B", str(tool), "--diff", "canopy_diff_U0_25c5c887_afed03f0.txt", "--text", "port_source_2026-10-10_text.md"],
                       capture_output=True, text=True, cwd=PORT)
    out = r.stdout
    rows = []
    for ln in out.splitlines():
        try:
            rows.append(json.loads(ln))
        except ValueError:
            pass  # not a JSON row (a summary line), so not a reference
    tally = collections.Counter(x.get("status") for x in rows)
    found = []
    for f, a in WANT:
        # "old" is a [first, last] list (the first run of this probe compared it as a string and matched nothing)
        hit = [x for x in rows if str(x.get("file", "")).endswith(f) and isinstance(x.get("old"), list) and x["old"][0] == int(a)]
        found.append((f + ":" + a, bool(hit)))
    print(f"{c}: exit {r.returncode}; rows {len(rows)}; equals the JSONL archived at {c}: {out == archived[c]}; tally {dict(tally)}")
    print(f"   rows for the three hidden references: {found}")
    if not rows:
        print("   stderr:", r.stderr[:300])
st = subprocess.run([sys.executable, "-I", "-B", str(LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc" / "2026-10-23_phase16_canopy_line_relocator.py"), "--self-test"], capture_output=True, text=True)
print("45f3281f --self-test:", st.stdout.strip().splitlines()[-1] if st.stdout.strip() else st.stderr[:200], "| exit", st.returncode)
