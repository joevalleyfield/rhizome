# Repository Guidelines

## Project Structure & Module Organization

Rhizome is currently schema-forward: canonical docs live at `README.md` and
`schema/ARCHITECTURE.md`. Add new protocol or policy specs alongside the
architecture file so reviewers can diff them together. When code starts landing,
place deterministic graph logic in `src/` (mirrored by `tests/`), isolate
experimental viewers or notebooks under `experiments/`, and keep any generated
assets or exports in `artifacts/` to avoid polluting the root. Reference files
in discussions using their relative paths (for example,
`schema/event-stream.md`) so agents and humans share the same anchor.

`docs/roadmap.md`, `docs/status.md`, `docs/tasks/open/*.md` are all good places
to look for and update next available actions.

## Build, Test, and Development Commands

Use fast feedback loops even while the codebase is mostly documentation. Run
`npx markdownlint README.md schema/**/*.md` before sending a PR to catch style
regressions. Prototype code should ship with a thin CLI—prefer
`python -m tools.replay` or `node tools/graph-cli.mjs` style entry points so
they can be executed without global installs. Once reducers and the reasoning
bus emerge, wire up a `make check` target that chains `markdownlint`, unit
tests, and any schema validators for reproducibility. After updating docs,
scripts/format-docs.sh should be run to make the format consistent.

### JJ Change Management

- Treat each JJ change as a small, focused unit of work.
- Prefer `jj describe --stdin` with a conventional-commit style summary once a
  change is logically complete.
- Open new changes frequently (`jj new '@'`) so schema docs, core modules, CLI
  tools, and CI wiring remain easy to review in isolation.

### Local Testing Preferences

- Use `python -m pytest` as the primary unit-test entry point; keep tests
  mirrored under `tests/` with paths that reflect `src/`.
- Use Behave for higher-level, user-visible behavior (CLI, event flows); feature
  files live in `features/`, step definitions in `features/steps/`.
- `ci-local.sh` is the canonical local check runner and should stay green: it
  runs `pytest`, then `behave`, then `markdownlint-cli2` on core docs.

## Coding Style & Naming Conventions

Target Python 3.11+ for backend utilities and TypeScript/ESM for any viewers.
Use four-space indentation in Python, two spaces in TS/JSON. Modules should be
snake_case (`event_bus.py`), while exported classes use PascalCase
(`ReasoningBus`). Events, nodes, and policies should use past-tense verbs
(`event_created`) to stay consistent with the log. Run `ruff format` on Python
when available and `eslint . --ext .ts,.tsx` for frontend experiments; include
config files alongside the code that relies on them.

## Testing Guidelines

Mirror each module in `tests/` using the same relative path (`src/bus/replay.py`
→ `tests/bus/test_replay.py`). Favor property-based tests for reducers to ensure
event replay stays deterministic, and include golden JSONL fixtures under
`tests/data/`. Execute `pytest` (or `bun test` for TypeScript utilities) before
publishing. If a feature manipulates the event log, add a replay scenario that
demonstrates round-trip integrity and document it in `schema/`.

## Commit & Pull Request Guidelines

Follow the short, imperative commit style already used in the repo
(`Add schema skeleton`, `Document reasoning bus`). Reference issues with
`Refs #42` in the body when relevant. Each pull request should describe the
motivation, the files touched, and any schema migrations or compatibility notes.
Attach screenshots or short terminal transcripts for CLI-facing changes, and
call out follow-up work explicitly so other agents can queue behind you.
- For LLM-assisted changes, append commit trailers to record provenance, e.g.:
  ```
  LLM-Model: codex-max-low-2025-12-08
  LLM-Provider: OpenAI
  LLM-Session: (leave blank or paste a durable link; include start/end timestamps for log lookup)
  LLM-Agent: Codex
  Human-Coauthor: Tim Myers <tim@jvsw.com>
  ```
  Tip: use `ls -lrt ~/.codex/sessions/YYYY/MM/DD/` to locate the relevant Codex session log.

### Commit-Type Hierarchy (Conventional Commits, Rhizome Variant)

Rhizome treats Conventional Commits as a semantic _hierarchy_, not as mutually
exclusive buckets. Atomicity takes precedence over purity: a single logical
change may span multiple concerns, but the prefix must reflect the **highest
impact** of that change.

The hierarchy is:

1. **BREAKING:** any change that requires user-facing migration
2. **feat:** introduces new capability or surface area
3. **fix:** corrects faulty behavior
4. **perf / refactor:** internal improvements without altering semantics
5. **test / docs:** verification or documentation changes
6. **chore:** non-functional repository maintenance (misc files, tooling
   scaffolding)

Rules:

- A commit may include lower-tier concerns, but its prefix must match the
  highest-tier effect.
- `docs:` is reserved for documentation-only changes.
- `test:` is reserved for test-only changes.
- `refactor:` implies no behavioral change.
- `chore:` is strictly for housekeeping not covered by build/ci/perf/refactor.
- `tasks:` is a Rhizome-specific type used when introducing or closing a task.

This model preserves commit atomicity while still giving agents and automation a
reliable semantic signal.

## Security & Configuration Tips

Do not check secrets into the repo; load API keys for local models via a
`.env.local` that is ignored by Git. When proposing new storage backends,
describe the trust boundary, encryption expectations, and retention policy
inside the corresponding schema document so downstream deployments can audit the
change.

## Local jj usage in sandboxed agents

- The harness can block writes under `.git`; `jj describe` / `jj new` will fail
  with “Operation not permitted” unless run with escalated permissions.
- Request escalation proactively when running jj commands so change metadata is
  recorded.
- When Codex authors a JJ change, use `Codex c/o Tim <tim@jvsw.com>` as the
  author; Tim can remain the committer. Prefer `jj metaedit --author` for
  author updates (instead of deprecated `jj describe --author`).
- When Codex authors a JJ change, use `Codex c/o Tim <tim@jvsw.com>` as the
  author; Tim can remain the committer.
