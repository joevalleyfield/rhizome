# Projection Identity Path Portability Audit

Status: draft audit note (informative, non-normative)

## Purpose

Inventory where projection identity depends on path semantics and assess
portability risks relative to the DPR position that path-stable or host-stable
identity is not guaranteed.

Anchor from `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Path-stable or host-stable identity." (listed under non-guarantees)

## Inventory (current schemas)

### Source-tree projection

Source: `schema/source-tree-projection.md`

- Anchor tuple uses a **workspace-relative path** to the metadata file:
  `(source_tree, path, anchor)`.
- Paths are explicitly described as "workspace-relative."

Portability notes:

- Workspace-relative anchors avoid host-specific absolute paths.
- Portability depends on consistent workspace-relative layouts.

### Conversation projection

Source: `schema/conversation-projection.md`

- Anchor UUID derives from
  `anchor_uuid("conversation", <absolute-input-path>, <turn-index>)`.
- `<absolute-input-path>` is "normalized via the universal projection identity."

Portability notes:

- Absolute input paths introduce host/mount dependence unless normalization
  explicitly collapses them to a portable form.
- The schema references normalization but does not specify the portability
  contract in this document.

### Notebook projection

Source: `schema/notebook-projection.md`

- Anchor UUID derives from `anchor_uuid("notebook", <absolute-path>, <i>)`.
- `<absolute-path>` is "normalized via universal projection identity."

Portability notes:

- Same host-path coupling risk as conversation projection.
- Normalization semantics are not spelled out here.

## Observations

- The source-tree projection anchors are workspace-relative and align with a
  portability stance.
- Conversation and notebook projections explicitly use absolute paths (even if
  normalized), which may conflict with portability expectations unless the
  normalization layer is explicitly workspace-relative or otherwise portable.

## Questions for follow-up

- Where is the universal projection identity normalization specified, and does
  it preserve portability across host/mount changes?
- Should conversation/notebook projections be reframed in terms of
  workspace-relative sources when operating under a workspace boundary?
- Is there a need for a boundary-relative path token distinct from a filesystem
  absolute path in projection metadata?

## Non-goals

- No changes to projection schemas or identity rules.
- No implementation or normalization mechanics.
