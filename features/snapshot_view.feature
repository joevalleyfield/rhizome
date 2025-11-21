Feature: Snapshot and view graph outputs

  Scenario: Save a snapshot from a flow log and view it
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow into a temp directory
    And I save a snapshot from that flow's events
    Then the snapshot file exists
    And viewing the snapshot prints a graph summary with 3 nodes and 2 edges
