# Selection Surface Schema Contracts

This document enumerates the structural kinds and properties available to
selection on existing projection surfaces. It does not introduce new projections
or schema beyond documenting current contracts.

## Common expectations

- Selection is surface-scoped; kinds and properties are valid only within the
  surface that defines them.
- Surface selection may be explicit (surface-prefixed) or resolved by the
  caller; unknown surfaces are rejected.
- Structural ordering and traversals are projection-defined and deterministic.
- Cross-surface inference is disallowed; composition is explicit.

## Response outline surface

- Surface: response-outline (ephemeral projection)
- Canonical references:
  - src/rhizome/projection/response_outline.py
  - src/rhizome/selection.py
- Structural kinds:
  - section
  - heading
  - paragraph
  - list
  - list_item
  - codeblock
  - blockquote
- Properties:
  - section: ordered children, optional provenance metadata (e.g., source
    heading level)
  - heading: payload (inline text/markup)
  - paragraph: payload (verbatim text)
  - list: ordered children (list_item)
  - list_item: payload (verbatim text)
  - codeblock: payload (verbatim text, optional language hint)
  - blockquote: payload (verbatim text)
- Traversals:
  - ordered child traversal is the default axis
  - descendant traversal is allowed
  - selection never descends into opaque payloads
- Notes:
  - The response outline is a rooted, ordered tree; section is the only node
    that introduces outline hierarchy (list and list_item introduce local
    containment only).
  - Each node is either expanded (children) or opaque (payload), never both.
  - Payload predicates may match a node's payload atomically but never expose
    payload structure or allow traversal.
  - Headings are content nodes, not containers; section nesting is derived from
    heading depth. An implicit root section contains content before the first
    heading.
  - Node kinds represent traversable structural units; semantic intent belongs
    in annotations or predicate-gated selection, not kinds.
  - Selection operates on outline nodes only; it does not reach into the
    response-split parts directly.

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
  - annotation: role, body.content (verbatim preview), projection metadata
  - edge: projection metadata
- Traversals:
  - linear next-edge chain in transcript order
- Notes:
- annotation body content is non-authoritative preview; canonical payload lives
  in Definition nodes or event mode.

## Notebook projection surface

- Surface: notebook (structural mode)
- Canonical reference:
  - schema/notebook-projection.md
- Structural kinds:
  - annotation node: notebook_cell
  - semantic edge: next
- Properties:
  - annotation: cell_type, metadata, body.content (preview), outputs (preview),
    projection metadata
  - edge: projection metadata
- Traversals:
  - linear next-edge chain by cell order
- Notes:
- annotation content/outputs are non-authoritative preview; canonical payload
  lives in event mode.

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
