#!/usr/bin/env python3
"""Session 22: ask GitHub's own renderer (POST /markdown, mode=gfm) which heading anchors it makes for the cases the

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md
docsvc lane disputes (#2810, #2815, #2805, merged #2801). Ground truth for the GitHub-fidelity question; sends only
these synthetic strings.

Usage: python3 gh_anchor_probe.py > out.txt
"""
import json
import re
import subprocess

CASES = {
    "accented": "# café\n",
    "nbsp_after_hash": "# nbsp heading\n",
    "tab_inside": "# tab\there\n",
    "u1680_inside": "# ogham space\n",
    "nbsp_inside": "# nb sp\n",
    "duplicate": "# dup\n\n# dup\n\n# dup\n",
    "fenced_hash": "```\n# not a heading\n```\n",
    "indented_4": "    # indented four\n",
    "indented_3": "   # indented three\n",
    "a_id": '<a id="custom-anchor"></a>\n\ntext\n',
    "a_name": '<a name="named-anchor"></a>\n\ntext\n',
    "angle_link": "[x](<target.md>)\n",
    "punct": "# Hello, World! (v2.0) -- done.\n",
    "underscore_dash": "# a_b--c\n",
    "emoji": "# rocket 🚀 launch\n",
    "code_span": "# the `foo()` call\n",
    "setext": "Setext Title\n============\n",
}
out = {}
for name, text in CASES.items():
    cp = subprocess.run(["gh", "api", "-X", "POST", "/markdown", "-f", f"text={text}", "-f", "mode=gfm"], capture_output=True, text=True)
    html = cp.stdout
    ids = re.findall(r'id="([^"]+)"', html)
    hrefs = re.findall(r'href="([^"]+)"', html)
    out[name] = {"ids": ids, "hrefs": hrefs, "rc": cp.returncode, "html_head": html[:240]}
print(json.dumps(out, indent=1, ensure_ascii=False))
