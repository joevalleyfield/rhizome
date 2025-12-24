# Align Code and Tests After Tier-2 Decision (Deferred)

- Category: execution / deferred
- Purpose: align code/tests with chosen Tier-2 deletion semantics
- Horizon: post-decision execution
- Outputs: conditional execution plan and acceptance criteria
- Success signal: once a deletion option is chosen, alignment is mechanical

## Goal

Prepare a future execution task to align code and tests with the selected Tier-2
deletion semantics, using the normalized projection terminology (P, P′, δ,
lift(δ)).

## Scope

Identify affected modules and test suites, including (non-exhaustive):

- `schema/source-tree-projection.md`
- `src/rhizome/projection/source_tree.py`
- `tests/projection/test_source_tree_projection.py`
- deletion-related porcelain and reducer paths

Define success criteria conditional on the chosen option from
`docs/tasks/open/define_tier2_deletion_options.md`.

## Non-Goals

- No implementation.
- No premature assumptions about which option wins.

## Outcome

Once a decision is made, this task becomes a straight refactor.

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - recorded Tier-2 alignment plan and conditional criteria
