# Node Schema v0

This document specifies the canonical on-disk representation of a Rhizome
**Node** for Schema v0. Node files are deterministic, stable across round-trips,
and serve as the atomic units of the Backbone Graph when serialized. This
canonical serialization is a storage artifact and does not grant filesystem
authority; it may be partial, compacted, regenerated, or lazily updated. A
projection surface (including source-tree) may materialize these files, but it
does not define identity. Canonical node files are expected to reside under
`.rhizome/` as internal storage, not as a user-facing surface.

The intent is to be precise enough that:

- two independent implementations can serialize/deserialize the same node
  without changing its meaning, and
- replay over an event log yields identical graph state on all backends.

---

## 1. Overview

A Node represents a single entity in the Backbone Graph. There are three
first-class node types:

- `definition` – canonical unit of knowledge (conceptual, structural, or
  executable)
- `instance` – particular application of a definition (call-site, composition,
  structural use)
- `annotation` – commentary, metadata, layout, or narrative

All nodes share a common envelope and differ only in conventions for `semantic`
and `body`.

---

## 2. Top-Level Fields

Canonical node files MUST be UTF-8 encoded YAML documents with the following
top-level keys:

```yaml
type: definition | instance | annotation
id: <uuid-v4-string>
name: <string?>

semantic: <SemanticSection>
body: <BodySection>
meta: <MetaSection>
```

### 2.1 `type`

- REQUIRED.
- One of: `definition`, `instance`, `annotation`.
- Drives how the node participates in semantic and annotation graphs but does
  not change the envelope structure.

### 2.2 `id`

- REQUIRED.
- Globally unique identifier for this node.
- MUST be a UUID (v4 recommended) encoded as a lowercase string.
- MUST remain stable for the lifetime of the node; all events and edges refer to
  nodes by `id`.

### 2.3 `name`

- OPTIONAL.
- Human-readable label for the node.
- SHOULD be stable across minor refactors; use `meta.tags` for ad-hoc labels.

### 2.4 Deterministic Key Order

For Schema v0, the canonical key order within a node file is:

```text
type
id
name
semantic
body
meta
```

Serializers SHOULD emit keys in this order to minimize spurious diffs.

---

## 3. `semantic` Section

The `semantic` section captures structural information used by reducers. It is
the only place where semantic edges appear inside a node.

```yaml
semantic:
  inputs: <InputPort[]> # may be empty
  outputs: <OutputPort[]> # may be empty
  edges: <SemanticEdge[]> # semantic edges only
```

### 3.1 `InputPort`

Each entry in `inputs` describes a logical input to the node:

```yaml
- name: <string>
  type: <string?>
  description: <string?>
```

- `name` – REQUIRED, stable identifier for the input.
- `type` – OPTIONAL, free-form type descriptor (e.g. `float`, `NodeID`, `Text`).
- `description` – OPTIONAL, human-readable explanation.

### 3.2 `OutputPort`

Each entry in `outputs` mirrors the structure of `InputPort`:

```yaml
- name: <string>
  type: <string?>
  description: <string?>
```

### 3.3 `SemanticEdge`

Semantic edges express relationships between nodes at the semantic layer.

```yaml
- kind: semantic
  to: <uuid-v4-string> # target node id
  role: <string?> # e.g. "refines", "implements", "uses"
```

- `kind` – REQUIRED, MUST be `semantic` for all entries in `semantic.edges`.
- `to` – REQUIRED, target node `id`.
- `role` – OPTIONAL, free-form relation label.

**Semantic DAG constraint:**  
Across all nodes, the induced subgraph of `semantic` edges MUST be acyclic.
Validation may occur at graph level; individual node files do not enforce this
in isolation.

### 3.4 Type-Specific Conventions

- `definition` nodes typically define `inputs` and `outputs` and have zero or
  few outgoing `semantic` edges.
