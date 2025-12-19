# Workspace Root Jurisdiction & Invariants

- Category: Foundations / Provenance
- Depends on: `docs/tasks/closed/source_tree_projection_canonicalization.md`,
  `docs/tasks/closed/porcelain_contract_normalization.md`,
  `docs/tasks/closed/projection_invariants_hardening.md`
- Enables: workspace initialization semantics, tooling that can refuse or fence
  operations outside jurisdiction

## Goal

Define the concept of a Rhizome workspace root as a jurisdictional boundary for
canonical meaning, provenance enforcement, and tool behavior. Establish
invariants and consequences that future tooling (CLI/TUI/agents/lenses) must
respect without prescribing implementation details.

## Motivation

Rhizome currently relies on ambient context (cwd, repo layout, operator intent)
to decide where canonical meaning applies. Without an explicit jurisdiction
boundary, tools can drift into ambiguous or unsafe behavior: admitting events
outside provenance control, treating external data as canonical, or implying
authority where none exists. This task makes the boundary explicit so future
tooling can consistently refuse, fence, or import with provenance.

## Sketch

A Rhizome workspace marks a place where knowledge is allowed to accumulate
without being immediately resolved, discarded, or flattened into a single
narrative. Within its boundary, artifacts are assumed to be related,
provisional, and attributable. The workspace does not promise correctness or
completion; it promises memory, context, and the possibility of return. Outside
the boundary, Rhizome observes cautiously. Inside it, the system is allowed to
care.

## Deliverables

- Definition of “under Rhizome control” for a directory tree, including the
  minimal jurisdictional guarantees provided by a workspace root.
- Explicit boundary rules for provenance: what must be imported, what is inert,
  and what is forbidden without explicit admission.
- Guidance for tool behavior outside a workspace: refuse, no-op, or read-only
  expectations by class of operation.
- Relationship map between workspace root, source-tree canonical projection,
  porcelain admission, and lenses/projections.
- Non-goals section that rules out configuration/UX semantics, identity minting,
  and implicit persistence.

## Core Invariants (draft)

- A workspace root marks the start of Rhizome jurisdiction; content outside the
  boundary is non-canonical and cannot be mutated or admitted without explicit
  import and provenance.
- Jurisdiction applies to meaning, not projection: the root declares where
  canonical meaning is allowed to exist, regardless of which projection/lens is
  active.
- A workspace root does not mint identity, persist data, or authorize writes by
  itself; it only defines where other rules may apply.
- The source-tree canonical projection is only valid within a workspace
  jurisdiction; outside the boundary it is inert and must not claim authority.
- Porcelain admission must refuse to append or mutate outside a workspace root;
  tools may read but cannot claim canonicalization.
- Lenses and projections must treat the workspace boundary as a hard fence: they
  may operate on data under jurisdiction only, and must refuse or sandbox any
  external material until explicitly imported.

## Tooling Expectations (draft)

- Read-only tooling may inspect outside the boundary but must not emit canonical
  events, projections, or provenance claims.
- Any tool that emits events, writes projections, or claims canonical meaning
  must ensure a workspace root exists and scope its operations within it.
- Import pathways must be explicit about provenance (source, actor/tool, and
  boundary crossing), treating external data as untrusted until admitted.

## Relationship Clarifications (draft)

- Workspace root: jurisdiction boundary defining where Rhizome meaning applies.
- Source-tree canonical projection: one projection that is only valid under
  jurisdiction; it does not define jurisdiction.
- Porcelain admission: the gate that enforces jurisdiction for writes; it is the
  execution path for boundary-respecting event admission.
- Lenses/projections: views and transforms that must respect jurisdiction and
  cannot expand or redefine it.

## Non-Goals / Explicit Exclusions

- No UX, CLI, or configuration schema is defined here.
- No “workspace settings” or preference storage.
- No identity creation, key management, or authorization policy.
- No persistence guarantees beyond those already defined by append-only logs and
  canonical projection rules.

## Exit Criteria

- A concise conceptual definition of workspace root and “under Rhizome control.”
- Boundary invariants that future tooling can cite to refuse or fence
  operations.
- Clear relationship statements linking workspace root, source-tree projection,
  porcelain admission, and lenses/projections.
- Explicit non-goals to prevent conflating jurisdiction with configuration or
  identity.

## Outcome

- Captured workspace jurisdiction policy and invariants in
  `schema/workspace-root.md`.
- Clarified projection authority boundaries in `schema/ARCHITECTURE.md`.
- Recorded workspace jurisdiction as a core schema doc in `docs/status.md`.

## Threading (registry and graph fields)

- file_id: workspace_root_jurisdiction
- human_title: Workspace Root Jurisdiction & Invariants
- origin: workspace_init.md (instruction)
- path: docs/tasks/closed/workspace_root_jurisdiction.md
- section: n/a
- depends_on: source_tree_projection_canonicalization,
  porcelain_contract_normalization, projection_invariants_hardening
- enables: workspace initialization semantics, tooling jurisdiction fences
- capabilities: workspace_jurisdiction_boundary
- state: closed
