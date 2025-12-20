# Selection Surface Schema Contracts

This document enumerates the structural kinds and properties available to
selection on existing projection surfaces. It does not introduce new projections
or schema beyond documenting current contracts.

## Common expectations

- Selection is surface-scoped; kinds and properties are valid only within the
  surface that defines them.
- Structural ordering and traversals are projection-defined and deterministic.
- Cross-surface inference is disallowed; composition is explicit.

## Response outline surface

- Surface: response-outline (ephemeral projection)
- Canonical references:
  - src/rhizome/projection/response_outline.py
  - src/rhizome/selection.py
- Structural kinds:
  - section
  - item
- Properties:
  - section: title, index (1-based in selection)
  - item: item_type (prose | list | code), content summary, index
  - item labels: optional labels attached to items (ex: `example`)
- Traversals:
  - section -> ordered items
  - outline order is deterministic by projection output sequence
- Notes:
  - Node kinds represent traversable structural units; semantic intent belongs
    in annotations or predicate-gated selection, not kinds.
  - Selection operates on outline sections/items only; it does not reach back
    into the response-split parts directly.

## Response split surface

- Surface: response-split (ephemeral projection)
- Canonical references:
  - src/rhizome/projection/response_split.py
- Structural kinds:
  - ResponsePart
- Properties:
  - part_type (code | prose | list)
  - content (verbatim slice)
  - source_response_id
- Traversals:
  - parts are ordered by appearance in the source response

## Conversation projection surface

- Surface: conversation (structural mode)
- Canonical reference:
  - schema/conversation-projection.md
- Structural kinds:
  - annotation node: conversation_message
  - semantic edge: next
- Properties:
  - annotation: role, body.content (verbatim), projection metadata
  - edge: projection metadata
- Traversals:
  - linear next-edge chain in transcript order

## Notebook projection surface

- Surface: notebook (structural mode)
- Canonical reference:
  - schema/notebook-projection.md
- Structural kinds:
  - annotation node: notebook_cell
  - semantic edge: next
- Properties:
  - annotation: cell_type, metadata, body.content, outputs, projection metadata
  - edge: projection metadata
- Traversals:
  - linear next-edge chain by cell order

## Source-tree projection surface

- Surface: source_tree
- Canonical references:
  - schema/source-tree-projection.md
  - src/rhizome/projection/source_tree.py
- Structural kinds:
  - node: canonical node types with source-tree projection hints
  - annotation edge role: section
  - annotation edge role: next
- Properties:
  - node: id, type, tags, meta.projection_hints (source, path, anchor, uuid)
  - edge: role, projection metadata
- Traversals:
  - section edges form a tree mirroring directories
  - next edges order siblings deterministically

## Disallowed cross-surface inference

- Selection must not treat one surface's kinds as valid on another surface.
- Selection must not traverse between surfaces without explicit composition.
