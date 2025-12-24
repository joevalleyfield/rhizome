# Semantic Debt Register

This register names semantic debt items that cut across documentation, code, and
behavior. Each item is a single, stable handle for scattered assumptions.

## Source-tree implicit deletion via omission

- Summary: Source-tree rendering (P) currently implies deletion when a shape is
  omitted, which asserts semantic change without a liftable surface change
  (δ via P′).
- Debt type: Tier-2 deletion semantics (implicit deletion via omission).
- Scope references:
  - `schema/source-tree-projection.md`
  - `src/rhizome/projection/source_tree.py`
  - `tests/projection/test_source_tree_projection.py`
  - `tmp/terminology_report.md`
- Impact: renders absence as semantic deletion, in tension with Tier-2
  invariants.
- Status: acknowledged; no behavior change.
