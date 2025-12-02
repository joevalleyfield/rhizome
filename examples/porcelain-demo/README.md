# Porcelain Demo

This demo shows the porcelain CLI end-to-end on a tiny graph:

- create two definition nodes (`story`, `mechanic`)
- link them semantically
- add an annotation
- snapshot and view as DOT

## Prerequisites

- `pip install -e .` from repo root

## Run

```bash
cd examples/porcelain-demo

# create a note used by the annotation
echo "Annotated via porcelain demo" > notes/comment.md

rhizome new definition story
rhizome new definition mechanic
rhizome link story uses mechanic
rhizome append-annotation story --body "$(cat notes/comment.md)"
rhizome snapshot save --log events.jsonl --out snapshot.json
rhizome graph view --snapshot snapshot.json --format dot
```

Outputs:

- `nodes/story.yaml`, `nodes/mechanic.yaml`
- `events.jsonl` with creation and edge events
- `snapshot.json` representing the graph
- DOT printed to stdout
