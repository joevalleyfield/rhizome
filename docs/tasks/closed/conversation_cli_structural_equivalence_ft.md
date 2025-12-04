# Conversation Projection: CLI Structural Equivalence

- Category: Projection Layer
- Depends on:
  - conversation_projection.md
  - projection_event_mode_jsonl.md
  - viewer_cli.md
- Enables:
  - tighten_conversation_projection_contract.md
  - projection_cli_consistency_suite.md

## Goal

Ensure that **structural-mode conversation projection** produced by the CLI:

```bash
python -m rhizome.tools.conversation_bundle --mode structural
```

is **semantically identical** to the internal API:

```python
project_transcript(path, mode="structural")
```

This guards against regressions where the CLI emits the wrong shape (e.g., event
envelopes, incomplete metadata, wrong node/edge typing, or drift in field
names).

## Scope

Add a _single_ Behave assertion to the existing structural-mode scenario in  
`features/conversation_projection.feature`:

- Load the CLI-emitted structural bundle.
- In the step, import `project_transcript` and compute the Python bundle.
- Normalize both bundles by:
  - stripping UUID fields (`id`, `from`, `to`, node IDs)
  - sorting `nodes` and `edges` by `metadata.projection.projection_order`
- Assert deep structural equality: `cli_bundle == py_bundle`.

## Invariants

The following must hold for **both** CLI and API structural bundles:

- Bundle keys are exactly: `{"nodes", "edges", "metadata"}`.
- `metadata.projection_type == "conversation"`.
- All nodes:
  - `type == "annotation"`
  - `annotation_type == "conversation_message"`
  - `metadata.role` is `"user"` or `"assistant"`
  - correct `projection_order` sequence
- All edges:
  - `semantic_type == "next"`
  - ordering preserved
- No event envelopes appear anywhere.
- After UUID stripping, the CLI and API bundles must match byte-for-byte.

## Test Update

Add a new Behave step to the structural scenario:

```text
Then the CLI and API structural bundles should be equivalent
```

Implement in `features/steps/conversation_steps.py`:

- Read the CLI bundle already stored in `context.bundle`.
- Call `project_transcript(context.transcript_path, mode="structural")`.
- Normalize and compare.

## Success Criteria

- The updated feature passes.
- If either the CLI or Python code path drifts, the behave test fails
  deterministically.
- Projection contract for structural-mode conversation projections becomes
  stable end-to-end.

## Closure Notes

- ✅ Structural scenario now asserts CLI/API equivalence via
  `features/conversation_projection.feature`.
- ✅ `features/steps/conversation_steps.py` now normalizes UUIDs, orders
  nodes/edges, and compares CLI bundle to `project_transcript(...)`.
- ✅ Verified end-to-end via `behave features/conversation_projection.feature`
  and the porcelain CLI suite (`python -m pytest tests/porcelain/test_cli.py`).
