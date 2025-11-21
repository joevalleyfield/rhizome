Feature: Event log CLI

  Scenario: Append an event via CLI and replay it
    Given an empty event log file for the CLI
    When I append a valid event via the CLI
    Then replaying the log via the CLI should yield that event
