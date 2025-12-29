# Conversation Projection (Authoritative Surface)

Conversation transcripts form an additional _projection surface_ in Rhizome.  
They convert raw conversational data (LLM chat logs, Tampermonkey/cliptools
scrapes, exported transcripts, etc.) into either:

1. **Event-level message sequences** (append-only, ordered), or
2. **Structural annotation nodes** forming a semantic conversation graph.

This document defines the authoritative mapping, invariants, and CLI boundary.

---

## Goals

- Provide a deterministic, replay-safe projection from transcript text to
  Rhizome events or structural nodes.
- Maintain projection UUID stability across re-imports of the same transcript.
- Preserve role order and message boundaries under both event and structural
  modes.
- Align conversation projection semantics with notebook/markdown/source-tree
  projections, using the universal projection identity contract.
- Make the Tampermonkey/cliptools transcript the canonical fixture for
  segmentation, extraction, and regression testing.

---

## Input Characteristics

Conversation transcript inputs are treated as plain text or JSON exports with
minimal heuristics. The only rules guaranteed by the projection contract are:

1. **Message boundaries** must be discoverable from the input.  
   In the Tampermonkey sample, messages appear as `#### You:` / `#### ChatGPT:`
   headings, followed by content until the next heading or EOF. Only whitelisted
   role headings are treated as boundaries; other `Word:` lines remain content.

2. **Role names** must be deterministically extractable.  
   Whitelisted roles: `"user"`, `"assistant"`, `"system"`, `"tool"`. Synonyms
   like `You`/`ChatGPT` map to the canonical role set.

3. Content is preserved _verbatim_.

4. No timestamp inference is performed. Ordering comes purely from transcript
   order.

### OpenAI JSON Export (Supported Variant)

OpenAI exports are JSON arrays containing a single conversation entry. The
supported variant must include:

- `mapping`: a mapping of node IDs to message nodes.
- `current_node`: the leaf node ID representing the active branch.

The importer walks the ancestor chain from `current_node` to the root and emits
messages in that linear order, skipping nodes without messages. Message content
is derived from `message.content.parts` when present; otherwise, the full
`message.content` mapping is serialized as JSON for preservation.

---

## Projection Identity

Conversation projection uses the same identity fabric as other surface
projections:

- **Anchor UUIDs** derive from:

  ```text
  anchor_uuid("conversation", <absolute-input-path>, <turn-index>)
  ```

  where:
  - `<absolute-input-path>` is normalized via the universal projection identity,
  - `<turn-index>` is the deterministic message index starting from 0.

- **Projection metadata** mirrors other projection types:
  - `projection_type: "conversation"`
  - `projection_source: <path>`
  - `projection_order: <turn-index>`
  - `projection_id: <anchor-uuid>`

These projection fields are required for both event and structural modes and are
validated by the shared projection metadata validator.

---

## Mode A — Event Projection (`--mode events`)

Event projection produces a strict append-only sequence of message events.

### Event Type

`append_message`

### Payload Shape

```yaml
type: append_message
actor: <role>
content: <verbatim text>
projection:
  projection_type: conversation
  projection_source: <path>
  projection_order: <turn-index>
  projection_id: <uuid>
```

### Events Invariants

- Events are emitted strictly in transcript order.
- `projection_id`s form a deterministic sequence; re-imports of the same input
  produce identical IDs and payloads.
- `append_message` events do not update or delete; they only append.
- Hash-chain and reducer invariants must hold (handled by the event log layer).

---

## Mode B — Structural Projection (`--mode structural`)

Structural projection emits **annotation nodes** representing each turn and
connects them with `next` semantic edges.

### Node Definition

For each message turn, emit:

```yaml
type: annotation
annotation_type: conversation_message
metadata:
  role: <role>
  projection:
    projection_type: conversation
    projection_source: <path>
    projection_order: <turn-index>
    projection_id: <uuid>
body:
  content: <verbatim message text>
```

Notes:

- Annotation content here is non-authoritative context or preview only.
- Canonical message payload must be provided via event mode or accompanying
  Definition nodes; annotations may not be the sole carrier of replay-critical
  content.

### Edges

For each adjacent pair `(i → i+1)`:

```yaml
type: semantic
semantic_type: next
from: <uuid(i)>
to: <uuid(i+1)>
metadata:
  projection:
    projection_type: conversation
    projection_source: <path>
```

### Structural Invariants

- The sequence of `next` edges must form a linear chain with no branching.
- The reducer enforces semantic DAG semantics, so cycles or cross-links are
  rejected.
- Projection metadata must be present on every node and edge.

---

## CLI Surface

The projection is exposed as:

```bash
python -m rhizome.tools.conversation_bundle \
    --md <transcript.md> \
    --out <bundle.json> \
    [--mode events|structural]

python -m rhizome.tools.conversation_bundle \
    --json <openai-export.json> \
    --out <bundle.json> \
    [--mode events|structural] \
    [--raw-out <raw.json>]
```

- **events** → JSONL event sublog.
- **structural** → bundle of annotation nodes and edges.
- Defaults to `structural` if omitted.
- All projection metadata is validated at output time.

---

## Determinism Requirements

Conversation projection must satisfy the same determinism contract as
markdown/notebook/source-tree projections:

- Stable UUIDs given identical input.
- Stable ordering of generated events/nodes/edges.
- No inference of metadata other than role, order, and content boundaries.
- No heuristics that depend on ambient timestamps or environment state.

---

## Test Fixtures

The reference fixture lives at:

```text
tests/data/transcript/cliptools_sample.md
```

Tests validate:

- Segmentation correctness.
- Deterministic order and stable UUIDs.
- Correct role extraction.
- Structural chain validity (`next` edges).
- Event payload fidelity.
- Round-trip behavior via `pytest` and `behave`.

---

## Reducer Expectations

- Event mode: appends message events but does not modify semantic graph.
- Structural mode: imports annotation nodes and `next` edges for context. No
  definition or instance nodes appear in structural bundles.
- Projection metadata must be preserved and validated; replay rejects malformed
  metadata.

---

## Relationship to Other Surfaces

Conversation projection stands beside:

- **Notebook projection** (cell → annotation node + order)
- **Source-tree projection** (file → node + section tree)
- **Markdown projection** (headings → outline nodes)
- **Bundle acceptance** (structural/semantic safety rails)

Shared principles:

- Deterministic segmentation
- Projection-first UUID assignment
- Reducer-verified invariants
- Authoritative surfaces never mutate canonical nodes directly

---

## Status

- Fully implemented (see `docs/status.md` Phase 9).
- Tests shipped in `tests/conversation/` and Behave feature.
- CLI wired and covered.
