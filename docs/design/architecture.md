# Architecture

## 0. Executive Summary — What This System Is Actually Doing

Rhizome is a system for working with evolving knowledge that treats **meaning, context, and human work** as first-class concerns—without confusing them with one another.

At its core, Rhizome maintains a **canonical semantic graph** composed of nodes, edges, and events. This graph is the system of record. It is where identity lives, where change is asserted, and where truth can always be reconstructed. Nothing outside this graph is relied upon for correctness.

At the same time, Rhizome explicitly rejects the idea that humans should primarily interact with that graph directly.

Instead, humans work through **projections**: opinionated, task-specific surfaces that interpret the graph into forms that are readable, writable, and meaningful to people. These projections may take many shapes—documents, conversations, notebooks, timelines, or filesystem layouts—but none of them are themselves the truth. They are *ways of seeing and working with* the truth.

This separation is intentional and load-bearing.

### Messages Are Not a Primitive

One consequence of this design is that **messages are not a fundamental node type** in the system.

A message—whether a chat turn, an email, or a conversational utterance—is treated as **content**, not as a special kind of thing. In Rhizome, such content lives in ordinary definition nodes. What makes something *message-like* is not its ontology, but the **context assembled around it**: adjacency to other content, participation in a conversational space, provenance, and the projection through which it is viewed.

By refusing to elevate “message” to a primitive, Rhizome avoids freezing interaction patterns into the ontology. Conversations, threads, and dialogues remain **emergent structures**, expressed through edges and realized through projections, rather than baked-in categories that later become constraints.

### Context Is Assembled, Not Canonical

Meaning in Rhizome arises from **content interpreted within context**. That context is not treated as a single authoritative object, container, or node. Instead, it is assembled dynamically by projections from relationships already present in the graph.

Ordering, adjacency, grouping, and conversational flow are treated as **signals**, not absolutes. They matter—but they matter locally, relative to a projection’s purpose. No global total order is assumed, and no single “correct” context is enforced.

This makes it possible for the same content to participate in many contexts over time: as a chat turn today, a cited note tomorrow, and a piece of durable knowledge later.

### Filesystems Matter—But Are Not the Truth

Rhizome takes the filesystem seriously as a **human interface**, not as a semantic authority.

Filesystem projections are allowed—even encouraged—to expose structure: grouping via directories, adjacency via ordering and naming, and human-friendly summaries in filenames. Some redundancy is acceptable if it improves comprehension and editability. Filenames may be approximate, stale, or editorial. Paths may reflect a particular projection’s sense of organization.

What they must not do is define identity or meaning.

All durable meaning flows back into the graph through explicit edges and events. The filesystem is an affordance, not a contract.

### Human Work Has a History—But Not Forever

Rhizome distinguishes between:

- **Canonical history**, which is durable, replayable, and semantic.
- **Human working history**, which is valuable but mutable: a record of how someone worked, reorganized, experimented, or refined ideas over time.
- **Ephemeral scratch**, which may never be ingested at all.

Human-oriented filesystem projections may be semi-persistently versioned—much like mutable change stacks—so that authors can revisit and understand their own process. This history can later be compacted, transformed, or forgotten without harming the integrity of the canonical graph.

Tools may rely on the canonical graph. Humans may rely on the working history. The system does not confuse the two.

### Projections Are Opinionated on Purpose

Projections in Rhizome are not passive views. They are **active interpreters**.

Each projection chooses:
- which nodes are relevant,
- which edges participate in context assembly,
- how adjacency and grouping are expressed,
- and how the result is surfaced to humans.

A projection may exhibit **bias**—for example, preferring one structural interpretation over another—without asserting that bias as universal truth. Such preferences can be recorded, versioned, and changed over time without rewriting the graph itself.

This allows Rhizome to support many ways of working without collapsing them into a single ontology or forcing premature consensus.

### The Core Idea, In One Sentence

Rhizome separates **what is true** from **how humans work with it**, and then treats both with respect.

Everything else in the system—messages without message nodes, filesystem projections, contextual adjacency, mutable human history—follows from that decision.

## 1. Core Invariants

This section records the invariants that anchor Rhizome’s design. These are not implementation details, preferences, or conveniences. They are constraints that exist to prevent semantic drift as the system grows.

Anything that violates these invariants is a design bug, even if it appears to “work.”

---

### 1.1. Canonical Truth Lives in the Graph

**Invariant:**  
All durable truth is represented in **nodes, edges, and events**.

- Nodes carry identity and payload.
- Edges carry declared relationships.
- Events are the only mechanism by which meaning changes.

No filesystem layout, projection artifact, cache, or UI surface is relied upon for correctness. Any state that matters long-term must be reconstructible from the graph.

---

### 1.2. Events Encode Intent, Not Interpretation

**Invariant:**  
Events record *what was asserted*, not *how it was interpreted*.

- Events do not reinterpret existing content.
- Events do not depend on projection-specific context.
- Events are replayable without reference to any particular surface.

Interpretation belongs to projections. Intent belongs to events.

