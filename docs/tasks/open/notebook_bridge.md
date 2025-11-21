# Task: Notebook Bridge (v0.9 Arc)

## Goal

Introduce the **non-linear notebook semantics** that map:

```text
cell edits
  → events
  → bundles
  → graph updates
```

This is not UI work — it is **semantic plumbing** that defines how a notebook becomes a Rhizome surface.

## Why This Matters

- Brings Rhizome into daily workflows.
- Provides a living, editable substrate for thought.
- Sets the stage for multi-agent interaction inside notebooks.
- Establishes deterministic replay of notebook sessions.

## Deliverables

### Notebook Adapter Skeleton

`rhizome.notebook.bridge`

Responsibilities:

- Capture cell edits (source text)
- Produce:
  - `node_created`
  - `node_updated`
  - `node_deleted`
  - optional `meta_attached`
- Maintain cell ↔ node mapping
- Assign a bundle (the notebook session) as context

### Serialization Rules

- Each cell becomes a node (type: annotation)
- The notebook itself becomes a bundle
- Cell ordering produces sequence edges

### Tests

- pytest:
  - adapter transforms a simulated set of cell edits into events
- behave:
  - Feature: “Notebook session replay regenerates structure”

## Non-Goals

- No need to integrate with Jupyter UI directly.
- No execution or kernel interaction.
- No layout engine.
