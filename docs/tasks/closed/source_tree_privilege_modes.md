# Source-Tree: Stub Explicit Privilege Modes

- Category: tooling / governance
- Purpose: add explicit privilege-mode flags to avoid silent semantic divergence
- Horizon: source-tree projection alignment
- Outputs: stub flags + guardrail enforcement
- Success signal: only explicit modes may bypass guardrails

## Goal

Add explicit privilege-mode flags (e.g., `--repair`, `--import`) to source-tree
front-ends. Enforce that only explicitly flagged modes may bypass interactive
guardrails. No new behavior beyond the guardrail checks is required.

## Deliverables

- Stub flags on tool and porcelain surfaces.
- Guardrail checks that refuse unflagged bypasses.
- Documentation of the flags as placeholders for future privileged modes.

## Scope

- `src/rhizome/tools/source_tree.py`
- `src/rhizome/porcelain/cli.py`
- CLI help text

## Non-Goals

- No new privileged behaviors.
- No changes to projection semantics.
- No policy selection beyond explicit flag requirement.

## Acceptance Criteria

- Flags exist and are visible in help output.
- Guardrail bypass is possible only when an explicit flag is set.
- Default behavior remains unchanged.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - added privilege-mode flags and guarded metadata
