# Interaction Invariants (Document-Oriented TUI)

This document defines the non-negotiable interaction principles for Rhizome’s
document-shaped TUI surfaces. These invariants exist to prevent surprise,
accidental modes, and event-model leakage into the user experience.

If a proposed interaction violates one of these rules, it is wrong by default.

## 1. Cursor and Node Semantics

### Single Cursor Rule

- There is exactly **one cursor**.
- The cursor always lives in text.
- There is no separate “node selection” gesture.

### Active Node Inference

- The **active node** is the structural node that contains the cursor.
- All structural actions operate on the active node.
- No explicit selection, highlighting, or confirmation step is required.

> If the cursor is there, that’s what I’m acting on.

## 2. Text Editing Invariants

### Typing

- Typing inserts text at the cursor position.
- Backspace deletes text to the left of the cursor.
- These operations **only modify text**.

### Headings Are Text

- Editing a heading edits its text directly.
- Structural metadata (outline labels, folding titles) update automatically.
- Renaming a section does not require a special mode or command.

### No Hidden Semantics

- Text edits never implicitly cause:
  - node replacement
  - node splitting
  - node movement
  - semantic role changes

Structure changes only occur when explicitly invoked.

## 3. Structural Editing Invariants

### Explicit Structure Changes

- Structural operations (move, promote, demote, wrap, convert) are:
  - invoked explicitly
  - scoped to the active node
  - applied immediately

### Subtree Preservation

- Structural operations always preserve the full subtree of the active node.
- Identity and lineage remain intact.

### No Structural Side Effects

- Typing text never alters structure.
- Navigation never alters structure.
- Folding never alters structure.

## 4. Rendering and Context

### Context-Preserving View

- The document view renders the selected node **with surrounding context**.
- Navigation should feel like reading, not object selection.
- Selection changes should not cause disorienting jumps.

### Folding

- Folding is a visibility toggle only.
- Folding does not change selection, identity, or structure.

## 5. Persistence and Events

### Semantic Events Only

- Rhizome records **semantic edits**, not keystrokes.
- Individual keypresses are buffer-local and ephemeral.

### Transaction Boundaries

Edits are coalesced and persisted when intent stabilizes, such as:

- cursor leaving the active node
- a structural command completing
- exiting the document view
- idle debounce

### No Explicit Save

- There is no user-visible “save” or “apply” step during document editing.
- Persistence is observable only after leaving the document surface.

## 6. Key Semantics (Least Surprise)

### Arrow Keys

- Move the cursor.
- Never change structure.
- Never change mode.

### ENTER

- Advances or commits **locally and predictably**:
  - inserts newline in text
  - confirms a palette choice
  - completes an inline edit
- ENTER never performs a destructive or global action.

### SPACE

- Toggles visibility or expansion:
  - fold / unfold
  - show / hide
- SPACE never commits structural change.

### ESC

- Cancels transient UI only:
  - command palette
  - move targets
  - overlays
- ESC never reverts committed document edits.

## 7. Command Palette

- The command palette is the primary surface for:
  - infrequent actions
  - discoverable structure transforms
  - node-level operations beyond muscle memory
- The palette is always contextual to the active node.

## 8. Modes (or Lack Thereof)

- There are no persistent edit modes.
- There is no normal/insert/visual split.
- State changes are transient and always visible.

If a user must ask “what mode am I in?”, the design has failed.

## Core Principle

> **Editing feels immediate.  
> Structure changes are explicit.  
> Persistence happens after intent stabilizes.**

This document exists to keep Rhizome coherent as features accrete.