---

### 1.3. Content Is Carried by Definitions

**Invariant:**  
All payload-bearing content lives in **definition nodes**.

This includes:
- documents
- notes
- utterances
- messages
- imported artifacts

There is no special node type for “message,” “chat,” or “conversation.” Those are projection-level interpretations over content plus context.

---

### 1.4. Annotations Are Metadata Only

**Invariant:**  
Annotations never serve as payload carriers.

Annotations may:
- label
- comment on
- qualify
- describe

Annotations may not:
- tunnel semantic content
- act as fallback content nodes
- substitute for missing definitions

If something has meaning when opened standalone, it is not an annotation.

---

### 1.5. Context Is Assembled, Not Stored

**Invariant:**  
Context is an emergent property of projections over the graph.

- Context is assembled from edges.
- Context is local, partial, and projection-relative.
- No single contextual representation is considered universally authoritative, even if persisted or reused.

Ordering, adjacency, grouping, and conversational flow are signals used by projections, not globally enforced truths.

---

### 1.6. Projections May Be Opinionated; Ontology May Not

**Invariant:**  
Projections are allowed to impose structure and bias.  
The ontology is not.

A projection may:
- prefer one structural interpretation
- choose a particular adjacency policy
- surface one view as primary

The graph itself does not declare winners.

Bias may be recorded and versioned as projection configuration, but it does not rewrite semantic truth.

---

### 1.7. Filesystem Structure Is an Affordance, Not Authority

**Invariant:**  
Filesystem layouts are human-facing affordances, not semantic contracts.

- Paths, filenames, and directory structure may encode grouping or adjacency.
- Redundancy is acceptable if it improves comprehension or editability.
- Filenames may be approximate, stale, or editorial.

Identity, meaning, and durability do **not** derive from filesystem structure. All durable effects must be reflected back into the graph via edges and events.

---

### 1.8. Identity Is Independent of Presentation

**Invariant:**  
Node identity does not depend on filenames, paths, ordering, or projection shape.

A node may:
- move
- be renamed
- appear in multiple projections
- be reordered

without becoming a different node.

Identity stability is required to support recontextualization over time.

---

### 1.9. Human Work Has Value Without Being Load-Bearing

**Invariant:**  
Human working history is valuable but not relied upon for correctness.

Rhizome distinguishes between:
- **canonical history** (durable, semantic, replayable)
- **human working history** (mutable, squashable, experiential)
- **ephemeral scratch**

Tools rely only on canonical truth. Humans may rely on richer working history. The system does not conflate the two.

---

### 1.10. No Silent Semantic Promotion

**Invariant:**  
No construct may gain semantic weight without an explicit design decision.

Examples of forbidden drift:
- annotations becoming content
- projections becoming authoritative
- filesystem structure becoming semantic truth
- convenience fields becoming ontology

If a concept needs to carry more meaning, it must be promoted explicitly and deliberately.

---

### Why These Invariants Exist

These invariants exist to preserve three long-term properties:

1. **Reconstructability** — the system can always explain how it got here  
2. **Recontextualization** — content can move across uses without loss  
3. **Human Legibility** — people can work comfortably without corrupting truth  

Everything else in Rhizome is negotiable. These are not.

Below is a **first draft of Section 2**.  
This section is meant to *stabilize the mental model*, not to enumerate fields or schemas. It should let a reader reason correctly about the system even if the implementation changes underneath.

---

## 2. Ontology — Nodes, Edges, and Events (by Role, Not Schema)

Rhizome’s ontology is intentionally small. Its power comes not from a rich taxonomy of object types, but from a clear separation of *roles*.

This section describes those roles in conceptual terms. It does not define schemas, storage formats, or APIs. Those are allowed to evolve as long as the roles described here remain intact.

---

### 2.1 Nodes — What Exists

**Role:**  
Nodes represent *things that exist independently of context*.

A node is something that:
- can be referred to
- can persist over time
- can be encountered in multiple contexts
- retains identity even as its presentation changes

Nodes are the anchor points of the graph.

#### Definitions

Most nodes in Rhizome are **definitions**. A definition node carries payload: text, data, media, or any other content that can be meaningfully opened or interpreted on its own.

Examples include:
- a paragraph of text
- a note
- a document
- an utterance imported from a chat system
- a binary artifact

Crucially, *definition* does not imply permanence, correctness, or importance. It only implies that the node carries content.

A message is not a special kind of thing. It is a definition whose payload happens to be utterance-like and whose context is assembled conversationally.

#### Identity

Node identity is:
- stable
- opaque
- independent of filenames, paths, or order

A node remains the same node even if:
- it is renamed
- it moves between directories
- it appears in multiple projections
- it is recontextualized for a different purpose

Identity is what allows content to be reused, reinterpreted, and revisited over time.

---

### 2.2 Edges — What Relates

**Role:**  
Edges represent *declared relationships* between nodes.

Edges do not carry payload. They do not exist on their own. They only matter in relation to the nodes they connect.

