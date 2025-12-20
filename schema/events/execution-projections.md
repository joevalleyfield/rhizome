# Execution Projections (Informative)

This document is informative, not normative. Canonical execution semantics are
defined in `schema/events/execution.md`. The patterns below describe how
projections may surface execution events without creating new invariants.

---

## 1. Projection Role

Projections typically:

- render `ExecutableBlock` identities as stable, selectable surfaces,
- display execution history (`ExecutionRequested` / `ExecutionCompleted`),
- surface artifacts inline or via expandable views, and
- provide affordances to request execution.

Projections never execute directly; they emit `ExecutionRequested` events. They
also act as trust boundaries between canonical events and human or agent
interaction.

---

## 2. Inline Rendering Patterns

Common projection behaviors include:

- showing the most recent `ExecutionCompleted` beneath a block,
- collapsing or expanding execution history,
- selecting which artifacts to display inline (text, tables, diffs), and
- rendering execution metadata (actor, intent, timestamp, executor).

Inline output is always derived from artifacts, never treated as the artifact.

---

## 3. Initiating Execution from a Projection

Projections often provide a run/execute affordance that:

- gathers inputs or parameters from the user or context,
- captures intent metadata (e.g. explore, validate, propose), and
- emits an `ExecutionRequested` event.

The projection does not run code; it only requests execution.

---

## 4. Re-execution and Comparison

Projections may:

- surface multiple executions of the same block,
- allow side-by-side comparison of artifacts,
- highlight differences in inputs, environment, or executor metadata.

These patterns rely on append-only execution history rather than mutation.

---

## 5. Replayable vs Explainable Executions

Projections may distinguish executions that are:

- **replayable** (sufficient inputs + environment for deterministic re-run),
- **explainable** (sufficient context for audit, not deterministic re-run).

A replay affordance may be shown only for replayable executions, while
explainable executions may emphasize provenance and audit views.

---

## 6. Proposals and Acceptance Flow

Projections may render proposal artifacts (diffs, tasks, suggested edits) and
provide acceptance/rejection affordances. Acceptance emits explicit apply events
that reference the artifacts being accepted, preserving the execution boundary.

---

## 7. Projection Types (Non-exhaustive)

At a conceptual level, execution projections might include:

- markdown or wiki views,
- terminal or TUI views,
- notebook-like interactive views,
- agent-driven or batch projections.

No specific syntax or layout is assumed.

---

## Explicit Non-Goals

This document does not:

- introduce new invariants,
- redefine execution semantics,
- define block syntax,
- specify executors or runtimes,
- prescribe storage layouts.
