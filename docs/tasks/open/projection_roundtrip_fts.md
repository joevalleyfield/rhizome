# Projection Round-Trip Feature Tests (Open)

- **Category:** End-to-End / BDD  
- **Depends on:**  
  - schema/source-tree-projection.md  
  - schema/notebook-projection.md  
  - schema/conversation-projection.md  
  - viewer_snapshot_determinism.md  
  - projection_metadata_harmonization.md  
- **Enables:**  
  - cross-surface integration tests  
  - mixed-projection workflows  
  - projection correctness guarantees

## Goal

Add high-level **feature tests** (Behave BDD) that exercise the new projection
surfaces exactly as an end-user would:

- run a projection CLI (source-tree / notebook / conversation),
- obtain events or structural bundles,
- replay events through the reducer,
- view results via the viewer CLI.

These tests codify the “this should work” flows that surfaced gaps during
manual exploration. They serve as regression anchors and as discovery
gateways for Codex to implement missing capabilities.

## Motivation

Manual experiments demonstrated:

- **Structural conversation projection** works end-to-end.
- **Event-mode conversation projection** writes malformed JSONL.
- **Notebook structural mode** works but lacks full round-trip coverage.
- **Mixed-projection integration** is not yet tested.
- **Source-tree projection** has deterministic identity rules but no full
  round-trip test.

Formalizing these workflows as BDD scenarios exposes the missing edges in the
system and drives implementation toward coherent, user-visible behavior.

## Scope

Create new Behave features under `features/projection_roundtrip.feature` covering:

### 1) Conversation → Structural Bundle → Viewer

Scenario: Project a 2-turn transcript to a structural bundle  
- Input: small transcript fixture  
- Action: `conversation_bundle --mode structural`  
- Expect:  
  - 2 annotation nodes  
  - 1 `next` edge  
  - stable projection metadata  
  - viewer text output contains node roles and order

### 2) Conversation → Events → Reducer → Viewer

Scenario: Project a 2-turn transcript to JSONL events  
- Input: same transcript  
- Action: `conversation_bundle --mode events` → `snapshot view`  
- Expect:  
  - exactly 2 valid JSONL lines  
  - reducer builds 2 annotation nodes  
  - viewer text output shows message nodes with projection metadata  
- **Note:** current expected status = *failing until JSONL writer is fixed*

### 3) Notebook → Structural Bundle → Viewer

Scenario: Project a simple `.ipynb` with 2 cells  
- Action: `notebook_bridge --mode structural`  
- Expect:  
  - 2 annotation nodes  
  - deterministic `next` chain  
  - body + metadata preserved  
  - viewer surfaces reflect outputs (if any)

### 4) Notebook → Event Log → Reducer → Viewer

Scenario: Project `.ipynb` to events  
- Action: `notebook_bridge --mode events` → `snapshot view`  
- Expect:  
  - `cell_created` events in deterministic order  
  - identity fields validated  
  - reducer constructs annotation nodes

### 5) Source-Tree → Structural Bundle → Viewer

Scenario: Project a tiny directory with 2 files  
- Action: `source_tree --format json`  
- Expect:  
  - nodes correspond to files with stable UUIDs  
  - deterministic ordering  
  - section edges (if relevant) included  
  - viewer surfaces show canonical content

### 6) Mixed Projection Integration (Conversation + Notebook)

Scenario: Combine event logs from two projections  
- Action: concat JSONL from notebook + conversation  
- Action: `snapshot view`  
- Expect:  
  - reducer merges into a single BackboneGraph  
  - nodes from each projection keep identity  
  - no invariant violations  
  - viewer displays combined structure deterministically

### 7) Mixed Projection Integration (Conversation + Source-Tree)

Scenario: Concatenate conversation events with source-tree structural events  
- Expect: reducer processes both cleanly  
- Expect: viewer surfaces unify nodes from both

## Acceptance Criteria

- All feature files run via `behave` under `ci-local.sh`.
- Failing tests are allowed temporarily if marked with `@xfail` or similar
  mechanism.  
  These will guide Codex toward missing behaviors.
- Structural scenarios must pass immediately.
- Event-mode scenarios must pass once JSONL writer and reducer hooks are
  corrected.
- Mixed-projection scenarios must pass after Codex fills the integration gaps.

## Out of Scope

- Performance testing  
- UI-level notebook interfaces  
- Multi-kernel or multi-session notebook projections  
- High-volume directory projections  
- Advanced markdown projections

## Notes

This task acts as the BDD “front door” for Codex to construct a mikado graph of
dependent fixes. Each failing scenario yields a discoverable sub-task with a
clear end-user shape.
