Feature: Append annotations via CLI
  Tools can attach annotations to nodes without reducer knowledge.

  Scenario: Attach an annotation to a definition node
    Given a fresh porcelain workspace
    And a markdown file "story.md" with the following content:
      """
      # story
      """
    When I run "rhizome bundle accept --from-md story.md --apply"
    And I run "rhizome append-annotation story --body note-body --name note-1 --attachment-role review --annotation-role comment --state open --path section:1"
    Then the event log should contain at least one "annotation_created"
    And the event log should include an annotation attached to "story"
