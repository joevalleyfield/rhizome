import asyncio
from pathlib import Path

from textual.widgets import Static

from rhizome_tui.app import RhizomeTuiApp


def _fixture_log_path() -> Path:
    return Path("tests/viewer/annotations/events.jsonl")


def test_projection_cycle_updates_status_label() -> None:
    app = RhizomeTuiApp(_fixture_log_path())

    async def interact() -> None:
        async with app.run_test() as pilot:
            status = app.query_one("#status", Static)
            assert "projection: Identity" in str(status.content)
            await pilot.press("p")
            assert "projection: Node list" in str(status.content)
            await pilot.press("p")
            assert "projection: Conversation" in str(status.content)
            await pilot.press("p")
            assert "projection: Notebook" in str(status.content)

    asyncio.run(interact())


def test_select_entry_allows_empty_tree(tmp_path) -> None:
    log_path = tmp_path / "empty_events.jsonl"
    log_path.write_text("")
    app = RhizomeTuiApp(log_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)

    asyncio.run(interact())


def test_help_overlay_toggles() -> None:
    app = RhizomeTuiApp(_fixture_log_path())

    async def interact() -> None:
        async with app.run_test() as pilot:
            help_widget = app.query_one("#help-overlay", Static)
            assert help_widget.has_class("hidden")
            await pilot.press("?")
            assert not help_widget.has_class("hidden")
            assert "Keybindings:" in str(help_widget.content)
            await pilot.press("escape")
            assert help_widget.has_class("hidden")
            assert app.focused is app.tree_widget

    asyncio.run(interact())
