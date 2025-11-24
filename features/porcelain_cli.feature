Feature: Porcelain CLI drives graph operations

  The porcelain UX should let a user work with Rhizome without touching raw
  YAML. This scenario captures the happy path for creating nodes, linking them,
  annotating, and viewing the resulting graph.

  Scenario: Create and inspect nodes via the porcelain CLI
    Given a fresh porcelain workspace
    And a markdown note at "notes/comment.md" containing "Annotated via porcelain"
    When I run "rhizome new definition story"
    And I run "rhizome new definition mechanic"
    And I run "rhizome link story uses mechanic"
    And I run "rhizome annotate story --md notes/comment.md"
    And I run "rhizome snapshot save --log events.jsonl --out snapshot.json"
    And I run "rhizome graph view --snapshot snapshot.json --format dot"
    Then the event log should record node and edge creation for "story" and "mechanic"
    And the snapshot should contain nodes named "story" and "mechanic" linked by "uses"
    And the DOT output should mention "story" and "mechanic" nodes

  Scenario: Rename and delete via porcelain
    Given a fresh porcelain workspace
    When I run "rhizome new definition alpha"
    And I run "rhizome new definition beta"
    And I run "rhizome link alpha uses beta"
    And I run "rhizome rename alpha alpha-renamed"
    And I run "rhizome delete --force beta"
    Then the node file "nodes/alpha-renamed.yaml" should exist
    And the node file "nodes/alpha.yaml" should not exist
    And the event log should contain a "node_updated" for "alpha-renamed"
    And the event log should contain a "node_deleted" for "beta"
    And the event log should contain at least one "edge_deleted"
