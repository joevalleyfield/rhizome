## 1. System Overview
```
Human / Agent
   ↓
Input Modality (prompt • gesture • voice)
   ↓
Local Model / Parser Layer
   ↓
Interaction Primitives API
   ↓
Reasoning Bus (event stream)
   ↓
Backbone Graph (nodes • edges • bundles)
   ↓
Storage / Policy Layer
```

**Flow:**  
Actors interact through a modality → translated into structured primitives → recorded as events → reduced into the current graph state → persisted under configurable policies.


## 2. Core Layers

### 2.1 Input Modalities
- Text prompt box, spatial UI, or programmatic API.  
- Responsible only for collecting intent and emitting raw text or signals.

### 2.2 Local Model / Parser
- Lightweight model or rule engine that maps free-form input into structured actions.  
- Provides intent classification, grounding, and micro-summarization.

### 2.3 Interaction Primitives
- Canonical verbs understood by the system: `create`, `update`, `link`, `annotate`, `promote`, `ablate`, etc.  
- Each primitive emits one or more **events**.

### 2.4 Reasoning Bus
- Message bus for all events, agnostic to actor type (human, AI, service).  
- Guarantees ordering, validation, and dispatch to reducers.  
- Provides APIs: `append(event)`, `subscribe(filter)`, `replay(range)`.

### 2.5 Backbone Graph
- Canonical state derived from event replay.  
- Entities:
  - **Node:** atomic unit of knowledge.  
  - **Edge:** relationship or dependency.  
  - **Bundle:** curated subset / notebook view.  
  - **Context:** execution or environment snapshot.  
- Deterministic reducers convert event streams into this graph.

### 2.6 Storage / Policy Layer
- Abstract persistence: Git repo, JSONL log, SQLite, or object store.  
- Policy controls:
  - visibility (public • team • private)  
  - signature / encryption mode  
  - ablation rights  
  - retention schedule

## 3. Supporting Components

| Component | Role |
|------------|------|
| **Schema Registry** | Versioned YAML/JSON specs for all core entities |
| **Policy Profiles** | Repository of default security / governance modes |
| **Viewer** | D3/React graph visualizer for browsing nodes and edges |
| **Prompt Console** | Text interface bound to interaction primitives |
| **Snapshot Tool** | Periodic state export for fast reload and diff |
| **Validator** | Ensures new events conform to current schema |

## 4. Data Flow Summary
1. User types or acts through an input modality.  
2. Local parser translates intent → primitive(s).  
3. Primitives become event objects → appended to Reasoning Bus.  
4. Reducers replay events → update Backbone Graph.  
5. Viewer renders updated graph and state summaries.  
6. Storage layer persists both event log and current snapshot.

## 5. Extensibility Principles
- **Policy-driven**: behavior changes via config, not code forks.  
- **Interface-agnostic**: new modalities bind to primitives, not core logic.  
- **Deterministic core**: replay yields identical state on any backend.  
- **Event integrity**: hash-chained log with optional signatures.  
- **Ablation-aware**: destructive edits are explicit, auditable, reversible by policy.

### 6. Next Steps
1. Finalize schema v0 for Node, Edge, Event.  
2. Implement minimal event bus and reducers.  
3. Build local CLI for append/replay.  
4. Prototype viewer and prompt console.  
5. Integrate policy profiles (Open Lab baseline).
