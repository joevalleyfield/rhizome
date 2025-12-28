Feature: Projection round trip
  As a projection maintainer
  I want to verify projection round-trips across multiple surfaces
  So that `snapshot view` can consume every CLI path deterministically

  Scenario: Conversation structural bundle → viewer
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation in structural mode
    Then the resulting graph should have 2 nodes and 1 edge in order
    And the structural bundle can be viewed via the viewer CLI

  Scenario: Notebook CLI output matches API session events (porcelain enforced)
    Given the notebook fixture "tests/data/notebook/roundtrip.json"
    When I bridge the fixture to a temporary log via the CLI
    Then the notebook CLI events should match the API session events ignoring provenance stamps

  Scenario: Conversation events → reducer → viewer
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation to events and view it through snapshot view
    Then the snapshot view summary should report 2 nodes and 1 edge

  Scenario: Notebook events → reducer → viewer
    When I bridge the notebook "tests/data/notebook/roundtrip.json" to events and view snapshot view
    Then the snapshot view summary should report 3 nodes and 3 edges
    And the snapshot view output should mention "role=next"

  Scenario: Source-tree projection → viewer
    When I apply the source-tree projection from "tests/data/source_tree/simple/nodes" and view snapshot view
    Then the snapshot view summary should report 4 nodes and 7 edges
    And the snapshot view output should mention "role=section"

  Scenario: Mixed projection (Conversation + Notebook)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I combine the conversation fixture with the notebook projection and view the snapshot
    Then the snapshot view summary should report 5 nodes and 4 edges
    And the snapshot view output should mention "role=next"

  Scenario: Mixed projection (Conversation + Source-Tree)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I combine the conversation fixture with the source-tree projection from "tests/data/source_tree/simple/nodes" and view the snapshot
    Then the snapshot view summary should report 6 nodes and 8 edges
    And the snapshot view output should mention "role=section"

  Scenario: Cross-projection ordering (Notebook → Conversation → Notebook)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    And I start a log from that conversation fixture
    When I append the notebook projection from "tests/data/notebook/roundtrip.json" to the log
    And I append the notebook projection from "tests/data/notebook/roundtrip_update.json" to the log using the previous notebook version
    And I view the snapshot of the log
    Then the snapshot view summary should report 7 nodes and 7 edges
    And the snapshot view output should mention "role=next"

  Scenario: Cross-projection ordering (Source-tree ↔ Conversation)
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    And I start a log from that conversation fixture
    When I merge the source-tree projection from "tests/data/source_tree/simple/nodes" into the log
    And I view the snapshot of the log
    Then the snapshot view summary should report 6 nodes and 8 edges
    And the snapshot view output should mention "role=section"
