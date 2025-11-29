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

## Implementation Design

### Data Structures

We will introduce a lightweight representation of a Notebook session that can be mapped to Rhizome primitives.

```python
@dataclass
class NotebookCell:
    id: str
    cell_type: str  # "code" | "markdown"
    source: str
    # execution_count: int | None  # Future consideration

@dataclass
class NotebookSession:
    id: str  # UUID for the session/bundle
    cells: List[NotebookCell]
    name: str | None = None
```

### Event Mapping Strategy

The `NotebookBridge` will transform a `NotebookSession` into a stream of events:

1.  **Session Bundle**: The session itself is treated as a **Bundle**.
    *   We may emit a `node_created` for the bundle if we represent bundles as nodes (currently bundles are just YAML files, but the task implies "The notebook itself becomes a bundle").
    *   *Clarification*: For now, we will treat the notebook as a *context* that generates a Bundle definition.

2.  **Cell Nodes**:
    *   Type: `annotation`
    *   ID: Deterministic UUID based on cell content + session ID (or random if we want mutable history). *Decision*: Use random UUIDs for new cells, or stable IDs if the notebook format provides them.
    *   Body: Cell source content.
    *   Meta: `notebook_cell_type` tag.

3.  **Structure**:
    *   **Sequence Edges**: `cell_N` -> `next` -> `cell_N+1`.
    *   **Containment**: The Bundle definition will list all cell Node IDs.

### Module Structure

```text
src/rhizome/notebook/
├── __init__.py
└── bridge.py       # Core adapter logic
```

### Proposed API

```python
def session_to_events(session: NotebookSession) -> List[EventDict]:
    """
    Transform a notebook session into a list of Rhizome events.
    - Creates nodes for each cell.
    - Creates sequence edges between cells.
    - Returns a list of events to be appended to the log.
    """
```

### Verification Plan

1.  **Unit Tests (`tests/notebook/test_bridge.py`)**:
    *   Create a dummy `NotebookSession`.
    *   Verify `session_to_events` produces correct `node_created` and `edge_created` events.
    *   Assert metadata carries `notebook:<id>` tags and positional `order` for cells.
    *   Verify sequence edges link cells correctly.

2.  **Behavior Tests (`features/notebook.feature`)**:
    *   Scenario: Ingesting a simple notebook.
    *   Given a notebook with 2 cells.
    *   When mapped to events.
    *   Then the graph contains 2 annotation nodes.
    *   And the nodes are linked sequentially.
    *   And nodes include the session tag and ordered metadata to preserve notebook ordering.

## Implementation Plan (ready to execute)

- [x] **Schema alignment**: Confirm `schema/event.md` and `schema/projection.md` fields needed for notebook events (bundle context, annotation nodes, sequence edges). Add any missing example payloads if gaps appear during implementation.
- [x] **Adapter scaffolding**: Create `src/rhizome/notebook/bridge.py` with `NotebookCell`, `NotebookSession`, and `session_to_events` plus helpers for deterministic IDs and ordering metadata.
- [x] **Unit coverage**: Add `tests/notebook/test_bridge.py` covering event emission for create/update/delete, bundle context tagging, and sequence edges.
- [x] **Behave scenario**: Add `features/notebook.feature` + steps asserting replay regenerates two-cell structure with ordering and session annotations.
- [x] **Docs touch-up**: Backfill any new semantics into `README.md` / `schema` references (e.g., bundle-as-context note for notebooks).
- [x] **Wire into flows**: `python -m rhizome.tools.notebook_bridge --in notebook.ipynb --log events.jsonl` bridges sessions (with optional `--prev` for diffs) and appends events to the log.

Status: Ready to close (bridge adapter, CLI, tests, docs done).
