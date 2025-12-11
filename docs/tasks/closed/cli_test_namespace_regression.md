# Category: CI / Regression Hygiene

## Summary

Pytest collection regressed when CLI tool tests were mirrored under both
`tests/cli/` and `tests/tools/`. Pytest treated matching basenames as the same
module, causing import mismatches and stopping collection after three errors.
The break masked downstream failures and blocked the full suite.

## Impact

- Full `pytest` run halted during collection; CI would fail before executing the
  suite.
- CLI snapshot/viewer regressions were hidden because collection never reached
  them.

## Fix

- Added package markers `tests/__init__.py`, `tests/cli/__init__.py`, and
  `tests/tools/__init__.py` so pytest namespaces the two suites separately.
- Regenerated golden fixtures (`tests/data/viewer/*.json`, annotation viewer
  fixtures, and `tests/data/snapshot/canonical_simple_flow.json`) to reflect the
  current snapshot/viewer outputs (including identity metadata).

## Follow-ups

- Add a guard test that asserts `pytest --collect-only` returns zero to catch
  future import mismatches earlier.
- Consider renaming duplicated basenames or using explicit `pytest_plugins`
  scoping to avoid accidental module aliasing.
