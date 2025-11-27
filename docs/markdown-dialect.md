# Rhizome Markdown Dialect (Bundle Parsing)

The markdown bundle parser (`rhizome.markdown.parse_markdown_bundle`) expects a
narrow subset of markdown and emits bundle proposals (nodes/edges)
deterministically.

## Inputs

- UTF-8 markdown files.
- Optional YAML frontmatter delimited by `---` at the top; parsed via
  `yaml.safe_load`.
- Headings parsed by `markdown-it-py`; heading tags (`h1`-`h6`) are honored.
- Inline links in headings are collected; body links are ignored.

## Semantics

- Document becomes an annotation node:
  - `id`: slug of filename.
  - `name`: filename stem.
  - `body`: entire markdown body.
  - `meta.tags`: `["document"]`.
  - `meta.frontmatter`: included if frontmatter parses.
- Each heading becomes an annotation node:
  - `id`: slug of heading text.
  - `name`: heading text.
  - `body`: heading body content (paragraphs until next heading) or heading text
    if empty.
  - `meta.tags`: `["heading", f"h{level}"]`.
  - `meta.links`: link list if present.
- Edges:
  - `section` edges from parent (nearest prior lower-level heading, or doc root)
    to heading.
  - `next` edges between sibling headings at the same level in order of
    appearance.
  - `link` edges from heading to in-document anchor targets when links start
    with `#`.
- Bundle metadata:
  - `id`: `bundle-<doc-slug>`
  - `name`: `Bundle for <filename>`
  - `nodes`: all generated node IDs
  - `edges`: all generated edge IDs
  - `events`: empty (proposal only)
  - `metadata.source`: path string; includes `frontmatter` if parsed.

## Constraints / Forbidden

- Frontmatter must be valid YAML; invalid frontmatter is ignored (treated as
  body).
- Only heading text is slugged; duplicate headings will collide (last wins).
  Avoid duplicates.
- Body links outside headings are ignored.
- No embedded code execution or HTML is interpreted.

## Determinism

- Slug generation uses lowercase alphanumerics with `-` separators (see `_slug`
  in `markdown.py`).
- Node/edge ordering follows document order; repeated runs on the same file
  yield identical bundle proposals.

## Examples

- `features/markdown_bundle.feature` drives the CLI
  `python -m rhizome.tools.markdown_bundle`.
- `tests/markdown/test_markdown_bundle.py` contains fixture-based expectations.
