# Rhizome  
*A self-hosting substrate for nonlinear reasoning.*

### Why Rhizome  
Rhizome begins as an experiment in building a **thinking environment** that grows sideways instead of up — a network of connected ideas, code, and conversations that can evolve without losing its history.  

Traditional notebooks, documents, and chats force thought into linear order. Rhizome records every edit, link, and reflection as **events in a living graph**, allowing ideas to branch, merge, and mature over time.

### What It Is  
At its core, Rhizome is:

- **An event-driven knowledge graph.**  
  Every action — writing text, running code, refining an idea — becomes a structured event in a log.  
- **A reasoning bus.**  
  Humans, local models, or external agents all talk through the same API to read, think, and write.  
- **A self-hosted sandbox.**  
  Runs locally with plain files or SQLite; no external dependencies required.  
- **A bridge to notebooks.**  
  The first MVP targets Jupyter, adding versioned cells and nonlinear navigation to existing workflows.

### What You Can Do (Eventually)
- Capture thought as a graph, not a scroll.  
- Replay the evolution of an idea from any point in time.  
- Merge divergent explorations without copy-pasting.  
- Use small local models to turn prompts into structured edits.  
- Curate context explicitly — decide what information any reasoning cycle sees.  
- Visualize the shape of your own thinking.

### Near-Term Goals
1. **Event Log v0** – JSONL storage + replay CLI.  
2. **Schema Definitions** – Node, Edge, Event, Policy.  
3. **Local Viewer** – D3 or NetworkX-based graph view.  
4. **Prompt Interface** – lightweight text box bound to event actions.  
5. **Integration Stub** – simple Jupyter cell extension or Streamlit prototype.

### Guiding Principles
- *Deterministic core, flexible edges.*  
  The graph must rebuild identically anywhere.  
- *Policy over hard rules.*  
  Identity, visibility, and ablation are configurable, not baked in.  
- *Human and AI symmetry.*  
  Both use the same interface to reason and record.  
- *Self-reflection first.*  
  Rhizome is built inside its own architecture; design decisions are logged as events.  

### Status
Exploration phase.  
Expect shifting schemas, broken prototypes, and a lot of curiosity.

### License
MIT License — freely use, modify, and distribute with attribution.
See [LICENSE](LICENSE) for details.