Edges answer questions like:
- “How does this relate to that?”
- “In what way was this adjacent?”
- “Where did this come from?”
- “What space did this participate in?”

#### Semantic vs. Structural Relationships

Rhizome distinguishes between:
- **semantic edges**, which assert meaning (e.g. derivation, reference, attribution), and
- **structural edges**, which assert organization or context (e.g. grouping, adjacency, containment).

This distinction is important, but it is not a type system split. It is a *discipline*.

Structural edges are allowed to be:
- projection-relative
- temporary
- revised over time

Semantic edges are expected to be:
- deliberate
- durable
- interpretation-agnostic

Both are edges. The difference lies in how projections use them and how strongly they are relied upon.

#### Context Assembly

Context is assembled by projections through traversal and interpretation of edges. While context often emerges dynamically from this process, projections may cache, persist, or materialize contextual views for performance, usability, or continuity. Such representations are always understood as derived artifacts, not as canonical semantic objects. No stored context supersedes the underlying nodes, edges, and events from which it was assembled.

---

### 2.3 Events — What Changed

**Role:**  
Events represent *asserted change over time*.

An event records that something happened:
- content was added
- content was revised
- a relationship was created
- a relationship was removed
- structure was reinterpreted

Events are the only mechanism by which the graph evolves.

#### Intent, Not Interpretation

Events encode *intent*.

They say:
- “this node was created”
- “this edge was added”
- “this payload was updated”

They do not say:
- “this now means X”
- “this should be read as Y”
- “this is more important than Z”

Interpretation belongs to projections. Events simply state what was asserted.

#### Replay and Reconstruction

Because all durable change flows through events:
- the graph can be reconstructed
- history can be inspected
- alternate projections can be regenerated later

Events do not depend on any particular projection or UI. They are valid even if all human-facing surfaces disappear.

### 2.4 What This Ontology Refuses to Do

The ontology deliberately avoids encoding:

- containers like “conversation” or “thread” as primitives
- total ordering as a universal property
- UI concepts as semantic facts
- fallback node types that accumulate meaning by accident

These things are not forbidden in the system. They are forbidden in the ontology.

They reappear—intentionally and visibly—in projections.

### 2.5 Why This Simplicity Matters

By keeping the ontology small and role-focused:

- Content can move across contexts without losing identity.
- Human work can leave traces without becoming semantic debt.
- New projections can be added without rewriting history.
- Familiar structures (documents, chats, notebooks) can be supported without hard-coding them.

Most importantly, this separation ensures that **no single way of working becomes the definition of truth**.

Nodes exist.  
Edges relate.  
Events change.

Everything else is interpretation.

## 3. Messages, Conversations, and Other Emergent Structures

Rhizome does not model conversations, messages, threads, or chats as primitive entities. This is not an omission. It is a deliberate refusal to freeze a particular interaction pattern into the ontology.

Instead, these structures emerge from ordinary content interpreted within assembled context.

This section explains how that works, why it is sufficient, and what it enables.

---

### 3.1 Messages Without a `message` Node-Type

In Rhizome, a “message” is not a special kind of thing. It is a **definition node** whose payload is utterance-like and whose surrounding relationships cause it to be interpreted conversationally.

A message-definition typically carries:
- textual or structured payload
- provenance (author, timestamp, source system)
- identity stable across recontextualization

What makes it feel like a *message* is not the node itself, but:
- adjacency to other utterances
- participation in a conversational space
- projection rules that assemble and surface those relationships

By keeping messages as ordinary definitions, Rhizome avoids creating a privileged content category whose semantics later become constraints.

---

### 3.2 Conversations as Contextual Assemblies

A conversation is not a container. It is not a node. It is not a globally ordered list.

A conversation is a **contextual assembly** produced by a projection that:
- selects a set of definitions
- selects a set of relationships among them
- interprets adjacency, grouping, and flow using projection-specific signals

Different projections may assemble different conversational views over the same underlying content:
- a linear chat transcript
- a threaded discussion
- a topical regrouping
- a time-sliced excerpt

None of these views are treated as universally authoritative. Each is useful within its scope.

---

### 3.3 Adjacency, Order, and Flow as Signals

Conversational systems often conflate *order* with *meaning*. Rhizome does not.

Ordering, adjacency, reply-to relationships, and turn-taking are treated as **signals** that projections may use when assembling context. These signals may be:
- directional or symmetric
- strong or weak
- local to a particular projection

They are not interpreted as global truth.

This allows Rhizome to represent situations where:
- multiple plausible orderings exist
- different surfaces emphasize different flows
- conversational adjacency matters locally without imposing total order globally

---

### 3.4 From Interaction to Knowledge

Because messages are ordinary content nodes, they can outlive the conversational surface that produced them.

The same definition may:
- appear as a chat turn today
- be cited as a note tomorrow
- be incorporated into a longer document later
- participate in multiple contexts simultaneously

Nothing about its identity or payload requires it to remain “a message.”

This is how interaction becomes knowledge without a phase change or migration step.

---

### 3.5 Projection Responsibility and Bias

