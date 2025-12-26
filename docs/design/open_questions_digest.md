# Open Questions Digest (Design)

Status: working discussion index (informative, non-normative)

Purpose: consolidate open questions across design notes into a single artifact
for discussion and sequencing. This digest does not add new questions; it
captures what is already recorded elsewhere.

## Workspace configuration and existence

### Should projection declaration be required to recognize a workspace instance

or is the boundary marker sufficient for jurisdiction but not existence?

Context:

- "A workspace exists only if at least one projection is declared."
- "A Rhizome workspace root is an explicit marker that declares jurisdiction
  over a filesystem tree."
- Resolved: boundary marker establishes jurisdiction only; workspace existence
  requires at least one declared projection and is an environmental fact.

### How should tools behave when a boundary is present but no projections are

declared (refuse, warn, or treat as read-only)?

Context:

- "Boundary policy assumes a workspace can exist via a marker alone."
- "A workspace exists only if at least one projection is declared."
- Resolved: a boundary-only context is not a workspace; tools should not act as
  a workspace without at least one declared projection.

### Where should configuration facts live in the documentation tree (design note

vs schema adjunct)?

Context:

- "Workspace configuration is the set of environmental facts that describe how a
  workspace instance is situated and which projections are declared to interpret
  its event substrate."
- "Existing schema documents do not define a concrete "configuration" artifact
  or registry."
- This remains unresolved because configuration is described conceptually but
  not placed within the documentation structure.

### Should boundary policy references include explicit mention of configuration

as environmental context?

Context:

- "Configuration can change without implying a semantic change. Conversely,
  events can occur without changing configuration."
- "The workspace root is not a projection and does not create canonical state by
  itself; it is the precondition that makes other rules valid."
- This remains unresolved because boundary policy does not explicitly call out
  configuration as environmental context.

## Projection declaration and completeness

### Should the registry be treated as an explicit artifact or as an inferred

environmental fact?

Context:

- "Projection declaration is the act (or fact) of naming which projection
  surfaces are in scope for a workspace instance."
- "Workspace configuration is the set of environmental facts."
- This remains unresolved because the declaration is framed as a fact but not
  defined as an explicit artifact.

### How should projection declaration interact with portability expectations and

path-relative identity?

Context:

- "Projection declaration is the act (or fact) of naming which projection
  surfaces are in scope for a workspace instance."
- "Path-stable or host-stable identity." (listed under non-guarantees)
- This remains unresolved because declaration scope and portability constraints
  are not yet reconciled.

### What minimal information is required to make declaration meaningful without

committing to a storage format?

Context:

- "Projection declaration is the act (or fact) of naming which projection
  surfaces are in scope for a workspace instance."
- "Workspace configuration is the set of environmental facts that describe how a
  workspace instance is situated and which projections are declared to interpret
  its event substrate."
- This remains unresolved because declaration needs clarity without implying a
  concrete storage layout.

### What indicators should signal completeness in documentation (conceptual

markers vs. formal declarations)?

Context:

- "Complete projections provide a full snapshot representation of the workspace
  content."
- "The source-tree projection (Pₛ) is globally complete."
- "Each projection's role is declared (complete vs incomplete), with at least
  one complete projection required for full workspace capability."
- This remains unresolved because the documentation does not define how
  completeness should be signaled beyond the role declaration requirement.

### How should a workspace instance convey which projections are complete without

binding it to a single surface?

Context:

- "Normally n = 1 at any given time (contingent, not axiomatic)."
- "Any other projection that achieves the same completeness is equally
  authoritative by construction."
- "Each projection's role is declared (complete vs incomplete), with at least
  one complete projection required for full workspace capability."
- This remains unresolved because completeness can be plural in principle but is
  not yet represented in workspace context.

## Projection identity portability

### Where is the universal projection identity normalization specified, and does

it preserve portability across host/mount changes?

Context:

- "`absolute-path` is normalized via universal projection identity."
- "Path-stable or host-stable identity." (listed under non-guarantees)
- This remains unresolved because the normalization contract is referenced but
  not specified in a way that makes portability clear.

### Should conversation/notebook projections be reframed in terms of

workspace-relative sources when operating under a workspace boundary?

Context:

- "Anchor UUIDs derive from:
  `anchor_uuid("conversation", absolute-input-path, turn-index)`."
- "For a given notebook `path` and cell index `i`, the projection UUID is:
  `anchor_uuid("notebook", absolute-path, i)`."
- This remains unresolved because current identity rules use absolute paths even
  when a workspace boundary exists.

### Is there a need for a boundary-relative path token distinct from a

filesystem absolute path in projection metadata?

Context:

- "A workspace root is an explicit marker that declares jurisdiction over a
  filesystem tree."
- "Path-stable or host-stable identity." (listed under non-guarantees)
- This remains unresolved because portability constraints suggest a boundary-
  relative token but no such token is defined.

## Boundary normalization

### Should the boundary-relative form be an opaque token, a normalized relative

path, or a structured tuple?

Context:

- "Normalize root comparisons by converting inputs to a boundary-relative form
  before equality checks."
- "The workspace root is an explicit marker that declares jurisdiction over a
  filesystem tree."
- This remains unresolved because the boundary-relative representation has not
  been specified.

### How should nested workspace roots be represented to preserve jurisdiction

ordering without host paths?

Context:

- "Nested workspace roots define distinct jurisdictions; tools must treat the
  nearest root as the active boundary."
- "Path-stable or host-stable identity." (listed under non-guarantees)
- This remains unresolved because nested ordering needs a portable encoding.

### Which layers (resolution, porcelain, projection tooling) should normalize

the boundary comparison?

Context:

- "Tools that emit events or claim canonical meaning must refuse to operate
  outside a workspace root."
- "Normalize root comparisons by converting inputs to a boundary-relative form
  before equality checks."
- This remains unresolved because the normalization layer is not assigned.

## Fidelity and semantic scars

### Should scars be represented as metadata, standalone artifacts, or narrative

notes in future designs?

Context:

- "Information loss is acceptable if it leaves a semantic scar."
- "Provenance gaps are normal and may be filled in or elided later."
- This remains unresolved because the representation of scars is not defined.

### How should scars interact with replay, auditing, or projection round-trips?

Context:

- "Information loss is acceptable if it leaves a semantic scar."
- "Invalid or inconsistent meaning is represented in the object graph rather
  than suppressed."
- This remains unresolved because scars are conceptual and not tied to replay or
  audit mechanics.

## Stewardship and substrates

### Whether event-only substrates should ever exist outside a workspace context

Context:

- "Whether event-only substrates should ever exist outside a workspace context."
- "Jurisdiction is explicit; absence of a workspace root means no canonical
  authority applies to the directory tree."
- This remains unresolved because the DPR raises the question without a policy
  resolution.

## Notes

- This digest is intentionally shallow; refer to the source documents for
  context and rationale.
