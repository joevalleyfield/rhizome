# Source-Tree Serialization Contract Operational Crosswalk

Purpose: map each obligation in `docs/design/source_tree_serialization_contract.md`
to current enforcement points, then enumerate gaps without proposing fixes.

Status: working crosswalk (non-normative; informs follow-up tasks)

## Contract → Enforcement Mapping

### 1. Role / Authority Boundary

- **Obligation**: canonical serialization defines identity; source-tree is an
  affordance layer and never a semantic fallback.
- **Enforcement surfaces**:
  - `schema/source-tree-projection.md` (authority boundary section)
  - `schema/node.md` (canonical serialization framing)
  - `schema/ARCHITECTURE.md` (canonical bytes vs filesystem authority)
- **Implementation surfaces**:
  - `src/rhizome/projection/source_tree_carrier.py` (materialization only)
  - `src/rhizome/projection/source_tree.py` (projection planner; no authority)
- **Status**: **Satisfied** (documented; no code path claims authority).

### 2. Lossless Responsibilities

- **Obligation**: serialize node identity, kind, explicit edges, and native
  payloads without reinterpretation; preserve projection hints and required
  metadata.
- **Enforcement surfaces**:
  - `schema/source-tree-projection.md` (lossless responsibilities per node kind)
  - `schema/node.md` (canonical field ordering and identity)
- **Implementation surfaces**:
  - `src/rhizome/nodes.py:dump_node` (deterministic YAML serialization)
  - `src/rhizome/projection/source_tree_carrier.py:_materialize_nodes`
- **Status**: **Partial**.
  - Deterministic YAML preserves identity/kind/edges/metadata.
  - Native payload materialization (paired content files) is not implemented in
    the carrier path; content currently lives in metadata YAML only.

### 3. Lossy-but-Declared Boundaries

- **Obligation**: any loss must be explicit and declared as loss; no
  reinterpretation or silent omission.
- **Enforcement surfaces**:
  - `docs/design/source_tree_serialization_contract.md` (explicit rule)
  - `schema/source-tree-projection.md` (explicit prohibitions)
- **Implementation surfaces**:
  - `src/rhizome/projection/source_tree_carrier.py:diagnostics.jsonl`
    (fallback diagnostics)
- **Status**: **Partial**.
  - Diagnostics exist for fallback paths, but the materialization path does not
    force explicit non-representability; unsupported payloads still serialize as
    YAML without surfacing loss.

### 4. Non-Representability (Form)

- **Obligation**: refusal is explicit; annotations never carry payloads; the
  mechanical form is open.
- **Enforcement surfaces**:
  - `docs/design/source_tree_serialization_contract.md` (rule, open form)
  - `docs/design/source_tree_fallback_representation.md` (fallback intent)
- **Implementation surfaces**:
  - `src/rhizome/projection/source_tree_carrier.py:_fallback_diagnostic`
- **Status**: **Missing** (mechanical form not chosen; no sentinel).

### 5. No Semantic Tunneling

- **Obligation**: no payload meaning smuggled through filenames, directory
  structure, or annotation bodies.
- **Enforcement surfaces**:
  - `docs/design/source_tree_serialization_contract.md`
  - `schema/source-tree-projection.md` (explicit prohibitions)
  - `docs/design/architecture.md` (no semantic tunneling invariant)
- **Implementation surfaces**:
  - `src/rhizome/projection/source_tree.py` (planner derives section/next edges)
  - `src/rhizome/projection/source_tree_carrier.py` (uses filenames for anchors)
- **Status**: **Partial**.
  - Prohibitions are documented; code does not yet prevent accidental tunneling
    (e.g., using filenames as the sole carrier of semantic meaning).

### 6. Accidental Alignment Disclosure

- **Obligation**: byte-level alignment between source-tree and canonical
  serialization is incidental and non-authoritative.
- **Enforcement surfaces**:
  - `docs/design/source_tree_serialization_contract.md`
  - `schema/canonical_snapshot_serialization.md`
  - `schema/source-tree-projection.md` (authority boundary)
- **Status**: **Satisfied** (documented; no code assumption relies on alignment).

## Gap List (for Follow-up Tasks)

1. **Native payload materialization** for text-like bodies in the carrier path
   is missing; content is only serialized into YAML metadata.
2. **Non-representability sentinel** form is undecided and not implemented.
3. **No-tunneling enforcement** is documented but lacks mechanical guardrails
   in planner/materialization paths.

## Notes / Open Choices

- Non-representability form remains a mechanical decision (sentinel file vs
  sentinel node vs projection diagnostics registry).
- Any enforcement must preserve: definitions as payload carriers, annotations as
  metadata only, and filesystem structure as an affordance.

## Ordered Implementation Plan

1. **Native payload materialization**
   - Task: `docs/tasks/open/source_tree_native_payload_materialization.md`
   - Rationale: closes the most visible contract breach and unlocks better
     round-trips for text-native content.
2. **Non-representability sentinel**
   - Task: `docs/tasks/open/source_tree_nonrepresentability_sentinel.md`
   - Rationale: establishes explicit loss handling needed before tightening
     guardrails.
3. **No-tunneling enforcement**
   - Task: `docs/tasks/open/source_tree_no_tunneling_enforcement.md`
   - Rationale: add refusals/diagnostics once representation and sentinel
     behavior are defined.
