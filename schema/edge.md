# Edge Schema v0

This document specifies the canonical representation of **Edges** in Rhizome for
Schema v0. While nodes may embed some semantic edges in their `semantic`
sections, the Edge schema defines standalone edge records used for graph-level
operations, validation, and alternative storage backends.

Edges connect nodes in one of several typed layers:

- `semantic` – forms a DAG
- `annotation` – may contain cycles
- `layout` – view/UI-only, may contain cycles
- `meta` – provenance and auxiliary edges, may contain cycles

---

## 1. Edge Record

An edge is represented as a single YAML or JSON object with the following
fields:

```yaml
id: <uuid-v4-string>
type: semantic | annotation | layout | meta

from: <uuid-v4-string> # source node id
to: <uuid-v4-string> # target node id

role: <string?>
weight: <number?>
meta: <EdgeMeta?>
```

### 1.1 `id`

- REQUIRED.
- Globally unique identifier for this edge.
- MUST be a UUID (v4 recommended) encoded as a lowercase string.

### 1.2 `type`

- REQUIRED.
- One of `semantic`, `annotation`, `layout`, `meta`.
- Determines the constraints applied to the edge (see Section 2).

### 1.3 `from` and `to`

- REQUIRED.
- `from` – source node `id`.
- `to` – target node `id`.
- Both MUST reference valid Node IDs in the Backbone Graph for the edge to be
  considered valid.

### 1.4 `role`

- OPTIONAL.
- Free-form relation label. Examples: `refines`, `implements`, `uses`,
  `annotates`, `positions`, `derives_from`.

### 1.5 `weight`

- OPTIONAL.
- Numeric weight for ranking or layout algorithms. Semantic meaning is left to
  consumers; Schema v0 does not interpret it.

### 1.6 `meta`

Optional metadata about the edge.

```yaml
meta:
  tags: <string[]>
  created: <timestamp>
  modified: <timestamp>
  source: <string?> # e.g. "heuristic", "manual", "import:pandoc"
```

- `tags` – OPTIONAL list of labels useful for search and tooling.
- `created` / `modified` – OPTIONAL ISO 8601 UTC timestamps.
- `source` – OPTIONAL provenance string indicating how this edge was created.

Canonical key order for an edge record is:

```text
id
type
from
to
role
weight
meta
```

---

## 2. Layer-Specific Constraints

Different edge types participate in different invariants.

### 2.1 Semantic Edges

Semantic edges form the backbone semantic DAG.

- For all edges where `type: semantic`, the induced graph across all nodes MUST
  be acyclic.
- Semantic edges SHOULD correspond to stable, meaning-bearing relationships:
  refinement, implementation, dependency, etc.

Validators MAY compute reachability over semantic edges to enforce the DAG
constraint. Individual edge records do not encode any cycle-breaking mechanism.

### 2.2 Annotation Edges

- `type: annotation` edges are free to form cycles.
- Common use cases include: comments attached to nodes, narrative threading, or
  cross-cutting views.
- Annotation edges may originate from annotation nodes (for example, review
  comments) and target definition/instance nodes without affecting semantic DAG
  constraints.
- Annotation nodes typically use `body.format: markdown` and may tag views via
  `meta.tags` (e.g., `layout:<view>`).
- Provenance-focused annotation edges should follow
  `schema/edge_annotation.yaml`. That schema requires `role` to be one of
  `annotates`, `derived_from`, `executed_from`, or `references` so reducers,
  projections, and viewers can reason explicitly about origin, derivation,
  execution, and cross references without interfering with the semantic DAG.

### 2.3 Layout Edges

- `type: layout` edges are view-specific and MAY be ignored by semantic
  reducers.
- They MAY form cycles and MAY reference nodes that exist only in a particular
  view configuration.
- Layout edges often connect to a view "canvas" node to anchor overlays without
  influencing semantic relationships.

### 2.4 Meta Edges

- `type: meta` edges capture provenance or auxiliary relationships (e.g.
  "generated from", "imported with").
- No global invariants are imposed in Schema v0 beyond requiring valid node
  references.

---

## 3. Example Edge Records

### 3.1 Semantic Edge (Instance → Definition)

```yaml
id: "7d3ce44e-9f8e-4a62-8b1d-0a1a3e6f9b21"
type: semantic

from: "0c49109e-0c5f-4a3f-b0d9-3accc5f0caaa" # instance node id
to: "e63f5c4f-6ba3-4c7b-ac91-1f27f1eadd55" # compute_velocity definition

role: "uses"
weight: 1.0
meta:
  tags: ["demo"]
  created: "2025-11-17T18:00:00Z"
  modified: "2025-11-17T18:00:00Z"
  source: "manual"
```

### 3.2 Annotation Edge (Comment → Target)

```yaml
id: "35f6b0a4-58dc-4cae-a4ac-4b6a6f1f9c41"
type: annotation

from: "c72483d6-6a8d-4f64-92d9-97f2f7b3f2d3" # annotation node id
to: "e63f5c4f-6ba3-4c7b-ac91-1f27f1eadd55" # compute_velocity

role: "comment_on"
meta:
  tags: ["review"]
  source: "manual"
```

---

## 4. Relationship to Node-Embedded Edges

Schema v0 allows simple semantic relationships to be embedded directly in a
node's `semantic.edges` list (see `schema/node.md`). These edges are logically
equivalent to standalone `type: semantic` edge records whose `from` field is the
containing node's `id`.

Backends MAY materialize node-embedded edges as standalone edge records for
validation or indexing. Implementations SHOULD avoid duplicating edges: either
store them in node files or in separate edge records, but treat them as the same
underlying concept.

Future schema versions MAY standardize a single storage form.
