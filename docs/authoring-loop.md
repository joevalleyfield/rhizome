# Authoring Loop (Markdown → Bundle → Events → Snapshot)

This walkthrough shows how to run the end-to-end authoring loop locally using
the porcelain CLI. It assumes a fresh workspace and no prior graph state.

## One-time workspace setup

```bash
mkdir -p nodes             # canonical node files
touch events.jsonl         # event log
```

## Run the loop

Given a markdown file (for example `docs/example.md`):

```bash
# Dry run: parse markdown -> bundle proposal -> validate -> print events
rhizome bundle --log events.jsonl accept --from-md docs/example.md

# Apply: append events and write a snapshot
rhizome bundle --log events.jsonl accept \
  --from-md docs/example.md \
  --apply \
  --snapshot artifacts/example-snapshot.json
```

What happens:

1. Markdown is parsed into a bundle proposal (annotation nodes and edges).
2. Acceptance validates the proposal against canonical state (all-or-nothing).
3. If valid, `node_created` / `edge_created` events are appended to the log.
4. The log is replayed to produce a snapshot (optional `--snapshot`).

## Inspect results

```bash
# View log entries
rhizome log replay --log events.jsonl | head

# Inspect the snapshot (simple text view)
rhizome graph view --snapshot artifacts/example-snapshot.json
```

## Notes

- Acceptance is deterministic and atomic: invalid proposals emit no events.
- Use `--actor` / `--context` on `bundle accept` to stamp provenance.
- Export back to Markdown with:

  ```bash
  rhizome bundle --nodes-dir nodes --log events.jsonl export \
    --bundle path/to/bundle.yaml --out exported.md
  ```
