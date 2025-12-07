# Task Example Fixtures

This directory mirrors the tiny catalog we use for CI/demo projection runs,
but it lives under `tests/data` so both tests and docs can reference the same
fixtures. The templates are minimal so regenerating `artifacts/task-graph.json`
doesn’t require crawling the full `docs/tasks` directory.

Use the standard projection helpers with explicit roots:

```bash
python -m rhizome.task_instance_generator \
  --templates-root tests/data/task_examples \
  --instances-root tmp/ci-task-instances \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --assigned-to "ci"

python -m rhizome.tools.task_graph \
  --templates-root tests/data/task_examples \
  --instances-root tmp/ci-task-instances \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --provenance-source "ci" \
  --out artifacts/ci-task-graph.json
```

Because the fixtures live under `tests/data`, any pytest or behave scenario can
reuse them without duplication. The example script in `scripts/demos/task-demo`
can also point at this directory so docs remain accurate.
