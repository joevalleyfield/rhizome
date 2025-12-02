# Porcelain Bundle Demo

Demonstrates generating a bundle provenance slice using the porcelain CLI and
existing bundle plumbing.

## Prerequisites

- `pip install -e .` from repo root
- Start from a fresh directory (run commands inside this folder)

## Steps

```bash
cd examples/porcelain-bundle-demo

# 1) Create nodes and events (name-only definitions + annotation)
mkdir -p notes
echo "Bundle note" > notes/comment.md
rhizome new definition story
rhizome new definition mechanic
rhizome link story uses mechanic
rhizome append-annotation story --body "$(cat notes/comment.md)"

# 2) Save a snapshot and view (optional)
rhizome snapshot save --log events.jsonl --out snapshot.json
rhizome graph view --snapshot snapshot.json --format dot

# 3) Prepare a bundle YAML selecting nodes/edges
cat > bundle.yaml <<'YAML'
id: demo-bundle
name: story-and-mechanic
nodes:
  - story
  - mechanic
edges: []
events: []
metadata: {}
YAML

# (Alt) Use the fixture bundle from tests/data to compare shapes
# cp ../../tests/data/bundles/simple_flow_subset.yaml bundle.yaml

# 4) Produce a provenance slice containing only bundle-matching events
rhizome bundle provenance --bundle bundle.yaml --log events.jsonl --out sublog.jsonl

# 5) Replay sublog to verify content (should only include story/mechanic + link)
python -m rhizome.tools.event_log replay --log sublog.jsonl

# 6) Optional: view sublog as graph
python -m rhizome.tools.snapshot view --log sublog.jsonl --format text
```

You should see only the events touching `story` and `mechanic` in
`sublog.jsonl`.
