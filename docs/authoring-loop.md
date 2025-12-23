# Authoring Loop (Markdown → Bundle → Events → Snapshot → Markdown)

This walkthrough shows the end-to-end markdown round-trip using the porcelain
CLI. It assumes a fresh workspace and no prior graph state.

## One-time workspace setup

```bash
mkdir -p nodes artifacts/md            # canonical nodes + demo outputs
mkdir -p .rhizome/events               # event log
touch .rhizome/events/events.jsonl
```

## Run the loop

Given a markdown file (for example `docs/example.md`):

```bash
# 1) Parse + accept (dry-run by default; add --apply to write events)
python -m rhizome.tools.markdown_bundle \
  --md docs/example.md \
  --out artifacts/md/proposal.json \
  --bundle-out artifacts/md/bundle.yaml

python -m rhizome.porcelain.cli bundle accept \
  --proposal artifacts/md/proposal.json \
  --log .rhizome/events/events.jsonl \
  --snapshot artifacts/md/snapshot.json

# 2) Apply for real (append events + snapshot)
python -m rhizome.porcelain.cli bundle accept \
  --proposal artifacts/md/proposal.json \
  --log .rhizome/events/events.jsonl \
  --apply \
  --snapshot artifacts/md/snapshot.json

# 3) View the resulting graph (text or DOT)
python -m rhizome.tools.snapshot view \
  --log .rhizome/events/events.jsonl \
  --format text

# 4) Export back to Markdown
python -m rhizome.porcelain.cli bundle export \
  --bundle artifacts/md/bundle.yaml \
  --out artifacts/md/roundtrip.md
```

What happens:

1. Markdown is parsed into a bundle proposal (annotation nodes and edges).
2. Acceptance validates the proposal against canonical state (all-or-nothing).
3. `--apply` appends `node_created` / `edge_created` events to the log and emits
   an updated snapshot.
4. Viewer renders the graph from the log or snapshot.
5. Export walks the bundle sequence to rebuild Markdown (round-trip).

## Inspect results

```bash
# View log entries
python -m rhizome.tools.event_log replay --log .rhizome/events/events.jsonl | head

# Inspect the snapshot (simple text view)
python -m rhizome.tools.snapshot view --snapshot artifacts/md/snapshot.json
```

## Notes

- Acceptance is deterministic and atomic: invalid proposals emit no events.
- Use `--actor` / `--context` on `bundle accept` to stamp provenance.
- Without `--apply`, `bundle accept` stays read-only; artifacts are safe to
  inspect under `artifacts/md/`.
