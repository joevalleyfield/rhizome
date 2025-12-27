# Source-Tree Fallback Representation (Design Stub)

Status: draft design note (informative, non-normative)

Purpose: name acceptable fallback forms when a node type does not map cleanly to
native, human-friendly representation. This preserves universal membership
without overpromising usability.

## Position

- Some node types will be awkward to represent in the source-tree surface.
- Awkward is acceptable; omission is forbidden.
- Fallback representation preserves membership and identity, not necessarily
  usability.
- Fallback representation must not retype nodes into annotations.

## Acceptable Fallback Forms (Non-Exhaustive)

- Opaque blobs stored as files with adjacent metadata.
- Foreign or uninterpreted payloads carried verbatim.
- Lossy display wrappers that preserve the original payload elsewhere as the
  authoritative artifact.

## Non-Goals

- No requirements for a specific serialization or file extension scheme.
- No claims of native accessibility for fallback forms.
- No new projection mechanics or lift rules.