Projections that present conversational views are allowed—expected, even—to be opinionated.

A message projection may:
- privilege recency
- emphasize adjacency
- collapse or expand context
- choose a primary flow

These choices constitute **projection bias**, not semantic truth.

Bias may be recorded, versioned, and changed over time without rewriting the underlying graph. This allows conversational surfaces to evolve while preserving the integrity of the content they expose.

---

### 3.6 Why This Matters

Treating conversations as emergent structures rather than primitives yields several long-term benefits:

- conversational data remains reusable
- ontology stays small and stable
- projections can adapt to new interaction styles
- filesystem and document views fall out naturally
- human workflows remain flexible

Most importantly, it avoids a design dead-end where early interaction patterns become permanent constraints.

Messages happen.  
Conversations happen.  
But neither defines what content *is*.

---

### 3.7 Looking Ahead

Once messages and conversations are understood as emergent, it becomes natural to ask:

- how these assemblies are projected into filesystems
- how humans edit them over time
- how working history is preserved without becoming canonical
- how structure is exposed without becoming semantic truth

Those questions are addressed next, where projections move from conceptual surfaces to concrete, human-operable forms.

Below is a **first draft of Section 4**. This section tightens the notion of projections from “interpretive views” into **active, biased, accountable actors**—without turning them into ontology.

---

## 4. Projections and Bias

Projections are not passive renderings of the graph. They are **active interpreters** with purpose.

A projection selects, assembles, emphasizes, and suppresses information in service of a task. This inevitably introduces bias. In Rhizome, that bias is not hidden or denied—it is **explicit, scoped, and reversible**.

This section explains what projections are allowed to do, where their authority begins and ends, and how bias is managed without corrupting semantic truth.

---

### 4.1 What a Projection Is Responsible For

A projection is responsible for:

- **Selection**  
  Choosing which nodes and edges are relevant to the task at hand.

- **Assembly**  
  Constructing context by interpreting relationships among selected elements.

- **Emphasis**  
  Highlighting certain signals (e.g., adjacency, grouping, provenance) over others.

- **Presentation**  
  Rendering the result into a surface that humans or tools can operate on.

A projection does *not* create meaning. It makes meaning accessible.

---

### 4.2 Bias Is a Feature, Not a Failure

Bias in Rhizome is understood as **intentional preference**, not distortion.

A projection may:
- privilege one structural interpretation
- choose a primary ordering
- collapse or expand context
- foreground recent or adjacent content
- adopt a domain-specific idiom (chat, document, notebook, filesystem)

These choices are necessary for usability. They are also necessarily partial.

The system does not attempt to eliminate bias. It confines bias to projections, where it can be inspected, versioned, and changed.

---

### 4.3 Projection Bias Versus Semantic Truth

A critical distinction:

- **Semantic truth** lives in nodes, edges, and events.
- **Projection bias** lives in how those elements are interpreted and surfaced.

A projection may treat one structure as primary without asserting that it is *the* structure. Another projection may make a different choice over the same graph.

Bias influences *what is easy to see*, not *what is true*.

---

### 4.4 Primacy as a Projection Preference

Some projections require a notion of **primacy**: a default structural interpretation used when multiple alternatives are available.

In Rhizome:
- Primacy is a **projection-level preference**, not a global fact.
- Initial primacy may be established by first materialization.
- Primacy may be changed deliberately over time.

Changing primacy alters how content is presented and navigated. It does not rewrite semantic history.

Primacy exists to reduce cognitive load, not to declare winners.

---

### 4.5 Recording Bias Without Canonizing It

Projection bias may be:
- recorded
- versioned
- shared
- revisited

This allows:
- consistent experiences across clones
- collaborative alignment on working views
- intentional reorganization over time

However, recording bias does not elevate it to ontology. Bias remains **attached to the projection instance**, not the graph itself.

The graph retains the raw materials. Projections retain the preferences.

---

### 4.6 Multiple Projections, Multiple Truths of Use

It is normal—and expected—for multiple projections to coexist over the same graph:

- a conversational view
- a document-centric view
- a filesystem layout
- an analytical summary

Each projection answers different questions. None invalidates the others.

The system does not force convergence. It allows pluralism without fragmentation.

---

### 4.7 Why This Separation Matters

By localizing bias to projections, Rhizome achieves:

- stability of semantic truth
- flexibility of human workflow
- resilience to changing interaction patterns
- freedom to add new surfaces without redesign

Most importantly, it prevents convenience from quietly becoming ontology.

Bias is visible.  
Bias is changeable.  
Bias is never silent.

---

### 4.8 Transition

With projections understood as biased but accountable interpreters, the next step is to examine how these principles apply to the **filesystem**—the most familiar, most powerful, and most dangerous projection surface.

The following section explores filesystem projections as human-first interfaces that expose structure without claiming authority.


## 5. Filesystem Projections

The filesystem is Rhizome’s most familiar and most demanding projection surface. It is powerful precisely because it is *not* neutral: paths, filenames, and directory structure communicate meaning whether we intend them to or not.

