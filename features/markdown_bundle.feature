Feature: Generate bundle proposals from markdown

  Scenario: Convert a simple markdown file into a bundle proposal via CLI
    Given a markdown file at "tests/data/markdown/simple.md"
    When I run the markdown bundle CLI into "artifacts/markdown_bundle/simple.json"
    Then the bundle proposal exists with 4 nodes and 5 edges
    And the CLI bundle matches the API proposal
