# Source-Tree: Emit Orphan Content Diagnostics

- Category: projection / diagnostics
- Purpose: represent orphan content as diagnostics in O without creating nodes
- Horizon: source-tree projection alignment
- Outputs: diagnostic events for orphan content + tests
- Success signal: orphan content emits diagnostics, no node objects created

## Goal

Represent orphan content files (content without matching metadata) as diagnostic
events attached to a container/workspace context. Do not create node objects for
orphan content.

## Deliverables

- Diagnostic event emission for orphan content files.
- Payload includes path and context (container/workspace) needed to surface the
  issue.
- Tests asserting diagnostic emission and absence of node creation.

## Scope

- `src/rhizome/projection/source_tree.py` (or diagnostics helper)
- Event log ingestion for diagnostics if needed
- Tests for diagnostic emission

## Non-Goals

- No node creation or implicit repair for orphans.
- No refusal of projection due to orphans.
- No new policy on conflict resolution.

## Acceptance Criteria

- Orphan content yields diagnostics in O tied to container/workspace context.
- No node objects are created for orphan content.
- Tests verify diagnostics and non-creation of nodes.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - added orphan diagnostics events and tests
