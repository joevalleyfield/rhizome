# Bundle CLI filters event logs

Feature: Bundle CLI filters event logs

  Scenario: Create a bundle provenance slice and replay it
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow into "artifacts/test_flow_bundle"
    And I create a bundle file selecting the sequence and story nodes
    And I run the bundle CLI to produce a provenance slice
    Then the sublog file exists with 3 events
    And replaying the sublog yields a graph with 2 nodes and 1 edges
