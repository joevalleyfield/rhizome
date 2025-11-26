# Task: Tighten Porcelain Contract (v0.7 alignment)

## Goal

Bring the porcelain interface into alignment with the architectural invariants
established by the event layer, reducer, and bundle-acceptance contract. Remove
prototype-era behavior, fold in the bundle-acceptance model, and ensure the
porcelain surface is minimal, deterministic, and fully consistent with the
v0.7 Markdown ⇄ Bundle Layer.

This task closes the gap between:
- what the contract promises,
- what porcelain actually does,
- what the architecture requires,
- and what markdown import/export now depends on.

Because Rhizome is still pre-release and all changes live in JJ’s mutable
history, we do not “deprecate” features. We simply remove or rewrite paths that
no longer match the architecture.

---

## Motivation

As the bundle acceptance pipeline landed and the markdown bridge matured, the
actual mutation boundary became clear:

> **Porcelain is the author-intent layer.  
> All porcelain mutations must produce canonical events and uphold invariants.**

Today, several porcelain commands still behave like early prototypes:

- `edit` shells out to `$EDITOR` without emitting `node_updated`.
- `link` emits `edge_created` with no DAG enforcement.
- `bundle apply` performs partial mutation and exits 0.
- The porcelain contract lists commands that do not exist or do not reflect the
  architecture.
- Tools and porcelain verbs are intermixed in the contract.

This task removes these mismatches so the v0.7 authoring loop has a stable,
coherent boundary.

---

## Deliverables

### 1. **Document `bundle accept` as the canonical porcelain mutation path**
- Add it to the porcelain contract’s command surface.
- Clarify that acceptance is the *only atomic* multi-node mutation mechanism.
- Draw a clear boundary: tools perform mechanical operations, porcelain expresses intent.

### 2. **Make `edit` a true canonical mutation**
Unify both the `$EDITOR` and `--from-body` paths so they:

- update `meta.modified`
- emit `node_updated`
- write YAML deterministically
- are atomic and invariant-safe

No silent or “ghost” edits remain.

### 3. **Make `link` invariant-safe**
- Enforce DAG rules prior to event emission.
- Reject duplicate semantic edges.
- Match reducer invariants.
- Update the porcelain contract to reflect this.

### 4. **Replace `bundle apply` with `bundle accept` semantics**
Since we are pre-release, we simply remove the prototype behavior:

- eliminate partial application (“warn + skip + exit 0”)
- either remove `apply` entirely or rebind it as a thin wrapper over `accept`
- ensure all bundle materialization is atomic

No deprecation process required.

### 5. **Split porcelain vs tool commands cleanly**
Update the porcelain contract to reflect:

**Porcelain (intent + canonical events)**
- bundle accept  
- bundle export  
- rename  
- delete  
- edit  
- link  

**Tools (mechanical operations)**
- log append / replay  
- snapshot save / view  
- bundle sublog  
- flow build  

### 6. **Add a Porcelain Truth Table**
Include a small table in porcelain-contract.md describing, for each porcelain verb:

- whether it emits events  
- whether it writes YAML  
- whether invariants are enforced  
- whether the operation is atomic  
- which reducer invariants it interacts with  

This becomes the authoritative behavioral map for all porcelain verbs.

---

## Non-Goals

- Adding new porcelain verbs (`new`, `annotate`, etc.)
- Notebook-surface porcelain (tracked under v0.9)
- Revisiting flow instantiation
- Expanding heuristic proposal logic
- Any form of deprecation or backwards-compat policy

---

## Acceptance Criteria

- Porcelain contract reflects only the implemented, invariant-safe surface.
- All porcelain verbs emit canonical events where appropriate.
- No porcelain command can perform partial mutation.
- `$EDITOR` edits produce canonical events and stable YAML on disk.
- `link` rejects DAG-breaking edges.
- `bundle apply` is removed or fully aligned with acceptance rules.
- Updated tests cover new porcelain behavior (unit + porcelain CLI).

---

## Notes

This task ensures the porcelain layer is stable enough to support the complete
v0.7 authoring loop: Markdown → Bundle → Accept → Events → Snapshot → Markdown.

Downstream, this clarity enables:

- notebook round-trip semantics (v0.9),
- richer proposal disambiguation,
- multi-agent editing,
- typed annotation edges,
- and a long-term authoring contract that can withstand toolchain evolution.