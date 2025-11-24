"""Top-level entrypoint that aliases to the porcelain CLI.

Allows `python -m rhizome ...` to invoke the same porcelain surface as
`python -m rhizome.porcelain.cli ...`.
"""

from __future__ import annotations

from rhizome.porcelain.cli import main as porcelain_main


def main(argv: list[str] | None = None) -> int:
    return porcelain_main(argv)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
