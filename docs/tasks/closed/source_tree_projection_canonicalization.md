# Source-Tree Projection Canonicalization (Meta-Arc)

- Category: planning / meta / arc
- Purpose: Crown the source-tree projection as the sole canonical projection and
  set decomposition guardrails.
- Horizon: Immediate declaration; guides near-term arcs.
- Outputs: Canonical projection decision, decomposition frame, guardrails for
  derived lenses.
- Success signal: All porcelain/derivative work targets the source-tree
  projection; follow-up arcs align to this frame without reopening the decision.

## Goal

Formally declare the source-tree projection (directory of fragments/files) as
the authoritative projection for Rhizome, demoting all other projections to
derived/ephemeral lenses, and provide decomposition guidance for subsequent arcs
without re-litigating the canonical choice.

## Deliverables

- Canonical statement: the source-tree projection is the sole authoritative
  projection; identity, persistence, and reversibility anchor here
  (snapshot/epoch contract, deterministic recompute, serialization authority).
- Derived/ephemeral projection rules: Markdown, TUI doc view, AST/LSP, notebook,
  and LLM rewrites may act only as lenses and event emitters through porcelain;
  they may not persist independent state, introduce new canonical node types, or
  bypass validation/recompute/trust boundaries.
- Decomposition frame: clearly scoped arcs for source-tree v1 completion,
  projection alignment/demotion, ephemeral editing lenses, and
  performance/hardening follow-ups, including which task shapes belong under
  each.
- Guardrails for future agents: explicit prohibition on new canonical
  projections or persistent lenses without revising this task; all porcelain
  clients target the canonical projection.

### Operational meaning of “canonical”

- Persistence boundary: only the source-tree projection writes and owns
  persisted state.
- Reversibility and replay: deterministic recompute (preview/apply) and
  validation are anchored on source-tree files; other projections replay through
  porcelain into source-tree mutations.
- Event emission: mutations are validated, replayable events targeting
  source-tree files via porcelain (preview/apply), never direct writes or
  parallel persistence.
- Identity authority: chunk/definition/instance identities and provenance are
  defined and resolved in the source tree; derived lenses cannot mint identities
  directly. If an identity cannot be reconstructed deterministically from the
  source tree alone, it is invalid.
- Non-goal: canonical status defines authority, not ergonomics; preferred
  editing surfaces or UX do not imply canonical persistence.

### Decomposition guidance (apply when filing follow-on tasks)

- Source-tree v1 completion: tasks that finalize canonical file layout,
  serialization rules, identity enforcement, and recompute workflows.
- Projection alignment/demotion: tasks that realign
  Markdown/TUI/AST/LSP/notebook projections to consume/emit events through
  porcelain, ensuring no persistent state outside the source tree.
- Ephemeral editing lenses: tasks that improve AST/LSP/LLM or notebook editing
  surfaces as transient lenses with strict event emission into the source tree.
- Performance/hardening: tasks that tune validation/recompute/preview/apply
  performance and trust boundaries while keeping the source tree authoritative.

### Failure modes this prevents

- Split-brain persistence across projections.
- Irreversible edits originating outside source-tree files.
- Identities or provenance that cannot be replayed from disk.
- Tool-driven canon drift (e.g., notebook becomes de facto source of truth).

## Exit Criteria

- Decision recorded in this task: source-tree projection is canonical; no other
  projection may become canonical without explicitly superseding this meta-arc.
- Rules for derived/ephemeral projections documented, including allowed
  behaviors (lenses, event emission) and prohibitions (persistence, new
  canonical node types, bypassing validation/recompute/trust gates).
- Decomposition guidance captured with arcs mapped to the appropriate domains
  (source-tree completion, projection alignment/demotion, ephemeral lenses,
  perf/hardening), enabling follow-up task creation without ambiguity.
- Guardrails stated for future agents; porcelain alignment to the source-tree
  projection is explicit.

## Scope

- In scope: authoritative projection declaration; roles/limitations of derived
  and ephemeral projections; decomposition frame for follow-on arcs; guardrails
  preventing canonical drift.
- Out of scope: re-evaluating which projection is canonical; detailed
  implementation tasks for specific projections; speculative notebook/AST
  roadmaps beyond their role as derived lenses.

## Messiness / Constraints

- Allowed: concise architectural statements; minimal decomposition pointers to
  unblock follow-up task filing.
- Not allowed: reopening canonical projection selection; introducing new
  persistent projections; burying decisions in chat instead of this task.

## Plan (lightweight)

- Capture the canonical decision and operational meaning (persistence,
  reversibility, identity authority).
- Enumerate allowed/forbidden behaviors for derived/ephemeral projections.
- Lay out decomposition arcs and what belongs in each.
- State guardrails and porcelain targeting requirements.

## Outcome

- Canonical decision enforced: source-tree projection crowned as sole
  authoritative projection with paired metadata/content layout, watcher routing
  split by role, and porcelain-only event admission with provenance.
- Derived lenses demoted/fenced: demotion loop closed with append gate sentinel;
  notebook and conversation imports now fenced through porcelain apply with
  provenance; no parallel persistence remains.
- Decomposition arcs executed: source-tree v1 completion invariants codified and
  enforced; projection alignment/demotion arc converged; compliance audit
  completed; ephemeral lens invariants documented. AST projection work remains
  as a future lens under this governance.
- Guardrails held: no new canonical projections introduced; future lenses must
  route through porcelain and avoid persistence/identity minting.

## Threading (registry and graph fields)

- file_id: source_tree_projection_canonicalization
- human_title: Source-Tree Projection Canonicalization
- origin: canonical_source_tree_metaarc_instruction.md (instruction)
- path: docs/tasks/closed/source_tree_projection_canonicalization.md
- section: n/a
- depends_on: none
- enables: source-tree v1 completion arc; projection alignment/demotion tasks;
  ephemeral editing lens tasks; perf/hardening follow-ups
- capabilities: canonical projection governance
- state: closed
