# Canonical Snapshot/Epoch Serialization

## Purpose

Define a platform-independent, deterministic serialization contract for semantic
snapshot and epoch state so SnapshotId/EpochId are derived from identical bytes
regardless of runtime or storage concerns. This document is the authority for
canonicalization rules and versioning. Source-tree materialization may align
with these bytes incidentally, but never defines identity; see
`docs/design/source_tree_serialization_contract.md`.

Canonical serialization artifacts are expected to live under `.rhizome/` as
internal storage, not as a user-facing surface. Residency may be partial,
compacted, regenerated, or lazily updated without changing canonical authority.

## Canonical Version

- Current canonical version: `rh.canon.v1`
- Version lives inside the canonical payload (`canonical_version`) and is
  immutable for a given fixture set. Any change to canonicalization rules
  requires a new version identifier and new fixtures; never mutate v1 outputs.

## Scope of Payload

- Input is the semantic snapshot or epoch header produced by deterministic
  reduction. Only data that affects semantic meaning belongs in the canonical
  payload.
- Excluded (must be stripped before canonicalization):
  - Storage/incidental IDs (database row IDs, JJ object IDs, Git hashes).
  - Transient timestamps not part of semantic state (ingest time, fetch time).
  - Runtime/environment metadata (hostname, PID, file paths).
  - Non-deterministic ordering artifacts.
- Required top-level fields:
  - `canonical_version`: canonical format identifier (e.g., `rh.canon.v1`).
  - `snapshot`: semantic payload (or `epoch_header` for epoch hashing) defined
    by the reducer’s schema. The reducer/schema is responsible for ensuring the
    payload is pure semantic content.

## Normalization Rules

- Map/object key ordering: sort lexicographically by UTF-8 code units before
  serialization.
- Sequence/array ordering: preserve reducer-defined order; do not sort.
- Text encoding: UTF-8 only; no BOM.
- Whitespace: none added; canonical output has no pretty-printing or trailing
  newline.
- Booleans/null: use JSON `true`/`false`/`null`.
- Numbers:
  - Only finite values allowed; reject NaN and ±Inf at validation time.
  - Use JSON number form per RFC 8785 (JSON Canonicalization Scheme, JCS) to
    avoid representation drift (no `+`, no superfluous zeros).
- Binary data: encode as lowercase hex or base64 strings at the schema layer;
  the canonicalizer never emits raw binary.
- Unknown fields: reject; canonical inputs must match the schema exactly.

## Canonicalization Process (v1)

1. Validate input against the semantic schema and strip excluded/incidental
   fields.
2. Assert `canonical_version == "rh.canon.v1"` (or the targeted version).
3. Canonicalize using RFC 8785/JCS semantics:
   - Sort object keys.
   - Preserve array order.
   - Encode numbers using the RFC 8785 number formatting rules.
   - Serialize to UTF-8 bytes with no extra whitespace or BOM.
4. Produce identifiers:
   - `SnapshotId = "rh:snap:" + sha256_hex(canonical_bytes)`
   - `EpochId    = "rh:epoch:" + sha256_hex(canonical_bytes)` (when applied to
     the epoch header payload).

## Bijection and Stability

- For a given canonical version, `semantic_state ↔ canonical_bytes ↔ SnapshotId`
  is deterministic: same semantic input yields the same bytes and ID; any
  semantic difference yields different bytes/ID.
- Canonical bytes are the source of truth for SnapshotId/EpochId and are stable
  across Python versions, OSes, and architectures when rules are followed.
- Changes to canonicalization require:
  - New canonical version identifier.
  - New golden fixtures stored alongside existing ones (old fixtures remain).
  - Migration guidance for consumers that need to bridge versions.

## Worked Example (v1)

Semantic snapshot (ordering chosen by reducer):

```json
{
  "canonical_version": "rh.canon.v1",
  "snapshot": {
    "schema_version": "1.0",
    "nodes": [
      {
        "id": "node-1",
        "kind": "task",
        "attributes": { "title": "hello", "score": 1.5 }
      },
      {
        "id": "node-2",
        "kind": "task",
        "attributes": { "title": "world", "score": 2 }
      }
    ],
    "edges": [{ "src": "node-1", "dst": "node-2", "type": "depends_on" }]
  }
}
```

Canonical v1 bytes (JCS, UTF-8, no trailing newline):

```json
{"canonical_version":"rh.canon.v1","snapshot":{"edges":[{"dst":"node-2","src":"node-1","type":"depends_on"}],"nodes":[{"attributes":{"score":1.5,"title":"hello"},"id":"node-1","kind":"task"},{"attributes":{"score":2,"title":"world"},"id":"node-2","kind":"task"}],"schema_version":"1.0"}}}
```

Hash outputs:

- `sha256(canonical_bytes) = 75fbf0e4e564e755fac77c84e5c7aa386d7591b0e57215ef4f406a19a0b97053`
- `SnapshotId = rh:snap:75fbf0e4e564e755fac77c84e5c7aa386d7591b0e57215ef4f406a19a0b97053`

Any change to semantic content (e.g., node order, attribute value) must alter
the canonical bytes and derived IDs.

## Validation and Fixtures

- Golden fixtures must record input payloads, canonical bytes, and resulting IDs
  per version under `tests/data/canonical_snapshots/`.
- Cross-environment checks should re-hash fixtures on representative OS/Python
  versions to catch drift.
- Fixture updates occur only when introducing a new canonical version; existing
  fixtures remain immutable for comparison.
