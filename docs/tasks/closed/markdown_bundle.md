# Task: Markdown ⇄ Bundle Layer (v0.7 Arc) — Closed

## Outcome

Markdown is now a first-class authoring surface with a reversible bridge:

- `parse_markdown_bundle` parses headings/frontmatter → bundle proposals
  (annotation nodes/edges + outline/TOC).
- Porcelain `bundle accept --from-md` validates and emits deterministic
  `node_created` / `edge_created`, with optional snapshot and bundle header
  output.
- Porcelain `bundle export` walks bundle sequence edges to reconstruct Markdown;
  fallback uses graph state when node files are absent.
- CLI docs updated in `docs/authoring-loop.md` with a runnable md → proposal →
  accept → view → export loop under `artifacts/md/`.

## Validation

- pytest: markdown accept/apply/snapshot/export round trip
  (`tests/porcelain/test_markdown_round_trip_export.py`) plus existing
  proposal/acceptance coverage.
- Behave: markdown bundle proposal and porcelain accept→export scenarios
  (`features/markdown_bundle.feature`, `features/markdown_ingest.feature`).

## Notes

- Acceptance remains deterministic and atomic; `--apply` gates event emission.
- IDs derive from slugged headings; duplicates are deduped (`heading`,
  `heading-2`, …).
- Export prefers on-disk nodes but will use the replayed graph when needed.
