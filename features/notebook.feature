Feature: Notebook Bridge
  As a user
  I want to ingest notebook sessions as Rhizome graphs
  So that I can reason about my nonlinear thought processes

  Scenario: Ingesting a simple notebook session
    Given a notebook session "nb-1" with the following cells:
      | id     | type     | source          |
      | cell-1 | markdown | # Introduction  |
      | cell-2 | code     | print("Hello")  |
    When the notebook session is bridged to events
    Then the graph should contain a node "cell-1"
    And the graph should contain a node "cell-2"
    And "cell-1" should be linked to "cell-2" with role "next"
    And the node "cell-1" should have a meta tag "notebook:nb-1"
    And the node "cell-1" should have meta order 0
    And the node "cell-2" should have meta order 1
