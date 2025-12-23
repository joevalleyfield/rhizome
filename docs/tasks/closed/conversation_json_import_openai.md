# Conversation JSON Import (OpenAI Variant)

- Category: parsing / ingestion
- Purpose: import conversation transcripts from a JSON format, starting with the
  OpenAI-style export
- Horizon: conversation JSON ingest
- Outputs: parser support, tests, and format notes
- Success signal: OpenAI-style JSON transcripts import into conversation events

## Goal

Add a JSON import path for conversation transcripts, beginning with the OpenAI
variant while acknowledging other variants will follow.

## Deliverables

- Parser support for OpenAI-style JSON transcript ingestion.
- Tests that cover minimal and realistic OpenAI JSON samples.
- Documentation describing the supported JSON shape and constraints.

## Exit Criteria

- OpenAI-style JSON transcripts ingest without loss of roles or content.
- Non-supported JSON variants are rejected with clear error messaging.
- Documentation notes that additional JSON variants will be supported later.

## Scope

- JSON input resembling `tmp/transcripts/ChatGPT-Work_surface_strategy.json`.
- Role/content mapping to existing conversation schema.

## Constraints / Invariants

- Only one JSON variant is supported initially.
- Do not treat the OpenAI variant as the only long-term option.
- Preserve raw JSON as an artifact so richer events can be derived later.

## Notes / Discovery

- Exported JSON includes metadata (timestamps, branching, tool calls, system
  messages) that the initial import may flatten.
- Capture and store the raw JSON alongside the derived conversation so later
  enrichment can recover provenance details.

## Anchors

- path: tmp/transcripts/ChatGPT-Work_surface_strategy.json
- path: schema/conversation.md

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/follow-on/conversation_json_import_variants.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-28 - Added OpenAI JSON parsing, CLI support, and tests;
  documented JSON shape in schema.
- progress: 2025-12-28 - Added JSON diagnostics and pointer-style shape errors;
  task complete.
