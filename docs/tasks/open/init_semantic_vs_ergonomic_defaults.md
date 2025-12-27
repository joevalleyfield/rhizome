# Init Semantic vs Ergonomic Defaults

- Category: Workspace / Configuration
- Depends on: (none)
- Enables: (none)

## Motivation

Design decision operationalized: "A workspace exists iff the minimal projection
declaration holds" while "rhizome init should, by default, declare a workspace
immediately" and marker-only states must remain valid but non-default.

The system needs a deliberate split between semantic meaning (boundary markers
are jurisdiction only) and ergonomic behavior (default init yields a usable
workspace).

## Goal

Define and implement `rhizome init` behavior that defaults to a minimal workspace
configuration but supports an explicit marker-only mode.

## Deliverables

- `rhizome init` writes the minimal workspace declaration by default.
- A `--bare` (or equivalent) option that creates only the boundary marker.
- Tests covering default and marker-only init behavior.

## Acceptance criteria

- Default init produces a declared workspace with one complete projection scoped
  to the boundary.
- Marker-only init requires explicit user intent and does not create workspace
  declaration metadata.
- Workspace existence semantics remain unchanged.

## Non-goals

- No new projections or synchrony changes.
- No changes to workspace existence rules beyond init behavior.
