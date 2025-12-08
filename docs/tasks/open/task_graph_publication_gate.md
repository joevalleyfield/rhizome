# Task Graph Publication Gate

Category: Release Gate / Artifact Hygiene Depends on: task_graph_projection.md
Enables: self-hosted navigation, CI visibility

Goal Keep task graph (and capability lattice) artifacts manual-only until they
can be regenerated iteratively, stay bijective with their canonical sources, and
avoid redundancy with upstream schema/registry data. Capture a clear trigger to
turn them on when ready.

Deliverables

- Document the readiness criteria for auto-generating artifacts (iterative,
  bijective, non-redundant).
- Add hygiene guardrails so accidental commits of generated artifacts are
  avoided until we opt in.
- Provide a switch/placeholder to enable artifact generation once criteria are
  met.

Exit Criteria There is an explicit “go” checklist for turning on automatic
artifact generation, and artifacts remain opt-in/manual until that checklist is
green.

Progress

- Added `.gitignore` coverage for `artifacts/*.json` so local graph/lattice runs
  don’t pollute commits by default.\*\*\*
