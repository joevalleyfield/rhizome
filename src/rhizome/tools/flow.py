"""CLI wrapper for flow instantiation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rhizome.flows.simple_flow import build_flow


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flow instantiation utilities")
    sub = parser.add_subparsers(dest="cmd", required=True)

    build_p = sub.add_parser("build", help="Build a flow from a YAML spec")
    build_p.add_argument("--spec", required=True, type=Path, help="Path to flow spec YAML")
    build_p.add_argument("--out", required=True, type=Path, help="Output directory for artifacts/events")

    args = parser.parse_args(argv)

    if args.cmd == "build":
        build_flow(args.spec, args.out)
        print(f"built flow to {args.out}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
