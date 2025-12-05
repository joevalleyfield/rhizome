# Rhizome Vision Integration

- Category: Documentation / Architecture
- Depends on:
  - architecture/overview.md
  - CONTRIBUTING.md
  - vision.md (new)
- Enables:
  - clearer task boundaries
  - contributor onboarding
  - projection and reducer design alignment

## Goal

Integrate a clear articulation of Rhizome’s destination — the unified knowledge
medium — into the project’s documentation structure. This ensures “forward” has
a stable meaning across tasks, design decisions, and Codex planning.

The task assembles three complementary expressions of the vision (compendious,
architectural mid-grain, and pithy) and places them where they best orient
contributors, guide task design, and anchor architectural thinking.

## Deliverables

Codex should:

1. Introduce a **top-level vision document** (`docs/vision.md`) containing the
   compendious, fully-articulated expression of Rhizome’s destination.

2. Update **`docs/architecture/overview.md`** to include the mid-grain
   architectural expression of “forward,” tying the destination to concrete
   subsystems such as:
   - projections
   - bundle/sublog operators
   - reducer stack
   - identity and lineage invariants
   - provenance and event log semantics
   - TUI as debugging substrate

3. Update **`CONTRIBUTING.md`** (or the task template, depending on Codex’s
   determination) to embed the pithy “forward” definition used to bound tasks
   and prevent scope loops.

4. Optionally add a short **manifesto paragraph** to the project’s README if it
   improves orientation without excess duplication.

Codex should preserve and incorporate the exact three expressions provided
below and may choose their placement and framing to avoid redundancy.

## Included Vision Material

### 1. Compendious Vision (for `vision.md`)

Rhizome’s destination is a fluid, unified knowledge medium.

Conversation, code, and narrative are not separate artifacts — they are
projections of the same semantic graph. Moving between them is frictionless:
a thought in conversation becomes runnable code; code becomes documented
reasoning; documentation becomes structured tasks; tasks become machine-checkable
invariants. Knowledge accretes as a living structure. Identity and lineage
are preserved across time and modalities. Navigation is nonlinear, allowing
operators to zoom from sentence to reducer chain to test fixture to projection
surface without losing context. Rhizome becomes a medium where thought,
software, and explanation coexist in a continuous fabric.

### 2. Architectural Mid-Grain Vision (for `architecture/overview.md`)

“Forward” means reducing the distance between Rhizome today and the unified
knowledge medium. Concretely:

- **Integration depth increases** across conversation ↔ narrative ↔ tasks ↔ code
  ↔ events ↔ graph ↔ projections.
- **Surfaces become interchangeable:** changes in one projection propagate
  coherently to others.
- **Semantic continuity strengthens:** identity, lineage, and invariants become
  richer and more reliable.
- **Cognitive friction decreases:** navigation fits human thought patterns —
  recursive, exploratory, nonlinear.
- **Expressiveness increases:** Rhizome captures intentions, reasoning, and
  transformations beyond what any single surface can express alone.

### 3. Pithy “Forward” Definition (for CONTRIBUTING or task template)

**Forward is movement toward Rhizome as a medium where ideas can originate in
any form and seamlessly evolve across conversation, code, and narrative while
preserving identity, meaning, and executability.**

This governs task boundaries:

- If work moves the system toward this, it belongs in the task.
- If not, it belongs in cleanup or future.
- If it improves fluidity across modalities, it is high priority.

### 4. Optional Manifesto (for README)

**Rhizome is a fluid knowledge medium.  
Ideas take shape as conversation, code, or narrative — and move freely among
them. Every artifact carries identity and lineage. Knowledge becomes a living
graph, executable and explorable.**

Codex should add this only if it sharpens the README without redundancy.

## Exit Criteria

- `docs/vision.md` exists and holds the detailed vision.
- `architecture/overview.md` incorporates the mid-grain articulation.
- `CONTRIBUTING.md` or the task template embeds the pithy “forward” definition.
- README optionally carries the manifesto paragraph if Codex judges it helpful.
- All additions fit naturally with existing documentation tone and hierarchy.

## Progress

- Added the “Rhizome’s Destination” section to `docs/vision.md`, making the
  compendious description the top-line of the vision document while preserving
  the existing philosophy and principles.
- Introduced a “Forward Vision” section in `docs/architecture_overview.md` that
  spells out how projections, bundles/sublogs, reducers, identity/lineage
  invariants, provenance/event log semantics, and the TUI collaborate to reduce
  the distance to the unified knowledge medium.
- Created `CONTRIBUTING.md` to embed the pithy “Forward is movement…” definition
  and to capture how that definition scopes future tasks and reviews.
- Tucked the optional manifesto into `README.md` so the landing page now echoes
  the fluid knowledge medium language without duplicating the vision doc.

## Resolution

- All required docs now incorporate the prescribed expressions of “forward,” so
  the vision integration work is complete and visible in the documentation
  hierarchy.

## Notes

Codex has discretion in:

- Exact placement of sections,
- Adjusting headings for rhythm and readability,
- Avoiding duplication across surfaces.

The priority is ensuring the vision becomes an enduring, visible part of the
documentation, guiding both human contributors and future automation.
