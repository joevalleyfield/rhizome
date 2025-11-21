Feature: DOT output for snapshots

  Scenario: View a snapshot as DOT
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow into a temp directory
    And I save a snapshot from that flow's events
    Then viewing the snapshot as DOT prints a graph with 3 nodes and 2 edges