Rhizome embraces the filesystem as a **human-first interface**—while refusing to treat it as semantic authority.

This section explains how filesystem projections expose structure, support editing, and preserve human comprehension without corrupting canonical truth.

---

### 5.1 The Filesystem as a Human Interface

The filesystem is where humans already know how to:
- navigate
- scan
- compare
- rename
- reorganize
- edit

Rhizome treats these affordances as assets, not accidents.

Filesystem projections are designed so that a person can understand *what they are looking at* using ordinary tools, without needing specialized queries or inspectors. The goal is legibility first, precision second.

This does not make the filesystem canonical. It makes it usable.

---

### 5.2 Structure Is Allowed to Shine Through

Filesystem projections are allowed—even encouraged—to expose structure.

In particular:
- **Path depth** expresses grouping or expansion  
  Moving one level deeper means “this is a child in this projection’s sense.”
- **Directory boundaries** communicate contextual containment.
- **Adjacency** may be expressed through ordering and naming.
- **Filenames** may include human-oriented summaries.

These structural cues are redundant by design. Their job is to help humans reason spatially and incrementally.

---

### 5.3 Filenames Are Affordances, Not Contracts

Filenames are not identifiers.

They may be:
- approximate
- stale
- editorial
- revised over time

They are initially mechanically derivable, but may later be refined by humans for clarity or emphasis. Changing a filename does not change identity. It may, however, produce new edges that record how humans chose to describe or group content.

The system tolerates imprecision here because the graph carries the truth.

---

### 5.4 Editing Is Expected—and Interpreted

Filesystem projections are writable surfaces.

Humans are expected to:
- edit payloads
- move files
- rename files
- reorganize directories

These actions are not taken as direct semantic truth. They are **interpreted as intent** and re-ingested as events and edges.

In other words:
- the filesystem is where humans *express* change
- the graph is where change becomes *true*

This separation allows ordinary editing workflows without making the filesystem load-bearing.

---

### 5.5 Structural Edits Persist as Relationships

While filesystem structure is not authoritative, it is not ignored.

When a human:
- groups files together
- moves content into or out of directories
- reorders elements

those actions can produce **structure edges** that preserve the intent behind the organization.

These edges allow:
- reconstruction of structure
- alternative projections later
- deliberate reorganization over time

Structure is writable—but it becomes durable only when expressed explicitly in the graph.

---

### 5.6 Adjacency Without Global Order

Filesystem projections may impose a local sense of order to support reading and navigation.

This order:
- is projection-relative
- need not be total
- may change over time

Adjacency is treated as a signal, not a claim about universal sequence. Different projections may surface different flows over the same content without contradiction.

---

### 5.7 Filesystem Projections and Working History

Filesystem projections are the primary site of **human working history**.

They may be:
- versioned semi-persistently
- mutable and squashable
- rich enough to reconstruct how work unfolded

This history is valuable to authors but not relied upon for correctness. Canonical truth remains reconstructible from events and the graph, even if filesystem history is compacted or discarded.

---

### 5.8 What the Filesystem Is Not

A filesystem projection is not:
- a schema
- a database
- a canonical ordering
- a semantic contract

It is a **surface**—powerful, expressive, and intentionally imperfect.

By allowing form to shine through without granting authority, Rhizome lets humans work naturally while preserving long-term semantic integrity.

---

### 5.9 Transition

With filesystem projections established as human-first, writable surfaces, the next question is how **human work over time** is captured, versioned, and reconciled with canonical truth.

The following section addresses time, history, and change—not as abstractions, but as lived workflow.

## 6. From Projections to Canonical Change

Filesystem projections give humans a place to work. Canonical history gives the system a place to stand. Section 6 is about the **crossing between them**.

This section describes how human actions on projection surfaces are interpreted, reconciled, and—when appropriate—committed to the graph as durable semantic change.

---

### 6.1 Projection Surfaces Express Intent

When a human edits a filesystem projection, they are not directly editing the graph. They are expressing **intent** through familiar operations:

- editing content
- renaming files
- moving items into or out of directories
- reorganizing structure
- deleting or restoring material

These actions are rich with meaning—but ambiguous.

A rename might clarify, summarize, or merely tidy.  
A move might assert grouping, scope, or temporary focus.  
A deletion might mean rejection, deferral, or cleanup.

Rhizome does not guess. It interprets.

---

### 6.2 Interpretation Is Explicit and Tool-Assisted

The transition from projection edits to canonical change is not automatic.

Instead, it is mediated by interpretation steps that:
- observe differences between projection states
- infer candidate intents
- present choices where ambiguity exists
- emit explicit events only when intent is confirmed

This preserves a crucial boundary:
- humans work freely
- tools help translate work into meaning
- the graph changes only through deliberate assertion

Interpretation is where caution belongs.

---

### 6.3 Deltas Are a Means, Not a Truth

Filesystem diffs are not semantic facts. They are **inputs** to interpretation.

A diff can suggest:
- content revision
- structural reorganization
- contextual reframing

