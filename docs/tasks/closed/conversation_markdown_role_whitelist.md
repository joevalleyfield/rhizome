# Conversation Markdown Role Whitelist

- Category: parsing / ingestion
- Purpose: treat role headings as explicit, whitelisted tokens to avoid
  misclassifying prose headings
- Horizon: conversation markdown import
- Outputs: parser rules, tests, and updated surface contract notes
- Success signal: prose headings no longer trigger role parsing unless
  whitelisted

## Goal

Make conversation markdown parsing explicit by recognizing only known role
headings at column 0 and treating all other `Word:` lines as prose.

## Deliverables

- Parser update to require role tokens to match the known role set.
- Tests covering known roles vs non-role prose headings (e.g., "Concretely:").
- Documented import behavior for role detection and prose fallback.

## Exit Criteria

- Only whitelisted role labels are parsed as conversation roles.
- Non-role `Word:` lines remain in the prose stream.
- Import behavior is deterministic without a forgiving mode toggle.

## Scope

- Role detection at column 0 with a trailing colon.
- Known role list from the current conversation schema
  (user/system/assistant/tool).

## Constraints / Invariants

- No strict/forgiving mode switch introduced.
- No changes to the external authoring format beyond the whitelist rule.

## Anchors

- origin: docs/ingest.md
- path: schema/conversation.md
- path: tmp/transcripts/ChatGPT-Work_surface_strategy.md

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/follow-on/conversation_markdown_custom_roles.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-28 - Whitelisted role headings only; non-role `Word:` lines
  remain content, tests/docs updated.
