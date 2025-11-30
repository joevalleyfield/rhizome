# Conversation Projection (v0.1 – Authoritative Narrative Surface)

- Category: Authoritative Surface

Enables:
  - transcript provenance
  - conversation → event-log projection
  - conversation → bundle export
  - AI-assisted editorial surfaces (future)

## Goal

Define the projection contract for ChatGPT/user conversations so a transcript
export (e.g. via cliptools or Tampermonkey) can be deterministically converted into:

- a **bundle** (utterance nodes + structural edges),
- an **event sublog** reconstructing the conversation as an event sequence,
- a **graph** representing the narrative substrate,
- and later, re-projections (summaries, stitched threads, notebook-like surfaces).

This establishes *conversation* as a first-class projection, not heuristic markdown.

## Why This Matters

Conversations are structured sequences of utterances with temporal, semantic, and 
hierarchical context. Without this projection:

- utterances collapse into opaque markdown text,
- provenance cannot be recovered,
- nested or embedded artifacts (file bundles, code fences) lose structure,
- content cannot be merged with flows, notebooks, or source-tree projections.

This projection unifies Rhizome’s *narrative* layer with its *structural* layer.

## Capability Unlocks

Adopting a canonical conversation projection enables:

- **Transcript provenance:** conversations become replayable event slices with
  causal integrity.
- **Conversation→event-log pathways:** utterances become first-class events,
  enabling timeline tooling, diffing, and replay.
- **Conversation→bundle export:** transcripts become manipulable structural
  artifacts.
- **Hybrid editing surfaces:** conversations can interleave with flows,
  notebooks, or source-tree nodes without losing identity or ordering.
- **Future generative surfaces:** AI-assisted editors can emit projected
  utterances directly into Rhizome’s event space, closing the assistive loop.

These are capabilities, *not* task dependencies — they describe what becomes
possible once conversation projection exists.

---

## Projection Definition

### 1. Utterance Node Type

Each message becomes a node:

```yaml
type: utterance
role: user | assistant | system
projection: conversation
```

Node identity is derived via:

```
anchor = (file_path, turn_index)
uuid = anchor_uuid(origin="conversation", path=file_path, anchor=turn_index)
```

Mandatory metadata fields:

- `projection_hints.uuid`
- `projection_hints.source` (origin file)
- `projection_hints.path` (path inside source)
- `projection_hints.anchor` (turn index)
- `role`
- `timestamp` (if available from scraper)

### 2. Utterance Detection Rules

A conversation markdown export MUST identify role boundaries.

Accepted patterns:

- `#### You:` / `#### ChatGPT:` (cliptools)
- `You:` / `Assistant:` at BOL
- JSON-like blocks from scrapers (future)

One message = one utterance node.

Content is verbatim markdown; embedded bundles remain embedded.

If no detectable role marker exists, reject with `ValidationError: UnknownRole`.

### 3. Ordering Invariants

Conversation ordering is strict:

- Let `u0, u1, u2, ...` be utterance nodes.
- Create edges: `u0 --next→ u1 --next→ u2 ...`
- These edges are `type: semantic`, `role: next`.

`turn_index` must be monotonic increasing.

Out-of-order input is rejected (helps prevent corrupt projections).

### 4. Reply / Quote Semantics

Optional but supported:

- If a message includes a blockquote from a prior utterance, an annotation edge is created:

```
uK --ref→ uJ
```

This is *not* a semantic edge; it's an annotation/reference edge.

### 5. Embedded Bundle Extraction

Embedded structured blocks (file bundles, code fences with filenames, file-bundle markers) become:

- child nodes (if `--extract-embedded`), or
- inline text content (default)

If extracted:

- bundle nodes inherit the utterance’s projection metadata with extended anchors:
  `(file_path, turn_index, embedded_index)`

### 6. Event Emission Contract

`conversation_bundle --> events` emits:

#### Node Events
```
node_created { id, role, projection_hints, content }
```

#### Edge Events
```
edge_created { from=uN, to=u(N+1), type=semantic, role=next }
```

#### Optional (if extracting embedded bundles)
```
node_created (embedded)
edge_created (utterance → embedded)
```

Deletion events not supported in v0.1.

No inference or mutation: all content is literal.

### 7. CLI

```
python -m rhizome.tools.conversation_bundle \
  --md conversation.md \
  --out bundle.json \
  [--extract-embedded]
```

Future:

```
rhizome porcelain conversation accept ...
```

### 8. Round-Trip Guarantees

Replaying emitted events must reconstruct exactly:

- node count N = number of utterances
- edge count N−1 (next-chain)
- identical UUIDs (projection identity)
- identical markdown content
- identical embedded bundle placement (if extracted)

Provenance extraction over the resulting bundle must produce a replayable sublog.

---

## Tests (Acceptance)

### pytest

`tests/conversation/test_conversation_projection.py`:

- detection of `You:` / `ChatGPT:` roles
- strict ordering
- UUID stability across rename/move (via source-tree projection)
- embedded bundle extraction
- replay equivalence to utterance chain
- invalid/malformed role markers → rejection

### behave

`features/conversation_projection.feature`:

- Given a conversation markdown file (`cliptools` output)
- When I run `conversation_bundle`
- And I accept the bundle
- Then I should replay a graph with the correct utterance chain

Uses the specimen:

```
ChatGPT-Tampermonkey_script_projection.md
```

as a canonical fixture.

---

## Status

Drafting & implementation pending.
