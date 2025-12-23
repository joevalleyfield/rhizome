# Selection Output Format Negotiation

- Category: planning / follow-on
- Purpose: support alternate output formats for selection results
- Horizon: follow-on UX/tooling improvement
- Outputs: output format flags and documented shapes
- Success signal: users can choose JSON vs human formats explicitly

## Goal

Introduce explicit output format flags (e.g. `--format json|tree|preview`) to
standardize selection output modes and enable scripting without guessing.

## Deliverables

- Output format flag with documented values.
- Documentation and examples.
- Tests covering format selection and error cases.

## Exit Criteria

- Output format is explicit and deterministic.
- Legacy flags remain compatible or are mapped clearly.

## Scope

- Output formatting only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: aliasing existing flags into a unified format option.
- Not allowed: breaking existing default JSON output.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_output_format_negotiation.md
  - human_title: Selection output format negotiation
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
