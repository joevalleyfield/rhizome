# Selection Preview Format Tuning

- Category: planning / follow-on
- Purpose: refine preview output formatting and limits
- Horizon: follow-on UX refinement
- Outputs: clearer preview formatting and configurable limits
- Success signal: previews are easy to read across long or nested selections

## Goal

Evaluate preview formatting details (line limits, heading labels, truncation
rules) and decide whether small flags or config values are needed for consistent
readability.

## Deliverables

- Guidance on preview line limits and truncation semantics.
- Optional flags for preview size (if needed) or documented defaults.
- Tests for preview formatting edge cases (deep nesting, empty sections).

## Exit Criteria

- Preview output is readable for both shallow and deep selections.
- Formatting rules are documented and stable.

## Scope

- Preview output only; selection semantics unchanged.
- Avoid adding global config unless clearly required.

## Messiness / Constraints

- Allowed: small flags, formatting refinements.
- Not allowed: changes to selector grammar or selection path semantics.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_preview_format_tuning.md
  - human_title: Selection preview format tuning
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
