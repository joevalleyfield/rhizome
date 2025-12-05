# Task Template Projection

- Category: Projection Layer / Knowledge Navigation
- Depends on:
  - vision_integration.md
  - universal_projection_identity.md
- Enables:
  - task graph projection
  - codex-assisted task authoring
  - contributor onboarding improvements

## Goal

Introduce a projection that indexes, classifies, and surfaces task templates and
task files, enabling contributors and Codex to navigate task patterns, discover
capabilities, and generate consistent new tasks.

The projection leans on heuristics while extracting metadata from the
pre-existing Markdown corpus (`docs/tasks/*/*.md`) but guarantees deterministic
serialization so any downstream tooling can rely on the summaries it renders.

## Why This Matters

- It lets contributors see the “shape” of work without digging through dozens of
  Markdown files, so onboarding conversations can reference a single,
  discoverable catalogue.
- Codex gains a structured surface it can query for patterns, dependencies, and
  progress without guessing from free-form prose.
- By treating filenames as stable identifiers, the projection keeps a tight link
  to the originating issue even if the task title drifts over time.

## Deliverables

- Task-template discovery logic that walks `docs/tasks`, normalizes filenames as
  keys, and heuristically extracts sections such as category, dependencies,
  enables, goal, motivation, exit criteria, and acceptance.
- Projection rendering that emits a deterministic tree/list view of every task
  template, along with the structured summaries the registry consumes.
- Metadata serializer that can backfill richer fields once templates standardize
  around the extracted headings (e.g., `Goal`, `Why This Matters`, `Deliverables`,
  `Non-Goals`, `Dependencies`, `Exit Criteria`, `Progress`).
- Integration with the projection registry so downstream viewers or tooling can
  consume this dataset directly.
- Tests that validate discovery on both open and closed examples, plus rendering
  stability as new templates land.

## Exit Criteria

- A prototype extractor can parse a random sample of existing task docs from
  `docs/tasks/open` and `docs/tasks/closed` and emit the expected structured
  fields; the projection registry consumes those records.
- The projection consistently uses filenames as identifiers (`docs/tasks/...`)
  and renders summaries that include title, metadata, sections, and dependency
  pointers.
- Tests cover a few real task files from the corpus and ensure rendering remains
  deterministic.

## Progress / Notes

- Existing task docs already follow helpful conventions (`Category`, `Depends on`,
  `Enables`, plus sections such as `Goal`, `Deliverables`, `Non-Goals`, etc.);
  the extraction heuristics should focus on these anchors.
- Sampling from both `docs/tasks/open` and `docs/tasks/closed` shows that
  filenames act as stable identifiers while titles may evolve—projection should
  keep the filename/title pair together.
- Implementation plan: (1) define the field schema, (2) write a heuristic parser
  that populates it for random samples, (3) normalize serialization, (4) connect
  it to the registry, (5) add regression tests covering representative docs.
- Added `rhizome.task_templates` plus pytest coverage so discovery heuristics can
  normalize real task files before the registry grows beyond this sample set.
- Added `TaskTemplateProjection` to `rhizome_tui.projection`, registering the
  metadata-driven view with the TUI and covering tree/detail rendering so
  contributors can browse extracted summaries directly.
- Added `rhizome.tools.task_templates` CLI so the catalog can be serialized as
  deterministic JSON/Markdown, making the projection’s data easily consumable
  outside the TUI and giving Codex a concrete artifact to reference.
- `ci-local` now produces `artifacts/task-template-catalog.json` via the CLI and
  a regression test compares the committed artifact against the current rendering
  so catalog drift must be accompanied by regeneration.
