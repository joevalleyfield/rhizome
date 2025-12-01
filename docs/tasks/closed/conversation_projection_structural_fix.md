# Conversation Projection – Structural Mode Fix

- **Category:** Projection Layer / CLI
- **Depends on:**
  - `schema/conversation-projection.md`
  - `schema/notebook-projection.md`
  - `projection_metadata_harmonization.md`
  - `universal_projection_identity.md`
  - `bundle_acceptance_upgrade.md`
- **Enables:**
  - Correct structural bundles for conversation projection
  - Reliable CLI workflows for transcript → graph workflows
  - Downstream viewer, snapshot, and porcelain stability

## Summary

Structural mode now produces canonical bundles instead of event envelopes. The
projection library returns `{nodes, edges, metadata}` with annotation nodes and
`next` semantic edges carrying projection metadata, and the CLI now defaults to
structural output while still exposing `--mode events`. The viewer can accept
the emitted bundle without errors and render it deterministically.

---

## Symptoms

Running:

```bash
python -m rhizome.tools.conversation_bundle \
  --md transcript.md \
  --out bundle.json \
  --mode structural
```

produces output beginning with:

```json
[
  {
    "id": "...",
    "type": "node_created",
    "actor": "conversation_projection",
    "payload": { "node": {...} },
    ...
  }
]
```

Viewer then errors with:

```text
ValueError: bundle file must be a mapping
```

---

## Expected Behavior (per schema)

### Structural Mode

`conversation --mode structural` should emit a **single mapping**:

```yaml
nodes: [annotation nodes...]
edges: [semantic next edges...]
metadata:
  projection_type: conversation
  projection_source: <path>
```

Each node must be:

```yaml
type: annotation
annotation_type: conversation_message
metadata:
  projection:
    projection_type: conversation
    projection_source: <path>
    projection_order: <i>
    projection_id: <uuid>
body:
  content: <verbatim text>
```

Edges must be `semantic_type: next` with identical projection metadata.

### Event Mode

Should emit `append_message` events only:

```yaml
type: append_message
actor: <role>
content: <verbatim>
projection: { ... }
```

No `node_created` events are part of the conversation surface contract.

---

## Root Cause Analysis

- The CLI wiring inside `rhizome.tools.conversation_bundle` routes structural
  mode through the **event-based** flow (likely via `bundle_to_event_sublog` or
  graph-instantiation helpers).
- The structural path does not call the bundle composer that wraps
  `nodes + edges` inside a mapping.
- Projection IDs and event metadata are being applied correctly; only the output
  type is wrong.
- The presence of `node_created` events indicates that the importer is
  accidentally delegating to the reducer-facing or flow-instantiation event API
  rather than constructing a structural bundle.

---

## Status

- `rhizome.conversation.projection.project_transcript` now emits structural
  bundles when asked and retains the event path for `append_message` mode.
- `rhizome.tools.conversation_bundle` writes either events or the structural
  mapping, defaults to structural, and reports node/edge counts.
- Behave and pytest cover structural bundle shape, viewer CLI rendering, and
  append_message ordering. `README.md` and tests were updated accordingly.
- Validated via
  `python -m pytest tests/conversation/test_conversation_projection.py` and
  `python -m behave features/conversation_projection.feature`.

## Scope of the Fix

1. **Implement proper structural emission:**
   - Parse transcript → message blocks.
   - Create annotation nodes (one per message).
   - Create `next` edges for ordering.
   - Wrap into `{nodes, edges, metadata}` mapping.
   - Serialize via deterministic helpers.

2. **Correct CLI mode dispatch:**
   - `--mode events` → call event emitter.
   - `--mode structural` → call structural bundle composer.

3. **Remove or isolate legacy event-path usage:**
   - Eliminate `node_created`/`edge_created` from conversation projection.
   - Ensure no fallback paths trigger the event-mode behavior.

4. **Add tests:**
   - Pytest: structural output is a mapping with correct shapes.
   - Pytest: events mode emits only `append_message`.
   - Behave: end-to-end viewer accepts structural bundle.

5. **Align viewer/CLI docs and error messages** (optional but useful).

---

## Acceptance Criteria

- Running structural mode:

  ```bash
  python -m rhizome.tools.conversation_bundle \
    --md transcript.md \
    --out bundle.json \
    --mode structural
  ```

  produces:
  - valid mapping (`nodes`, `edges`, `metadata`)
  - annotation nodes with projection metadata
  - exactly N-1 `next` edges
  - deterministic content and ordering
  - no event envelopes

- Running:

  ```bash
  python -m rhizome.tools.viewer bundle --bundle bundle.json
  ```

  succeeds and shows a deterministic text view.

- Running:

  ```bash
  --mode events
  ```

  produces only `append_message` events.

- All new tests pass (pytest + behave).

---

## Follow-Ups (Non-Blocking)

- Extend Porcelain bundle acceptance to validate conversation bundles.
- Add conversation-surface snapshots to test fixtures.
- Add dot / json / text viewers for conversation chains.