But it does not, by itself, define what *changed* in the knowledge base.

Canonical change occurs only when:
- a diff is interpreted
- intent is resolved
- events are emitted

This prevents accidental semantic drift caused by purely mechanical transformations.

---

### 6.4 Structure Becomes Durable Through Edges

When human reorganization reflects lasting intent, it can be preserved as structure edges.

Examples include:
- asserting containment or grouping
- recording adjacency preferences
- capturing a chosen organization

These edges make structure explicit without granting filesystem layout authority.

Structure is not lost—but it is not trusted implicitly either.

---

### 6.5 Reconciliation Is Not Required to Be Immediate

Human work does not need to be reconciled continuously.

Edits may accumulate across:
- sessions
- devices
- projections
- time

Reconciliation may happen:
- incrementally
- in batches
- after reflection
- with hindsight

This allows thinking to remain fluid while meaning becomes precise only when ready.

---

### 6.6 Projections Remain Regenerable

Once canonical events are emitted:
- filesystem projections can be regenerated
- alternative projections can be derived
- structure can be reinterpreted later

Nothing about the reconciliation process locks future views into place.

This ensures that committing meaning does not freeze presentation.

---

### 6.7 Why This Separation Matters

By separating:
- *where humans work*  
from
- *where meaning becomes durable*

Rhizome avoids two common failure modes:

- treating raw edits as truth
- forcing humans to work in prematurely rigid forms

Instead, it allows:
- expressive human activity
- careful semantic commitment
- durable knowledge evolution

---

### 6.8 Transition

With the reconciliation boundary established, the remaining question is how **time and history** are treated across these layers.

That question—how work accumulates, how long it persists, and how it is remembered—is addressed in the next section.


## 7. Human Work, Time, and History

Rhizome treats time as more than a sequence of changes. It treats time as **experience**.

Human work unfolds unevenly: through bursts of activity, partial reorganizations, experiments, false starts, and moments of clarity. Preserving *some* of this texture is valuable—not because it defines truth, but because it helps humans understand what they did and why.

This section describes how Rhizome accommodates human working history without confusing it with canonical semantic truth.

---

### 7.1 Three Layers of Time

Rhizome distinguishes between three temporal layers, each serving a different purpose.

#### Canonical History
Canonical history is:
- durable
- replayable
- semantic

It consists of events applied to the graph. This history answers questions like:
- *What changed?*
- *When was this asserted?*
- *How did the knowledge base evolve?*

Canonical history is relied upon by tooling. It is the system of record.

---

#### Human Working History
Human working history is:
- semi-persistent
- mutable
- experiential

It records how a person worked:
- how content was rearranged
- how ideas were refined
- how projections were shaped over time

This history may be versioned, reordered, squashed, or discarded. It is not relied upon for correctness, but it is valuable to authors as a record of their own process.

This layer is analogous to mutable change stacks: real, useful, but not final.

---

#### Ephemeral Scratch
Ephemeral scratch consists of:
- uncommitted edits
- mobile work
- temporary projections
- experiments never meant to last

This layer may never be ingested at all. It exists to reduce friction and support opportunistic work.



### 7.2 Filesystem Projections as the Site of Work

Filesystem projections are where human working history most naturally accumulates.

They provide:
- a place to edit
- a place to reorganize
- a place to explore structure

Changes made here are interpreted—not trusted—and may later be translated into canonical events.

This separation allows humans to work freely without polluting semantic truth.

---

### 7.3 From Working History to Canonical Change

At certain moments, human work is ready to become durable.

This transition may involve:
- selecting a span of working history
- interpreting edits as intent
- emitting events that update the graph
- optionally compacting or discarding the working history

The system does not require this transition to be immediate. Human work may accumulate for days, weeks, or months before being reconciled.

Canonical truth lags human activity by design.

---

### 7.4 Why Working History Is Worth Keeping

Human working history is not necessary for the system to function—but it is important for people.

It supports:
- reflection
- understanding one’s own reasoning
- revisiting earlier approaches
- reconstructing “how I got here”

By keeping this history separate from canonical truth, Rhizome avoids forcing premature formalization while still respecting human cognition.

---

### 7.5 Version Control Without Dogma

Rhizome does not prescribe a single version control philosophy.

Instead, it acknowledges that:
- some history must be immutable
- some history benefits from being mutable
- some history can be forgotten entirely

By layering these histories, Rhizome avoids the false choice between “everything is sacred” and “nothing matters.”

---

### 7.6 History Is a Surface, Not a Burden

History in Rhizome is something to be **looked at**, not something that dictates future design.

Canonical history ensures accountability and reconstructability.  
Working history preserves narrative and intent.  
Ephemeral scratch lowers the cost of thinking.

Each layer exists to serve a purpose. None is required to do the others’ job.

---

### 7.7 Closing the Loop

By separating human working history from canonical semantic history, Rhizome makes it possible to:

- work casually without losing rigor
- revise structure without rewriting truth
- preserve experience without freezing it
- let tools depend on what is stable
- let humans depend on what is meaningful

