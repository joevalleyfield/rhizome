Feature: Ingest Bundle Proposal
  As a user
  I want to apply a bundle proposal to the graph
  So that I can turn my markdown designs into actual graph nodes

  Scenario: Apply a bundle proposal to the graph
    Given a markdown file at "tests/data/markdown/simple.md"
    And I run the markdown bundle CLI into "artifacts/markdown_bundle/simple.json"
    When I run the bundle apply command with the proposal "artifacts/markdown_bundle/simple.json"
    Then the event log should contain "node_created" events for the proposed nodes
    And the graph should contain the nodes from the proposal

  Scenario: Round-trip export from bundle to markdown
    Given a markdown file at "tests/data/markdown/simple.md"
    And I run the markdown bundle CLI into "artifacts/markdown_bundle/simple.json"
    And I run the bundle apply command with the proposal "artifacts/markdown_bundle/simple.json"
    When I run the bundle export command for "bundle-simple" into "artifacts/markdown_bundle/exported.md"
    Then the exported markdown file should contain "Title"
    And the exported markdown file should contain "## Section A"
    And the exported markdown file should contain "Content A"
