Feature: Porcelain bundle sublog

  Scenario: Filter a log to a bundle via porcelain CLI
    Given a fresh porcelain workspace
    And a markdown note at "notes/comment.md" containing "Bundle note"
    When I run "rhizome new definition story"
    And I run "rhizome new definition mechanic"
    And I run "rhizome link story uses mechanic"
    And I run "rhizome annotate story --md notes/comment.md"
    And a bundle file selecting "story" and "mechanic"
    And I run "rhizome bundle sublog --bundle bundle.yaml --log events.jsonl --out sublog.jsonl"
    Then the file "sublog.jsonl" should contain 3 events
