# Rhizome

_A self-hosting substrate for nonlinear reasoning._

## Rhizome’s Destination

Rhizome’s destination is a fluid, unified knowledge medium.

Conversation, code, and narrative are not separate artifacts — they are
projections of the same semantic graph. Moving between them is frictionless: a
thought in conversation becomes runnable code; code becomes documented
reasoning; documentation becomes structured tasks; tasks become
machine-checkable invariants. Knowledge accretes as a living structure. Identity
and lineage are preserved across time and modalities. Navigation is nonlinear,
allowing operators to zoom from sentence to reducer chain to test fixture to
projection surface without losing context. Rhizome becomes a medium where
thought, software, and explanation coexist in a continuous fabric.

---

## Why Rhizome

Rhizome is an experiment in building a **thinking environment** that grows
sideways instead of up — a graph of ideas, code, structure, and commentary that
evolves without losing its lineage.

Most tools force thought into a linear scroll.  
Rhizome captures every edit, link, and structural move as **events in an
append-only log**, then reduces those events into a graph you can explore,
query, and replay.

You get a record of how ideas formed, not just their final shape.

---

## What It Is

At its core, Rhizome provides:

- **An event-driven backbone graph.**  
  Nodes (definitions, instances, annotations) and typed edges (semantic,
  annotation, layout) form the durable state.

- **A deterministic reasoning bus.**  
  All graph mutations pass through a single API that appends events, validates
  them, and rebuilds state via replay.

- **Canonical node files.**  
  Every node is a standalone YAML document with stable structure and free-form
  body content (Markdown, code, narrative).

- **A self-hosted local sandbox.**  
  Runs from plain files, JSONL logs, or SQLite. No cloud services required.

- **Bridges to notebooks.**  
  Early MVPs target Jupyter: versioned cells, nonlinear navigation, structural
  operators, and local-model assistance.

---

## What You Can Do (Eventually)

- Think in graphs, not feeds.
- Branch ideas, refine them, and merge them without losing context.
- Replay the evolution of any concept or document.
- Use lightweight local models to turn prompts into structured edits.
- Control what information any reasoning cycle sees via explicit bundles.
- Visualize structure: semantic DAG, annotation graph, layout overlays.
- Cross-layer flow: see `schema/ARCHITECTURE.md` for bundle/flow → events →
  reducer → snapshot/view.

Rhizome aims to make thinking itself a first-class artifact.

---

## Near-Term Goals

1. **Schema v0**  
   Canonical formats for Node, Edge, and Event.

2. **Parser + Validator**  
   Load node files, enforce semantic DAG, serialize deterministically.

3. **Reasoning Bus MVP**  
   JSONL event log, append/replay CLI, reducers → Backbone Graph.

4. **Viewer Prototype**  
   Minimal D3 or React graph view: semantic + annotation layers.

5. **Prompt Console**  
   Lightweight text interface bound to interaction primitives.

6. **Notebook Integration Stub**  
   Jupyter/Streamlit extension for nonlinear workflows.

---

## Event Log CLI (Early)

An initial CLI wraps the event log so you can experiment with append/replay from
the terminal without writing code.

Append a single event (JSON) to a log:

```bash
cat <<'EOF' \
  | python -m rhizome.tools.event_log append --log .rhizome/events/events.jsonl
{"id":"00000000-0000-0000-0000-000000000001",\
"ts":"2025-11-17T17:24:00Z",\
"type":"meta_attached",\
"payload":{"target_type":"node","target_id":"demo","meta":{"tag":"cli"}}}
EOF
```

Replay the log as JSONL and verify the hash chain:

```bash
python -m rhizome.tools.event_log replay --log .rhizome/events/events.jsonl
```

Under the hood, this uses the same `append_events` and `replay_events` functions
that power the reasoning bus and reducers.

---

## Guiding Principles

- **Deterministic core, expressive surface.**  
  Replay must yield identical state; bodies remain free-form.

- **Typed layers.**  
  Semantic edges form a DAG; annotation/layout layers may cycle.

- **Policy over rigidity.**  
  Identity, visibility, ablation, and signatures are driven by profiles.

- **Human ↔ AI symmetry.**  
  Both interact through the same primitives and event flow.

- **Self-reflection as architecture.**  
  Rhizome develops inside itself — design decisions become events.

---

## Status

Active exploration.  
Expect shifting schemas, partial implementations, and rapid iteration.

The foundation is stabilizing; higher-level affordances will grow from here.

---

## License

MIT License — freely use, modify, and distribute with attribution.  
See [LICENSE](LICENSE) for details.
