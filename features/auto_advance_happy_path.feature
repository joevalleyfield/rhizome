# Auto-advance complete projection

Feature: Auto-advance complete projection

  Background:
    Given a fresh porcelain workspace

  Scenario: Default auto-advance after log append
    When I append a node_created event via the porcelain log append command
    Then the projection frontier for "source-tree" should be synchronized
    And the projection base snapshot for "source-tree" should exist
