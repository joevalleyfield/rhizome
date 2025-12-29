# Refactor Source-Tree Workspace Loader Return Type

- Category: Refactor / Projection / Source-tree
- Depends on: (none)
- Enables: clearer call sites, safer evolution of workspace loader outputs

## Motivation

`_load_workspace` now returns multiple values (planned nodes, path map,
sentinels, tunneling). Tuple unpacking is brittle and obscures intent.

## Goal

Replace the tuple return with a small dataclass (or named tuple) that makes the
workspace loader outputs explicit and stable.

## Deliverables

- A structured return type for `_load_workspace`.
- Updated call sites to use named attributes.
- Tests updated where necessary.

## Acceptance criteria

- No call sites rely on tuple length or position.
- Behavior is unchanged.
- Any new fields can be added without breaking unpacking.

## Non-goals

- No functional changes to projection logic.

## Closure

- Status: closed
- Closed on: 2025-01-14
