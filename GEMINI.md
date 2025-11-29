# Gemini Workspace Context: Rhizome

This document provides context for the Rhizome project, a nonlinear knowledge workspace.

## Project Overview

Rhizome is a graph-based knowledge management system that runs on the local filesystem. It's built around three core concepts:

*   **Nodes:** Atomic units of knowledge, stored as YAML files. Nodes can be definitions, instances, or annotations.
*   **Edges:** Typed relationships that connect nodes.
*   **Event Log:** An append-only log of all changes to the graph, stored as JSONL.

The project is a hybrid Python and Node.js application. The core logic and CLI are written in Python, while Node.js is used for scripting and documentation generation.

## Building and Running

### Installation

The project uses `pip` for Python dependencies and `npm` for Node.js dependencies.

To install Python dependencies:
```bash
pip install -e .
```

To install Node.js dependencies:
```bash
npm install
```

### Running the CLI

The main entrypoint for the application is the `rhizome` command-line interface.

```bash
rhizome --help
```

### Key Commands

*   `rhizome new definition <name>`: Create a new definition node.
*   `rhizome new instance <name> --of <definition>`: Create a new instance node.
*   `rhizome link <source> <verb> <target>`: Create a semantic edge between two nodes.
*   `rhizome append-annotation <target> --body "<content>"`: Attach an annotation to a node (accepts `--body-file`).
*   `rhizome graph view --log events.jsonl`: View the graph from an event log.
*   `rhizome snapshot save --log events.jsonl --out snapshot.json`: Create a snapshot of the graph.

### Testing

The project uses `pytest` for Python tests and `behave` for higher-level feature tests.

*   **Unit Tests:** Run `pytest` to execute the Python unit tests. Test files are mirrored under `tests/`.
*   **Feature Tests:** The `features/` directory contains `.feature` files for `behave`.
*   **CI Script:** The `ci-local.sh` script is the canonical way to run all local checks. It runs `pytest`, `behave`, and `markdownlint-cli2`.

## Development Conventions

*   **Architecture Diagrams:** The project uses Mermaid.js to generate architecture diagrams. The source for these diagrams is in `.md` files in the `schema/` directory. To render them, run: `npm run render:architecture`.
*   **CLI:** The CLI is built using Python's `argparse` library. The implementation can be found in `src/rhizome/porcelain/cli.py`.
*   **Coding Style:**
    *   **Python:** Use Python 3.11+, 4-space indentation, and snake_case for modules. Run `ruff format` to format Python code.
    *   **TypeScript/ESM:** Use 2-space indentation.
*   **Data Model:** The core data models (Node, Edge, Event) are defined as Python classes and documented in the `schema/` directory.
*   **Event Sourcing:** The application follows an event sourcing pattern, where the state of the graph is derived from replaying the event log.
*   **Porcelain and Plumbing:** The project distinguishes between "porcelain" (user-facing interfaces like the CLI) and "plumbing" (the core underlying logic).
