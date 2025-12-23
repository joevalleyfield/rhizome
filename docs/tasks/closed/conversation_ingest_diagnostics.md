# Conversation Ingest Diagnostics

- Category: parsing / ingestion
- Purpose: improve error reporting with file and line context
- Horizon: conversation ingestion
- Outputs: error reporting updates and tests
- Success signal: parse errors include path and line number context

## Goal

Add richer diagnostics to conversation ingestion so parse errors point to the
exact location in the source input.

## Deliverables

- Parse errors include path and line number.
- Optional context lines included for user-facing errors.
- Tests covering error localization for markdown and JSON ingestion.

## Exit Criteria

- Errors include input path and line number when available.
- Parsing stops at the first localized failure with a clear message.
- No semantic changes to parsing behavior.

## Scope

- Ingestion surfaces for conversation markdown and JSON.
- Error rendering in porcelain interfaces.

## Constraints / Invariants

- Diagnostics improvements only; parsing semantics remain unchanged.
- Early failure is favored over ambiguous recovery.

## Anchors

- path: docs/ingest.md
- path: schema/conversation.md

## Dependencies / Enables

- depends_on: docs/tasks/open/conversation_markdown_role_whitelist.md
- depends_on: docs/tasks/closed/conversation_json_import_openai.md
- enables:

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-28 - Added markdown transcript diagnostics
  (path/line/context) and CLI rendering; JSON ingest localization pending on
  JSON import task.
- progress: 2025-12-28 - Added JSON diagnostic output (line/context) and
  pointer-style shape errors; task complete.
