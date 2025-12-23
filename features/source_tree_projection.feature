# Source-tree projection CLI

Feature: Source-tree projection CLI

  Background:
    Given a fresh porcelain workspace

  Scenario: Source-tree CLI dry-run matches the API plan
    Given a node file "nodes/alpha.yaml" with body "Alpha"
    And a node file "nodes/beta.yaml" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --format json"
    Then the source-tree projection plan matches the API plan

  Scenario: Paired meta/content projection plans and applies
    Given a paired node "alpha" with body "Alpha"
    And a paired node "beta" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply"
    Then the event log should contain at least one "node_created"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --format json"
    Then the source-tree projection plan matches the API plan

  Scenario: Apply source-tree projection and replay is a no-op
    Given a node file "nodes/alpha.yaml" with body "Alpha"
    And a node file "nodes/beta.yaml" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply"
    Then the event log should contain at least one "node_created"
    And the event log should contain at least one "edge_created"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl"
    And I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply"
    Then the event log should contain exactly 11 lines

  Scenario: Update and delete apply via projection with snapshot
    Given a fresh porcelain workspace
    And a node file "nodes/alpha.yaml" with body "Alpha"
    And a node file "nodes/beta.yaml" with body "Beta"
    When I run "projection source-tree --nodes-dir nodes --log .rhizome/events/events.jsonl --apply"
    And I overwrite node file "nodes/alpha.yaml" with body "Alpha updated"
    And I delete file "nodes/beta.yaml"
    And I run "projection source-tree --apply --snapshot snapshot.json"
    Then the event log should contain at least one "node_updated"
    And the event log should contain at least one "node_deleted"
    And the file "snapshot.json" should exist
