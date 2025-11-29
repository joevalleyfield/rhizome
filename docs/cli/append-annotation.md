# `append-annotation`

Attach an annotation node to an existing graph node via the porcelain CLI without touching reducer internals. The command writes the annotation YAML to the workspace and emits an `annotation_created` event.

## Usage

```bash
rhizome append-annotation TARGET \
  --body "note content" \
  [--name NOTE_NAME] \
  [--format markdown] \
  [--attachment-role comment] \
  [--annotation-role review] \
  [--state draft] \
  [--thread THREAD_ID] \
  [--path section:1] \
  [--tag extra-tag] \
  [--order-position 1 --order-key anchor#1] \
  [--projection-source markdown --projection-path body:1 --projection-anchor story-1]
```

Global options such as `--allow-prefix` and `--prompt/--no-prompt` apply.

## Arguments

- `TARGET` — node name or UUID to annotate (definition, instance, or annotation nodes).
- `--body` / `--body-file` — annotation body content (required).
- `--format` — body format; defaults to `markdown`.
- `--name` — optional annotation name; used for the node filename.
- `--attachment-role` — role on the attachment edge (e.g., `comment`, `review`).
- `--path` — projection/path hint for the attachment address.
- `--annotation-role` — annotation-level role stored in `meta.role`.
- `--state` — lifecycle state (e.g., `draft`, `open`, `resolved`).
- `--thread` — thread identifier for grouping related annotations.
- `--tag` — repeatable extra tags; `annotation` is added automatically.
- `--order-position` / `--order-key` — deterministic ordering hints.
- `--projection-*` — optional projection metadata (`source`, `path`, `anchor`, `slug`, `uuid`).
- `--actor` / `--context` — optional event envelope metadata.

## Behavior

- Resolves the target from `--nodes-dir`; fails if unknown or body is empty.
- Creates a `type: annotation` node with an `annotation` edge pointing to the target.
- Emits `annotation_created` into `--log` and writes the node to `--nodes-dir`, refusing to overwrite existing files.
- Tags always include `annotation`; supplied tags are merged and deduplicated.
