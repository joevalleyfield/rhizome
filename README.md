# Rhizome

A **nonlinear knowledge workspace** built from **nodes**, **edges**, and an
**append-only event log**, running entirely from your filesystem.

Rhizome gives you a graph-shaped alternative to linear notebooks and ad-hoc
markdown piles.  
Every idea, definition, annotation, or structured block becomes a **node**.  
Every relationship becomes a **typed edge**.  
Every change becomes a **replayable event**.

**Rhizome is a fluid knowledge medium.  
Ideas take shape as conversation, code, or narrative — and move freely among
them. Every artifact carries identity and lineage. Knowledge becomes a living
graph, executable and explorable.**

You browse and edit it like a directory.  
You evolve it like a Git repo.  
You reason with it like a graph.

---

## 1. What Rhizome Lets You Do

Today’s plumbing is real. The porcelain wraps it into usable workflows:

### **Create nodes**

```bash
rhizome new definition calculate_speed
rhizome new annotation notes/velocity.md
```

(You can also run `python -m rhizome ...` as a shorthand for the porcelain CLI.)

### **Edit nodes in-place**

Nodes are plain YAML files:

```bash
rhizome edit calculate_speed
```

(`rhizome` is installed as a console script; `python -m rhizome ...` also
works.)

You can still open the file directly if you prefer.

### **Link nodes semantically**

```bash
rhizome link calculate_speed uses position
rhizome link calculate_speed uses time
```

These create DAG-checked semantic edges.

### **Attach annotations**

```bash
rhizome append-annotation calculate_speed \
  --body "$(cat notes/compare.md)" \
  --attachment-role review \
  --annotation-role comment
```

### **Run flows**

From a declarative YAML spec:

```bash
rhizome flow build --spec flow.yaml --out build/
```

### **Append and replay events**

Every mutation is an event:

```bash
cat event.json | rhizome log append --log events.jsonl
rhizome log replay --log events.jsonl
```

### **View graphs, events, and bundles (read-only)**

Deterministic text or DOT outputs:

````bash
python -m rhizome.tools.viewer graph --log events.jsonl --format text
python -m rhizome.tools.viewer graph --snapshot snapshot.json --format dot
python -m rhizome.tools.viewer events --log events.jsonl
python -m rhizome.tools.viewer bundle --bundle bundle.yaml --log events.jsonl
# Bundle subgraph DOT (needs a graph source)
python -m rhizome.tools.viewer bundle --bundle bundle.yaml \
       --snapshot snapshot.json --format dot

# Notebook sessions → events (nonlinear replay)

Bridge a notebook JSON/ipynb into replayable events (optional `--prev` for diffs):

```bash
python -m rhizome.tools.notebook_bridge \
  --in my_notebook.ipynb \
  --log events.jsonl \
  --actor alice@example.com
```

### **Conversation transcripts → projection events**

Prefer the porcelain import path when you want append_message events in the workspace log:

```bash
rhizome import conversation --md tests/data/transcript/cliptools_sample.md
rhizome import conversation --json tests/data/conversation/openai_minimal.json
```

See `docs/ingest.md` for the full import notes and help entry points.

Project a ChatGPT transcript (e.g., Tampermonkey export) to either append-only message events or structural nodes/edges:

```bash
# Structural node/edge mode (default)
python -m rhizome.tools.conversation_bundle \
  --md tests/data/transcript/cliptools_sample.md \
  --out artifacts/conversation_structural.json

# Event-log mode
python -m rhizome.tools.conversation_bundle \
  --md tests/data/transcript/cliptools_sample.md \
  --out artifacts/conversation_events.json \
  --mode events
```

### **Snapshot the entire graph**

```bash
rhizome snapshot save --log events.jsonl --out snapshot.json
```

### **Bundle provenance (porcelain wrapper)**

```bash
rhizome bundle provenance --bundle proposal.yaml --log events.jsonl --out sublog.jsonl  # provenance slice
```

### **Markdown → bundle → export**

