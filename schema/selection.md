# Selection Invariants

This document defines the invariant semantics for Rhizome selection. It
intentionally does not define concrete syntax, CLI grammar, or implementation.

## Invariants

### Selection is structural by default

Selection is descriptive, not interpretive. Structural questions must never be
reinterpreted as semantic ones. Returning an empty result is a valid and
successful outcome.

### Surface x kind is a well-formed question

A selector that specifies a surface (projection or view) and a kind (structural
node type) is always a valid query. Surfaces may be explicit or supplied by the
caller. Outcomes are:

- Zero matches: success (empty result).
- One or more matches: success.
- Unknown surface or unknown kind-for-surface: error.

No substitution between surfaces or kinds is allowed.

### Surface schemas define structural kinds

Each surface declares the kinds of nodes it may contain, the properties those
kinds expose, and supported structural traversals. Selection operates only
within that surface schema.

Cross-surface inference is not implicit and must be expressed as composed
selections rather than a single selector.

If a surface marks a node as opaque (payload only), selection treats it as a
hard traversal boundary. Opaque payloads are not parsed or descended into.

### Structural selection is first-class

Structural concerns have highest precedence and lowest friction, including:

- Surface
- Kind
- Identity
- Containment or hierarchy
- Ordering and position

Structural selection is deterministic, projection-relative, and never uses
heuristics or guesses intent.

### Semantic selection requires an explicit predicate gate

Semantic meaning is allowed only when the selector explicitly crosses a
predicate boundary. Semantic defaults are acceptable inside that boundary.

If semantics are in play, there must be a visible predicate gate. Structural
syntax must never silently activate semantic behavior.

Payload predicates may test a node's literal content but do not expose internal
structure. Selection never descends into payloads; payloads are matched
atomically.

### Precedence model (intent ladder)

Selection intent follows a strict precedence hierarchy:

1. Structural attributes (what the node is)
2. Indexed or relational constraints (where or which node)
3. Semantic predicates (what the node means)

The further down the ladder, the more explicit the syntax must be.

### Absence is data, not an error

Empty selections are meaningful and must be preserved. They must not be expanded
or reinterpreted. Downstream actions decide how to handle emptiness; selection
does not.

### Selection is composable and explainable

A selection conceptually consists of:

- Surface
- Optional anchor
- Traversal
- Structural filters (kind, position)
- Optional semantic predicates
- Result shape

Evaluation must be explainable in terms of these steps, even if user-facing
syntax is compact.

### Selection does not collapse with actions

Selection answers what is selected. Actions decide what to do with it. Selection
must not summarize, reinterpret, transform, or substitute meaning.

## Non-goals

- No commitment to concrete CLI grammar or syntax.
- No requirement that everything fit in a single string.
- No backward compatibility guarantees.
- No semantic inference without an explicit predicate gate.

## Summary

Selection answers the exact structural question asked; semantics require an
explicit gate; emptiness is success.
