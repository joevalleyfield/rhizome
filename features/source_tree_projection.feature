# Source-tree projection CLI

Feature: Source-tree projection CLI

  Background:
    Given a fresh porcelain workspace

  Scenario: Source-tree CLI dry-run matches the API plan
    Given a paired node "alpha" with body "Alpha"
    And a paired node "beta" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --format json"
    Then the source-tree projection plan matches the API plan

  Scenario: Paired meta/content projection plans and applies
    Given a paired node "alpha" with body "Alpha"
    And a paired node "beta" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply --import"
    Then the event log should contain at least one "node_created"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --format json"
    Then the source-tree projection plan matches the API plan

  Scenario: Apply source-tree projection and replay is a no-op
    Given a paired node "alpha" with body "Alpha"
    And a paired node "beta" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply --import"
    Then the event log should contain at least one "node_created"
    And the event log should contain at least one "edge_created"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl"
    And I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply"
    Then the event log should contain exactly 11 lines

  Scenario: Update and delete apply via projection with snapshot
    Given a fresh porcelain workspace
    And a paired node "alpha" with body "Alpha"
    And a paired node "beta" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply --import"
    And I overwrite file "nodes/alpha.content.md" with content "Alpha updated"
    And I delete file "nodes/beta.meta.yaml"
    And I delete file "nodes/beta.content.md"
    And I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply --snapshot snapshot.json"
    Then the event log should contain at least one "node_updated"
    And the event log should contain at least one "node_deleted"
    And the file "snapshot.json" should exist

  Scenario: Source-tree apply refuses when frontier is stale
    Given a fresh porcelain workspace
    And a paired node "alpha" with body "Alpha"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply --import"
    And I append a node_created event via the event log CLI
    And I overwrite file "nodes/alpha.content.md" with content "Alpha updated"
    And I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply" allowing failure
    Then the command should refuse with reason "projection_frontier_mismatch"
