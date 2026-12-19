# Archived 2026-10-27: Phase 16 review, round 12, The orchestrator of round 12 (its reads: the merge states of the sibling PRs under the 2026-10-26 temp-directory rule, and pytest 9.2.0's exposure across the Juniper repos) (lane 'o').
# Its own probe, copied from the lane's scratch path 'pytest92_exposure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only: which Juniper pytest configs does pytest 9.2.0 (PyPI 2026-10-27 21:30:19Z) break?

The observed failure (juniper-cascor-worker#217, 22:42Z): pytest 9.2.0 + pytest-asyncio 1.4.1 + filterwarnings "error"
+ asyncio_default_fixture_loop_scope unset -> INTERNALERROR at pytest_configure (PytestDeprecationWarning). Worker
main passed at 21:09Z on pytest 9.1.1 with the same pytest-asyncio. For each pyproject on each repo's main, print:
whether it names pytest-asyncio, whether filterwarnings holds a bare "error", whether the loop scope is set, and the
asyncio mode.
"""

import base64
import json
import re
import subprocess

TARGETS = [
    ("juniper-canopy", "pyproject.toml"),
    ("juniper-cascor", "pyproject.toml"),
    ("juniper-cascor-client", "pyproject.toml"),
    ("juniper-cascor-worker", "pyproject.toml"),
    ("juniper-data", "pyproject.toml"),
    ("juniper-data-client", "pyproject.toml"),
    ("juniper-deploy", "pyproject.toml"),
    ("juniper-recurrence", "juniper-recurrence/pyproject.toml"),
    ("juniper-recurrence", "juniper-recurrence-model/pyproject.toml"),
    ("juniper-recurrence", "juniper-recurrence-client/pyproject.toml"),
    ("juniper-ml", "pyproject.toml"),
    ("juniper-ml", "juniper-ci-tools/pyproject.toml"),
    ("juniper-ml", "juniper-config-tools/pyproject.toml"),
    ("juniper-ml", "juniper-doc-tools/pyproject.toml"),
    ("juniper-ml", "juniper-model-core/pyproject.toml"),
    ("juniper-ml", "juniper-observability/pyproject.toml"),
    ("juniper-ml", "juniper-service-core/pyproject.toml"),
]


def fetch(repo, path):
    out = subprocess.run(["gh", "api", f"repos/pcalnon/{repo}/contents/{path}?ref=main"], capture_output=True, text=True)
    if out.returncode != 0:
        return None
    return base64.b64decode(json.loads(out.stdout)["content"]).decode("utf-8", "replace")


for repo, path in TARGETS:
    text = fetch(repo, path)
    if text is None:
        print(f"{repo}:{path}: not found")
        continue
    m = re.search(r"^\[tool\.pytest\.ini_options\]\s*$(.*?)(?=^\[|\Z)", text, re.S | re.M)
    section = m.group(1) if m else ""
    asyncio_dep = "pytest-asyncio" in text
    fw = re.search(r"filterwarnings\s*=\s*\[(.*?)\]", section, re.S)
    fw_error = bool(fw and re.search(r"""^\s*["']error["']\s*,?\s*$""", fw.group(1), re.M))
    scope = re.search(r"asyncio_default_fixture_loop_scope\s*=\s*\"?([A-Za-z]+)", section)
    mode = re.search(r"asyncio_mode\s*=\s*\"?([A-Za-z]+)", section)
    exposed = asyncio_dep and fw_error and not scope
    print(
        f"{repo}:{path}: pytest-asyncio={asyncio_dep} ini_options={bool(m)} filterwarnings_error={fw_error} "
        f"loop_scope={scope.group(1) if scope else 'UNSET'} mode={mode.group(1) if mode else '-'}"
        f"{'   <-- EXPOSED' if exposed else ''}"
    )
