# Add Minimal Ruff Config and CI Integration

- Category: Tooling / Lint
- Depends on: (none)
- Enables: faster feedback on linting regressions

## Motivation

The codebase has accumulating style smells (e.g., tuple unpacking drift). We
need a lightweight lint pass without introducing heavy tooling or friction.

## Goal

Add a minimal Ruff configuration and wire it into `ci-local.sh` as a fast
linting step.

## Deliverables

- `ruff.toml` (or `pyproject.toml` section) with a small, targeted rule set.
- A `ruff` invocation added to `ci-local.sh`.
- Documentation note in `docs/` if required by existing conventions.

## Acceptance criteria

- CI runs the Ruff check locally via `ci-local.sh`.
- The rule set is intentionally small and focused (avoid over‑broad churn).
- Existing code passes or explicit, scoped ignores are recorded.

## Non-goals

- No formatting changes unless required for the minimal rule set.
- No migration to new linters beyond Ruff.

## Closure

- Status: closed
- Closed on: 2025-01-14
