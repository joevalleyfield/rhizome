# Identity Projection Hardening

- Category: Projection Layer / Validation
- Depends on:
  - universal_projection_identity.md
  - backbone_graph.md
  - reducer_invariant_enforcement.md
- Enables:
  - annotation_overlays.md
  - identity_visual_debugger.md
  - projection_diffing.md

## Goal

Strengthen the Universal Identity projection so it becomes a reliable debugging
surface for node identity, anchor resolution, and reducer correctness. Use the
TUI to surface inconsistencies that aren't obvious from static inspection.

## Deliverables

- Clear labeling for definition/instance/annotation nodes.
- Visual indicators for:
  - anchor nodes
  - child artifact counts
  - annotation counts
  - semantic edge counts
- Stable UUID suffix toggle in the tree.
- Improved navigation ergonomics (expand/collapse, direct focus).
- Detail pane hardened:
  - definition text
  - inbound/outbound semantic edges
  - annotations (names only, no bodies yet)

## Exit Criteria

- Identity projection reliably surfaces:
  - graph shape errors
  - missing anchors
  - identity mis-resolutions
  - reducer inconsistencies
- TUI enables inspecting any node’s identity context cleanly.
