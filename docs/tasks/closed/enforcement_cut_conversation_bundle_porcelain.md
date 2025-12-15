# Enforcement Cut: Fence Conversation Bundle Direct Appends

- Category: refactor / enforcement
- Purpose: Remove projection authority by stopping conversation bundle CLI from
  writing events directly to logs.
- Scope: `rhizome.tools.conversation_bundle` event mode; structural output
  unaffected.
- Authority removed: Direct append_events from the conversation projection;
  events must flow through porcelain/recompute with provenance stamps to reach
  the source-tree log.
- Success signal: Conversation bundle emits only porcelain-mediated, validated
  events; no direct log writes or parallel persistence.

## Outcome

- Conversation bundle event mode now routes through porcelain `apply_batch`,
  stamping actor/tool/version metadata and returning JSON status; direct
  append_events path removed.
- Structural mode unchanged (writes bundle JSON only).

## Exit Criteria

- Conversation bundle CLI/event flow routes through porcelain apply; direct
  append_events path removed or fenced.
- Provenance (actor/tool/version) stamped; source-tree remains sole canonical
  projection.
- Change is irreversible by intent; no fallback to direct persistence.

## Constraints / Discipline

- Single enforcement cut; no batching or API redesign beyond fencing the direct
  write.
- Task does not perform audits; assumes this violating pathway is identified.
- No weakening of existing invariants; porcelain gate remains mandatory.

## Threading (registry and graph fields)

- file_id: enforcement_cut_conversation_bundle_porcelain
- human_title: Enforcement Cut: Fence Conversation Bundle Direct Appends
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_conversation_bundle_porcelain.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
