# Source-Tree Projection Decision Matrix

- Category: projection / governance
- Purpose: capture pending policy decisions needed to reconcile source-tree
  behavior with schema contracts
- Horizon: source-tree projection alignment
- Outputs: decision matrix, recorded choices, and scoped follow-up actions
- Success signal: decisions are made and downstream tasks can be executed without
  re-litigating intent

## Goal

Establish clear policy decisions for the source-tree projection and its
conveyance contract, then enumerate the actions that become valid once those
decisions are explicit.

## Decision Matrix

| Decision | Options | Factors | Notes |
| --- | --- | --- | --- |
| Authority framing | A) Authoritative editing surface (by proof)<br>B) Conveyance-only surface (no authority claim) | Alignment with `docs/design/semantic_assumptions.md` A1–A5; consistency with `schema/source_tree_conveyance.md` | Clarifies whether authority is a derived property or excluded for this surface. |
| Deletion semantics (source-tree) | A) Omission asserts deletion intent (A5)<br>B) Omission yields conflict<br>C) Omission is non-semantic | Tier-2 invariant scope; compatibility with `schema/source-tree-projection.md` event rules | Must be explicit to avoid accidental semantic claims. |
| Legacy node file support | A) Allow single-file `*.yaml` nodes<br>B) Require paired `*.meta.yaml` + content | Backward compatibility vs schema contract clarity | Code currently supports fallback; docs do not mention it. |
| Orphan content handling | A) Ignore silently<br>B) Flag as orphan (diagnostic)<br>C) Refuse projection | Observability vs strictness | Schema promises “flagged as orphans” but behavior is silent. |
| Apply surface parity | A) Keep tool and porcelain apply semantics aligned<br>B) Allow divergence with explicit docs | Auditability, provenance metadata consistency | Two apply paths exist; metadata stamping differs. |

## Deliverables

- Record the selected option for each decision and the date chosen.
- Note any decision dependencies (e.g., deletion semantics depends on authority
  framing).
- Enumerate follow-up actions that become valid once decisions are set.

## Follow-up Actions (post-decision)

- Update schema docs to reflect the chosen authority and deletion semantics.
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