Time is not flattened. It is stratified.

## 8. End-to-End Example: From Interaction to Knowledge

This section walks through a complete cycle: an interaction enters Rhizome, is worked on by a human through a filesystem projection, and becomes durable knowledge—without collapsing layers or smuggling meaning through convenience.

The example is intentionally ordinary.

---

### 8.1 Ingestion: An Interaction Enters the System

A short chat exchange is imported from an external system.

On ingestion:
- each utterance becomes a **definition node**
- provenance is recorded (source system, author, timestamp)
- adjacency and conversational participation are recorded as **edges**
- an **import event** asserts the creation of these nodes and edges

At this point:
- nothing is a “message” in the ontology
- nothing is a “conversation” as a container
- the graph simply contains content and relationships

No projection has been applied yet.

---

### 8.2 First Projection: A Conversational View

A conversational projection is applied.

The projection:
- selects the imported definitions
- selects adjacency and participation edges
- assembles a local conversational context
- renders a familiar chat-like surface

This view feels like a conversation because:
- adjacency signals are emphasized
- ordering is chosen for readability
- provenance is surfaced

The projection is opinionated. It does not claim to be the truth.

---

### 8.3 Filesystem Projection: Making It Workable

The same projection is rendered as a **filesystem projection**.

A directory appears containing files such as:

```
conversation/
  001-question.md
  002-response.md
  003-followup.md
```

Here:
- path depth expresses grouping
- filenames summarize content and encode local adjacency
- payloads are human-editable

This layout is convenient, not authoritative. Identity does not come from filenames.

---

### 8.4 Human Work: Editing and Reorganization

Over several sessions, a human works in this directory.

They:
- edit text for clarity
- rename files to better summaries
- group related items into a subdirectory
- delete a redundant fragment

These actions express intent but do not yet change the graph.

During this period:
- filesystem history accumulates
- work may be versioned semi-persistently
- nothing semantic has been asserted

The human is thinking, not committing.

---

### 8.5 Interpretation: Turning Work into Meaning

At a chosen moment, tooling is used to reconcile the working surface with the graph.

The tool:
- compares projection states
- presents candidate interpretations:
  - content revisions
  - structural groupings
  - removals
- asks for confirmation where ambiguity exists

Once intent is resolved:
- **events are emitted**
- payload updates become canonical
- structural intent becomes explicit edges

The graph changes. The filesystem was only the means.

---

### 8.6 Canonical Truth: Durable, Reconstructable

After reconciliation:
- the graph reflects the refined content
- structure is preserved as edges
- events record how and when meaning changed

At this point:
- the filesystem projection can be regenerated
- alternate projections can be applied
- the original conversational view still exists
- nothing depends on the original directory layout

Canonical truth has caught up to human understanding.

---

### 8.7 Reuse: Beyond the Original Interaction

Later, a new projection is applied.

The same definitions now appear:
- as notes in a document-centric view
- as cited material in a broader knowledge space
- alongside unrelated content that shares context

The content is no longer “a chat.”  
It is simply content with history.

---

### 8.8 What This Example Demonstrates

This single cycle shows that:

- messages need not be primitives
- conversations need not be containers
- context can be assembled many ways
- filesystems can be writable without being authoritative
- human history can exist without burdening truth
- meaning can become durable without freezing presentation

Nothing special was required. The system behaved this way by design.

---

### 8.9 The Point of the Example

The purpose of this example is not to prescribe workflow.

It is to show that Rhizome:
- tolerates ambiguity early
- demands clarity only when it matters
- respects human cognition
- preserves semantic integrity

Interaction becomes knowledge without ceremony.  
Knowledge remains flexible without decay.

## 9. Non-Goals and Explicit Rejections

Rhizome is opinionated. Just as important as what it enables is what it **deliberately does not attempt to do**.

This section records non-goals and explicit rejections. These are not temporary omissions or deferred features. They are design boundaries that protect the system from semantic drift and accidental complexity.

---

### 9.1 Messages as Ontological Primitives

**Rejected:**  
Introducing a `message` node type or equivalent primitive.

Messages are treated as content (definitions) interpreted through context and projection. Elevating messages to a first-class ontology element would prematurely freeze interaction patterns and constrain future uses.

Conversations are emergent. Messages are content. The ontology remains neutral.

---

### 9.2 Conversations as Containers

**Rejected:**  
Modeling conversations, threads, or chats as canonical containers or parent nodes.

Containers collapse context into structure and imply ownership that does not hold over time. Rhizome represents participation and adjacency through edges, allowing content to outlive and outgrow the surface that produced it.

---

### 9.3 Annotations as Payload Carriers

**Rejected:**  
Allowing annotations to carry semantic payload or act as fallback content nodes.

Annotations are metadata only. Any construct that has meaning when opened standalone must be a definition. This boundary prevents annotations from becoming a semantic junk drawer.

---

### 9.4 Filesystem Structure as Semantic Truth

**Rejected:**  
Treating paths, filenames, or directory layout as authoritative meaning.

