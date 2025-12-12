# Chunk Reason Schema (Draft)

Chunk reasons explain why a chunk exists and where its boundaries came from.
They travel with chunk payloads so reducers, porcelain, and replay can audit
provenance and re-derive spans deterministically. **Semantic roles** (what the
chunk represents) are tracked separately so overlapping chunks can coexist when
they serve different interpretive purposes.

This draft describes the schema; the chunker now emits reasons alongside spans
and content.

## Fields

- `reason_kind` (enum): `symbol` | `heading` | `ast` | `heuristic` |
  `annotation` | `manual`
- `source` (enum): `lsp` | `parser` | `heuristic` | `user`
- `rule_id` (string, optional): identifier for the heuristic or symbol kind
  (e.g., `Section`, `Function`, `paragraph_break`)
- `label` (string, optional): human-readable name (e.g., heading text)
- `range` (object): `{ "start": int, "end": int }` byte offsets in normalized
  text
- `message` (string, optional): short justification or note
- `provenance` (object, optional):
  - `tool` (string)
  - `version` (string, optional)
- `confidence` (number, optional): 0.0–1.0 when a heuristic is used

## Semantics

- Every chunk MUST carry at least one reason.
- Ranges MUST align with the chunk span; multiple reasons may overlap when
  combining symbols and heuristics.
- `reason_kind` describes the type of signal; `source` captures where it came
  from (e.g., LSP `documentSymbol` vs. local parser).
- Folding ranges are NOT reasons; they are optional hints for span derivation.
  The chunker emits folding reasons only when spans come from LSP folding
  capture; otherwise symbols/heuristics provide the reason.

## Semantic Role (Interpretation)

- `semantic_role` (object, optional): interpretive role of the chunk.
  - `kind` (string): e.g., `section`, `list`, `callout`, `summary`.
  - `level` (number, optional): abstraction level or heading depth.
  - `label` (string, optional): human-readable role label.
  - `scope` (string, optional): namespace for role kinds (e.g., `markdown`,
    `projection`, `user`).
- Roles are orthogonal to reasons; they justify overlap when spans coincide but
  roles differ.

## Invariants (Nesting, Overlap, Identity)

- Span is an attribute, not identity: `chunk_id` is derived from content +
  projection origin; identical spans do not imply equivalence.
- Nesting is preferred when roles align (e.g., `section` parent/child); treat
  containment as an edge/relationship, not by inferring from byte ranges.
- Overlap is permitted when semantic roles differ (e.g., `section` vs `callout`
  covering the same lines); do not dedupe solely on span equality.
- Overlap of identical roles and spans should be rejected or reduced at the
  projection layer; emit a single chunk per `(span, semantic_role)` tuple.
- Projections must surface containment vs overlap explicitly (edges or metadata)
  so reducers can reason about structure vs alternative semantic windows.

## Examples

### LSP symbol (Marksman)

```json
{
  "reason_kind": "symbol",
  "source": "lsp",
  "rule_id": "Section",
  "label": "Usage",
  "range": { "start": 0, "end": 42 },
  "provenance": { "tool": "marksman", "version": "2024-12-01" }
}
```

### Heuristic paragraph split

```json
{
  "reason_kind": "heuristic",
  "source": "heuristic",
  "rule_id": "paragraph_break",
  "message": "blank-line-separated paragraph",
  "range": { "start": 42, "end": 98 },
  "confidence": 0.9
}
```

### Human/manual annotation

```json
{
  "reason_kind": "manual",
  "source": "user",
  "label": "Refactor plan",
  "range": { "start": 100, "end": 140 },
  "message": "User-selected block for rewrite"
}
```

## Integration Notes

- Chunker outputs include reasons alongside `chunk_id`, `start`, `end`, and
  `text`. Symbols are primary; folding is optional; heuristics fill gaps.
- Event payloads that materialize chunks should carry reasons to keep replay
  deterministic and auditable (see example payload below).
- Projection tools (Markdown, notebook, conversation) should attach structured
  reasons whenever they segment content; heuristics must name the rule used.
- LSP usage should shift to `documentSymbol` for reasons; folding spans remain
  optional hints and do not satisfy the reason requirement.

### Example event payload (draft)

```json
{
  "type": "chunk_created",
  "doc_identity": "sample_task_doc.md",
  "projection_origin": "markdown",
  "chunk": {
    "chunk_id": "f769d5f1-c251-57a1-ad4d-28e50d122f0c",
    "start": 0,
    "end": 7,
    "text": "Title\n\n",
    "semantic_role": {
      "kind": "section",
      "level": 1,
      "label": "Title",
      "scope": "markdown"
    },
    "reasons": [
      {
        "reason_kind": "symbol",
        "source": "lsp",
        "rule_id": "Section",
        "range": { "start": 0, "end": 7 },
        "provenance": { "tool": "marksman", "version": "2024-12-01" }
      }
    ]
  }
}
```

Fixtures: see `tests/data/lsp_symbols/sample_task_doc_symbols.json` and
`tests/data/chunks/sample_task_doc_symbols.json` for a symbol-backed example;
`tests/data/chunks/sample_task_doc.json` for a heuristic split.
