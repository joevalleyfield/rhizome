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
