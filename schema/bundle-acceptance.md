# Bundle Acceptance

Bundle acceptance is the gate between human-authored bundles (often from
Markdown) and durable graph updates (events). Acceptance is deterministic and
atomic: a proposal is either fully accepted (events emitted) or rejected
without side effects.

## Roles

- **Proposal**: structured bundle representation produced by parsers/builders.
- **Acceptance Validator**: checks the proposal against canonical state and
  bundle-level rules.
- **Porcelain**: explicit commands (rename/delete/merge/split) that can adjust
  canonical state outside acceptance.
- **Event Emitter**: produces `node_*` and `edge_*` events from an accepted
  proposal.

## Validity Buckets

Every rejection falls into exactly one bucket:

1. **Contradicts canonical structure** (fix the proposal to obey rules)
   - semantic edge would introduce a cycle
   - rename collides with an existing slug
   - deletion breaks bundle boundaries or refers to non-bundle nodes
2. **Internally inconsistent proposal** (fix the bundle itself)
   - references an ID not present in the bundle
   - declared nodes/edges do not match outlined content
   - link edges point at nonexistent bundle slices
3. **Ambiguous mapping** (requires an explicit choice)
   - multiple nodes match the same slug/title
   - unclear whether a heading is update vs new
   - near-duplicate IDs differing only by case/punctuation

Healing always means editing the proposal (or the source Markdown), not
mutating canonical state.

## Atomicity Rule

- Accept → emit the full, deterministic event set.
- Reject → emit nothing.
- No partial acceptance, no best-effort fixes inside acceptance.

## Validation Outputs

Validation returns an ordered list of actionable messages:

- `ERROR`: blocks acceptance. Examples:
  - `semantic edge H2 -> H1 would introduce a cycle`
  - `node slug 'overview' collides with existing node abc123`
  - `link to 'design-kernel' has no matching target node`
- `SUGGEST`: hint to repair the proposal, never mutates state. Examples:
  - `rename this heading or exclude it from the bundle`
  - `accept as new node instead of update`
  - `move 'design-kernel' into this bundle or link externally`
- `CHOICE`: ambiguity that needs user selection (Phase 2).
  - `multiple matches for heading 'API': 1) abc123 2) def456 3) new`

Phase 1 (now) should implement `ERROR` only; `SUGGEST`/`CHOICE` arrive later.

## Allowed Mutations

The acceptance step never changes canonical state to accommodate a proposal.
Canonical mutations happen only through explicit porcelain commands:
`rename`, `delete`, `merge-node` (future), `split-node` (future).

## Processing Path

1. Receive proposal.
2. Validate:
   - structural checks (DAG for semantic edges; bundle boundaries)
   - consistency checks (IDs, outlines, references)
   - ambiguity detection (optional Phase 2)
3. If any `ERROR` → reject with messages.
4. If clean → emit deterministic events (`node_created`, `node_updated`,
   `edge_created`, `edge_deleted`, etc.) and append to the log.

## Determinism and Snapshots

- Validation and emission are pure functions of (proposal, canonical state).
- Snapshots generated after acceptance serve as golden fixtures.
- Heuristics may propose structure but must not auto-heal proposals.

## Acceptance CLI (porcelain shape)

- `accept-bundle <proposal> [--dry-run] [--interactive]`
  - default: dry-run, prints validation results and would-be events
  - `--apply`: append events if valid
  - `--interactive`: enable `CHOICE` handling (Phase 2)
  - exits non-zero on invalid proposals

This keeps the authoring loop clean: Markdown → Proposal → Accept →
Events → Reduce → Graph/Snapshot → re-render → Markdown.
