# Discoverability of Conversation Import

- Category: docs / tooling
- Purpose: make conversation import entry points obvious and easy to find
- Horizon: porcelain command surface
- Outputs: docs updates, CLI help improvements, and completion guidance
- Success signal: users can find the import path without repo spelunking

## Goal

Improve discoverability for conversation import affordances, including a clear
porcelain command path, better docs, and tab completion hints.

## Deliverables

- Documented "how to import a conversation" path in repo docs.
- A single obvious porcelain entry point (or alias) for import.
- `rhizome help import` or equivalent help text for import workflows.
- Tab completion surfaces updated to highlight import commands.

## Exit Criteria

- Users can find the import entry point from README or docs without search.
- CLI help surfaces show import options clearly.
- Completion scripts list import-related commands.

## Scope

- Documentation, CLI help text, and completion scripts.
- Command surface organization for import flows.

## Constraints / Invariants

- Focus on discoverability, not new import semantics.
- Do not broaden ingestion scope beyond existing affordances.

## Anchors

- path: README.md
- path: docs/ingest.md
- path: src/rhizome/porcelain/cli.py

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/follow-on/command_surface_consolidation.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-28 - Documented import path, added porcelain import entry,
  help topic, and completion script for discovery.
