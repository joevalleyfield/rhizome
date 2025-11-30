# Conversation Projection (v0.1 — Authoritative Narrative Surface)

- Category: Authoritative Surface

## Goal

Define the projection contract for ChatGPT/user conversations so a transcript
export (e.g. via cliptools or Tampermonkey) can be deterministically converted into:

- a **bundle** (utterance nodes + structural edges),
- a **replayable event-log slice**,
- a **graph** representing the narrative substrate,
- and later, re-projections (summaries, stitched threads, notebook-like surfaces).

Conversation becomes a first-class projection alongside markdown, notebooks, flows,
and source-tree structures.

---

## Why This Matters

Conversations are structured sequences of utterances with temporal, semantic, and
hierarchical context. Without a proper projection:

- utterances collapse into opaque text,
- provenance cannot be recovered,
- nested artifacts (code fences, bundles) lose structure,
- transcripts cannot integrate with Rhizome’s event pipeline or reducer invariants.

Rhizome needs a **narrative substrate** that preserves identity, order, and content
deterministically while allowing structured re-projection.

---

## Capability Unlocks

- **Transcript provenance:** conversations become replayable causal slices.
- **Conversation→event-log:** utterances map directly to a minimal event stream.
- **Conversation→bundle:** transcripts become structurally manipulable.
- **Hybrid editing surfaces:** conversations interleave with flows, notebooks, and
  source-tree projections.
- **AI-assisted surfaces (later):** projected utterances can be emitted as events,
  not opaque markdown.

These are capability enablers, not dependency constraints.

---

# Projection Modes

Conversation projection supports two sanctioned modes:

## 1. Structural Mode (default)

Produces nodes and edges:

- one **utterance node** per message,
- a linear chain of `next` semantic edges,
- optional extraction of embedded bundles.

This mode integrates directly with reducer graphs and snapshot/viewer surfaces.

## 2. Event-Log Mode (MVP)

Produces only message events:

```
type: append_message
payload:
  role: user|assistant
  content: <raw_markdown_block>
```

No nodes or edges are created.  
This is the minimal pipeline for causal transcript replay and is used for the
initial implementation and tests.

Both modes operate on the same segmentation rules.

---

# Reference Fixture

The projection contract MUST be validated against a canonical sample transcript:

```
tests/data/transcript/cliptools_sample.md
```

This is the cleaned fixture corresponding to the earlier file:

```
ChatGPT-Tampermonkey_script_projection.md
```

This file defines the segmentation and role-detection expectations for v0.1.

---

# Projection Definition

## 1. Utterance Node Type (Structural Mode)

```yaml
type: utterance
role: user | assistant | system
projection: conversation
```

Canonical identity:

```
anchor = (file_path, turn_index)
uuid   = anchor_uuid(origin="conversation", path=file_path, anchor=turn_index)
```

Required metadata:

- `projection_hints.uuid`
- `projection_hints.source`
- `projection_hints.path`
- `projection_hints.anchor`
- `role`
- `timestamp` (if transcript provides it; otherwise omitted)

Content is preserved verbatim as markdown in the `body.content` section.

---

## 2. Deterministic Segmentation Rules

Extract messages using:

1. **Role headings** marking message boundaries:  
   - `#### You:` → `role=user`  
   - `#### ChatGPT:` → `role=assistant`  
   - Also accept `You:` / `Assistant:` at BOL for robustness.

2. **Message content** is the raw markdown block until the next heading or EOF.

3. **Byte preservation:**  
   - No trimming  
   - No normalization  
   - No re-indentation  
   - No line wrapping  
   - No stripping of whitespace  
   - No formatting re-leveling

4. **Ordering:**  
   - The first detected message is `turn_index = 0`, next is `1`, and so on.

5. **Errors:**  
   - Unknown/malformed role headings → `ValidationError: UnknownRole`  
   - Out-of-order turn indexing indicates importer bug and must fail fast.

This segmentation algorithm is normative for v0.1.

---

## 3. Structural Edges (Structural Mode Only)

A conversation is a linear semantic chain:

```
u0 --next→ u1 --next→ u2 …
```

- `type: semantic`
- `role: next`
- Enforced by the reducer as a strict DAG

Reply annotation edges (`ref`) may be added in future versions but are
**disabled** for v0.1.

---

## 4. Embedded Bundle Handling

By default, embedded structured blocks (BEGIN/END FILE BUNDLE, code fences with
filenames, structured dumps) remain inline text.

If `--extract-embedded` is set:

- each embedded artifact becomes a child node with an extended anchor:  
  `(file_path, turn_index, embedded_index)`
- an annotation edge is created from the utterance to the embedded node.

v0.1 implementation may defer extraction; the contract is defined here for future
expansion.

---

# Event Emission

## Structural Mode

Produce:

### Node Events
```
node_created { id, role, projection_hints, content }
```

### Edge Events
```
edge_created { from=uN, to=u(N+1), type=semantic, role=next }
```

### Optional Embedded Nodes
```
node_created (embedded)
edge_created (utterance → embedded, type=annotation)
```

## Event-Log Mode (MVP)

Produce only:

```
append_message {
  role: user|assistant
  content: <raw_markdown>
}
```

Order is authoritative; identical inputs yield identical event-log slices under
projection identity rules.

---

# Round-Trip Guarantees

- **One node per utterance** (structural mode).  
- **One event per utterance** (event-log mode).  
- **Strict ordering** is preserved in both modes.  
- **UUID stability:** identical input → identical UUIDs.  
- **Content fidelity:** round-trip must be byte-identical for each utterance’s
  raw markdown.  
- **Embedded bundle positions** must remain identical if extraction is enabled.  
- **Provenance extraction** over a conversation bundle yields a replayable
  sublog with no off-bundle leakage.

---

# Out-of-Scope for v0.1

These are explicitly *not* part of the initial projection:

- no threading or reply-chain inference,
- no timestamp inference or normalization,
- no semantic lifting or tag extraction,
- no summarization or rewriting,
- no multi-turn grouping or scene detection,
- no annotation-lifting from quoted content,
- no title/heading inference inside utterance bodies.

v0.1 defines the minimal stable surface for later expansion.

---

# CLI

```
python -m rhizome.tools.conversation_bundle \
  --md conversation.md \
  --out bundle.json \
  [--extract-embedded] \
  [--mode structural|events]
```

`--mode events` defaults to the MVP event-log mode.

---

# Tests (Acceptance)

## pytest

`tests/conversation/test_conversation_projection.py` must cover:

- role detection (You/ChatGPT headings)
- segmentation fidelity (byte preservation)
- UUID stability
- ordering invariants
- event-log mode (`append_message`)
- structural mode (node/edge creation)
- embedded extraction (if implemented)
- malformed headings → rejection

## behave

`features/conversation_projection.feature` must cover:

- Given a cliptools transcript
- When projecting to bundle
- And accepting the bundle
- Then replay produces the correct utterance chain (structural mode)
- And replaying the event-log mode produces the same ordered content

Uses the canonical fixture:

```
tests/data/transcript/cliptools_sample.md
```

---

# Status

- Ready for implementation (v0.1).
- Structural and event-log modes defined.
- MVP fixture locked in for regression coverage.