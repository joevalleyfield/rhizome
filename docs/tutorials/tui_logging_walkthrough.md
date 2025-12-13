# Logging Overview TUI Walkthrough

A step-by-step session that shows the intended document-native TUI experience
for Rhizome using `docs/examples/logging_overview.md`. It starts from the empty
launcher, keeps editing predictable, and uses only explicit structural actions.

## Launch into the Lobby

- Run `rhizome` with no arguments. The app opens to the workspace lobby.
- The lobby lists recent documents and projections. `Logging Overview` appears
  in the documents panel with its last-updated time.
- Arrow keys move the cursor between lobby items without changing anything.

## Open the Document

- Press `ENTER` on `Logging Overview`. The document view opens with the cursor
  placed at the start of the title.
- Any available structure cues (inline folding or an outline, if shown) reflect
  the active section based on where the cursor sits; no extra selection step is
  needed.

## Read Naturally

- Use arrow keys to move through the text. The view scrolls with context so you
  always see nearby sections.
- Press `SPACE` on a folded heading to toggle it open or closed. Folding only
  hides or shows text; it does not change the document.
- While reading “Current Architecture”, notice the nested “Reducers” section
  feels misplaced—it should stand on its own after the architecture section.

## Fix the Structure Calmly

1. Place the cursor inside the `### Reducers` heading. Typing here edits the
   heading text directly.
2. Rename the heading to `Reducers (expectations)` using normal typing. This is
   a text edit only; structure stays the same.
3. Open the command palette. It is scoped to the active section under the
   cursor.
4. Choose `Promote section to H2`. The `Reducers (expectations)` section lifts
   to the same level as `Current Architecture`, keeping its content intact.
5. With the cursor still in that heading, open the palette again and choose
   `Move section…`. Pick `After: Current Architecture`. The section moves below
   that heading. No confirmation or apply step is needed.

## Keep Reading

- Arrow down into “Open Questions” to continue. Any visible structure cue
  reflects the new layout, and the cursor remains in text.
- Press `ESC` if you open the palette by mistake; it only dismisses transient UI
  and never reverts edits.
- When you back out to the lobby, the document shows as up to date. There is no
  explicit save; edits persist once intent stabilizes (for example, after
  completing a structural command or moving away from the changed section).

## Recap

- Launch with no arguments; start in the lobby.
- Navigate into a document and read with a single cursor.
- Text edits are direct; structure changes are explicit via the palette.
- Folding and navigation never change structure.
- Edits persist once intent stabilizes (for example, after completing a
  structural command or leaving the document).
