# Porcelain naming and ambiguity guidance

Porcelain resolution is pragmatic: it favors precise matches and lets you opt
into fuzzier lookups when you want speed.

## Defaults

- Exact match on name (case-insensitive).
- Exact match on full UUID.
- Prefix/suffix matching is **off** unless you pass `--allow-prefix` on the
  command.

## Prefix/suffix lookups

- Pass `--allow-prefix` (global flag) to match UUID or name prefixes/suffixes.
- If multiple candidates match, the CLI will prompt in an interactive TTY; use
  `--no-prompt` to make ambiguity a hard error (recommended for scripts).

## Recommendations

- Prefer unique, descriptive names to avoid collisions.
- Use `--allow-prefix` only in tight contexts (small working sets) to reduce
  ambiguity.
- When scripting, stick to full UUIDs for deterministic behavior.

## Error messages

- `unknown node: <id>` → nothing matched; use a fuller name or UUID.
- `ambiguous node name '<id>'` → multiple matches; use a more specific
  identifier or disable `--allow-prefix`.

These conventions mirror the porcelain quickstart examples in `README.md` and
the BDD scenario in `features/porcelain_cli.feature`.

## Demo tie-in

The porcelain demo in `examples/porcelain-demo/` uses exact names for clarity.
You can opt into `--allow-prefix` during the demo if you want shorter
identifiers, and use `--no-prompt` in scripted runs.
