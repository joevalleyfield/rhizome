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

## Progress

- Added anchor diagnostics, attachment stats, and enriched detail sections
  (definition text, semantic edge lists, annotation names) to the identity
  projection rendering helpers (`src/rhizome_tui/projection.py`).
- Extended the TUI with expand/collapse, focus controls, and a UUID-suffix
  toggle plus refreshed status instructions so the projection tree stays
  navigable (`src/rhizome_tui/app.py`).
- Updated projection tests to match the new labels/detail output and verified
  `python -m pytest tests/rhizome_tui/test_projection.py`.
- Introduced an anchor context summary to the detail pane so origin/path info
  and semantic child/parent counts are surfaced when inspecting nodes.
- Added lightweight heuristics for highlighting orphan annotations, duplicate
  anchors, and dangling edges so warnings are surfaced explicitly in the detail
  pane.
- Each warning now points directly at the reducer/log invariant docs
  (`schema/projection.md`, `schema/reducer.md`) so users know which constraints to
  verify in the log/reducer stack when an anomaly appears.
- Added a `rhizome.tools.viewer warnings` command plus Behave coverage over
  `tests/data/identity_warnings/bad_identity.jsonl` so reducer invariants are
  exercised whenever missing anchors or duplicates surface.
- Warnings now list each source event with its log path/line (e.g.,
  `e-dup-a (tests/data/identity_warnings/bad_identity.jsonl:1)`) so operators can
  jump directly to the offending entry in the JSONL.
- Each warning now also includes the actual JSONL line (e.g., `First duplicate
  anchor`) so triage can begin without opening a text editor.

## Next steps

- Continue cataloging reducer/log outputs so each warning can surface the exact
  event/log entry (IDs, file locations) that caused the anomaly for quicker triage.

## Technical smells to revisit

- The identity warning helpers now live under `rhizome.projection.identity_warnings`
  and no longer force `rhizome.tools.viewer` to depend on `rhizome_tui`. Leave
  this module in sync with any future projection refactors so higher layers can
  continue sharing the same logic without importing UI-specific packages.
