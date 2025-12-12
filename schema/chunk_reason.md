# Chunk Reason Schema (Draft)

Chunk reasons explain why a chunk exists and where its boundaries came from.
They travel with chunk payloads so reducers, porcelain, and replay can audit
provenance and re-derive spans deterministically.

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

- Chunker outputs should include reasons alongside `chunk_id`, `start`, `end`,
  and `text`.
- Event payloads that materialize chunks should carry reasons to keep replay
  deterministic and auditable.
- Projection tools (Markdown, notebook, conversation) should attach structured
  reasons whenever they segment content; heuristics must name the rule used.
- LSP usage should shift to `documentSymbol` for reasons; folding spans remain
  optional hints and do not satisfy the reason requirement.
