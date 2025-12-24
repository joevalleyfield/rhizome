# Tier-2 Deletion Alignment Plan (Deferred)

This plan prepares a mechanical alignment pass once a Tier-2 deletion option is
selected. It does not choose an option or change behavior.

## Decision dependency

- Requires: `docs/design/tier2_deletion_options.md` decision outcome.

## Affected surfaces (initial inventory)

Schema and docs:

- `schema/source-tree-projection.md`
- `schema/source_tree_conveyance.md`
- `schema/ARCHITECTURE.md`
- `docs/design/tier2_semantic_invariant.md`
- `docs/design/tier2_deletion_options.md`

Code and tests:

- `src/rhizome/projection/source_tree.py`
- `tests/projection/test_source_tree_projection.py`
- Reducer pathways that interpret projection diffs (if any emerge in audit).

## Conditional success criteria (by option)

### Option 1: Explicit deletion only (δ + lift(δ))

- Source-tree omission does not remove objects without an explicit deletion
  operation.
- Tests asserting omission-based deletion are removed or rewritten to assert
  no-op behavior without explicit deletion.

### Option 2: Omission → conflict

- Source-tree omission yields conflict objects with provenance.
- Tests assert conflict emission rather than deletion.
- Conveyance paths preserve conflicts without loss.

### Option 3: Omission → deletion (legacy behavior)

- Documentation explicitly states omission-based deletion as a rule.
- Tests assert omission-based deletion and round-trip semantics match.

## Notes

- The alignment is a refactor pass that aligns code/tests/docs with the selected
  semantics.
- No behavior changes are scoped until the option is chosen.
