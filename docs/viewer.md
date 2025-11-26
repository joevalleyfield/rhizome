# Viewer (v0.8)

The viewer is a read-only CLI that renders Rhizome state deterministically for
inspection and tests. It supports text or DOT output and can read from event
logs, snapshots, or bundles.

- Graphs: `python -m rhizome.tools.viewer graph --log events.jsonl --format text`
- Snapshots: `python -m rhizome.tools.viewer graph --snapshot snapshot.json --format dot`
- Events: `python -m rhizome.tools.viewer events --log events.jsonl`
- Bundles: `python -m rhizome.tools.viewer bundle --bundle bundle.yaml`
- Bundle subgraph DOT (requires graph source):  
  `python -m rhizome.tools.viewer bundle --bundle bundle.yaml --snapshot snapshot.json --format dot`

Notes:

- Outputs are sorted for deterministic diffs/fixtures.
- Bundle DOT/text views are restricted to nodes/edges present in the bundle and
  require a log or snapshot to materialize the subgraph.
