# Task: Markdown ⇄ Bundle Layer (v0.7 Arc)

## Goal

Introduce a reversible bridge between **Markdown documents** and **Bundle structures**.

This is the first major “heuristic” layer — it proposes structure without modifying canonical graph state.

## Why This Matters

- Lets users work in Markdown while Rhizome infers structure.
- Allows design docs to become navigable graphs.
- Establishes the projection pipeline for alternative Markdown views.
- Sets the path toward notebook integration (cells behave much like headings).

## Deliverables

### Phase 1: Markdown → Bundle

Module: `rhizome.markdown`

Functions:

- `parse_markdown_bundle(path: Path) -> BundleProposal`
  - Parses headings.
  - Generates proposed nodes (definition/annotation).
  - Generates proposed edges:
    - layout (doc → section)
    - sequence (section order)
  - Does NOT write node files or mutate the graph.

### Phase 2: Bundle → Markdown Views

- `bundle_to_markdown_outline(bundle) -> str`
- `bundle_to_markdown_toc(bundle) -> str`

### Proposed Node Structure

Nodes derived from Markdown are *annotation nodes*, unless overridden by heuristics.

Example:

```markdown
# Title
## Section A
### Point 1
```

becomes:

- Node(doc)
- Node(section: "Section A")
- Node(point: "Point 1")

### Tests

- pytest:
  - Markdown fixture → bundle proposal
  - bundle → outline
  - bundle → TOC
- behave:
  - Feature: “Simple markdown file becomes a bundle proposal”

## Non-Goals

- No fuzzy heading recognition.
- No execution semantics.
- No automatic acceptance into the BackboneGraph.

### Phase 3: Ingestion (Proposal → Graph)

- **Goal**: Commit a `BundleProposal` to the event log.
- **Functionality**:
  - Iterate through proposed nodes/edges.
  - Emit `node_created` / `edge_created` events.
  - Handle ID stability (reuse existing IDs if matching names found?).
- **CLI**: `rhizome bundle apply --proposal <json>`

### Phase 4: Round-trip Export (Bundle → Markdown)

- **Goal**: Reconstruct a monolithic Markdown document from a Bundle.
- **Functionality**:
  - Traverse bundle structure (using `sequence` edges).
  - Concatenate node bodies.
  - Reconstruct headings based on hierarchy.
- **CLI**: `rhizome bundle export --bundle <yaml> --out <md>`

