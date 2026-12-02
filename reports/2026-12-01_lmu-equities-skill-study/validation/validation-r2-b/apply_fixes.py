#!/usr/bin/env python3
"""Round-2 lane b: apply tmp/validation-r2-b/fixes.json to COPIES of the files under tmp/validation-r2-b/fixed/<repo
path> (the committed files are never touched), then syntax-check them: compile() for Python, `bash -n` for bash,
yaml.safe_load for YAML. Run from the worktree root."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import yaml

FIXED = os.path.join("tmp", "validation-r2-b", "fixed")


def main() -> int:
    fixes = json.load(open(os.path.join("tmp", "validation-r2-b", "fixes.json")))
    shutil.rmtree(FIXED, ignore_errors=True)
    texts: dict[str, str] = {}
    for fx in fixes:
        texts.setdefault(fx["file"], open(fx["file"]).read())
        assert texts[fx["file"]].count(fx["old"]) == 1, fx["id"]
        texts[fx["file"]] = texts[fx["file"]].replace(fx["old"], fx["new"], 1)
    for path, text in texts.items():
        dst = os.path.join(FIXED, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w") as fh:
            fh.write(text)
        shutil.copymode(path, dst)
        if path.endswith(".py"):
            compile(text, dst, "exec")
            check = "compile() ok"
        elif path.endswith(".bash"):
            r = subprocess.run(["bash", "-n", dst], capture_output=True, text=True)
            check = "bash -n ok" if r.returncode == 0 else f"bash -n FAILED: {r.stderr}"
        elif path.endswith((".yaml", ".yml")):
            yaml.safe_load(text)
            check = "yaml ok"
        else:
            check = "text"
        print(f"{path}: {sum(1 for f in fixes if f['file'] == path)} fix(es) applied -> {dst} ({check})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
