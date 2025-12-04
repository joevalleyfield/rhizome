Feature: Conversation Projection
  As a user
  I want to project a conversation transcript
  So that utterances replay deterministically

  Scenario: Projecting the cliptools transcript to a structural bundle
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation in structural mode
    Then the resulting graph should have 2 nodes and 1 edge in order
    Then the CLI and API structural bundles should be equivalent
    And the structural bundle can be viewed via the viewer CLI

  Scenario: Projecting the cliptools transcript to append_message events
    Given the conversation transcript "tests/data/transcript/cliptools_sample.md"
    When I project the conversation in event mode
    Then the append_message events should preserve order and content
    And the CLI and API event bundles should be equivalent
