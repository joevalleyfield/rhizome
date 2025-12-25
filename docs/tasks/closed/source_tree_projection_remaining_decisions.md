# Source-Tree Projection Remaining Decisions

- Category: projection / governance
- Purpose: capture remaining policy decisions needed to reconcile source-tree
  behavior with schema contracts
- Horizon: source-tree projection alignment
- Outputs: recorded decisions, decision matrix for remaining items, and scoped
  follow-up actions
- Success signal: remaining decisions are made and downstream tasks can be
  executed without re-litigating resolved intent

## Goal

Record the decisions that are already settled by A1–A5, then isolate remaining
policy choices for the source-tree projection and its conveyance contract.

## Decisions Already Made

- The source-tree projection is authoritative by construction (global
  completeness + intent-bearing diffs), but it is not epistemically privileged
  over other globally complete projections.
- Omission in the source-tree asserts deletion intent (A5).

## Decision Matrix

| Decision                 | Options                                                                                                           | Factors                                                                                | Notes                                                                                                                            |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Legacy node file support | A) Allow single-file `*.yaml` nodes<br>B) Require paired `*.meta.yaml` + content                                  | Backward compatibility vs schema contract clarity                                      | **Decision: B** (2025-12-24). Independent of A1–A5. Code currently supports fallback; docs do not mention it.                    |
| Orphan content handling  | A) Ignore silently<br>B) Flag as orphan (diagnostic)<br>C) Represent as invalid-state objects or diagnostics in O | Observability vs strictness; consistency with A4 (invalid meaning is represented in O) | **Decision: C** (2025-12-24). Tied to A4. Schema promises “flagged as orphans” but behavior is silent.                           |
| Apply surface parity     | A) Keep tool and porcelain apply semantics aligned<br>B) Allow divergence with explicit docs                      | Auditability, provenance metadata consistency                                          | **Decision: single semantic apply engine** (2025-12-24). Independent of A1–A5. Two apply paths exist; metadata stamping differs. |

## Deliverables

- Record the selected option for each remaining decision and the date chosen.
- Note any decision dependencies.
- Enumerate follow-up actions that become valid once decisions are set.

## Recorded Decisions

### Legacy node file support

- Choice: B) Require paired `*.meta.yaml` + content.
- Rationale: Preserve a single canonical source-tree shape; keep identity and
  projection hints explicit; avoid permanent dual-format complexity.
- Follow-up actions:
  - Remove legacy `*.yaml` fallback support entirely.
  - Add tests asserting refusal when only single-file YAML nodes exist.
  - Document that single-file YAML nodes are dropped without conversion.

### Orphan content handling

- Choice: C) Represent orphan content as invalid-state objects or diagnostics in
  O.
- Rationale: Consistent with A4; preserves signal without blocking projection;
  avoids silent loss.
- Follow-up actions:
  - Implement diagnostic event emission attached to container/workspace context.
  - Add tests for diagnostic emission.
  - Update docs to reflect diagnostic behavior.

### Apply surface parity

- Choice: Single semantic apply engine; tool and porcelain are front-ends with
  identical semantics.
- Rationale: Prevent multi-path meaning; preserve determinism and auditability;
  justify tool existence only for bulk, headless, or privileged modes.
- Constraint: Any divergence must be explicit (mode or flag) and semantically
  named; silent divergence is forbidden.

## Additional Decisions

### Apply semantics infrastructure

- Choice: Prefer shared apply infrastructure, but defer projection-shared vs
  projection-specific split until concrete needs emerge.
- Rationale: Directionally aligns with parity while avoiding premature
  structure.

### Workspace boundary enforcement

- Choice: Strict enforcement for all source-tree operations, not just apply.
- Rationale: Outside the workspace root, source-tree semantics do not exist.

## Follow-up Actions (post-decision)

- Align implementation with schema (projection planner + CLI surfaces).
- Document or remove legacy `*.yaml` fallback behavior.
- Implement orphan handling policy and tests.
- Normalize apply path metadata stamping if required.

## Non-Goals

- No immediate code changes.
- No schema rewrites before decisions are recorded.
- No policy selection by this task alone.

## Acceptance Criteria

- Each decision has a recorded choice, rationale, and timestamp.
- A concrete list of follow-up tasks exists and references the selected options.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - decisions recorded; follow-up tasks created; task
  closed
