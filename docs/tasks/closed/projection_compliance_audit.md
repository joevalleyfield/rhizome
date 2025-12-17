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

## Findings (static inspection)

- Source-tree projection (canonical; `schema/source-tree-projection.md`,
  `src/rhizome/projection/source_tree.py`): Compliant; paired metadata/content
  layout enforced, watcher routing split by role, porcelain and bundle flows
  emit via apply with provenance.
- Notebook bridge (derived lens; `src/rhizome/notebook/bridge.py`): Emits
  deterministic events for sessions/cells; no persistent state. Must continue to
  route through porcelain apply; keep projection hints constrained to metadata,
  not content. Follow-up: add provenance/assertions for notebook import path.
- Conversation transcript projection (derived lens;
  `src/rhizome/conversation/projection.py`): Parses markdown transcripts into
  events with deterministic IDs; no persistence outside source tree. Ensure
  apply path remains via porcelain/batch. Follow-up: add provenance stamps/tests
  for transcript imports.
- Bundle acceptance/export (tools; `src/rhizome/bundle_acceptance.py`,
  `src/rhizome/porcelain/cli.py` bundle commands): Round-trips now produce
  paired meta/content files; persists only via source-tree projection. Compliant
  under paired layout; monitor for direct file writes outside porcelain.
- CLI/TUI porcelain surfaces (`src/rhizome/porcelain/cli.py`, TUI doc view):
  Event admission fenced to porcelain apply with provenance; no parallel
  persistence. Compliant post demotion loop; sentinel test guards append gate.
- AST/LSP / LLM rewrite lenses: Not present as persistent projections; treated
  as future ephemeral lenses only. No compliance risk today; any new lens must
  emit via porcelain and avoid persistence.

## Follow-up suggestions

- Add provenance/assertions for notebook and conversation import flows to prove
  porcelain admission and non-persistence.
- Keep bundle/porcelain flows under the append gate sentinel; extend sentinel if
  new porcelain entry points appear.
- When AST/LSP/LLM lenses land, ensure tasks are filed to fence persistence and
  identity minting.

## Outcome

- Audit completed: all known projections/tools inventoried; source-tree, bundle,
  porcelain CLI/TUI compliant under paired layout and porcelain apply with
  provenance.
- Notebook and conversation imports now enforced via porcelain apply with
  provenance/actor and guarded by tests; follow-up tasks closed.
- No remaining non-compliant projections identified; future AST/LSP/LLM lenses
  will follow the documented ephemeral invariants.

## Threading (registry and graph fields)

- file_id: projection_compliance_audit
- human_title: Projection Compliance Audit
- origin: docs/tasks/open/source_tree_projection_canonicalization.md
- path: docs/tasks/closed/projection_compliance_audit.md
- section: n/a
- depends_on: docs/tasks/open/source_tree_projection_canonicalization.md
- enables: follow-up tasks for projection alignment/demotion and enforcement
- capabilities: canonical projection governance (audit)
- state: closed
