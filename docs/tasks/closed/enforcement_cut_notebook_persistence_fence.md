# Enforcement Cut: Fence Notebook Direct Persistence

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing notebook-driven persistence
  that bypasses porcelain.
- Scope: Notebook export/save flows that write directly to source-tree files
  without porcelain mediation.
- Authority removed: Direct file writes from notebook projection; all notebook
  edits must emit validated porcelain events targeting the source-tree; no
  identity minting or implicit persistence outside that path.
- Success signal: Notebook workflows can no longer persist or remint authority
  outside porcelain; source-tree remains sole canonical projection.

## Outcome

- Notebook bridge CLI now routes through porcelain `apply_batch`, stamping
  actor/tool/version provenance and dropping direct log writes.
- BDD scenario updated to compare CLI/API parity while ignoring required
  provenance stamps, keeping enforcement intact.

## Exit Criteria

- Direct notebook writes are fenced or removed; only porcelain-mediated events
  reach the source-tree.
- No residual identity/persistence pathways remain in notebook projection;
  change is irreversible by intent.
- Invariants re-baselined to confirm source-tree authority holds.

## Constraints / Discipline

- Single enforcement cut only; no batching or API redesign.
- Irreversible demotion; no undo once landed.
- Task does not perform audits; assumes the violating pathway is already
  identified.

## Threading (registry and graph fields)

- file_id: enforcement_cut_notebook_persistence_fence
- human_title: Enforcement Cut: Fence Notebook Direct Persistence
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_notebook_persistence_fence.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
