# Executable Blocks as Canonical Events

This document defines policy-level schema invariants for execution in Rhizome.
Executions are recorded as canonical events and remain independent of any
projection format (Markdown, Org, notebooks, etc.). This is a
policy/specification for events and invariants, not an implementation guide.

---

## Principles (non-negotiable)

1. Execution is explicit. Nothing executes implicitly.
2. Execution is not editing. Execution alone never mutates canonical state.
3. Outputs are first-class artifacts, not projection-only text.
4. Executable blocks are identifiable independent of their projections.
5. Executors are pluggable; policy records execution, not how to run it.
6. Provenance is mandatory; execution is replayable and explainable.

---

## Canonical Concepts

### ExecutableBlock

An **ExecutableBlock** is a stable, canonical identity for a runnable block. Its
identity is distinct from any particular textual projection.

Required attributes (policy-level):

- `id`: stable identifier.
- `executor`: declared executor type (e.g. python, shell, sql, llm).
- `inputs`: declared inputs (by name, role, or type; policy does not define a
  concrete schema here).
- `scope`: safety classification (pure, effectful, unsafe, etc.).
- `origin`: provenance anchor linking the block to its projections.

Notes:

- The block identity is persistent even if its projection text changes.
- The block MAY have multiple projections; no projection is authoritative alone.
- The identity MUST be anchored to an explicit provenance reference (such as a
  creation event or declared origin), not inferred solely from projection text.

### ExecutionRequested (event)

The **ExecutionRequested** event is the only valid trigger for execution.

Required invariants:

- MUST reference the `ExecutableBlock` identity.
- MUST declare actor, intent, inputs, and parameters.
- MUST capture environment context sufficient for replay or explanation.
- MUST be recorded before execution begins.
- Execution intent metadata is advisory and MUST NOT alter execution semantics;
  it exists to support projection, filtering, and policy enforcement.

### ExecutionCompleted (event)

The **ExecutionCompleted** event records outcomes for a prior request.

Required invariants:

- MUST reference the corresponding `ExecutionRequested` event.
- MUST record success or failure.
- MUST enumerate produced artifacts.
- MUST capture execution metadata (timestamps, executor identity, environment
  info, and any errors).

### Artifacts

Artifacts are canonical outputs of execution. They are referenceable, typed
objects stored as part of the event log or its attached storage.

Required invariants:

- Each artifact MUST have a stable identifier.
- Each artifact MUST declare a type (text, data, file, proposal, diff, etc.).
- Artifacts MUST be addressable independently of projections.
- Inline display of artifacts in a document or UI is a projection only.

### Execution Metrics

- Metrics describe realization, not meaning.
- Metrics attach to execution-to-materialization edges as metadata.
- Metrics enable cost-aware caching and recomputation policy; they do not alter
  canonical semantics.

### Acceptance / Apply Boundary

Execution MAY produce proposals or diffs, but these are not applied to canonical
state unless an explicit acceptance/apply event is emitted.

Required invariants:

- Execution alone never mutates canonical state.
- Any canonical mutation MUST be captured by explicit acceptance/apply events.
- Acceptance MUST reference the specific artifacts it is applying.

---

## Lifecycle

1. **ExecutableBlock exists** (identity + executor + inputs + scope).
2. **ExecutionRequested** references the block and declares intent and inputs.
3. **ExecutionCompleted** records results and artifacts.
4. **Optional Acceptance/Apply** event applies selected artifacts to canonical
   state; no other event may do so implicitly.

This lifecycle is append-only and replayable. Reprojection does not alter
execution history; it only changes how it is displayed.

---

## Provenance Requirements

Every execution event MUST record enough provenance for reasoning and replay:

- Actor identity (human, agent, or system).
- Executor identity (tool name, version, and runtime where available).
- Environment context (working directory, config, sandbox, model info, etc.).
- Inputs and parameters as passed to the executor.
- Output artifacts and their identifiers.

When exact replay is not possible (e.g. external services), the event MUST still
capture intent, inputs, and environment context to enable auditing.

Executions fall into two provenance expectations:

- **Replayable**: environment + inputs are sufficient for deterministic re-run.
- **Explainable**: environment + intent are sufficient for audit, not re-run.

---

## Explicit Non-Goals

- UI/UX or projection syntax definitions.
- Implementation code or execution engine design.
- Task orchestration or scheduling logic.
- Performance optimization details.
