# Workspace Root Jurisdiction (Policy)

A Rhizome workspace root is an explicit marker that declares jurisdiction over a
filesystem tree. Jurisdiction is the boundary within which canonical meaning,
provenance enforcement, and projection authority are allowed to apply. The
workspace root is not a projection and does not create canonical state by
itself; it is the precondition that makes other rules valid.

## Definitions

- **Workspace root:** An explicit, discoverable marker (a `.rhizome/` directory)
  that defines the start of Rhizome jurisdiction for a directory tree. The
  legacy `.rhizome-root` file remains recognized during migration.
- **Jurisdiction:** The bounded region (root + descendants) where Rhizome
  semantics may claim canonical meaning.
- **Under Rhizome control:** A path that is within jurisdiction and therefore
  eligible for canonical projection, porcelain admission, and provenance
  enforcement.
- **External material:** Any path or artifact outside the workspace
  jurisdiction.
- **Import (boundary crossing):** An explicit act that brings external material
  under jurisdiction with recorded provenance.

## Jurisdiction Invariants

- Jurisdiction is explicit; absence of a workspace root means no canonical
  authority applies to the directory tree.
- Jurisdiction is bounded by the root and its descendants; nothing outside the
  boundary may be treated as canonical without explicit import.
- Nested workspace roots define distinct jurisdictions; tools must treat the
  nearest root as the active boundary and treat crossings as imports.
- The workspace root defines where meaning may be canonical, not how it is
  projected or stored.
- Jurisdiction does not mint identity, persist data, or grant authorization by
  itself; those remain governed by projections, porcelain, and append gates.

## Guarantees of a Workspace Root

- Canonical projections (including the source-tree projection) may operate only
  within jurisdiction.
- Porcelain admission may accept event writes only within jurisdiction.
- Provenance enforcement applies within jurisdiction and requires explicit
  import for external material.
- Lenses and projections may read within jurisdiction but must not expand it.

## Tooling Consequences

- Tools that emit events or claim canonical meaning must refuse to operate
  outside a workspace root.
- Read-only tools may inspect external material but must not attribute canonical
  meaning or provenance to it.
- Import pathways must record boundary crossing in provenance (source, tool,
  actor, and import context).

## Relationship to Other Contracts

- **Source-tree projection:** Canonical only within jurisdiction; the projection
  does not define the boundary.
- **Porcelain admission:** The gate that enforces jurisdiction for writes and
  boundary-crossing imports.
- **Lenses and derived projections:** Must treat jurisdiction as a hard fence;
  they may suggest or emit events only through porcelain within the boundary.

## Non-Goals

- No CLI, UX, or configuration schema is defined here.
- No workspace preferences, settings, or metadata storage are implied.
- No identity minting, authorization, or key management is established.
- No persistence guarantees beyond existing append-only and projection rules.
