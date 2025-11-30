# Notebook Bridge Identity + Semantics Upgrade

- Category: Seam D
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md
- Enables: porcelain_contract_normalization.md, viewer_snapshot_determinism.md, flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Adopt projection UUID identity for every cell and expand notebook event semantics to reflect structural and execution changes.

## Deliverables

- Projection UUID identity applied to all cells.
- Expressive event types: `cell_moved`, `cell_reordered`, `cell_split`, `cell_merge`, `cell_output_updated`.
- Distinguish content updates vs ordering vs delete vs move.
- Optional execution lineage metadata carried through events.
- (High value) Validate notebook events through bundle acceptance pipelines.

## Acceptance

- Notebook import/export and event tests cover new event families and UUID identity.
- Bundle acceptance (where applied) rejects malformed notebook events with clear errors.
