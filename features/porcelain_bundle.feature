# Porcelain bundle provenance

Feature: Porcelain bundle provenance

  Scenario: Filter a log to a bundle via porcelain CLI
    Given a fresh porcelain workspace
    And a markdown file "nodes.md" with the following content:
      """
      # story

      uses: mechanic

      # mechanic
      """
    When I run "rhizome bundle accept --from-md nodes.md --apply"
    And a bundle file selecting "story" and "mechanic"
    And I run "rhizome bundle provenance --bundle bundle.yaml --log .rhizome/events/events.jsonl --out sublog.jsonl"
    Then the file "sublog.jsonl" should contain 4 events
