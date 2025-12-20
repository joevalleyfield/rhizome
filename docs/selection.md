# Selection

This document describes user-facing selection behavior in the Rhizome CLI. It
focuses on what selectors do, how they are resolved, and how to interpret the
results.

## What selection does

Selection is a read-only query over a projection surface (today: response
outline). It lets you pick a structural slice and then pass that selection to
other commands without re-typing the context.

Selection does not create events, does not mutate state, and does not infer
meaning unless you explicitly request semantic matching.

## Surface: response outline

Selections operate on the most recent `response_captured` event and its
response-outline projection. The outline is a hierarchy of:

- sections
- items (prose, list, code)

## Selector shapes

Selectors are strings passed to `rhizome select`.

- `outline:<value>` selects a single outline item.
- `item:<value>` is an alias for `outline:<value>`.
- `section:<value>` selects a section heading.
- `section+:<value>` selects a section and its items.

`<value>` can be a 1-based index or a label string.

### Examples

Select the second outline item by index:

```bash
rhizome select outline:2
```

Select a section by title:

```bash
rhizome select section:Details
```

Select a section and its items:

```bash
rhizome select section+:Details
```

## Exact vs semantic matching

By default, label matching is exact (case-insensitive). If you want contains
matching, you must opt in with a semantic predicate gate using `?`:

- `section:tail` requires an exact label match (case-insensitive).
- `section?:tail` matches any section label containing `tail`.
- `outline?:line` matches any item label containing `line`.

### Semantic match examples

Exact match (fails if the label is only a substring):

```bash
rhizome select section:tail
```

Contains match (semantic gate enabled):

```bash
rhizome select section?:tail
```

## Empty selections

If nothing matches, selection returns successfully with an empty `entries` list.
Downstream commands decide how to handle emptiness.

## Output format

`rhizome select` prints a JSON payload and writes the selection to
`tmp/selection.json` inside the workspace root.

Fields include:

- `selector`: the selector string you passed.
- `response_id`: the response event id.
- `entries`: the selected structural entries.

Each entry includes:

- `kind`: `section` or `item`
- `section_index`, `section_title`
- `item_index`, `item_type`, `item_content` (for item entries)
- `item_labels` (optional list of labels, e.g. `example`)

## Notes

- Selection is surface-scoped. Response-outline selectors do not reach into
  response-split parts or other projections directly.
- Semantic intent is not encoded in kinds; it is represented via labels or
  predicate-gated selection.