```bash
# 1) Propose a bundle from markdown
python -m rhizome.tools.markdown_bundle \
  --md docs/example.md \
  --out artifacts/proposal.json

# 2) Apply the proposal to materialize nodes/events
rhizome bundle \
  --nodes-dir artifacts/nodes \
  --log artifacts/events.jsonl \
  accept --proposal artifacts/proposal.json --apply --snapshot artifacts/snapshot.json

# 3) Save the bundle section to YAML for export
python - <<'PY'
import json, yaml, pathlib
data = json.loads(pathlib.Path("artifacts/proposal.json").read_text())
pathlib.Path("artifacts/bundle.yaml").write_text(
    yaml.safe_dump(data["bundle"]), encoding="utf-8"
)
PY

# 4) Reconstruct markdown from the bundle slice
rhizome bundle \
  --nodes-dir artifacts/nodes \
  --log artifacts/events.jsonl \
  export --bundle artifacts/bundle.yaml \
  --out artifacts/exported.md
```

See `docs/authoring-loop.md` for a focused end-to-end walkthrough (workspace
setup, dry-run acceptance, apply + snapshot, and inspection).

This gives you a durable semantic DAG, an annotation layer, a view layer, and
replayable history.

### **Capture LSP spans for chunking**

Segment docs with LSP-first chunking by capturing document symbols (default) or
folding ranges:

```bash
python -m rhizome.tools.lsp_capture path/to/file.py > tests/data/lsp_folding/example.json
python -m rhizome.tools.lsp_capture path/to/file.md --document-symbols > tests/data/lsp_symbols/example.json
```

Default Markdown/Python LSP: `marksman server`. `pylsp` works out of the box for
chunking spans. `pyright-langserver --stdio` is protocol-compliant but typically
emits no folding or symbol spans (a well-behaved no-op). Override the server
with `--server`, the language with `--language-id`, or disable LSP usage in the
chunker CLI via `--no-lsp`. When no spans are provided, `python -m
rhizome.tools.chunker` attempts LSP capture automatically (document symbols by
default; folding optional) before falling back to deterministic heuristics.
Chunk JSON output includes `reasons` aligned to `schema/chunk_reason.md`.

---

## 2. Porcelain Quickstart (happy path)

This is the smallest end-to-end porcelain flow. It uses defaults:

- nodes live under `./nodes`
- events append to `./events.jsonl`
- snapshots write wherever you point them

```bash
# 1) Create two definition nodes
rhizome new definition story
rhizome new definition mechanic

# 2) Link them semantically (DAG enforced)
rhizome link story uses mechanic

# 3) Attach a markdown annotation to story
echo "Annotated via porcelain" > notes/comment.md
rhizome append-annotation story --body "$(cat notes/comment.md)" --annotation-role comment

# 4) Materialize a snapshot from the log
rhizome snapshot save --log events.jsonl --out snapshot.json

# 5) View as DOT
rhizome graph view --snapshot snapshot.json --format dot

# 6) Reconcile nodes/ into events (source-tree projection)
rhizome projection source-tree --nodes-dir nodes --log events.jsonl --apply
```

You should see DOT output that references both nodes. The same flow powers the
Behave scenario in `features/porcelain_cli.feature`.

### Name resolution

- Matching is case-insensitive.
- You can pass full UUIDs. Prefix/suffix matching is opt-in via `--allow-prefix`
  (global flag applied to subcommands).
- If multiple nodes match, the CLI aborts with an ambiguity error listing
  candidates.
- When ambiguous in an interactive TTY, the CLI will prompt you to choose; use
  `--no-prompt` to disable prompting (helpful for scripts).

See `docs/porcelain-naming.md` for deeper guidance and ambiguity
troubleshooting.

### Non-interactive edits

Use `rhizome edit NAME --from-body file.md` to replace the node body and emit a
`node_updated` event. Interactive `$EDITOR` edits remain supported via
`rhizome edit NAME`.

---

## 3. Core Concepts

### **Nodes**

