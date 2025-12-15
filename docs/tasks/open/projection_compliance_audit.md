# Projection Compliance Audit (Source-Tree Canonicalization)

- Category: planning / audit
- Purpose: Enumerate projections/tools/workflows and assess compliance with
  source-tree canonicalization guardrails.
- Horizon: Single pass inventory and reasoning (static inspection; no edits).
- Outputs: Projection inventory, compliance assessment, gaps, and follow-up task
  suggestions.
- Success signal: All known projections/tools/workflows are listed with
  compliance status against the canonical source-tree rules and next actions are
  clear without re-litigation of authority.

## Goal

Enumerate existing projections, tools, and workflows and assess their compliance
with the source-tree canonicalization rules via static inspection and light
reasoning (no edits).

## Deliverables

- Inventory of projections/lenses/tools/workflows (Markdown, TUI document view,
  AST/LSP, notebook bridges, LLM rewrites, CLI/TUI porcelain surfaces) with
  pointers to their locations/docs.
- Compliance assessment for each against source-tree canon rules: persistence
  boundary, event emission via porcelain, identity reconstruction,
  validation/recompute/trust boundaries, no parallel persistence.
- Findings and gaps noted with recommended follow-up tasks (not fixes),
  including any required demotion/alignment or identity/provenance risks.
- Explicit confirmation that canonical authority is not reconsidered; audit is
  enforcement-oriented.

## Exit Criteria

- Complete inventory produced with compliance status per
  projection/tool/workflow and evidence references.
- Non-compliant or ambiguous cases identified with suggested follow-up tasks to
  resolve alignment.
- No code/data changes performed; outputs are documentation notes suitable for
  follow-up task filing.
- Canonical authority stance remains unchanged and explicitly referenced for all
  assessments.

## Scope

- In scope: static inspection of existing projections/tools/workflows; reasoning
  about compliance; documenting findings and suggested tasks.
- Out of scope: code changes, rewrites, or refactors; reopening canonical
  projection selection; implementing fixes.

## Messiness / Constraints

- Allowed: notes from code/doc review; lightweight reasoning; drafting follow-up
  suggestions.
- Not allowed: direct edits to projections or persistence behavior; bypassing
  the source-tree authority; speculative redefinition of canon.

## Plan (lightweight)

- Review docs and code to list current projections/tools/workflows.
- For each, map behaviors to canonical rules (persistence, event emission via
  porcelain, identity reconstruction).
- Record compliance status and propose follow-up tasks where gaps exist.

## Threading (registry and graph fields)

- file_id: projection_compliance_audit
- human_title: Projection Compliance Audit
- origin: docs/tasks/open/source_tree_projection_canonicalization.md
- path: docs/tasks/open/projection_compliance_audit.md
- section: n/a
- depends_on: docs/tasks/open/source_tree_projection_canonicalization.md
- enables: follow-up tasks for projection alignment/demotion and enforcement
- capabilities: canonical projection governance (audit)
- state: open
