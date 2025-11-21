# Parsing and Heuristics

Rhizome distinguishes between canonical structure (nodes, edges, events) and
heuristic structure derived from user-authored Markdown or code.

This document will define how Pandoc, AST extraction, and other importers
produce suggested nodes or edges without mutating canonical state.
