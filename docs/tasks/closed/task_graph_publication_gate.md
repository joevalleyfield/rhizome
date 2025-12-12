# Task Graph Publication Gate

- Category: Release Gate / Artifact Hygiene
- Depends on: task_graph_projection.md
- Enables: self-hosted navigation, CI visibility

## Goal

Keep task graph (and capability lattice) artifacts manual-only until they can be
regenerated iteratively, stay bijective with their canonical sources, and avoid
redundancy with upstream schema/registry data. Capture a clear trigger to turn
them on when ready.

## Deliverables

- Document readiness criteria for auto-generating artifacts (iterative,
  bijective, non-redundant).
- Add hygiene guardrails so accidental commits of generated artifacts are
  avoided until we opt in.
- Provide a switch/placeholder to enable artifact generation once criteria are
  met.
- Keep task templates (`docs/tasks/templates`) and authored tasks
  (`docs/tasks/open|closed`) distinct: the task-template catalog is built from
  templates only; the task graph derives instances from authored tasks or
  instance YAMLs unless explicitly told to treat tasks as templates.

## Readiness Criteria (Go Checklist)

- Projection fidelity: task graph/lattice generation proven to be bijective with
  template + instance sources; golden fixtures cover node/edge ids and metadata.
- Identity health: identity debugger reports no collisions/missing UUIDs for the
  catalog and instances.
- Deterministic pipeline: `scripts/generate-task-artifacts.sh` (or successor)
  runs idempotently and is exercised in CI dry-run mode.
- Publication toggle: config flag or make target clearly gates artifact writes
  (manual-only by default).
- Hygiene guardrails: `.gitignore` or pre-commit checks prevent accidental
  artifact commits until the toggle is flipped.

## Switch / Enablement Plan

- Add an explicit `PUBLISH_TASK_ARTIFACTS` (env or config) gate around artifact
  generation/writes.
- Keep CI in dry-run/report mode until the go checklist is green; emit a
  readiness summary in CI logs.
- Document the “flip” procedure in `docs/roadmap.md` or `README.md` once ready.

## Progress

- Added `.gitignore` coverage for `artifacts/*.json` so local graph/lattice runs
  don’t pollute commits by default.
- Identity debugger is in `--strict` mode over the real corpus artifacts (via
  `scripts/generate-task-artifacts.sh` + `ci-local.sh`); task
  templates/instances carry seeded UUIDs.
- Publication gate flipped: artifact generation runs by default against the real
  corpus (still ignored by Git) and is exercised in CI/local as a dry run.

## Outcome

- Go criteria met: deterministic generation, bijective identity health, and CI
  coverage in strict mode. Publication gate is now open for regeneration;
  artifacts remain `.gitignore`’d to avoid accidental commits.
