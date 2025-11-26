Feature: Viewer CLI renders graphs, events, and bundles

  Scenario: View a flow via the viewer CLI
    Given a flow spec at "tests/data/flows/simple_flow_spec.yaml"
    When I build the flow into a temp directory
    And I view the graph via the viewer CLI as "text"
    And I view the graph via the viewer CLI as "dot"
    And I view the events via the viewer CLI
    And I view the bundle "tests/data/bundles/simple_flow_subset.yaml" via the viewer CLI
    Then the viewer text output lists 3 nodes and 2 edges
    And the viewer DOT output includes 3 nodes and 2 edges
    And the viewer events output lists 5 events
    And the viewer bundle output mentions "bundle-simple-flow" and "edge-first"
