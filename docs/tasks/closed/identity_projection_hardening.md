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
- Verified `behave features/viewer.feature` so the viewer CLI flows (graph,
  events, bundle views, and warning output) stay locked in alongside the reducer
  diagnostics.
- Introduced an anchor context summary to the detail pane so origin/path info
  and semantic child/parent counts are surfaced when inspecting nodes.
- Added lightweight heuristics for highlighting orphan annotations, duplicate
  anchors, and dangling edges so warnings are surfaced explicitly in the detail
  pane.
- Each warning now points directly at the reducer/log invariant docs
  (`schema/projection.md`, `schema/reducer.md`) so users know which constraints
  to verify in the log/reducer stack when an anomaly appears.
- Added a `rhizome.tools.viewer warnings` command plus Behave coverage over
  `tests/data/identity_warnings/bad_identity.jsonl` so reducer invariants are
  exercised whenever missing anchors or duplicates surface.
- Warnings now list each source event with its log path/line (e.g.,
  `e-dup-a (tests/data/identity_warnings/bad_identity.jsonl:1)`) so operators
  can jump directly to the offending entry in the JSONL.
- Each warning now also includes the actual JSONL line (e.g.,
  `First duplicate anchor`) so triage can begin without opening a text editor.
- Extended `tests/rhizome_tui/test_projection.py` to assert that identity
  warnings mention the referenced event IDs, their file/line locations, and the
  matching JSONL snippets so the detail pane can fully trace anomalies back to
  their sources.

## Resolution

- Cataloged reducer/log outputs and verified every warning can surface the
  source event, file, line, and snippet so the identity detail pane stays
  actionable.
- Revisited the exit criteria (graph shape errors, missing anchors, identity
  mis-resolutions, reducer inconsistencies, clean node context inspection)
  through projection replay coverage so the TUI reliably surfaces those
  diagnostics.

## Status

- Task complete; the identity projection hardening story is ready for review.

## Technical smells to revisit

- The identity warning helpers now live under
  `rhizome.projection.identity_warnings` and no longer force
  `rhizome.tools.viewer` to depend on `rhizome_tui`. Leave this module in sync
  with any future projection refactors so higher layers can continue sharing the
  same logic without importing UI-specific packages.
- Adding a direct call to `rhizome.tools.viewer warnings` inside `ci-local.sh`
  would bind the local CI script to a fairly heavyweight CLI and make the
  projection diagnostics harder to run in isolation; keep such checks optional
  or split into a dedicated smoke harness instead of botching the main script.
- Any inclination to pull `rhizome_tui` into the viewer CLI should be treated as
  a layer violation: the viewer should stay in `rhizome.tools` and depend only
  on projection primitives so we can reuse the warning heuristics without
  dragging UI-specific packages into backend tooling.
