"""``python -m juniper_logging`` entry point.

Provides ``--version`` for parity with the sibling juniper-ml packages'
module-form invocations. There is no other CLI: juniper-logging is a library.
"""

from __future__ import annotations

import argparse
import sys

from juniper_logging._version import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m juniper_logging",
        description="juniper-logging -- the Juniper ecosystem's shared, stdlib-only logging foundation.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