- `instance` nodes commonly reference one or more `definition` nodes via
  `semantic.edges`.
- `annotation` nodes MAY omit `inputs` and `outputs` entirely and instead
  reference other nodes via annotation edges (to be modeled at the edge/event
  level).

---

## 4. `body` Section

The `body` section holds free-form content. Semantics are derived from explicit
structure, not from `body.content`.

```yaml
body:
  format: markdown | python | json | ast | text | <other>
  content: |
    <arbitrary text/markdown/code>
```

### 4.1 `format`

- REQUIRED.
- Describes the representation of `content` for tooling and viewers.
- Recommended values include: `markdown`, `python`, `json`, `ast`, `text`.

### 4.2 `content`

- REQUIRED.
- Multiline block scalar containing the node's body.
- No semantic guarantees are made about the content in Schema v0; higher layers
  may parse it heuristically but MUST NOT treat those heuristics as canonical.

---

## 5. `meta` Section

Metadata about the node that does not affect core semantics.

```yaml
meta:
  tags: <string[]>
  created: <timestamp>
  modified: <timestamp>
  role: <string?> # annotation role (e.g. comment, hint)
  state: <string?> # lifecycle hint (e.g. draft, published, resolved)
  thread: <string?> # grouping identifier for related annotations
  projection_hints: <ProjectionHints?>
  order: <OrderKey?>
  lineage: <LineageRef?>
```

### 5.1 `tags`

- OPTIONAL.
- List of short, free-form labels useful for search and grouping.

### 5.2 `created` and `modified`

- OPTIONAL but RECOMMENDED.
- ISO 8601 timestamps in UTC (e.g. `2025-11-17T17:24:00Z`).
- These fields MAY be updated outside the event log for practical reasons, but
  durable semantics remain anchored in events.

### 5.3 Annotation Metadata Fields

These fields are primarily used by `type: annotation` nodes but MAY be set on
other node types when projections attach auxiliary metadata:

```yaml
meta:
  role: <string?>
  state: <string?>
  thread: <string?>
  projection_hints:
    source: <string?>
    path: <string?>
    anchor: <string?>
  order:
    position: <integer?>
    key: <string?>
  lineage:
    parent: <uuid-v4-string?>
    thread: <string?>
```

- `role` – OPTIONAL. Describes the purpose of the annotation (e.g. `comment`,
  `review`, `hint`).
- `state` – OPTIONAL. Lifecycle hint (e.g. `draft`, `published`, `resolved`).
- `thread` – OPTIONAL. Identifier for grouping related annotations.
- `projection_hints` – OPTIONAL. Anchors an annotation to a projection origin,
  path, and anchor to keep attachments stable across reprojection.
- `order` – OPTIONAL. Deterministic ordering hints when multiple annotations
  target the same node; reducers sort by `position`, then `key`, then `id`.
- `lineage` – OPTIONAL. Advisory links to prior annotations; tools SHOULD
  preserve `parent` when replacing an annotation.

---

## 6. Example: Definition Node

This example mirrors `examples/simple_flow/compute_velocity.yaml` and conforms
to Schema v0.

```yaml
type: definition
id: "e63f5c4f-6ba3-4c7b-ac91-1f27f1eadd55"
name: "compute_velocity"

semantic:
  inputs:
    - name: position
      type: float
    - name: time
      type: float
  outputs:
    - name: velocity
      type: float
  edges: []

body:
  format: python
  content: |
    def compute_velocity(position, time):
        """
        Simple example function for a Rhizome definition node.
        """
        return position / time

meta:
  tags: ["physics", "demo"]
  created: "2025-11-17T17:24:00Z"
  modified: "2025-11-17T17:24:00Z"
```

---

## 7. Future Extensions

Later schema versions may add optional fields such as `version`, richer
provenance metadata, or per-port constraints. Schema v0 intentionally keeps the
Node surface minimal so the event and edge schemas can stabilize around it.
