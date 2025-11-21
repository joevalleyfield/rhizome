Feature: Flow instantiation produces nodes, edges, and a graph

  Scenario: Instantiate a simple flow spec into events and replay
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow into "artifacts/test_flow_simple"
    Then the events file exists with 5 entries
    And replaying the events yields a graph with 3 nodes and 2 edges

  Scenario: Build a flow via CLI and replay
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow via CLI into "artifacts/test_flow_simple_cli"
    Then the events file exists with 5 entries
    And replaying the events yields a graph with 3 nodes and 2 edges
