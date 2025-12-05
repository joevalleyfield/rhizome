# Contributing to Rhizome

Rhizome is a small team and a big vision. This document captures the guiding
mental model that keeps our tasks bounded and our reviews focused.

## Forward Is Our North Star

**Forward is movement toward Rhizome as a medium where ideas can originate in
any form and seamlessly evolve across conversation, code, and narrative while
preserving identity, meaning, and executability.**

This definition governs how we slice work:

- If a change moves the system toward that medium, it belongs in the task at
  hand.
- If not, write it down as cleanup or park it for a future task.
- Work that improves fluidity across modalities (projections, bundles, logs,
  event/reducer surfaces, viewers) is high priority.

## Working With Tasks

Rhizome tracks work through the task files in `docs/tasks/open/` and `docs/tasks/closed/`.
Before starting new work, review the applicable task file to understand dependencies,
exit criteria, and known smells. Use `jj describe --stdin` with a conventional-commit
style summary when closing a task, and prefer small, focused changelogs.

## Reviews & Testing

- Keep tests simple: `python -m pytest` drives the core suite.
- `behave` features cover higher-level flows.
- `npx markdownlint README.md schema/**/*.md` guards doc changes.
- Keep contributions ASCII-only except where required.

See the root README and AGENTS instructions for additional operational details.