Filesystem projections are affordances for humans. They may express structure, but they do not define identity, order, or truth. Any durable intent expressed through the filesystem must be captured explicitly as edges or events.

---

### 9.5 Global Total Ordering

**Rejected:**  
Imposing a single global order over content.

Ordering is contextual and projection-relative. Different surfaces may legitimately emphasize different flows over the same material. Total order is treated as a signal where useful, not as a universal constraint.

---

### 9.6 Projection Neutrality

**Rejected:**  
Requiring projections to be neutral or unbiased.

Projections are expected to be opinionated. Bias is confined, visible, and reversible. Pretending to eliminate bias would merely hide it.

---

### 9.7 Direct Editing of Canonical Truth

**Rejected:**  
Forcing humans to work directly against canonical graph representations.

Humans work through projections. Canonical truth changes only through explicit interpretation and events. This separation is essential for preserving both usability and integrity.

---

### 9.8 Treating Human Working History as Load-Bearing

**Rejected:**  
Depending on human working history for correctness or reconstruction.

Working history is valuable but optional. Canonical truth must remain reconstructible even if all working history is compacted or discarded.

---

### 9.9 Freezing Early Interaction Models

**Rejected:**  
Encoding current interaction styles (chat, notebooks, documents) as permanent architectural commitments.

Rhizome is designed to outlive its initial surfaces. New projections should be possible without redesigning the ontology or invalidating history.

---

### 9.10 Why These Rejections Matter

Each rejection above exists to prevent a specific failure mode:

- semantic shortcuts becoming permanent constraints
- UI convenience leaking into ontology
- early assumptions hardening into debt
- human workflow dictating long-term truth

By stating these non-goals explicitly, Rhizome protects its core premise:

> Meaning is durable.  
> Context is flexible.  
> Human work is respected, not canonized.

---

## 10. Open Questions and Future Directions

Rhizome is deliberately unfinished.

The preceding sections establish invariants, boundaries, and explicit rejections. Within those constraints, however, there remains a wide design space—one that is expected to evolve as new projections, tools, and workflows emerge.

This section records areas of active uncertainty and future exploration. None of these questions invalidate the current design. All of them are framed so that progress can occur without breaking established invariants.

---

### 10.1 Richer Structural Relationships

Filesystem projections and conversational views already rely on structural relationships such as grouping and adjacency. Over time, it may be useful to:

- refine the vocabulary of structure edges
- distinguish weak signals from strong assertions
- represent competing structural interpretations more explicitly

Any such work must preserve the distinction between **structure as preference** and **structure as meaning**.

---

### 10.2 Multiple Concurrent Layouts

Rhizome currently assumes that a projection instance prefers a single primary structural interpretation at a time.

Future work may explore:
- multiple concurrent layouts over the same content
- side-by-side projections
- comparative or diff-based structural views

These capabilities should remain optional and projection-scoped, avoiding pressure to converge on a single canonical structure.

---

### 10.3 Tool-Assisted Interpretation

The reconciliation process between human working surfaces and canonical truth is intentionally cautious.

Future tooling may:
- assist more aggressively with intent inference
- offer richer previews of semantic impact
- learn from past reconciliation decisions

Such tools must remain advisory. The boundary between expression and assertion should not be erased.

---

### 10.4 Context Materialization and Optimization

Projections may benefit from:
- caching assembled context
- persisting contextual views
- compressing or summarizing large neighborhoods
- indexing or embedding contextual slices

These optimizations are encouraged as long as they do not elevate derived context to semantic authority.

---

### 10.5 Long-Term History Management

Canonical history is durable by design, but durability raises questions of scale and ergonomics.

Possible future directions include:
- event compaction
- history summarization
- multi-resolution views of change over time

Any such mechanisms must preserve reconstructability and intent.

---

### 10.6 Additional Projection Surfaces

The projections discussed so far—conversational, document-centric, filesystem—are not exhaustive.

Future projections may include:
- analytical views
- timeline-centric views
- spatial or visual metaphors
- agent-oriented working surfaces

The ontology should not need to change to accommodate these additions.

---

### 10.7 Collaboration and Multiplicity

This document has largely assumed a single human actor.

Future work may explore:
- multi-user editing
- conflicting interpretations
- visible disagreement
- negotiated reconciliation

Rhizome’s emphasis on explicit intent and durable events provides a foundation for such work, but the social layer remains open.

---

### 10.8 What Will Not Change

While many details remain open, certain commitments are not provisional:

- Nodes, edges, and events remain the semantic core.
- Projections remain interpreters, not authorities.
- Filesystems remain affordances, not truth.
- Human working history remains valuable but non-load-bearing.

Future evolution must work *with* these commitments, not around them.

---

### 10.9 Closing Thought

Rhizome is not an attempt to predict the perfect knowledge system.

It is an attempt to build a system that can **survive being wrong**—about interfaces, workflows, and interaction patterns—without losing what matters.

By separating meaning from presentation, and truth from convenience, Rhizome leaves room for growth without collapse.

That is the design’s deepest goal.

---