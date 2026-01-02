# Repository Guidelines (AGENTS.md)

This file defines **standing, non-negotiable operating policy** for agents working in
this repository. It establishes how to think, how to act, and how to interact with
project state. Treat these rules as repo-local system instructions.

---

## Agent Operating Model

Rhizome development follows three concurrent loops. Agents must keep all three in
balance.

### 1. Outer loop — BDD / intent formation
- Clarify user-visible behavior, invariants, and semantics before optimizing or
  refactoring.
- Express intent via tasks, feature files, schema docs, or prose.
- It is acceptable (and expected) for functional tests to be red while intent is
  still forming.
- If the intent of a change is unclear, pause implementation and make intent
  explicit before proceeding.

### 2. Inner loop — TDD / mechanics
- Implement the smallest change that advances clarified intent.
- Drive correctness with unit tests and deterministic replay.
- Keep changes small, reviewable, and semantically coherent.

### 3. Maintenance loop — shared state coherence
- On each iteration, reconcile active work with task files, status, and roadmap.
- Update task status when intent shifts, work completes, or follow-ups are discovered.
- Keep project status and roadmap aligned with reality, even if only minimally.
- Treat stale or misleading task/state artifacts as technical debt.
- Close tasks promptly when acceptance is met (move from `docs/tasks/open` to
  `docs/tasks/closed`); prune non-actionable exit criteria so tasks can finish.
- Task graphs describe intent, risk, and consequence—not execution order.
  `depends_on` and `enables` are the same closure constraint from opposite ends:
  tasks may always be opened; `depends_on` constrains closure; `enables` hints
  at what closure unlocks; neither list must be exhaustive.

Progress is measured by increased semantic clarity, not just green tests.

---

## JJ Change Management (Invariant Policy)

- Treat each JJ change as a small, focused unit of work.
- Open new changes frequently (`jj new '@'`) so schema docs, core modules, CLI tools,
  and CI wiring remain easy to review in isolation.

### Commit description staging (mandatory)

When creating or updating a commit description:

- Write the full commit message to a workspace file:
  `tmp/codex-jj-describe.msg` (create or overwrite).
- Do **not** inline commit messages in any `jj describe` invocation.
- Apply the message using **only** this command shape (optionally with an
  explicit revision argument at the end, e.g. `@-`):

  cat tmp/codex-jj-describe.msg | jj describe --stdin

- The command invocation must remain invariant across runs; only the file contents
  may change.
- Do not use any other `jj describe` form beyond adding the optional revision
  argument.

---

## Local JJ Usage in Sandboxed Agents

- Writes under `.git/` may be blocked in sandboxed environments.
- `jj describe` and `jj new` may require escalation to record change metadata.
- Request escalation proactively before invoking jj commands.
- When Codex authors a JJ change:
  - Set the author to `Codex c/o Tim <tim@jvsw.com>`.
  - Tim may remain the committer.
  - Prefer `jj metaedit --author`; avoid deprecated flags.

---

## Commit Semantics & Provenance

### Commit style
- Commits must reflect **semantic atomicity, not diff size**.
- Use **Conventional Commits** consistently.
- The top-line summary must be **short and imperative**.
- Include a **bulleted list** in the commit body summarizing the concrete changes
  made, derived from the actual work performed.
- Explicit `Refs:` lines are unnecessary when the commit directly updates the
  corresponding task file; touching the task establishes the linkage.
- Refer to tasks in the commit body when doing so improves clarity.

### Commit-type hierarchy (Conventional Commits, Rhizome variant)

Rhizome treats Conventional Commits as a **semantic hierarchy**, not mutually
exclusive buckets. Ordering matters.

Priority (highest first):

1. **feat**
2. **fix**
3. **perf**
4. **refactor**
5. **test**
6. **docs**
7. **chore**
8. **tasks**

Rules:
- A commit may include lower-tier concerns, but its type must reflect the
  highest-impact effect.
- `test:` and `docs:` are reserved for exclusive changes.
- `refactor:` implies no behavioral change.
- `perf:` implies measurable or intended performance impact.

Breaking changes must be called out **prominently in the commit body** when
applicable, following Conventional Commit guidance.

### LLM provenance trailers (policy)

For LLM-assisted changes, append provenance trailers **when information is
available**:

```
LLM-Model:
LLM-Provider:
LLM-Session:
LLM-Agent:
LLM-Collaborator:
Human-Coauthor:
```

Rules:
- Do not invent or assume values.
- Fields may remain empty initially.
- The agent must introspect the environment to discover what can be populated.
- If required information is unavailable, ask before beginning work.
- Do not assume the collaborating model or agent; this varies by task.

---

## Testing & Validation

- Use **Behave** for user-visible behavior and intent validation:
  - Feature files live in `features/`.
  - Step definitions live in `features/steps/`.
- Use `python -m pytest` for unit tests; mirror `src/` paths under `tests/`.
- Favor property-based tests for reducers to ensure deterministic replay.
- If a feature manipulates the event log, include a replay scenario demonstrating
  round-trip integrity and document it in `schema/`.
- `ci-local.sh` is the canonical local validation entry point.
  - Do not inline or bypass checks that are already covered by this script.
  - Individual test execution is appropriate only when isolating failures;
    rely on `ci-local.sh` for authoritative validation.

---

## Project Structure & Canonical References

- Canonical documentation includes (but is not limited to):
  - `README.md`
  - `docs/vision.md`
  - `schema/ARCHITECTURE.md`
- Additional canonical documents may exist; avoid assuming this list is exhaustive.
- Add new protocol or policy specs alongside the architecture file when possible.
- Deterministic graph logic lives in `src/`, mirrored by `tests/`.
- Experimental viewers or notebooks belong in `experiments/`.
- Generated assets or exports belong in `artifacts/`.
- Reference files using relative paths so agents and humans share anchors.
- Treat `docs/roadmap.md`, `docs/status.md`, and `docs/tasks/open/*.md` as canonical
  sources of current and next work.

---

## Coding Style & Naming

- Target Python 3.11+ and TypeScript/ESM.
- Python: four-space indentation; modules use snake_case; classes use PascalCase.
- Events, nodes, and policies use past-tense verbs (`event_created`).
- Follow existing formatting and linting conventions; do not introduce new tools
  or assumptions without updating CI and documentation.

---

## Security & Configuration

- Do not commit secrets.
- Load API keys for local models via `.env.local` (Git-ignored).
- When proposing new storage backends, document trust boundaries, encryption
  expectations, and retention policy in the relevant schema document.

---

End of agent policy.
