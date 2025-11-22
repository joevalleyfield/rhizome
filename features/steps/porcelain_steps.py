from __future__ import annotations

from pathlib import Path

from behave import given, then, when


PENDING_MESSAGE = (
    "Porcelain CLI not implemented yet; use this scenario to drive development."
)


@given("a fresh porcelain workspace")
def step_fresh_workspace(context) -> None:  # type: ignore[no-untyped-def]
    workspace = Path(".behave-porcelain")
    workspace.mkdir(parents=True, exist_ok=True)
    context.working_dir = workspace  # type: ignore[attr-defined]
    context.cleanup_paths.append(workspace)  # type: ignore[attr-defined]


@given('a markdown note at "{path}" containing "{text}"')
def step_markdown_note(context, path: str, text: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    note_path = base_dir / path
    note_path.parent.mkdir(parents=True, exist_ok=True)
    note_path.write_text(f"{text}\n", encoding="utf-8")
    context.note_path = note_path  # type: ignore[attr-defined]


@when('I run "{command}"')
def step_run_cli_command(context, command: str) -> None:  # type: ignore[no-untyped-def]
    pending = getattr(context, "pending_commands", [])
    pending.append(command)
    context.pending_commands = pending  # type: ignore[attr-defined]
    raise NotImplementedError(PENDING_MESSAGE)


@then('the event log should record node and edge creation for "{a}" and "{b}"')
def step_assert_event_log(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    context.event_log_targets = (a, b)  # type: ignore[attr-defined]
    raise NotImplementedError(PENDING_MESSAGE)


@then('the snapshot should contain nodes named "{a}" and "{b}" linked by "uses"')
def step_assert_snapshot(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    context.snapshot_targets = (a, b)  # type: ignore[attr-defined]
    raise NotImplementedError(PENDING_MESSAGE)


@then('the DOT output should mention "{a}" and "{b}" nodes')
def step_assert_dot_output(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    context.dot_targets = (a, b)  # type: ignore[attr-defined]
    raise NotImplementedError(PENDING_MESSAGE)
