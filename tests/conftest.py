import json
from pathlib import Path

import pytest


@pytest.fixture
def sample_task_doc_text() -> str:
    return Path("tests/data/sample_task_doc.md").read_text(encoding="utf-8")


@pytest.fixture
def sample_task_doc_symbols() -> dict:
    return json.loads(Path("tests/data/lsp_symbols/sample_task_doc_symbols.json").read_text(encoding="utf-8"))