Plain YAML files with:

- `type`: definition | instance | annotation
- `id`: UUID
- `semantic`: ports + embedded semantic edges
- `body`: free-form text/markdown/code
- `meta`: timestamps, tags, etc.

Nodes are the filesystem footprint of your graph.

---

### **Edges**

Edges are created by:

- `rhizome link`
- flow instantiation
- bundle parsing
- explicit `edge_created` events

Types:

- `semantic` (DAG-enforced)
- `annotation` (cyclic allowed)
- `layout` (view-only)
- `meta` (provenance)

---

### **Events**

All mutation flows through a deterministic event bus.

Event types:

```text
node_created
node_updated
node_deleted
edge_created
edge_deleted
meta_attached
meta_detached
cell_created
cell_updated
cell_deleted
cell_executed
```

Projection anchors (`origin`, `path`, `anchor`) travel in event
`metadata.projection` and node `meta.projection_hints` to keep IDs stable across
reprojection (see `schema/projection.md`). The log is JSONL with hash chaining
for integrity. Replaying the log rebuilds the entire graph deterministically.

---

## 4. Installing & Running

### Install

```bash
pip install -e .
```

### Check CLI commands

```bash
rhizome --help
```

The porcelain is thin and intentionally simple; it wraps the core primitives
without hiding them.

---

### Identity debugger (experimental)

Use `python -m rhizome.tools.identity_debugger` to sanity-check task template
catalogs, task graphs, and task instances for duplicate `file_id`/UUIDs and
missing anchors/UUIDs/schema versions. UUIDs are derived deterministically from
`file_id` via `rhizome.task_identity`.

- Generate the real corpus artifacts with `scripts/generate-task-artifacts.sh`
  (defaults to the repo’s `docs/tasks`), which writes
  `artifacts/task-template-catalog.json` and `artifacts/task-graph.json` plus
  matching instances under `tmp/task-instances/`.
- Run `python -m rhizome.tools.identity_debugger artifacts/task-template-catalog.json artifacts/task-graph.json tmp/task-instances`
  (or omit paths to read stdin) to check collision/missing UUIDs/anchors/schema
  versions and projection drift. `ci-local.sh` invokes this in `--strict` mode
  by default.
- Lenient flags remain available during seeding
  (`--allow-missing-uuids`, `--allow-missing-anchors`,
  `--allow-missing-schema-version`, `--allow-missing-projection`), but the
  strict path is the baseline once identities are seeded.

---

## 5. Repository Layout

```text
README.md            ← you are here (user-facing porcelain)
docs/                ← deeper design, internals, vision
  porcelain-naming.md← naming and ambiguity guidance for the CLI
  porcelain-contract.md← stable porcelain CLI surface/semantics
  markdown-dialect.md← markdown bundle parsing rules
schema/              ← canonical specs for node/edge/event/reducer
  ARCHITECTURE.md    ← cross-layer diagram (bundle → flow → events → snapshot/view)
src/rhizome/         ← implementation (plumbing)
  tools/             ← CLI commands
  graph/             ← reducer + DAG logic
  nodes/             ← canonical node loader/dumper
  snapshot/          ← deterministic snapshotting
  bundles/           ← bundle spec + sublogs
  flows/             ← flow builder
examples/            ← runnable demos (see examples/porcelain-demo)
```

---

## 6. Next Steps (Porcelain Roadmap)

These expand the CLI into a real user-facing system:

### ✓ Node creation helpers

`rhizome new definition foo` generates a legal canonical YAML node.

### ✓ Annotation helpers

Markdown → annotation node + annotation edge.

### ✓ Linking helpers

Human-friendly identifiers → UUID resolution → semantic edges.

### ✓ Bundle workflows

Markdown bundle → node+edge proposal → sublog filtering.

### ✓ Notebook bridge (optional)

Treat cells as nodes; map execution to events.

Each step builds on the plumbing already in place.

---

## 7. License

MIT License — see [LICENSE](LICENSE).
````
