# Generate Prompt From Current Selection

- Category: Porcelain / Selection
- Depends on: outline_selection_primitive.md
- Enables: (none)

## Goal

Add a prompt-generation command that turns the current selection into a
user-authored prompt without invoking any LLM.

## Motivation

Selection gives us a stable way to point at derived content, but there is no
built-in way to turn that selection into a ready-to-send prompt. A minimal
prompt command makes selection immediately useful for downstream workflows
without introducing new semantics.

## Deliverables

- New CLI command: `rhizome prompt`.
- Command behavior:
  - Reads `tmp/selection.json` from the workspace root.
  - Accepts the user question as argv, or prompts interactively if omitted.
  - Renders a prompt that includes the selected content and the question.
  - Prints to stdout and does not emit events.
  - Refuses to act when no workspace root or selection file is present.

## Constraints

- No LLM calls.
- No clipboard integration.
- No persistence or event emission unless explicitly requested later.

## Acceptance

- Tests prove:
  - Selection content is included verbatim in the prompt output.
  - The question comes from argv when provided, or stdin otherwise.
  - Missing selection or workspace root refuses with a clear error.
