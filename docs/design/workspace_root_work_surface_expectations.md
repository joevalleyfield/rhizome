# Workspace Root Work-Surface Expectations

These expectations describe how tools should sense and respect workspace
jurisdiction without introducing new semantics.

## Editor / LSP

- Detect the nearest workspace root for any file it indexes or edits with
  canonical meaning.
- Refuse or fence actions that would emit events or imply canonical meaning
  outside jurisdiction.
- Allow read-only inspection of external material without attributing provenance
  or canonical status.

## CLI / TUI

- Refuse to write events or claim canonical meaning outside a workspace root.
- Treat nested roots as hard boundaries and require explicit import to cross
  them.
- Surface boundary crossings as part of the operation context without adding new
  flags or configuration.

## Agent / Automation

- Locate and respect the nearest workspace root before emitting events or
  transforming state.
- Treat external material as inert until explicitly imported with provenance.
- Fail closed when no workspace root is discoverable.

## Non-Goals

- No new schema, CLI design, UX flows, or configuration formats.
- No changes to projection, porcelain, identity, authorization, or persistence
  semantics beyond `schema/workspace-root.md`.
