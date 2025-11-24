# Porcelain Contract (CLI Surface & Semantics)

This document captures the user-facing guarantees for the porcelain CLI. Tools and agents can depend on this contract to stay stable over time.

## Commands (surface)

- `rhizome new definition NAME`
- `rhizome new instance NAME --of DEFINITION`
- `rhizome new annotation NAME --md FILE`
- `rhizome edit NAME [--from-body FILE]`
- `rhizome link SOURCE VERB TARGET`
- `rhizome annotate TARGET --md FILE`
- `rhizome rename NAME NEW_NAME`
- `rhizome delete NAME`
- `rhizome graph view [--log LOG | --snapshot SNAPSHOT] [--format text|dot]`
- `rhizome snapshot save --log LOG --out SNAPSHOT`
- `rhizome log append --log LOG` (stdin JSON event)
- `rhizome log replay --log LOG`
- `rhizome bundle apply --proposal PROPOSAL`
- `rhizome bundle sublog --bundle BUNDLE --log LOG --out OUT`
- `rhizome bundle export --bundle BUNDLE --out OUT`
- `rhizome flow build --spec SPEC --out OUT`

## Resolution rules

- Matching is case-insensitive on names.
- Exact UUIDs always work.
- Prefix/suffix matching is **opt-in** via `--allow-prefix` (global flag).
- Ambiguity:
  - Interactive TTY: prompts to select a match (disable with `--no-prompt`).
  - Non-interactive: errors with candidate list.

## Events & IO

- Mutating commands emit Schema v0 events to `events.jsonl` by default (or `--log`).
- `new`/`annotate` write node YAML under `nodes/` by default (or `--nodes-dir`).
- `edit --from-body` updates body content, sets modified timestamp, emits `node_updated`.
- `link` creates semantic edges with DAG enforcement.
- `annotate` creates annotation nodes and edges.
- `rename` updates node name, rewrites the YAML, and emits `node_updated`.
- `delete` removes a node YAML and emits `edge_deleted` for incident edges
  (based on the current log state), then `node_deleted`; requires `--force`
  when incident edges are present to avoid accidental deletions.
- `bundle apply` materializes bundle proposals: writes node YAML, emits `node_created`
  for each node, and `edge_created` for each edge (IDs preserved if present).
- `bundle export` reconstructs markdown from a bundle slice:
  - root: first node tagged `document`
  - children ordered via `section` edges, then `next` edges among siblings,
    falling back to name/id order if `next` links are missing or cyclic
  - emits a markdown document to `--out` without mutating state
- `bundle sublog` filters logs by bundle and preserves hash chaining.
- `flow build` instantiates specs under `--out` with `events.jsonl` + `node_*.yaml`.

## Exit & errors

- Successful commands exit 0 and print paths or DOT/text output.
- Missing files or permission errors emit clear messages and exit nonzero.
- Ambiguous/unknown identifiers are explicit (see resolution rules).

## Stability commitments

- CLI verbs and required options are stable; new flags will be additive.
- Default file locations (`nodes/`, `events.jsonl`) remain unless overridden by flags.
- Event shapes follow `schema/event.md`; node shapes follow `schema/node.md`.

Refer to `examples/` for runnable transcripts and `features/porcelain*.feature` for BDD coverage.
