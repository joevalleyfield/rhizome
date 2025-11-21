# Node format

This document defines the canonical on-disk representation of a Rhizome node.
Node files are deterministic, stable across round-trips, and serve as the atomic
units of the Backbone Graph.

```text
type: definition | instance | annotation
id: <uuid>
name: <string?>

semantic:
  inputs: []
  outputs: []
  edges: []      # semantic edges only

body:
  format: markdown | python | json | ast | whatever
  content: |
    <free text/code/markdown/etc>

meta:
  tags: []
  created: <timestamp>
  modified: <timestamp>
```
