Feature: Event log append and replay

  Scenario: Append events and replay them in order
    Given an empty event log file
    When I append two valid events to the log
    Then replaying the log should yield the same events in order

