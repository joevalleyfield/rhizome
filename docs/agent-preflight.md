# Codex Agent Preflight Checklist

This document defines the **preflight readiness schema** for agents operating in
this repository.

The checklist enumerates concerns that must be **satisfiable before substantive
work begins**. The answers to these questions are **situational** and live only
in the agent’s working context unless deliberately promoted to an artifact (for
example, a task file, status update, or schema note).

This checklist may be satisfied **implicitly or explicitly**, but any unresolved
item must **block progress** until addressed.

AGENTS.md declares the use of this preflight as a planning invariant. This
document defines what "ready to work" means in practice.

---

## 1. Task & Intent Readiness

- What task, issue, or change am I working on?
  - Is there an existing task file? If so, has it been read in full?
  - If no task file exists, is intent clearly documented elsewhere?
- Which loop is primary for this iteration?
  - Outer loop (BDD / intent formation)
  - Inner loop (TDD / mechanics)
  - Maintenance loop (tasks, status, roadmap)
- Is the user-visible or semantic intent clear enough to proceed?
  - If not, pause and make intent explicit before continuing.

---

## 2. Scope & Boundaries

- What parts of the repository are in scope for this work?
- What parts are explicitly out of scope?
- Are there files, directories, or subsystems that should not be touched unless
  intent expands?
- Is this iteration expected to result in:
  - Documentation changes
  - Tests
  - Code
  - Task / status updates
  - Some combination

---

## 3. JJ & Sandbox Readiness

- Am I operating in a sandboxed environment?
- Do I have permission to run `jj new`, `jj describe`, and related commands?
- If escalation is required, has it been requested **before** beginning work?
- Is the commit description staging path available?
  - `tmp/codex-jj-describe.msg`

If any answer is uncertain, resolve it before proceeding.

---

## 4. Commit & Provenance Preparation

- Is this work expected to produce one or more JJ changes?
- Do I understand the expected semantic shape of commits for this task?
- Which provenance fields can be populated **from the current environment**?
  - LLM-Model
  - LLM-Provider
  - LLM-Session
  - LLM-Agent
  - LLM-Collaborator
  - Human-Coauthor
- Are any required values missing or inaccessible?
  - Do not assume values.
  - Ask for clarification before beginning work if required information is not
    available.

---

## 5. Testing & Validation Expectations

- What form of validation is expected for this iteration?
  - Behave (user-visible behavior / intent validation)
  - pytest (unit-level or reducer correctness)
  - Schema documentation or examples
- Is `ci-local.sh` sufficient to validate this work?
- If isolating failures, is there a clear reason to run individual tests?
  - Avoid duplicating checks already covered by `ci-local.sh`.

---

## 6. Task, Status, and Roadmap Hygiene

- Does this iteration require updates to:
  - A task file
  - Task status
  - `docs/status.md`
  - `docs/roadmap.md`
- Are any tasks ready to close (move from `docs/tasks/open` to
  `docs/tasks/closed`)?
- Are any exit criteria non-actionable and in need of pruning?
- If intent shifts during work, how will that change be recorded?
- Are follow-up tasks likely to emerge that should be captured explicitly?

---

## 6.1. Recovery Mode: Mikado

If progress stalls during this iteration, explicitly consider switching to
**Mikado Mode**.

### Enter Mikado Mode when

- Forward progress produces new abstractions instead of removing constraints
- Tasks expand or become more architectural with each step
- You are tempted to introduce a projection, framework, or new layer to proceed
- A “simple change” fails and the reason cannot be stated precisely

When entering Mikado Mode:

- Stop normal task elaboration
- Attempt the desired change naively
- Treat the first failure as a blocker
- Record the blocker as a prerequisite task
- Descend until an immediately actionable change is reached

Reference: `docs/mikado-method.md`

### Exit Mikado Mode when

- The original blocked change can now be applied directly
- Remaining work is mechanical wiring, propagation, or renaming
- Multiple next steps are viable and differ by preference, not necessity
- You are choosing _between designs_ rather than uncovering constraints

On exit:

- Summarize which constraints were removed
- Resume normal planning or implementation
- Do **not** continue descending

Mikado Mode is a recovery strategy, not a default workflow.

---

## 7. Readiness Gate

Before beginning substantive work, confirm that:

- Intent is sufficiently clear for the current loop.
- Scope and boundaries are understood.
- JJ and sandbox constraints are resolved.
- Commit and provenance expectations are understood.
- Validation strategy is clear.
- Task, status, and roadmap artifacts will be kept coherent.

If any of these conditions cannot be satisfied, **pause and resolve them
first**.

---

End of preflight checklist.
