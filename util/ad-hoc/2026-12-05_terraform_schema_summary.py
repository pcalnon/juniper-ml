"""Summarize resource / data-source schemas from ``terraform providers schema -json`` output.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- documentation verification
Related: notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md

The Terraform primer's worked example names provider attributes (``libvirt_domain.devices.disks``,
``aws_instance.metadata_options`` ...). Provider prose docs can disagree with the provider itself;
the schema the provider binary reports is the source of truth. This prints, for each requested
type, every attribute and nested block with its mode (R required, O optional, C computed,
OC optional+computed) so a reviewer can re-probe a claimed attribute in one command.

Usage::

    terraform -chdir=<initialized dir> providers schema -json > schema.json
    python3 util/ad-hoc/2026-12-05_terraform_schema_summary.py schema.json libvirt_domain [--depth 3]
    python3 util/ad-hoc/2026-12-05_terraform_schema_summary.py schema.json --list

Exit codes: 0 printed / 2 unknown type or bad input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _mode(attr: dict) -> str:
    if attr.get("required"):
        return "R"
    if attr.get("optional") and attr.get("computed"):
        return "OC"
    if attr.get("optional"):
        return "O"
    return "C"


def _walk(block: dict, depth: int, max_depth: int, indent: str) -> list[str]:
    lines: list[str] = []
    for name, attr in sorted(block.get("attributes", {}).items()):
        nested = attr.get("nested_type")
        kind = f"nested {nested['nesting_mode']}" if nested else json.dumps(attr.get("type"))
        flags = " sensitive" if attr.get("sensitive") else ""
        flags += " write_only" if attr.get("write_only") else ""
        flags += " deprecated" if attr.get("deprecated") else ""
        lines.append(f"{indent}{name} [{_mode(attr)}] {kind}{flags}")
        if nested and depth < max_depth:
            lines.extend(_walk(nested, depth + 1, max_depth, indent + "    "))
    for name, nested_block in sorted(block.get("block_types", {}).items()):
        lines.append(f"{indent}{name} <block {nested_block.get('nesting_mode')} min={nested_block.get('min_items', 0)} max={nested_block.get('max_items', 0)}>")
        if depth < max_depth:
            lines.extend(_walk(nested_block.get("block", {}), depth + 1, max_depth, indent + "    "))
    return lines


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("schema", type=Path)
    parser.add_argument("types", nargs="*", help="resource or data-source type names (data sources: prefix with data.)")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--list", action="store_true", help="list every resource and data-source type")
    args = parser.parse_args(argv)

    providers = json.loads(args.schema.read_text(encoding="utf-8")).get("provider_schemas", {})
    if args.list:
        for source, provider in sorted(providers.items()):
            print(source)
            print("  resources:   " + " ".join(sorted(provider.get("resource_schemas", {}))))
            print("  data sources: " + " ".join(sorted(provider.get("data_source_schemas", {}))))
        return 0

    status = 0
    for wanted in args.types:
        is_data = wanted.startswith("data.")
        name = wanted.removeprefix("data.")
        table = "data_source_schemas" if is_data else "resource_schemas"
        found = [(src, p[table][name]) for src, p in providers.items() if name in p.get(table, {})]
        if not found:
            print(f"!! {wanted}: not in any provider schema", file=sys.stderr)
            status = 2
            continue
        for source, schema in found:
            print(f"== {wanted} ({source}, schema version {schema.get('version')})")
            print("\n".join(_walk(schema["block"], 1, args.depth, "  ")))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
