# Architecture Doc Alignment and Retirement

- Category: Architecture / Docs
- Depends on: (none)
- Enables: annotation semantics crosswalk

## Motivation

We have multiple architecture documents with overlapping claims. We need to
realign and consolidate their purposes, then retire the temporary alignment
proposal once alignment is complete.

## Goal

Establish distinct purposes for:

- `docs/design/architecture.md`
- `schema/ARCHITECTURE.md`
- `docs/architecture_overview.md`

Then update the documents so they align with the resolved positions and each
serves a clearly scoped role. After alignment, retire the alignment proposal.

## Deliverables

- A short "purpose" statement added to each of the three architecture docs.
- Edits that realign terminology and invariants across the three docs.
- Retirement of the alignment proposal once alignment is complete.
- Update any cross-references pointing at the retired proposal.

## Acceptance criteria

- Each architecture document declares a unique purpose and audience.
- No conflicting claims about payload carriers, annotations, or projection
  authority remain across the three docs.
- The alignment proposal is no longer referenced and is removed or archived.

## Non-goals

- No changes to code or schema beyond documentation alignment.
