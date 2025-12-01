Feature: Projection round trip
  As a projection maintainer
  I want to verify projection round-trips across multiple surfaces
  So that `snapshot view` can consume every CLI path deterministically

  Scenario: Conversation structural bundle → viewer
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation in structural mode
    Then the resulting graph should have 2 nodes and 1 edge in order
    And the structural bundle can be viewed via the viewer CLI

  Scenario: Conversation events → reducer → viewer
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation to events and view it through snapshot view
    Then the snapshot view summary should report 2 nodes and 1 edge

  Scenario: Notebook events → reducer → viewer
    When I bridge the notebook "tests/data/notebook/roundtrip.json" to events and view snapshot view
    Then the snapshot view summary should report 2 nodes and 1 edge
    And the snapshot view output should mention "role=next"

  Scenario: Source-tree projection → viewer
    When I apply the source-tree projection from "tests/data/source_tree/simple/nodes" and view snapshot view
    Then the snapshot view summary should report 4 nodes and 4 edges
    And the snapshot view output should mention "role=section"

  Scenario: Mixed projection (Conversation + Notebook)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I combine the conversation fixture with the notebook projection and view the snapshot
    Then the snapshot view summary should report 4 nodes and 2 edges
    And the snapshot view output should mention "role=next"

  Scenario: Mixed projection (Conversation + Source-Tree)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I combine the conversation fixture with the source-tree projection from "tests/data/source_tree/simple/nodes" and view the snapshot
    Then the snapshot view summary should report 6 nodes and 5 edges
    And the snapshot view output should mention "role=section"
