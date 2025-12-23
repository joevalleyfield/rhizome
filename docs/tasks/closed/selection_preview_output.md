# Selection Preview Output

- Category: planning / execution
- Purpose: provide bounded preview output for selected entries
- Horizon: near-term UX improvement
- Outputs: preview mode for selection output
- Success signal: container selections can show a concise snippet without full
  subtree rendering

## Goal

Add a `rhizome select --preview` mode that renders a short, bounded
representation of each selection entry (including opaque payloads or a small
child sample) without dumping a full tree.

## Deliverables

- `rhizome select --preview` output mode.
- Clear rules for preview formatting and truncation.
- Documentation and tests covering preview output for container nodes.

## Exit Criteria

- Preview output is deterministic and stable.
- Preview output remains optional; default JSON output is unchanged.
- Examples show how preview differs from `--tree`.

## Scope

- Output formatting only; no selector grammar changes.
- Preview is derived from the outline projection already used by selection.

## Messiness / Constraints

- Allowed: truncation rules, size caps, simple formatting.
- Not allowed: implicit semantic expansion or selector changes.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/closed/selection_preview_output.md
  - human_title: Selection preview output
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - added `rhizome select --preview` output mode
