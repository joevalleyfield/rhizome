# Porcelain Contract (CLI Surface & Semantics)

This document captures the user-facing guarantees for the porcelain CLI. Tools
and agents can depend on this contract to stay stable over time.

## Porcelain Commands (intent + canonical events)

These commands express authorial intent and produce canonical, invariant-checked
events.

- `rhizome bundle accept [--proposal PROPOSAL | --from-md MARKDOWN]`: Atomically
  accepts a bundle proposal, creating/updating nodes and edges. This is the
  **only** sanctioned path for multi-node atomic mutations.
- `rhizome bundle export --bundle BUNDLE --out OUT`: Reconstructs a markdown
  document from a bundle, preserving its structure.
- `rhizome edit NAME [--from-body FILE]`: Updates a node's body, metadata, and
  emits a `node_updated` event.
- `rhizome link SOURCE VERB TARGET`: Creates a DAG-checked semantic edge and
  emits `edge_created`.
- `rhizome append-annotation TARGET --body/--body-file ...`: Creates an
  annotation node attached to a target via an annotation edge and emits
  `annotation_created`.
- `rhizome rename NAME NEW_NAME`: Renames a node, updates its YAML, and emits
  `node_updated`.
- `rhizome delete NAME`: Deletes a node and its incident edges, emitting
  `node_deleted` and `edge_deleted` events.

## Tool Commands (mechanical operations)

These commands perform mechanical operations without expressing author intent.

- `rhizome graph view [--log LOG | --snapshot SNAPSHOT] [--format text|dot]`
- `rhizome snapshot save --log LOG --out SNAPSHOT`
- `rhizome init [PATH]` (initialize a workspace marker and stub metadata)
- `rhizome log append --log LOG` (stdin JSON event)
- `rhizome log replay --log LOG`
- `rhizome bundle provenance --bundle BUNDLE --log LOG --out OUT`
- `rhizome flow build --spec SPEC --out OUT`

## Resolution rules

- Matching is case-insensitive on names.
- Exact UUIDs always work.
- Prefix/suffix matching is **opt-in** via `--allow-prefix` (global flag).
- Ambiguity:
  - Interactive TTY: prompts to select a match (disable with `--no-prompt`).
  - Non-interactive: errors with candidate list.

## Events & IO

- Porcelain commands emit Schema v0 events to `.rhizome/events/events.jsonl` (or
  `--log`).
- Node YAML is stored under `nodes/` (or `--nodes-dir`).
- `bundle accept` validates a full proposal, then atomically appends all
  required creation/deletion events. If validation fails, no events are appended
  and no files are written.
- `edit` updates body content, sets `meta.modified`, emits `node_updated`, and
  rewrites the node YAML deterministically.
- `link` creates semantic edges with DAG enforcement, rejecting cycles and
  duplicates.
- `append-annotation` writes an annotation YAML with an `annotation` edge
  pointing to the target and emits `annotation_created`. Body is required; tags
  always include `annotation` (extras deduped).
- `rename` updates node name, rewrites the YAML, and emits `node_updated`.
- `delete` removes a node YAML and emits `edge_deleted` for incident edges
  (based on the current log state), then `node_deleted`; requires `--force` when
  incident edges are present to avoid accidental deletions.
- `projection source-tree` reconciles `--nodes-dir` against canonical state:
  dry-run by default with `--format text|json`, applies changes with `--apply`,
  and can emit a post-apply snapshot via `--snapshot`.
- `bundle export` reconstructs markdown from a bundle slice:
  - root: first node tagged `document`
  - children ordered via `section` edges, then `next` edges among siblings,
    falling back to name/id order if `next` links are missing or cyclic
  - emits a markdown document to `--out` without mutating state
- `bundle provenance` implements the **provenance** operator (bundle→sublog):
  filters logs by bundle and preserves hash chaining so the slice is replayable
  (alias: `bundle sublog`).
- `flow build` instantiates specs under `--out` with `events.jsonl` +
  `node_*.yaml`.

## Exit & errors

- Successful commands exit 0 and print paths or DOT/text output.
- Missing files or permission errors emit clear messages and exit nonzero.
- Ambiguous/unknown identifiers are explicit (see resolution rules).
- Invariant violations (e.g., in `bundle accept` or `link`) are reported and the
  command aborts with a non-zero exit code.

## Stability commitments

- CLI verbs and required options are stable; new flags will be additive.
- Default file locations (`nodes/`, `.rhizome/events/events.jsonl`) remain
  unless overridden by flags.
- Event shapes follow `schema/event.md`; node shapes follow `schema/node.md`.

## Porcelain Truth Table

This table summarizes the behavior of each porcelain command.

| Verb                | Emits Events | Writes YAML | Enforces Invariants | Atomic | Reducer Invariants        |
| ------------------- | ------------ | ----------- | ------------------- | ------ | ------------------------- |
| `bundle accept`     | Yes          | Yes         | Yes                 | Yes    | DAG, Node/Edge Uniqueness |
| `bundle export`     | No           | No          | N/A                 | N/A    | N/A                       |
| `edit`              | Yes          | Yes         | Yes                 | Yes    | Node Existence            |
| `link`              | Yes          | No          | Yes                 | Yes    | DAG, Node Existence       |
| `append-annotation` | Yes          | Yes         | Yes                 | Yes    | Target Existence          |
| `rename`            | Yes          | Yes         | Yes                 | Yes    | Node Uniqueness           |
| `delete`            | Yes          | Yes         | Yes                 | Yes    | Node/Edge Existence       |

Refer to `examples/` for runnable transcripts and `features/porcelain*.feature`
for BDD coverage.
