Feature: Porcelain CLI drives graph operations

  The porcelain UX should let a user work with Rhizome without touching raw
  YAML. This scenario captures the happy path for creating nodes and linking
  them via the `bundle accept` command.

  Scenario: Create and inspect nodes via the porcelain CLI
    Given a fresh porcelain workspace
    And a markdown file "story.md" with the following content:
      """
      # story

      uses: mechanic

      # mechanic
      """
    When I run "rhizome bundle accept --from-md story.md --apply"
    And I run "rhizome snapshot save --log .rhizome/events/events.jsonl --out snapshot.json"
    And I run "rhizome graph view --snapshot snapshot.json --format dot"
    Then the event log should record node and edge creation for "story" and "mechanic"
    And the snapshot should contain nodes named "story" and "mechanic" linked by "uses"
    And the DOT output should mention "story" and "mechanic" nodes

  Scenario: Rename and delete via porcelain
    Given a fresh porcelain workspace
    And a markdown file "nodes.md" with the following content:
      """
      # alpha

      uses: beta

      # beta
      """
    When I run "rhizome bundle accept --from-md nodes.md --apply"
    And I run "rhizome rename alpha alpha-renamed"
    And I run "rhizome delete --force beta"
    Then the node file "nodes/alpha-renamed.meta.yaml" should exist
    And the node file "nodes/alpha.meta.yaml" should not exist
    And the event log should contain a "node_updated" for "alpha-renamed"
    And the event log should contain a "node_deleted" for "beta"
    And the event log should contain at least one "edge_deleted"
