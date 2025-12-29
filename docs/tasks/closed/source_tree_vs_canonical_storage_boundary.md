# Source-Tree Authority Boundary vs Canonical Serialization

- Category: docs / architecture
- Outcome: explicit boundary between canonical serialization authority and
  source-tree affordance guarantees
- In scope: `docs/design/architecture.md`, `schema/ARCHITECTURE.md`,
  `schema/node.md`, `schema/source-tree-projection.md`
- Out of scope: storage backend changes, projection behavior changes
- Success signal: docs state which artifacts define identity vs affordance

## Goal

Clarify that canonical serialization defines identity, while source-tree defines
human-editable affordances. Source-tree may serialize canonical state, but it
never becomes the authority for semantic identity.

## Context

- Architecture docs treat filesystem structure as affordance, not authority.
- `schema/ARCHITECTURE.md` and `schema/node.md` describe canonical node files.
- Source-tree docs describe materialized node files with paired metadata and
  content.

The boundary to clarify is not “projection vs storage,” but “identity authority
vs affordance serialization.”

## Open questions

- Where does canonical identity live (canonical bytes, node files, or both), and
  how is that stated in architecture docs?
- Are canonical node files an internal storage artifact distinct from
  source-tree materialization, or are they identical representations with
  different semantics?
- If the source-tree materializes canonical node files, what does it mean for
  working-history edits that do not yet reconcile to events?
- How should docs describe colocated storage (canonical bytes stored inside a
  workspace) without implying filesystem authority?

## Deliverables

- A clarified boundary statement (architecture + schema docs) naming the
  authority of canonical serialization and the affordance role of source-tree.
- Updates to wording that currently implies filesystem authority.
