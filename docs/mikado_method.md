# Mikado Method (Agent Reference)

This document defines **Mikado Mode** as an _explicit fallback strategy_ for
agents when normal task decomposition or implementation progress stalls.

It is not a default workflow. It is a recovery technique.

---

## When to Switch to Mikado Mode

Enter Mikado Mode when one or more of the following symptoms appear:

- Forward progress produces _new abstractions_ instead of fewer constraints
- Tasks grow broader or more architectural with each iteration
- The solution space keeps expanding rather than collapsing
- You are tempted to introduce a projection, framework, or new layer to "make
  things fit"
- You cannot name the concrete reason a simple change fails

If progress feels busy but non-convergent, stop and switch modes.

---

## Core Principle

> **Do not design the solution. Excav­ate the constraints.**

The Mikado Method works by attempting the desired change _as if it were
trivial_, then turning each failure into an explicit prerequisite task. Progress
proceeds bottom‑up by removing constraints, not top‑down by inventing structure.

---

## Mikado Rules (Operational)

1. **State the target change clearly**  
   One concrete end goal. No implied implementation.

2. **Attempt the smallest direct step**  
   Modify the system as if the goal were easy.

3. **Stop at the first failure**  
   No workarounds. No refactors. No redesigns.

4. **Name the blocker precisely**  
   Identify the exact condition that prevented the step.

5. **Record the blocker as a prerequisite task**  
   The original task is paused. The blocker becomes the new focus.

6. **Repeat recursively**  
   Apply the same process to the blocker.

7. **Resolve bottom‑up**  
   Complete leaf tasks first. Each completion unlocks exactly one parent.

---

## What Counts as a Blocker

A blocker is a _concrete constraint_, for example:

- An invariant that is violated
- A caller assumption that no longer holds
- An ordering or lifecycle dependency
- Tight coupling that prevents isolation
- Missing data at the moment it is required

A blocker is **not**:

- A desire for cleanliness
- A hypothetical future need
- An architectural preference
- A new abstraction that might simplify things

If the statement contains "we should introduce…", it is not a blocker.

---

## Critical Anti‑Pattern

### Jumping to Abstractions

Introducing a projection, framework, or general mechanism during Mikado Mode
indicates the method has already failed.

This usually means:

- The true constraint was not identified
- The failure was bypassed instead of recorded
- New dependencies are being created rather than removed

**Correct response:**

> Ask: _What specifically prevents the naive change from working right now?_

That answer is the next task.

---

## Task Shape Guidance

Each Mikado task should be narrowly framed and answer three questions:

- What was attempted?
- Why did it fail?
- What must be true for it to succeed?

Do not encode solutions beyond the immediate step. The task exists to remove
_one_ constraint.

---

## Completion Signal

You are exiting Mikado Mode successfully when:

- Tasks are shrinking in scope
- Constraints are disappearing, not moving
- A previously blocked change becomes obvious or mechanical
- Abstractions, if introduced, are forced by resolved constraints rather than
  speculation

At that point, resume normal task elaboration.

---

## Usage Note for Agents

Mikado Mode is a conscious switch.

If you notice abstraction churn or plan inflation, stop, descend, and remove
constraints until the path forward becomes unavoidable.
