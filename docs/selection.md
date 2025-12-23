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
response-outline projection. The outline is a rooted, ordered tree of:

- sections
- headings
- paragraphs
- lists and list items
- code blocks
- blockquotes

Each node is either expanded (children) or opaque (payload), never both. Opaque
nodes are traversal boundaries.

## Selector shapes

Selectors are strings passed to `rhizome select`. The shape is path-first and
structural (XPath-shaped, but not XPath). You may optionally prefix a selector
with a surface name:

- `outline:` (alias for the response-outline surface)
- `response-outline:` (canonical surface name)

- Ordered child traversal is the default axis.
- Positional filters select a sibling by index (1-based).
- Kind filters select by node kind.
- Descendant traversal (`//`) is allowed.
- Any-child selection is available via `[N]` (or `*[N]`) when the kind is
  unknown.

Selection never descends into opaque payloads.

To discover paths, run:

```bash
rhizome projection response-outline --last --with-paths
```

### Examples

Select the second section by position:

```bash
rhizome select section[2]
```

Select the same section with an explicit surface prefix:

```bash
rhizome select outline:section[2]
```

Select the heading within the second section:

```bash
rhizome select section[2]/heading
```

Select the first code block anywhere in the outline:

```bash
rhizome select //codeblock[1]
```

Select the second child of the root regardless of kind:

```bash
rhizome select [2]
```

Select the second child of the first section without naming its kind:

```bash
rhizome select section[1]/[2]
```

## Payload predicates

Payload predicates let you match a node's payload without traversing it. The
predicate gate is explicit and always attached to a path step:

- Substring (case-insensitive):
  - `[content ~= "phrase"]`
- Regex (case-sensitive by default):
  - `[content ~= /phrase.*/]`
  - Optional flags: `i` (ignore case), `m` (multiline), `s` (dotall)

Regex predicates use search semantics. Use anchors for exact matches:
`[content ~= /^exact$/]`.

### Payload predicate examples

Find headings that mention a phrase (case-insensitive):

```bash
rhizome select //heading[content ~= "details"]
```

Find code blocks matching a regex:

```bash
rhizome select //codeblock[content ~= /UnknownRoleError:/]
```

Find headings with a case-insensitive regex:

```bash
rhizome select //heading[content ~= /^details$/i]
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

- `kind`: the outline node kind
- `path`: ordered child indices from the root
- `payload`: present only for opaque nodes

## Selection feedback

Use `--tree` when you want a readable outline for the selection entries instead
of raw JSON:

```bash
rhizome select --tree section[1]
```

Tree output is textual feedback only; it does not change the selection saved to
`tmp/selection.json`.

Use `--preview` for a compact summary of each selection entry:

```bash
rhizome select --preview section[1]
```

To show the saved selection without re-running a selector:

```bash
rhizome select --show
```

You can combine this with `--tree` to render the saved selection as a subtree.
Use `--preview` to show the saved selection in compact form.

## Notes

- Selection is surface-scoped. Response-outline selectors do not reach into
  response-split parts or other projections directly.
- If no surface prefix is supplied, `rhizome select` defaults to the
  response-outline surface today.
- Semantic intent is not encoded in kinds; it is represented via labels or
  predicate-gated selection.
