# `<Title: viewer / TUI surface>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless viewer/TUI-specific structure is required.

Category: viewer / interaction Depends on: viewer_substrate.md,
`<projection tasks>` Enables: `<lenses or UX outcomes>` When to use: changing
interactive surface behavior (navigation, filters, detail panes, overlays) for a
lens.

## Goal

Describe the interactive surface change (navigation, filters, detail panes,
status/help overlays) and which lens or projection it targets.

## Summary

- Outcome sentence (what users can see/do).
- Mention affected lens/projection.

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<viewer / interaction focus>`

## Goal (template)

- `<what the surface enables>`

## Deliverables

- `<UX changes, tests, demos>`

## Exit Criteria

- `<observable checks>`

## Why This Matters (optional)

- `<risk/impact rationale>`

## Non-Goals (optional)

- `<what is out of scope>`

## Progress (optional)

- `<timestamped summaries if needed>`

## Notes (optional)

- `<edge cases or lens-specific notes>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: viewer substrate, lens
  specs, projections.
- enables: specific lens UX or related tasks.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Navigation model and default focus/ordering.
- Filters/sorts: defaults, grouping, hotkeys.
- Detail pane fields and rendering expectations.
- Help/overlay notes; demo commands (`python -m rhizome.porcelain.cli tui ...`).
