from __future__ import annotations

from rhizome import __main__ as rhizome_main
from rhizome.porcelain import cli as porcelain_cli


def test_top_level_main_aliases_porcelain() -> None:
    assert rhizome_main.porcelain_main is porcelain_cli.main
